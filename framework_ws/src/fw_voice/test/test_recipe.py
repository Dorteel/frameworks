import pytest

from fw_interfaces.action import Speak
from fw_voice import node


def test_playback(monkeypatch):
    calls = []
    monkeypatch.setenv("FW_SPEAKER", "null")
    monkeypatch.setattr(node, "synthesize", lambda text, check: b"RIFF")
    monkeypatch.setattr(node, "run_tool", lambda args, data, check: calls.append((args, data)))
    result = node.Voice.work(None, Speak.Goal(text="hello"), lambda: None, calls.append)
    assert result.code == "OK"
    assert calls == ["synthesizing", "speaking", (["aplay", "-q", "-D", "null"], b"RIFF")]


def test_missing_model(monkeypatch, tmp_path):
    monkeypatch.setattr(node, "AUDIO", tmp_path)
    with pytest.raises(FileNotFoundError):
        node.synthesize("hello", lambda: None)
