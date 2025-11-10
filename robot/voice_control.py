# tests/voice_control.py
from robot.motor_driver import MotorDriver
from robot.ultrasonic_sensor import UltrasonicSensor
from robot.voice_input import VoiceInput
from robot.audio_output import AudioOutput
from time import sleep
import threading

# Initialize components
motor = MotorDriver()
ultra = UltrasonicSensor()
voice = VoiceInput()
speaker = AudioOutput()

# Global flags
obstacle_detected = False
stop_event = threading.Event()
auto_mode = False  # Will allow voice toggle later (“switch to auto mode”)


def find_clear_path():
    """Simple AI: look left and right, pick the clearer direction."""
    speaker.speak("Finding clear path")

    # Stop before scanning
    motor.stop()
    sleep(0.5)

    # Check left
    motor.turn_left(speed=60)
    sleep(0.5)
    left_distance = ultra.get_distance()

    # Return to center
    motor.stop()
    sleep(0.3)

    # Check right
    motor.turn_right(speed=60)
    sleep(0.5)
    right_distance = ultra.get_distance()

    # Stop before deciding
    motor.stop()
    sleep(0.3)

    if left_distance > right_distance and left_distance > 20:
        speaker.speak("Turning left")
        motor.turn_left()
        sleep(1)
        motor.move_forward()
    elif right_distance > left_distance and right_distance > 20:
        speaker.speak("Turning right")
        motor.turn_right()
        sleep(1)
        motor.move_forward()
    else:
        speaker.speak("Path blocked. Waiting.")
        motor.stop()


def obstacle_monitor():
    """Continuously monitor obstacles and trigger avoidance if needed."""
    global obstacle_detected

    while not stop_event.is_set():
        distance = ultra.get_distance()
        if distance < 15:
            if not obstacle_detected:
                obstacle_detected = True
                speaker.speak("Obstacle detected. Stopping.")
                motor.stop()

                if auto_mode:
                    find_clear_path()

        else:
            obstacle_detected = False
        sleep(0.2)


def handle_command(command):
    """Handle user voice commands."""
    global obstacle_detected, auto_mode

    if not command:
        return

    if "auto" in command:
        auto_mode = True
        speaker.speak("Auto mode activated")

    elif "manual" in command:
        auto_mode = False
        speaker.speak("Manual mode activated")

    elif "forward" in command:
        if obstacle_detected:
            speaker.speak("Cannot move forward. Obstacle ahead.")
            motor.stop()
        else:
            speaker.speak("Moving forward")
            motor.move_forward()

    elif "back" in command or "reverse" in command:
        if obstacle_detected:
            speaker.speak("Cannot move backward. Obstacle behind.")
            motor.stop()
        else:
            speaker.speak("Moving backward")
            motor.move_backward()

    elif "left" in command:
        speaker.speak("Turning left")
        motor.turn_left()

    elif "right" in command:
        speaker.speak("Turning right")
        motor.turn_right()

    elif "stop" in command:
        speaker.speak("Stopping")
        motor.stop()

    else:
        speaker.speak("Command not recognized")


try:
    speaker.speak("Voice control ready. Say a command.")

    # Start obstacle monitoring in the background
    monitor_thread = threading.Thread(target=obstacle_monitor, daemon=True)
    monitor_thread.start()

    while True:
        cmd = voice.listen()
        handle_command(cmd)
        sleep(0.5)

except KeyboardInterrupt:
    speaker.speak("Shutting down voice control.")
    stop_event.set()
    motor.stop()
