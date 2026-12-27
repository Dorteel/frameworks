from fw_interfaces.srv import Search
from fw_library.example import EDITION, search


def lookup(text, limit=1, edition=""):
    return search(Search.Request(query=text, limit=limit, source_id=edition))


def test_exact_provenance():
    result = lookup("PENCIL!")
    assert result.code == "OK"
    hit, = result.hits
    assert (hit.source_id, hit.locator, hit.derived) == (EDITION, "line 1", False)
    assert hit.excerpt == "The spare pencil is in the blue drawer."


def test_no_invention():
    assert lookup("pen").code == "EMPTY"
    assert lookup("pencil", edition="0" * 64).hits == []
    assert lookup("green pencil").code == "EMPTY"


def test_bounds():
    assert lookup("???").code == "INVALID"
    assert lookup("the", 0).code == lookup("the", 9).code == "INVALID"
    assert len(lookup("the", 2).hits) == 2
    assert len(lookup("the").hits) == 1
