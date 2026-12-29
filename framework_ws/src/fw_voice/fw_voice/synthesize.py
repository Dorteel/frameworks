"""Generate one in-memory WAV using the isolated Piper installation."""

import io
import json
import sys
import wave
from pathlib import Path

import onnxruntime as ort
from piper.config import PiperConfig
from piper.voice import PiperVoice


def main():
    model = sys.argv[1]
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    session = ort.InferenceSession(model, sess_options=options, providers=["CPUExecutionProvider"])
    config = PiperConfig.from_dict(json.loads(Path(model + ".json").read_text()))
    voice = PiperVoice(session=session, config=config)
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        voice.synthesize_wav(sys.stdin.read(), wav)
    sys.stdout.buffer.write(buffer.getvalue())


if __name__ == "__main__":
    main()
