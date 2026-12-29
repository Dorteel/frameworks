"""After setup, exercise ROS and optionally both real models without hardware."""

import argparse
import json
import os
import select
import subprocess
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


def fixture(directory):
    from fw_voice.node import synthesize

    wav = synthesize("Hey Atlas, where is the spare pencil?", lambda: None)
    audio = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "-", "-ar", "16000",
                            "-ac", "1", "-f", "s16le", "-"], input=wav,
                           check=True, stdout=subprocess.PIPE).stdout
    (directory / "sample").write_bytes(audio + bytes(32000))
    recorder = directory / "arecord"
    recorder.write_text("""#!/bin/sh
exec cat "$(dirname "$0")/sample"
""")
    recorder.chmod(0o700)


class ChatFixture(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        assert self.path == "/v1/chat/completions" and body["model"] == "fixture"
        turns = body["messages"]
        assert turns[0]["role"] == "system"
        if len(turns) == 2:
            assert turns[-1]["content"] == "First question"
            answer = "First response"
        else:
            assert [m["content"] for m in turns[1:]] == [
                "First question", "First response", "Second question"]
            answer = "History received"
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps({"choices": [{"message": {"content": answer}}]}).encode())


def smoke(audio, port=None):
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, FW_MIC="fixture_only", FW_SPEAKER="null", FW_MIC_THRESHOLD="200")
        env.pop("FW_CHAT_MODEL", None)
        if port:
            env.update(FW_CHAT_MODEL="fixture", FW_CHAT_PORT=str(port))
        command = ["tools/voice.sh"]
        if audio:
            fixture(Path(tmp))
            env["PATH"] = tmp + os.pathsep + env["PATH"]
            command.append("--wake")
        with subprocess.Popen(command, env=env, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE) as desk:
            pending = b""

            def expect(label):
                nonlocal pending
                deadline = time.monotonic() + 45
                while label.encode() not in pending:
                    if time.monotonic() >= deadline:
                        raise TimeoutError(label)
                    if select.select([desk.stdout], [], [], 0.5)[0]:
                        data = os.read(desk.stdout.fileno(), 4096)
                        if not data:
                            raise RuntimeError(f"Exited before {label}")
                        print(data.decode(), end="", flush=True)
                        pending += data
                pending = pending.partition(label.encode())[2]

            def send(line):
                desk.stdin.write(line.encode() + b"\n")
                desk.stdin.flush()

            try:
                if not audio:
                    expect("[idle]")
                    send("Where is the spare pencil?")
                expect("blue drawer")
                expect("Practice notebook line 1")
                if audio:
                    expect("[speaking]")
                    expect("[waiting for Hey Atlas]")
                    time.sleep(0.15)
                    send("")
                    expect("[interrupted]")
                expect("[idle]")
                send("find compass")
                expect("No matching passage.")
                expect("[idle]")
                if port:
                    send("First question")
                    expect("Atlas: First response")
                    expect("[idle]")
                    send("Second question")
                    expect("Atlas: History received")
                    expect("[idle]")
            finally:
                if desk.poll() is None:
                    send("/quit")
                if desk.wait(timeout=15):
                    raise RuntimeError("Desk failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--audio", action="store_true")
    if parser.parse_args().audio:
        smoke(True)
    else:
        with HTTPServer(("127.0.0.1", 0), ChatFixture) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                smoke(False, server.server_port)
            finally:
                server.shutdown()
