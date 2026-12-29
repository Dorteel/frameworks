from fw_ears.logic import utterance


SILENCE = bytes(640)
LOUD = b"\x00\x10" * 320


def test_ignore_silence_and_clicks():
    assert not utterance([SILENCE] * 250 + [LOUD] * 20, 450)
    assert not utterance([LOUD] * 5 + [SILENCE] * 40, 450)


def test_preroll_and_stop():
    frames = [SILENCE] * 25 + [LOUD] * 10 + [SILENCE] * 41 + [LOUD]
    assert utterance(frames, 450) == SILENCE * 14 + LOUD * 10 + SILENCE * 40


def test_bounded_noise():
    assert len(utterance([LOUD] * 900, 450)) == 12 * 32000
