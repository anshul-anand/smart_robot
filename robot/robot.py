import time

class Robot:
    def __init__(self, left_motor, right_motor, sensor=None):
        self.left = left_motor
        self.right = right_motor
        self.sensor = sensor

    # === Basic Motion ===
    def move_forward(self, speed=80):
        self.left.move("forward", speed)
        self.right.move("forward", speed)

    def move_backward(self, speed=80):
        self.left.move("backward", speed)
        self.right.move("backward", speed)

    def stop(self):
        self.left.stop()
        self.right.stop()

    # === Turning / Rotating ===
    def turn_left(self, speed=70):
        """Both sides move in opposite directions (pivot left)"""
        self.left.move("backward", speed)
        self.right.move("forward", speed)

    def turn_right(self, speed=70):
        """Both sides move in opposite directions (pivot right)"""
        self.left.move("forward", speed)
        self.right.move("backward", speed)

    def pivot_left(self, speed=60):
        """Left wheels stop, right move forward — soft left"""
        self.left.stop()
        self.right.move("forward", speed)

    def pivot_right(self, speed=60):
        """Right wheels stop, left move forward — soft right"""
        self.left.move("forward", speed)
        self.right.stop()

    # === Smart Movement ===
    def safe_move(self, speed=70, stop_distance=20):
        """Move forward until obstacle within stop_distance"""
        if not self.sensor:
            raise ValueError("No sensor attached to robot.")
        distance = self.sensor.get_distance()
        print(f"Distance: {distance} cm")

        if distance < stop_distance:
            print("⚠️ Obstacle detected! Stopping and turning.")
            self.stop()
            time.sleep(0.5)
            self.move_backward(speed)
            time.sleep(1)
            self.turn_right(speed)
            time.sleep(0.7)
        else:
            self.move_forward(speed)
