"""16 kHz, signed little-endian mono PCM. One 20 ms frame is 640 bytes."""

import os
import select
import subprocess
from array import array
from collections import deque


def utterance(frames, threshold):
    lead = deque(maxlen=15)
    audio = bytearray()
    voiced = quiet = 0
    for index, frame in enumerate(frames):
        samples = array("h", frame)
        loud = sum(x*x for x in samples) >= len(samples) * threshold**2
        if not audio:
            lead.append(frame)
            if not loud:
                if index >= 249:
                    break
                continue
            audio.extend(b"".join(lead))
        else:
            audio.extend(frame)
        voiced += int(loud)
        quiet = 0 if loud else quiet + 1
        if quiet >= 40 or len(audio) >= 12 * 32000:
            break
    return bytes(audio) if voiced >= 6 else b""


def capture(device, threshold, check):
    command = ["arecord", "-q", "-D", device, "-t", "raw", "-f", "S16_LE",
               "-r", "16000", "-c", "1"]
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as mic:
        def frames():
            frame = bytearray()
            while True:
                check()
                if select.select([mic.stdout], [], [], 0.1)[0]:
                    chunk = os.read(mic.stdout.fileno(), 640 - len(frame))
                    if not chunk:
                        raise OSError("Microphone disconnected")
                    frame.extend(chunk)
                    if len(frame) == 640:
                        yield bytes(frame)
                        frame.clear()
        try:
            return utterance(frames(), threshold)
        finally:
            mic.kill()
