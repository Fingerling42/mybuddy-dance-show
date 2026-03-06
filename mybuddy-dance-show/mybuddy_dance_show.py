import threading
import time
from typing import Any

import rclpy
import serial
from pymycobot.mybuddy import MyBuddy
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node

SERIAL_PORT = "/dev/ttyAMA0"
BAUD_RATE = 115200
DANCE_PAUSE_SECONDS = 30


class MyBuddyDanceShow(Node):

    def __init__(self) -> None:
        super().__init__("mybuddy_dance_show")

        self.declare_parameter("serial_port", SERIAL_PORT)
        self.declare_parameter("baud_rate", BAUD_RATE)
        self.declare_parameter("dance_pause_seconds", DANCE_PAUSE_SECONDS)

        serial_port = self.get_parameter("serial_port").value
        baud_rate = int(self.get_parameter("baud_rate").value)
        self.dance_pause_seconds = int(
            self.get_parameter("dance_pause_seconds").value
        )

        try:
            self.mc = MyBuddy(serial_port, baud_rate)
            self.get_logger().info("Serial port is successfully found")
        except serial.serialutil.SerialException:
            self.get_logger().error("Serial port not found")
            raise SystemExit

        self.stop_event = threading.Event()
        self.dance_thread = threading.Thread(
            target=self.dance_loop,
            daemon=True,
        )

        self.perform_initial_pose()
        self.dance_thread.start()

    def perform_initial_pose(self) -> None:
        self.mc.send_angle(3, 1, 0.0, 100)
        time.sleep(3.5)

        self.mc.send_angles(
            1,
            [0.0, 0.0, 90.0, 0.0, 0.0, 0.0],
            [100, 100, 100, 100, 100, 100],
        )
        time.sleep(1.5)

        self.mc.send_angles(
            2,
            [0.0, 0.0, 90.0, 0.0, 0.0, 0.0],
            [100, 100, 100, 100, 100, 100],
        )
        time.sleep(1.5)

        self.mc.send_angles(
            1,
            [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            [100, 100, 100, 100, 100, 100],
        )
        time.sleep(1.5)

        self.mc.send_angles(
            2,
            [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            [100, 100, 100, 100, 100, 100],
        )
        time.sleep(1.5)

    def publish_angles(self) -> None:
        self.get_logger().info("Publish left hand 90")
        self.mc.send_angles(
            1,
            [0.0, 0.0, -90.0, 0.0, 0.0, 0.0],
            [100, 100, 100, 100, 100, 100],
        )
        time.sleep(1.5)

        self.get_logger().info("Publish left hand 0")
        self.mc.send_angles(
            1,
            [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            [100, 100, 100, 100, 100, 100],
        )
        time.sleep(1.5)

        self.get_logger().info("Publish right hand 90")
        self.mc.send_angles(
            2,
            [0.0, 0.0, 90.0, 0.0, 0.0, 0.0],
            [100, 100, 100, 100, 100, 100],
        )
        time.sleep(1.5)

        self.get_logger().info("Publish left hand 0")
        self.mc.send_angles(
            2,
            [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            [100, 100, 100, 100, 100, 100],
        )
        time.sleep(1.5)

        self.get_logger().info("Publish waist")
        self.mc.send_angle(3, 1, 60.0, 100)
        time.sleep(4.5)

        self.get_logger().info("Publish waist")
        self.mc.send_angle(3, 1, -60.0, 100)
        time.sleep(4.5)

        self.get_logger().info("Publish waist")
        self.mc.send_angle(3, 1, 0.0, 100)
        time.sleep(4.5)

    def dance_loop(self) -> None:
        while rclpy.ok() and not self.stop_event.is_set():
            self.publish_angles()
            self.get_logger().info(
                "Dance cycle completed. Sleep %d seconds",
                self.dance_pause_seconds,
            )
            if self.stop_event.wait(timeout=self.dance_pause_seconds):
                return

    def destroy_node(self) -> bool:
        self.stop_event.set()
        if self.dance_thread.is_alive():
            self.dance_thread.join(timeout=2.0)
        return super().destroy_node()

    def __enter__(self) -> "MyBuddyDanceShow":
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.destroy_node()


def main(args=None) -> None:
    rclpy.init(args=args)

    executor = MultiThreadedExecutor(num_threads=2)

    with MyBuddyDanceShow() as mybuddy_dance_show:
        try:
            executor.add_node(mybuddy_dance_show)
            executor.spin()
        except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
            mybuddy_dance_show.get_logger().warn(
                "Killing the mybuddy_dance_show node..."
            )
            executor.remove_node(mybuddy_dance_show)
            executor.shutdown()
        finally:
            rclpy.shutdown()


if __name__ == "__main__":
    main()
