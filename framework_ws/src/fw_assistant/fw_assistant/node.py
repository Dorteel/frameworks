import json
import os
import re
import sys
import time
import uuid
from collections import deque
from pathlib import Path

from fw_interfaces.action import Ask
from fw_presence.runtime import Stopped, Worker, request, run_tool, serve, valid
from rclpy.action import ActionClient

from .logic import messages, route


class Assistant(Worker):
    def __init__(self):
        super().__init__("assistant", Ask, "voice/ask", 35, lambda g: (
            g.skill == "conversation" and re.fullmatch("[0-9a-f]{32}", g.job_id)
            and valid(g.question, 1024)))
        self.lookup = ActionClient(self, Ask, "ask")
        self.model = os.environ.get("FW_CHAT_MODEL")
        self.port = os.getenv("FW_CHAT_PORT", "11434")
        self.history = deque(maxlen=4)

    def work(self, goal, check, phase):
        kind, text = route(goal.question, self.model)
        phase(kind)
        if kind == "reply":
            return Ask.Result(code="OK", answer=text)
        if kind == "lookup":
            if not valid(text, 256):
                raise Stopped("INVALID")
            seconds = min(5, int(self.deadline - time.monotonic()))
            if seconds < 1:
                raise Stopped("TIMEOUT")
            child = Ask.Goal(job_id=uuid.uuid4().hex, question=text,
                             skill="lookup", max_seconds=seconds)
            return request(self.lookup, child, check)
        payload = json.dumps(messages(self.history, text)).encode()
        answer = run_tool([sys.executable, "-I", Path(__file__).with_name("chat.py"),
                           self.port, self.model], payload, check).decode().strip()
        check()
        if not valid(answer, 4096):
            raise Stopped("INVALID")
        self.history.append((text, answer))
        return Ask.Result(code="OK", answer=answer)


def main():
    serve(Assistant)
