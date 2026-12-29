import os
from pathlib import Path

from fw_interfaces.action import Speak
from fw_presence.runtime import AUDIO, PYTHON, Worker, display, run_tool, serve, valid


def synthesize(text, check):
    model = AUDIO / "en_US-lessac-medium.onnx"
    if not model.is_file() or not model.with_suffix(".onnx.json").is_file():
        raise FileNotFoundError("Run tools/setup_voice.sh audio")
    return run_tool([PYTHON, "-I", Path(__file__).with_name("synthesize.py"), model],
                    display(text).encode(), check)


class Voice(Worker):
    def __init__(self):
        super().__init__("voice", Speak, "voice/speak", 90, lambda g: valid(g.text, 4096))

    def work(self, goal, check, phase):
        phase("synthesizing")
        wav = synthesize(goal.text, check)
        phase("speaking")
        run_tool(["aplay", "-q", "-D", os.getenv("FW_SPEAKER", "default")], wav, check)
        return Speak.Result(code="OK")


def main():
    serve(Voice)
