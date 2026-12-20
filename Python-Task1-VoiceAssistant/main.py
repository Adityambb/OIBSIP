"""Run on a computer with a microphone. Text mode is available for testing."""
import argparse
import threading
from voice_core import Assistant

def main():
    parser = argparse.ArgumentParser(description="OIBSIP Voice Assistant")
    parser.add_argument("--text", action="store_true", help="Use typed commands instead of microphone")
    parser.add_argument("--no-tts", action="store_true", help="Print responses only")
    args = parser.parse_args()
    lock = threading.Lock()
    engine = None
    if not args.no_tts:
        try:
            import pyttsx3
            engine = pyttsx3.init()
        except Exception as exc:
            print(f"TTS unavailable: {exc}. Falling back to text.")
    def speak(message):
        with lock:
            print("Assistant:", message, flush=True)
            if engine is not None:
                try:
                    engine.say(message)
                    engine.runAndWait()
                except Exception:
                    print("Audio playback is unavailable.")
    assistant = Assistant(speak=speak)
    print("Voice Assistant | type/say help, exit to finish")
    recognizer = None
    if not args.text:
        try:
            import speech_recognition as sr
            recognizer = sr.Recognizer()
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.6)
        except Exception as exc:
            print("Microphone unavailable; use --text on this machine.", exc)
            return
    while True:
        try:
            if args.text:
                query = input("You: ")
            else:
                with sr.Microphone() as source:
                    print("Listening...", flush=True)
                    audio = recognizer.listen(source, timeout=8, phrase_time_limit=10)
                # The Google recognition backend receives audio; disclosed in README.
                query = recognizer.recognize_google(audio, language="en-IN")
                print("You:", query)
            reply = assistant.handle(query)
            if reply == "Goodbye.":
                break
        except (KeyboardInterrupt, EOFError):
            break
        except Exception:
            speak("I did not understand or the microphone is unavailable. Please repeat.")
    for timer in assistant.timers:
        timer.cancel()

if __name__ == "__main__":
    main()
