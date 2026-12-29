"""Executed by the isolated audio Python. No ROS imports or model downloads."""

import sys
from pathlib import Path

import numpy as np
from pywhispercpp.model import Model


def main():
    model = Path(sys.argv[1]).resolve(strict=True)
    samples = np.frombuffer(sys.stdin.buffer.read(), dtype="<i2").astype(np.float32) / 32768
    decoder = Model(str(model), n_threads=4, language="en", print_progress=False,
                    print_realtime=False, redirect_whispercpp_logs_to=None)
    print(" ".join(s.text.strip() for s in decoder.transcribe(samples)))


if __name__ == "__main__":
    main()
