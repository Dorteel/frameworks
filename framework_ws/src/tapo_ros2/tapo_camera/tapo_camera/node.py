import os
import sys
import time
import signal
import json
import tempfile
import threading
import subprocess
from pathlib import Path

import cv2
import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer, CancelResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from std_srvs.srv import SetBool, Trigger
from cv_bridge import CvBridge
from tapo_camera_interfaces.srv import GetFrame, SaveFrame, ListRecordings
from tapo_camera_interfaces.action import Download, Record, Replay, MoveRelative
from .core import rtsp_url, safe_path, check_date, positive, validate_move


class Camera(Node):
    def __init__(self):
        super().__init__('camera')
        for name, value in dict(host='192.168.178.154', credential_prefix='TAPO1', stream='stream2', transport='tcp', output_dir='~/tapo_recordings/camera1', publish_hz=10.0, history_timeout=300.0, history_python='~/ros2_ws/.venvs/tapo/bin/python').items():
            self.declare_parameter(name, value)
        self.host = self.p('host')
        self.prefix = self.p('credential_prefix')
        self.url = rtsp_url(self.host, os.environ[self.prefix+'_USER'], os.environ[self.prefix+'_PASSWORD'], self.p('stream'))
        transport = self.p('transport')
        if transport not in ('tcp','udp'):
            raise ValueError('transport must be tcp or udp')
        os.environ['OPENCV_FFMPEG_CAPTURE_OPTIONS'] = 'rtsp_transport;'+transport
        self.root = Path(self.p('output_dir')).expanduser().resolve()
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.bridge = CvBridge()
        self.group = ReentrantCallbackGroup()
        self.lock = threading.Lock()
        self.history_lock = threading.Lock()
        self.file_lock = threading.Lock()
        self.replay_lock = threading.Lock()
        self.record_lock = threading.Lock()
        self.stop = threading.Event()
        self.enabled = threading.Event(); self.enabled.set()
        self.latest = None
        self.sequence = 0
        self.published = -1
        self.live = self.create_publisher(Image, 'image_raw', qos_profile_sensor_data)
        self.replayed = self.create_publisher(Image, 'replay/image_raw', qos_profile_sensor_data)
        self.services = [self.create_service(kind, name, cb, callback_group=self.group) for kind,name,cb in [(GetFrame,'get_frame',self.get_frame),(SaveFrame,'save_frame',self.save_frame),(ListRecordings,'history/list',self.list_recordings),(SetBool,'set_stream',self.set_stream),(Trigger,'status',self.status)]]
        self.actions = [ActionServer(self, kind, name, execute_callback=cb, cancel_callback=lambda _: CancelResponse.ACCEPT, callback_group=self.group) for kind,name,cb in [(Download,'history/download',self.download),(Record,'record',self.record),(Replay,'replay',self.replay),(MoveRelative,'motor/move_relative',self.move_relative)]]
        self.timer = self.create_timer(1/positive(self.p('publish_hz'),60), self.publish, callback_group=self.group)
        self.worker = threading.Thread(target=self.capture, daemon=True); self.worker.start()

    def p(self, name):
        return self.get_parameter(name).value

    def capture(self):
        while not self.stop.is_set():
            if not self.enabled.is_set():
                self.stop.wait(.2); continue
            cap = None
            try:
                cap = cv2.VideoCapture(self.url, cv2.CAP_FFMPEG, [cv2.CAP_PROP_OPEN_TIMEOUT_MSEC,5000,cv2.CAP_PROP_READ_TIMEOUT_MSEC,5000])
                while cap.isOpened() and self.enabled.is_set() and not self.stop.is_set():
                    ok, frame = cap.read()
                    if not ok: break
                    with self.lock:
                        if self.enabled.is_set():
                            self.sequence += 1
                            self.latest = (frame, time.monotonic(), self.get_clock().now().to_msg(), self.sequence)
            except Exception:
                self.get_logger().warning('Capture failed; retrying')
            finally:
                if cap is not None: cap.release()
                with self.lock: self.latest = None
            self.stop.wait(1)

    def snapshot(self, age=2.0):
        with self.lock:
            item = self.latest
        if not self.enabled.is_set() or item is None or time.monotonic()-item[1] > age:
            raise RuntimeError('No fresh frame')
        return item

    def image(self, frame, stamp, replay=False):
        msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        msg.header.stamp = stamp
        msg.header.frame_id = self.get_namespace().strip('/').replace('/','_') + '_optical_frame'
        return msg

    def publish(self):
        try: frame, _, stamp, seq = self.snapshot()
        except RuntimeError: return
        if seq != self.published:
            self.live.publish(self.image(frame, stamp)); self.published = seq

    def get_frame(self, req, res):
        try:
            frame, _, stamp, _ = self.snapshot(positive(req.max_age_seconds or 2.0,60))
            res.image = self.image(frame,stamp); res.success = True; res.message = 'OK'
        except Exception as exc: res.message = str(exc)
        return res

    def save_frame(self, req, res):
        try:
            frame, *_ = self.snapshot(positive(req.max_age_seconds or 2.0,60))
            with self.file_lock:
                path = safe_path(self.root, req.filename, '.jpg')
                ok, data = cv2.imencode('.jpg', frame)
                if not ok: raise RuntimeError('JPEG encoding failed')
                with path.open('xb') as f: f.write(data.tobytes())
            res.success = True; res.path = str(path); res.message = 'OK'
        except Exception as exc: res.message = str(exc)
        return res

    def set_stream(self, req, res):
        if req.data: self.enabled.set()
        else:
            self.enabled.clear()
            with self.lock: self.latest = None
        res.success = True; res.message = 'Live capture enabled' if req.data else 'Live capture disabled (SD recording unchanged)'
        return res

    def status(self, req, res):
        try: self.snapshot(); fresh = True
        except RuntimeError: fresh = False
        res.success = fresh; res.message = json.dumps({'host':self.host,'enabled':self.enabled.is_set(),'fresh_frame':fresh})
        return res

    def command(self, operation, *args):
        return [str(Path(self.p('history_python')).expanduser()),'-m','tapo_camera.history',self.host,self.prefix,operation,*map(str,args)]

    def list_recordings(self, req, res):
        try:
            date = check_date(req.date)
            if not self.history_lock.acquire(blocking=False): raise RuntimeError('Camera history API busy')
            try:
                proc = subprocess.run(self.command('list',date), capture_output=True,text=True,timeout=30,check=True)
                res.recordings_json = json.dumps(json.loads(proc.stdout)); res.success = True; res.message = 'OK'
            finally: self.history_lock.release()
        except Exception: res.message = 'Recording query failed or camera busy; check date and credentials'
        return res

    def finish(self, goal, result, error=None):
        if goal.is_cancel_requested:
            result.success = False; result.message = 'Canceled'; goal.canceled()
        elif error:
            result.success = False; result.message = error; goal.abort()
        else:
            result.success = True; result.message = 'OK'; goal.succeed()
        return result

    def download(self, goal):
        res = Download.Result(); req = goal.request
        if not self.history_lock.acquire(blocking=False): return self.finish(goal,res,'History API busy')
        proc = None
        try:
            if req.start_time <= 0 or not 0 < req.end_time-req.start_time <= 3600: raise ValueError('Require positive Unix timestamps, interval at most one hour')
            with tempfile.TemporaryDirectory(dir=self.root) as tmp:
                with self.file_lock: target = safe_path(self.root,req.filename,'.mp4')
                staging = Path(tmp)/target.name
                with tempfile.TemporaryFile() as logs:
                    proc = subprocess.Popen(self.command('download',req.start_time,req.end_time,staging), stdout=logs,stderr=logs,start_new_session=True)
                    deadline = time.monotonic()+positive(self.p('history_timeout'),3600)
                    try:
                        while proc.poll() is None:
                            if goal.is_cancel_requested or self.stop.is_set(): return self.finish(goal,res,'Interrupted')
                            if time.monotonic()>deadline: raise TimeoutError('Download timed out')
                            feedback = Download.Feedback(); feedback.status = 'Downloading historical media'; goal.publish_feedback(feedback)
                            time.sleep(.5)
                    finally:
                        if proc.poll() is None:
                            os.killpg(proc.pid, signal.SIGTERM)
                            try: proc.wait(timeout=3)
                            except subprocess.TimeoutExpired: os.killpg(proc.pid,signal.SIGKILL); proc.wait()
                if proc.returncode or not staging.is_file() or staging.stat().st_size == 0: raise RuntimeError('Download failed or produced no file')
                self.validate_video(staging)
                if goal.is_cancel_requested: return self.finish(goal,res)
                with self.file_lock: os.link(staging,target)
                res.path = str(target)
            return self.finish(goal,res)
        except Exception as exc: return self.finish(goal,res,str(exc))
        finally: self.history_lock.release()

    def move_relative(self, goal):
        res = MoveRelative.Result()
        if not self.history_lock.acquire(blocking=False):
            return self.finish(goal, res, 'Camera management API busy')
        try:
            pan, tilt = validate_move(goal.request.pan, goal.request.tilt)
            if goal.is_cancel_requested or self.stop.is_set():
                return self.finish(goal, res, 'Interrupted before dispatch')
            feedback = MoveRelative.Feedback()
            feedback.status = 'Sending relative motor command'
            goal.publish_feedback(feedback)
            subprocess.run(self.command('move', pan, tilt), capture_output=True,
                           text=True, timeout=30, check=True)
            # API acknowledgement does not establish that physical motion finished.
            if goal.is_cancel_requested:
                res.message = 'Canceled after dispatch; camera may still move'
                goal.canceled()
            else:
                res.success = True
                res.message = 'Motor command acknowledged; physical completion not verified'
                goal.succeed()
            return res
        except ValueError as exc:
            return self.finish(goal, res, str(exc))
        except Exception:
            return self.finish(goal, res, 'Motor API failed or timed out; physical movement unknown')
        finally:
            self.history_lock.release()

    def validate_video(self,path):
        cap = cv2.VideoCapture(str(path))
        try:
            ok,_ = cap.read()
            if not ok: raise RuntimeError('Output video cannot be decoded')
        finally: cap.release()

    def record(self, goal):
        res = Record.Result(); req = goal.request
        writer = None
        if not self.record_lock.acquire(blocking=False): return self.finish(goal,res,'Recording busy')
        try:
            duration = positive(req.duration_seconds,3600)
            fps = positive(self.p('publish_hz'),60)
            frame,*_ = self.snapshot()
            with self.file_lock: target = safe_path(self.root,req.filename,'.mp4')
            with tempfile.TemporaryDirectory(dir=self.root) as tmp:
                staging = Path(tmp)/target.name
                writer = cv2.VideoWriter(str(staging),cv2.VideoWriter_fourcc(*'mp4v'),fps,(frame.shape[1],frame.shape[0]))
                try:
                    if not writer.isOpened(): raise RuntimeError('Cannot open video writer')
                    start = time.monotonic(); tick = start
                    while time.monotonic()-start < duration:
                        if goal.is_cancel_requested or self.stop.is_set(): return self.finish(goal,res,'Interrupted')
                        frame,*_ = self.snapshot()
                        writer.write(frame)
                        feedback = Record.Feedback(); feedback.elapsed_seconds = float(time.monotonic()-start); goal.publish_feedback(feedback)
                        tick += 1/fps; time.sleep(max(0,tick-time.monotonic()))
                finally: writer.release()
                self.validate_video(staging)
                if goal.is_cancel_requested: return self.finish(goal,res)
                with self.file_lock: os.link(staging,target)
                res.path = str(target)
            return self.finish(goal,res)
        except Exception as exc: return self.finish(goal,res,str(exc))
        finally: self.record_lock.release()

    def replay(self, goal):
        res = Replay.Result(); req = goal.request
        if not self.replay_lock.acquire(blocking=False): return self.finish(goal,res,'Replay busy')
        cap = None
        try:
            speed = positive(req.speed or 1.0,8)
            path = safe_path(self.root,req.filename,'.mp4',existing=True)
            cap = cv2.VideoCapture(str(path)); fps = cap.get(cv2.CAP_PROP_FPS)
            if not cap.isOpened() or not fps > 0: raise RuntimeError('Cannot open video')
            start = time.monotonic()
            while not self.stop.is_set():
                if goal.is_cancel_requested: return self.finish(goal,res)
                ok,frame = cap.read()
                if not ok: break
                self.replayed.publish(self.image(frame,self.get_clock().now().to_msg(),True))
                res.frames += 1
                feedback = Replay.Feedback(); feedback.position_seconds = float(res.frames/fps); goal.publish_feedback(feedback)
                self.stop.wait(max(0,start+res.frames/fps/speed-time.monotonic()))
            return self.finish(goal,res,None if res.frames and not self.stop.is_set() else 'No frames or interrupted')
        except Exception as exc: return self.finish(goal,res,str(exc))
        finally:
            if cap is not None: cap.release()
            self.replay_lock.release()

    def close(self):
        self.stop.set(); self.worker.join(timeout=12)


def main():
    rclpy.init(); node = Camera(); executor = MultiThreadedExecutor(num_threads=8); executor.add_node(node)
    try: executor.spin()
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException): pass
    finally:
        node.close(); executor.shutdown(); node.destroy_node()
        if rclpy.ok(): rclpy.shutdown()
