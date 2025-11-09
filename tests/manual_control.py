# tests/manual_control.py
from robot.motor_driver import MotorDriver
from robot.ultrasonic_sensor import UltrasonicSensor
from robot.robot import Robot
import RPi.GPIO as GPIO, time, sys, termios, tty, threading

GPIO.setmode(GPIO.BCM)

# === Initialize components ===
left = MotorDriver(22, 27, 18, 23, 24, 13, 17)
right = MotorDriver(6, 12, 16, 20, 21, 26, 5)
sensor = UltrasonicSensor(11, 9)
robot = Robot(left, right, sensor)

# === Shared safety flag ===
obstacle_detected = False
distance_value = 0.0

def obstacle_monitor(threshold=15):
    """Continuously check distance and set the obstacle flag."""
    global obstacle_detected, distance_value
    while True:
        distance = sensor.get_distance()
        if distance is not None:
            distance_value = distance
            if distance < threshold:
                if not obstacle_detected:
                    obstacle_detected = True
                    robot.stop()
                    print(f"\n🚨 Obstacle detected at {distance:.1f} cm — forward/backward blocked.")
            else:
                if obstacle_detected:
                    print(f"\n✅ Path cleared ({distance:.1f} cm). You can move forward/backward again.")
                obstacle_detected = False
        time.sleep(0.2)

def get_key():
    """Read key press (including arrow keys) without Enter."""
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch1 = sys.stdin.read(1)
        if ch1 == '\x1b':  # Escape sequence (arrow keys)
            ch2 = sys.stdin.read(1)
            ch3 = sys.stdin.read(1)
            return ch1 + ch2 + ch3
        else:
            return ch1
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

# === Start background obstacle thread ===
thread = threading.Thread(target=obstacle_monitor, daemon=True)
thread.start()

print("""
======================
🚗 Smart Robot — Manual Mode (Safe)
======================
Use arrow keys or WASD:
↑ or w = Forward
↓ or s = Backward
← or a = Left
→ or d = Right
q = Stop
x = Exit

Safety: Only forward/backward are blocked by obstacle.
----------------------
""")

try:
    while True:
        key = get_key()

        if key in ['w', '\x1b[A']:
            if obstacle_detected:
                print(f"⚠️ Forward blocked (distance={distance_value:.1f} cm)")
            else:
                robot.move_forward(80)
                print("↑ Forward")

        elif key in ['s', '\x1b[B']:
            if obstacle_detected:
                print(f"⚠️ Backward blocked (distance={distance_value:.1f} cm)")
            else:
                robot.move_backward(80)
                print("↓ Backward")

        elif key in ['d', '\x1b[C']:
            robot.turn_left(70)
            print("← Left")
        

        elif key in ['a', '\x1b[D']:
            robot.turn_right(70)
            print("→ Right")

        elif key == 'q':
            robot.stop()
            print("⏹ Stop")

        elif key == 'x':
            print("Exiting...")
            break

        time.sleep(0.1)

except KeyboardInterrupt:
    print("\nStopped by user.")

finally:
    robot.stop()
    left.cleanup()
    right.cleanup()
    GPIO.cleanup()
    print("GPIO cleaned up.")
