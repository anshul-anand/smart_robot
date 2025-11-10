# robot/audio_output.py
import pyttsx3

class AudioOutput:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 160)  # speech speed
        self.engine.setProperty('volume', 1.0)  # max volume

    def speak(self, text):
        print(f"💬 Robot says: {text}")
        self.engine.say(text)
        self.engine.runAndWait()
