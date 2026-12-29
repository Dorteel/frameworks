from fw_assistant.logic import messages, route


def test_lookup_before_chat():
    for text in ("Where is the spare pencil?", "Find spare pencil.", "Look up my spare pencil"):
        assert route(text, True) == ("lookup", "spare pencil")
    assert route("map", False) == ("lookup", "map")
    assert route("How are you?", True) == ("chat", "How are you?")
    assert route("Hello Atlas", True)[0] == "reply"


def test_roles():
    data = messages([("ping", "pong")], "more")
    assert [m["role"] for m in data] == ["system", "user", "assistant", "user"]
    assert data[-1]["content"] == "more"
