# Task 1 — Echo Voice Assistant

A local web assistant with a Python intent router and Flask backend. The UI supports typed commands, browser speech recognition and optional spoken responses. A desktop Python speech-recognition/TTS implementation is included as an alternative.

## Run

From the repo root install `requirements-dev.txt`, then:

```bash
cd Python-Task1-VoiceAssistant
python voice_web.py
```

Open http://127.0.0.1:5002. Try “Hello”, “What time is it?”, “Today's date”, “Search for Python tutorials”, “Weather in Kolkata”, “Remind me in 10 seconds to stretch” or “What is Python?”. Search results are provided as clickable links. The browser polls reminders once a second; keep the tab and server running. The knowledge base is intentionally small and local, not a general chatbot.

To add a custom command, type “add command welcome says welcome back”. Custom commands are saved in a local ignored JSON file; sample defaults are in `commands.json`. The application starts at port 5002. If a browser does not support speech recognition, use typed mode.

Optional native assistant: install `requirements.txt` (PyAudio may require platform-specific PortAudio packages) and run `python main.py`; `python main.py --text --no-tts` runs without audio dependencies.

## Test email configuration

No email is sent unless an explicitly configured **test** SMTP mailbox exists. Set `OIB_SMTP_HOST`, `OIB_SMTP_PORT`, `OIB_SMTP_FROM`, `OIB_SMTP_TEST_TO` and optionally `OIB_SMTP_USER`, `OIB_SMTP_PASSWORD` in the environment. Test locally with a mail catcher, e.g. localhost on its configured SMTP port. Use “send test email saying hello”. Never commit credentials.

## Privacy & limitations

Browser-native speech recognition may send speech to a speech service. The optional Python `SpeechRecognition.recognize_google` mode sends audio to Google's recognition backend; the chosen transcript is processed locally by Flask. Reminders are held in process memory and do not survive restart; browser session isolates reminder notifications. Do not include confidential voice input, and don't use this as a safety-critical reminder. Weather lookup contacts Open-Meteo; browser search opens Google only after the user clicks. Local single-user demo, not a hardened public service. Real microphone/TTS and SMTP verification require corresponding hardware/service. See root verification report.

## Captured browser output

![Actual application screenshot](evidence/typed-commands.png)
