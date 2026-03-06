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
        self.cycle_index = 0

        try:
            self.mc = MyBuddy(serial_port, baud_rate)
            self.get_logger().info(
                "Connected to MyBuddy (serial_port=%s, baud_rate=%d)"
                % (serial_port, baud_rate)
            )
        except serial.serialutil.SerialException:
            self.get_logger().error("Serial port not found")
            raise SystemExit

        self.stop_event = threading.Event()
        self.dance_thread = threading.Thread(
            target=self.dance_loop,
            daemon=True,
        )

        self.get_logger().info(
            "Dance node started (pause_between_cycles=%d sec)"
            % self.dance_pause_seconds
        )
        self.perform_initial_pose()
        self.dance_thread.start()

    def perform_initial_pose(self) -> None:
        self.get_logger().info("Initial pose: center waist (joint=1, angle=0.0)")
        self.mc.send_angle(3, 1, 0.0, 100)
        time.sleep(3.5)

        self.get_logger().info(
            "Initial pose: move left arm to [0, 0, 90, 0, 0, 0] (speed=100)"
        )
        self.mc.send_angles(
            1,
            [0.0, 0.0, 90.0, 0.0, 0.0, 0.0],
            [100, 100, 100, 100, 100, 100],
        )
        time.sleep(1.5)

        self.get_logger().info(
            "Initial pose: move right arm to [0, 0, 90, 0, 0, 0] (speed=100)"
        )
        self.mc.send_angles(
            2,
            [0.0, 0.0, 90.0, 0.0, 0.0, 0.0],
            [100, 100, 100, 100, 100, 100],
        )
        time.sleep(1.5)

        self.get_logger().info(
            "Initial pose: move left arm to [0, 0, 0, 0, 0, 0] (speed=100)"
        )
        self.mc.send_angles(
            1,
            [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            [100, 100, 100, 100, 100, 100],
        )
        time.sleep(1.5)

        self.get_logger().info(
            "Initial pose: move right arm to [0, 0, 0, 0, 0, 0] (speed=100)"
        )
        self.mc.send_angles(
            2,
            [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            [100, 100, 100, 100, 100, 100],
        )
        time.sleep(1.5)

    def publish_angles(self) -> None:
        self.get_logger().info(
            "Dance step: left arm -> [0, 0, -90, 0, 0, 0] (speed=100)"
        )
        self.mc.send_angles(
            1,
            [0.0, 0.0, -90.0, 0.0, 0.0, 0.0],
            [100, 100, 100, 100, 100, 100],
        )
        time.sleep(1.5)

        self.get_logger().info(
            "Dance step: left arm -> [0, 0, 0, 0, 0, 0] (speed=100)"
        )
        self.mc.send_angles(
            1,
            [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            [100, 100, 100, 100, 100, 100],
        )
        time.sleep(1.5)

        self.get_logger().info(
            "Dance step: right arm -> [0, 0, 90, 0, 0, 0] (speed=100)"
        )
        self.mc.send_angles(
            2,
            [0.0, 0.0, 90.0, 0.0, 0.0, 0.0],
            [100, 100, 100, 100, 100, 100],
        )
        time.sleep(1.5)

        self.get_logger().info(
            "Dance step: right arm -> [0, 0, 0, 0, 0, 0] (speed=100)"
        )
        self.mc.send_angles(
            2,
            [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            [100, 100, 100, 100, 100, 100],
        )
        time.sleep(1.5)

        self.get_logger().info("Dance step: waist joint=1 -> 60 deg (speed=100)")
        self.mc.send_angle(3, 1, 60.0, 100)
        time.sleep(4.5)

        self.get_logger().info("Dance step: waist joint=1 -> -60 deg (speed=100)")
        self.mc.send_angle(3, 1, -60.0, 100)
        time.sleep(4.5)

        self.get_logger().info("Dance step: waist joint=1 -> 0 deg (speed=100)")
        self.mc.send_angle(3, 1, 0.0, 100)
        time.sleep(4.5)

    def dance_loop(self) -> None:
        while rclpy.ok() and not self.stop_event.is_set():
            cycle_started_at = time.time()
            self.cycle_index += 1
            self.get_logger().info(
                "Starting dance cycle #%d" % self.cycle_index
            )
            self.publish_angles()
            cycle_duration = time.time() - cycle_started_at
            self.get_logger().info(
                "Dance cycle #%d completed in %.1f sec. Sleep %d sec"
                % (
                    self.cycle_index,
                    cycle_duration,
                    self.dance_pause_seconds,
                )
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
        executor.add_node(mybuddy_dance_show)
        try:
            executor.spin()
        except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
            pass
        finally:
            executor.remove_node(mybuddy_dance_show)
            executor.shutdown()

    if rclpy.ok():
        rclpy.shutdown()


if __name__ == "__main__":
    main()
