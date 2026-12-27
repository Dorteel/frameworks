"""One cancellable lookup. No model or persistent state is involved."""

import threading
import time

import rclpy
from fw_interfaces.action import Ask
from fw_interfaces.srv import Search
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node


class Reader(Node):
    def __init__(self):
        super().__init__("coordinator")
        self.slot = threading.Lock()
        self.lookup = self.create_client(Search, "library/search")
        self.server = ActionServer(
            self, Ask, "ask", self.execute,
            callback_group=ReentrantCallbackGroup(),
            goal_callback=self.admit,
            cancel_callback=lambda handle: CancelResponse.ACCEPT)

    def admit(self, goal):
        if (goal.job_id and goal.skill == "lookup" and 1 <= goal.max_seconds <= 30
                and 0 < len(goal.question.encode()) <= 256 and self.slot.acquire(False)):
            return GoalResponse.ACCEPT
        return GoalResponse.REJECT

    def execute(self, handle):
        pending = None
        try:
            goal = handle.request
            deadline = time.monotonic() + goal.max_seconds
            handle.publish_feedback(Ask.Feedback(phase="search", completed=0, total=1))
            # The second executor thread services the reply and cancellation.
            ready = threading.Event()
            pending = self.lookup.call_async(Search.Request(query=goal.question, limit=1))
            pending.add_done_callback(lambda future: ready.set())
            while rclpy.ok():
                if handle.is_cancel_requested:
                    handle.canceled()
                    return Ask.Result(code="CANCELED")
                if time.monotonic() >= deadline:
                    break
                if ready.wait(0.025):
                    response = pending.result()
                    if response.code in ("OK", "EMPTY"):
                        answer = response.hits[0].excerpt if response.hits else "No matching passage."
                        handle.succeed()
                        return Ask.Result(code=response.code, answer=answer, citations=response.hits)
                    handle.abort()
                    return Ask.Result(code=response.code)
            handle.abort()
            return Ask.Result(code="TIMEOUT")
        except Exception as exc:
            self.get_logger().error(type(exc).__name__)
            if handle.is_active:
                handle.abort()
            return Ask.Result(code="ERROR")
        finally:
            if pending is not None and not pending.done():
                self.lookup.remove_pending_request(pending)
            self.slot.release()


def main():
    rclpy.init()
    node = Reader()
    pool = MultiThreadedExecutor(num_threads=3)
    pool.add_node(node)
    try:
        pool.spin()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        pool.shutdown()
        node.destroy_node()
        rclpy.try_shutdown()
