import os
from pathlib import Path

from fw_interfaces.action import Listen
from fw_presence.runtime import AUDIO, PYTHON, Worker, run_tool, serve, valid

from .logic import capture


def transcribe(audio, check):
    return run_tool([PYTHON, "-I", Path(__file__).with_name("transcribe.py"),
                     AUDIO / "ggml-tiny.en.bin"], audio, check).decode().strip()


class Ears(Worker):
    def __init__(self):
        super().__init__("ears", Listen, "voice/listen", 40, lambda _: True)
        self.threshold = int(os.getenv("FW_MIC_THRESHOLD", "450"))
        if not 1 <= self.threshold <= 32767:
            raise ValueError("FW_MIC_THRESHOLD must be 1..32767")

    def work(self, goal, check, phase):
        phase("listening")
        audio = capture(os.getenv("FW_MIC", "default"), self.threshold, check)
        if not audio:
            return Listen.Result(code="EMPTY")
        phase("transcribing")
        text = transcribe(audio, check)
        if not text:
            return Listen.Result(code="EMPTY")
        if not valid(text, 1024):
            return Listen.Result(code="INVALID")
        return Listen.Result(code="OK", text=text)


def main():
    serve(Ears)
