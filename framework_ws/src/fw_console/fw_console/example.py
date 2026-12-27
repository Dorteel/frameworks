"""One-shot lookup client for the synthetic notebook."""

import sys
import uuid

import rclpy
from fw_interfaces.action import Ask
from rclpy.action import ActionClient
from rclpy.node import Node
from rclpy.utilities import remove_ros_args


def wait(node, future):
    rclpy.spin_until_future_complete(node, future, timeout_sec=8)
    if not future.done():
        raise TimeoutError("No reply within eight seconds")
    return future.result()


def main():
    query = " ".join(remove_ros_args(args=sys.argv)[1:]) or "pencil"
    if len(query.encode()) > 256:
        raise SystemExit("Use up to 256 bytes of search terms")
    rclpy.init()
    node = Node("desk")
    try:
        client = ActionClient(node, Ask, "ask")
        if not client.wait_for_server(timeout_sec=8):
            raise SystemExit("Start the example servers first")
        goal = Ask.Goal(job_id=uuid.uuid4().hex, question=query, skill="lookup", max_seconds=5)
        handle = wait(node, client.send_goal_async(goal))
        if not handle.accepted:
            raise SystemExit("Goal rejected")
        result = wait(node, handle.get_result_async()).result
        print(result.code, result.answer)
        for hit in result.citations:
            print(hit.title, hit.locator, hit.source_id)
        if result.code not in ("OK", "EMPTY"):
            raise SystemExit(1)
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
