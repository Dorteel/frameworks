"""Rehearse broken-service behavior without a catalog in a private namespace."""

import os
import threading
import uuid

os.environ["ROS_AUTOMATIC_DISCOVERY_RANGE"] = "LOCALHOST"
os.environ.setdefault("ROS_DOMAIN_ID", "67")

import rclpy
from action_msgs.msg import GoalStatus
from fw_console.example import wait
from fw_home.example import Reader
from fw_interfaces.action import Ask
from rclpy.action import ActionClient
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node


def main():
    namespace = "/rehearsal_" + uuid.uuid4().hex
    rclpy.init(args=["--ros-args", "-r", "__ns:=" + namespace])
    server = Reader()
    pool = MultiThreadedExecutor(num_threads=3)
    pool.add_node(server)
    thread = threading.Thread(target=pool.spin)
    thread.start()
    desk = Node("desk")
    client = ActionClient(desk, Ask, "ask")

    def send(seconds):
        goal = Ask.Goal(job_id=uuid.uuid4().hex, question="map", skill="lookup",
                        max_seconds=seconds)
        return wait(desk, client.send_goal_async(goal))

    try:
        if not client.wait_for_server(timeout_sec=5):
            raise TimeoutError("Coordinator did not start")
        first = send(6)
        assert first.accepted
        assert not send(1).accepted, "A second task bypassed the slot limit"
        cancel = wait(desk, first.cancel_goal_async())
        assert cancel.goals_canceling
        result = wait(desk, first.get_result_async())
        assert result.status == GoalStatus.STATUS_CANCELED
        assert result.result.code == "CANCELED"
        second = send(1)
        assert second.accepted, "Cancellation did not release the slot"
        result = wait(desk, second.get_result_async())
        assert result.status == GoalStatus.STATUS_ABORTED
        assert result.result.code == "TIMEOUT"
        print("PASS concurrent rejection, cancellation, slot recovery and missing-service timeout")
    finally:
        pool.shutdown()
        thread.join(timeout=3)
        desk.destroy_node()
        server.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
