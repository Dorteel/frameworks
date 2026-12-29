"""Local terminal owns the conversation. Only state labels are broadcast."""

import argparse
import select
import sys
import threading
import time
import uuid

import rclpy
from fw_interfaces.action import Ask, Listen, Speak
from rclpy.action import ActionClient
from rclpy.executors import ExternalShutdownException, SingleThreadedExecutor
from rclpy.node import Node
from rclpy.utilities import remove_ros_args
from std_msgs.msg import String

from .logic import after_wake
from .runtime import Stopped, display, request, valid


class Desk(Node):
    def __init__(self, args):
        super().__init__("presence")
        self.args = args
        self.state = self.create_publisher(String, "voice/state", 1)
        self.ears = ActionClient(self, Listen, "voice/listen")
        self.assistant = ActionClient(self, Ask, "voice/ask")
        self.voice = ActionClient(self, Speak, "voice/speak")
        self.hands_free = args.wake
        self.label = None

    def show(self, label):
        if self.label != label:
            self.label = label
            self.state.publish(String(data=label))
            print(f"[{label}]", flush=True)

    def call(self, client, goal):
        deadline = time.monotonic() + goal.max_seconds + 5

        def check():
            if not rclpy.ok():
                raise Stopped("QUIT")
            if time.monotonic() > deadline:
                raise Stopped("TIMEOUT")
            if self.args.once is None and select.select([sys.stdin], [], [], 0)[0]:
                line = sys.stdin.readline()
                self.hands_free = False
                raise Stopped("QUIT" if not line or line.strip() == "/quit" else "CANCELED")

        def feedback(message):
            phase = message.feedback.phase
            if phase == "listening":
                self.show("waiting for Hey Atlas" if self.hands_free else "listening")
            elif phase in ("transcribing", "synthesizing", "speaking"):
                self.show(phase)

        result = request(client, goal, check, feedback)
        if result.code not in ("OK", "EMPTY"):
            raise Stopped(result.code)
        return result

    def listen(self):
        self.show("opening microphone")
        result = self.call(self.ears, Listen.Goal(max_seconds=35))
        if result.code == "EMPTY":
            return None
        text = result.text
        if self.hands_free:
            text = after_wake(text)
            if text == "":
                self.show("opening microphone")
                text = self.call(self.ears, Listen.Goal(max_seconds=35)).text
        if text:
            print("You:", display(text), flush=True)
        return text

    def turn(self, text):
        if not valid(text, 1024):
            raise Stopped("INVALID")
        self.show("thinking")
        goal = Ask.Goal(job_id=uuid.uuid4().hex, skill="conversation",
                        question=text, max_seconds=30)
        reply = self.call(self.assistant, goal)
        if not valid(reply.answer, 4096):
            raise Stopped("INVALID")
        print("Atlas:", display(reply.answer), flush=True)
        for hit in reply.citations:
            print("Source:", display(hit.title), display(hit.locator), display(hit.source_id))
        if self.args.audio:
            self.call(self.voice, Speak.Goal(text=reply.answer, max_seconds=90))

    def interact(self):
        if self.args.once is not None:
            self.turn(self.args.once)
            self.show("idle")
            return
        print("Type a question or /quit. During a turn press Enter to interrupt.")
        if self.args.audio:
            print("Enter starts the mic. /wake enables hands-free. Enter pauses it.")
        while rclpy.ok():
            try:
                if self.hands_free:
                    text = self.listen()
                else:
                    self.show("idle")
                    text = input("> ").strip()
                    if text == "/quit":
                        return
                    if self.args.audio and text == "/wake":
                        self.hands_free = True
                        continue
                    if self.args.audio and not text:
                        text = self.listen()
                if text:
                    self.turn(text)
            except Stopped as exc:
                if str(exc) == "QUIT":
                    return
                self.hands_free = False
                self.show("interrupted" if str(exc) == "CANCELED" else "error")
                print(str(exc), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", help="Ask one typed question, then exit")
    parser.add_argument("--audio", action="store_true", help="Enable Enter-to-talk and speech")
    parser.add_argument("--wake", action="store_true", help="Listen for Hey Atlas (enables audio)")
    args = parser.parse_args(remove_ros_args(args=sys.argv)[1:])
    args.audio = args.audio or args.wake
    rclpy.init()
    desk = Desk(args)
    pool = SingleThreadedExecutor()
    pool.add_node(desk)

    def spin():
        try:
            pool.spin()
        except ExternalShutdownException:
            pass

    thread = threading.Thread(target=spin)
    thread.start()
    try:
        desk.interact()
    except (EOFError, KeyboardInterrupt):
        pass
    except Stopped as exc:
        raise SystemExit(str(exc))
    finally:
        pool.shutdown()
        thread.join()
        desk.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
