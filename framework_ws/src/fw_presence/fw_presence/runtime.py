"""Common cancellation, deadlines and one-at-a-time admission for the voice nodes."""

import os
import subprocess
import threading
import time
from pathlib import Path

import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node


AUDIO = Path(os.environ.get("FW_AUDIO_HOME", "~/.local/share/framework-voice")).expanduser()
PYTHON = AUDIO / "venv/bin/python"


def valid(text, limit):
    return bool(text.strip()) and "\0" not in text and len(text.encode()) <= limit


def display(text):
    return "".join(c if c.isprintable() else " " for c in text)


class Stopped(Exception):
    pass


def run_tool(command, data, check):
    """Feed stdin once. Reap the child on cancel, timeout or failure."""
    check()
    # A pipe can fill while the child imports its model. Keep input seekable in RAM.
    with os.fdopen(os.memfd_create("voice"), "w+b") as source:
        source.write(data)
        source.seek(0)
        with subprocess.Popen(command, stdin=source, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL) as child:
            try:
                while True:
                    check()
                    try:
                        output, _ = child.communicate(timeout=0.1)
                        if child.returncode:
                            raise OSError(f"{Path(command[0]).name} failed")
                        return output
                    except subprocess.TimeoutExpired:
                        continue
            finally:
                if child.poll() is None:
                    child.kill()


def wait_for(future, check):
    ready = threading.Event()
    future.add_done_callback(lambda _: ready.set())
    while not ready.wait(0.05):
        check()
    return future.result()


def request(client, goal, check, feedback=None):
    """The executor spins independently. Cancel even if admission arrives late."""
    while not client.wait_for_server(timeout_sec=0.1):
        check()
    check()
    pending = client.send_goal_async(goal, feedback_callback=feedback)
    try:
        handle = wait_for(pending, check)
    except Stopped:
        def cancel_late(future):
            if rclpy.ok() and future.result().accepted:
                future.result().cancel_goal_async()
        pending.add_done_callback(cancel_late)
        raise
    if not handle.accepted:
        raise Stopped("BUSY")
    result = handle.get_result_async()
    try:
        return wait_for(result, check).result
    except Stopped:
        if rclpy.ok():
            handle.cancel_goal_async()
            done = threading.Event()
            result.add_done_callback(lambda _: done.set())
            done.wait(1)
        raise


class Worker(Node):
    def __init__(self, name, action, endpoint, limit, validate):
        super().__init__(name)
        self.action = action
        self.slot = threading.Lock()
        self.stopping = threading.Event()

        def admit(goal):
            if 1 <= goal.max_seconds <= limit and validate(goal) and self.slot.acquire(False):
                return GoalResponse.ACCEPT
            return GoalResponse.REJECT

        self.server = ActionServer(
            self, action, endpoint, self.execute, callback_group=ReentrantCallbackGroup(),
            goal_callback=admit, result_timeout=30,
            cancel_callback=lambda _: CancelResponse.ACCEPT)

    def execute(self, handle):
        self.deadline = time.monotonic() + handle.request.max_seconds

        def check():
            if self.stopping.is_set() or not rclpy.ok() or handle.is_cancel_requested:
                raise Stopped("CANCELED")
            if time.monotonic() >= self.deadline:
                raise Stopped("TIMEOUT")

        def phase(name):
            check()
            handle.publish_feedback(self.action.Feedback(phase=name))

        try:
            try:
                check()
                result = self.work(handle.request, check, phase)
                check()
            except Stopped as exc:
                result = self.action.Result(code=str(exc))
            except Exception as exc:
                self.get_logger().error(f"Worker failed ({type(exc).__name__}). See docs/VOICE.md")
                result = self.action.Result(code="UNAVAILABLE")
            if handle.is_cancel_requested:
                handle.canceled()
                return self.action.Result(code="CANCELED")
            if result.code in ("OK", "EMPTY"):
                handle.succeed()
            else:
                handle.abort()
            return result
        finally:
            self.slot.release()


def serve(factory):
    rclpy.init()
    node = factory()
    pool = MultiThreadedExecutor(num_threads=3)
    pool.add_node(node)
    try:
        pool.spin()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.stopping.set()
        pool.shutdown()
        node.destroy_node()
        rclpy.try_shutdown()
