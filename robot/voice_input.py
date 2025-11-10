# robot/voice_input.py
import speech_recognition as sr

class VoiceInput:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone(device_index=3)  # use 'arecord -l' to verify correct index

    def listen(self):
        with self.microphone as source:
            print("🎧 Listening... (say something)")
            self.recognizer.adjust_for_ambient_noise(source)
            audio = self.recognizer.listen(source)

        try:
            command = self.recognizer.recognize_google(audio)
            print(f"🗣 You said: {command}")
            return command.lower()
        except sr.UnknownValueError:
            print("❌ Could not understand audio")
            return None
        except sr.RequestError as e:
            print(f"⚠️ Speech recognition error: {e}")
            return None
