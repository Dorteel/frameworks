"""Small, entirely synthetic corpus for the first programming exercise."""

import hashlib
import re

import rclpy
from fw_interfaces.msg import Hit
from fw_interfaces.srv import Search
from rclpy.node import Node

BOOK = (
    "The spare pencil is in the blue drawer.\n"
    "The folding map is in the green folder.\n"
)
EDITION = hashlib.sha256(BOOK.encode()).hexdigest()


def tokens(text):
    return set(re.findall(r"\w+", text.casefold()))


def search(request):
    words = tokens(request.query)
    if not words or not 1 <= request.limit <= 8:
        return Search.Response(code="INVALID")
    hits = []
    if request.source_id in ("", EDITION):
        for line, passage in enumerate(BOOK.splitlines(), start=1):
            if words <= tokens(passage):
                hits.append(Hit(source_id=EDITION, title="Practice notebook",
                                modality="text", locator=f"line {line}",
                                excerpt=passage, derived=False))
    return Search.Response(code="OK" if hits else "EMPTY", hits=hits[:request.limit])


def main():
    rclpy.init()
    node = Node("catalog")
    node.create_service(Search, "library/search", lambda req, res: search(req))
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
