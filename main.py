from robot.motor_driver import MotorDriver
from robot.ultrasonic_sensor import UltrasonicSensor
from robot.robot import Robot
import RPi.GPIO as GPIO, time

GPIO.setmode(GPIO.BCM)

left = MotorDriver(22, 27, 18, 23, 24, 13, 17)
right = MotorDriver(6, 12, 16, 20, 21, 26, 5)
sensor = UltrasonicSensor(11, 9)
robot = Robot(left, right, sensor)

try:
    print("Smart Robot started... Press Ctrl+C to exit.")
    while True:
        robot.safe_move(speed=70, stop_distance=20)
        time.sleep(0.2)

except KeyboardInterrupt:
    print("\nStopping robot safely...")

finally:
    robot.stop()
    left.cleanup()
    right.cleanup()
    GPIO.cleanup()
