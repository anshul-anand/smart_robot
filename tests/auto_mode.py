# tests/auto_mode.py
from robot.motor_driver import MotorDriver
from robot.ultrasonic_sensor import UltrasonicSensor
from robot.robot import Robot
import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)

# === Initialize components ===
left = MotorDriver(22, 27, 18, 23, 24, 13, 17)
right = MotorDriver(6, 12, 16, 20, 21, 26, 5)
sensor = UltrasonicSensor(11, 9)
robot = Robot(left, right, sensor)

# === Parameters ===
THRESHOLD = 15          # cm — obstacle detection distance
TURN_TIME = 0.7         # seconds for quick left/right check
FORWARD_SPEED = 70
TURN_SPEED = 65

# === Memory storage ===
path_memory = []

def check_direction(direction):
    """Turn slightly and measure distance."""
    if direction == "left":
        robot.turn_left(TURN_SPEED)
    elif direction == "right":
        robot.turn_right(TURN_SPEED)
    time.sleep(TURN_TIME)
    robot.stop()
    dist = sensor.get_distance()
    time.sleep(0.1)
    # Return to center
    if direction == "left":
        robot.turn_right(TURN_SPEED)
    else:
        robot.turn_left(TURN_SPEED)
    time.sleep(TURN_TIME)
    robot.stop()
    return dist

print("""
======================
🤖 Auto Mode — Smart Obstacle Avoidance
======================
The robot will:
→ Move forward
→ Stop if obstacle detected
→ Check left & right
→ Choose the clearer side
→ Continue moving
Press Ctrl+C to stop.
----------------------
""")

try:
    while True:
        distance = sensor.get_distance()

        if distance is None:
            continue

        # If path is clear, move forward
        if distance > THRESHOLD:
            robot.move_forward(FORWARD_SPEED)
            path_memory.append(("forward", time.time(), distance))
            print(f"✅ Moving forward — distance: {distance:.1f} cm")
        else:
            # Obstacle detected
            robot.stop()
            print(f"\n🚨 Obstacle detected at {distance:.1f} cm — checking paths...")

            # Check left and right
            left_dist = check_direction("left")
            right_dist = check_direction("right")

            print(f"Left: {left_dist:.1f} cm, Right: {right_dist:.1f} cm")

            # Choose direction
            if right_dist > left_dist:
                print("➡️ Turning Right (clearer path)")
                robot.turn_right(TURN_SPEED)
                time.sleep(1.0)
                path_memory.append(("turn_right", time.time(), right_dist))
            else:
                print("⬅️ Turning Left (clearer path)")
                robot.turn_left(TURN_SPEED)
                time.sleep(1.0)
                path_memory.append(("turn_left", time.time(), left_dist))

            robot.stop()
            print("✅ Path adjusted, continuing forward...")

        time.sleep(0.2)

except KeyboardInterrupt:
    print("\nStopped by user.")

finally:
    robot.stop()
    left.cleanup()
    right.cleanup()
    GPIO.cleanup()

    # Save path memory for future learning
    with open("path_memory.log", "w") as f:
        for step in path_memory:
            f.write(f"{step}\n")

    print("🧠 Path memory saved to path_memory.log")
