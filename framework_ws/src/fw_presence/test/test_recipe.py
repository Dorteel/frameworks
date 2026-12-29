import sys
import time

import pytest

from fw_presence.logic import after_wake
from fw_presence.runtime import Stopped, display, run_tool, valid


def test_wake():
    assert after_wake("Hey Atlas!") == ""
    assert after_wake("Hey, ATLAS, find pencil.") == "find pencil."
    for other in ("find pencil", "Hey Atlases", "I said hey atlas"):
        assert after_wake(other) is None


def test_display_and_bounds():
    assert not valid("é" * 513, 1024)
    assert valid("é" * 512, 1024)
    assert not valid("x\0", 10)
    assert not valid("  ", 10)
    assert display("a\x1b\nb") == "a  b"


def test_slow_consumer():
    data = b"ab" * 100000
    code = "import sys,time; time.sleep(.2); sys.stdout.buffer.write(sys.stdin.buffer.read())"
    assert run_tool([sys.executable, "-c", code], data, lambda: None) == data


def test_interrupt():
    start = time.monotonic()

    def cancel():
        if time.monotonic() - start > 0.1:
            raise Stopped("CANCELED")

    with pytest.raises(Stopped, match="CANCELED"):
        run_tool([sys.executable, "-c", "import time; time.sleep(10)"], b"", cancel)
    assert time.monotonic() - start < 3
