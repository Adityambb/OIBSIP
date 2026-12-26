# OIBSIP — Python Programming

**Aditya Kumar · Oasis Infobyte internship**

[Open all five interactive demos and walkthroughs](https://adityambb.github.io/OIBSIP/)
 
[Watch the complete walkthrough](https://adityambb.github.io/OIBSIP/demos/Aditya_Kumar_Tasks1-5.mp4)

Five Python projects developed with AI assistance. The browser editions in docs/ run in JavaScript on GitHub Pages. The Python implementations below run locally. Browser chat supports local tabs and optional peer connections. For authenticated rooms and persistent history run the Python version.

| Task | Project | Frontend | Python backend | Run from project directory |
|---|---|---|---|---|
| 1 | [Echo — Voice Assistant](Python-Task1-VoiceAssistant) | HTML, CSS, JavaScript | Flask, command routing, optional microphone/TTS | `python voice_web.py` → port 5002 |
| 2 | [Index — BMI Calculator](Python-Task2-BMICalculator) | CLI or Tk | Python, SQLite, matplotlib | `python main.py` or `python main.py --gui` |
| 3 | [Cipher — Password Generator](Python-Task3-PasswordGenerator) | HTML, CSS, JavaScript | Flask, secrets | `python password_web.py` → port 5003 |
| 4 | [Atmos — Weather Dashboard](Python-Task4-WeatherApp) | React, CSS | Flask, Open-Meteo API | `python weather_web.py` → port 5001 |
| 5 | [Threadline — Real-Time Chat](Python-Task5-ChatApplication) | React, CSS | Flask-SocketIO, SQLite | `python app.py` → port 5000 |

## Setup

Python 3.11+ recommended.

```bash
git clone https://github.com/Adityambb/OIBSIP.git
cd OIBSIP
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Open the port printed by the relevant app in a local browser. These are local demos; GitHub hosts the source, not the running Flask processes. Never expose Flask development servers directly to the public Internet.

React bundles are checked in so Node is not required to run the apps. To rebuild from the JSX:

```bash
npm ci
npm run build
```

## Architecture

Each web interface uses Flask HTTP routes; the weather dashboard retrieves current data and forecasts through a dedicated API client. The password generator uses Python's cryptographic random generator; chat adds authenticated Socket.IO events, invitation-only membership and persistent encrypted SQLite message bodies. The voice assistant routes free-form commands through a reusable Python command engine and provides a typed fallback.

## Quality and limitations

- Automated Python tests cover validation, generated passwords, intent routing, reminder delivery, weather parsing/error responses, authentication, socket events, room separation and persistent history.
- CI is configured to validate Python tests and React production builds.
- Live weather uses Open-Meteo's non-commercial API; it requires internet access but no key.
- Microphone and spoken replies require browser support, permissions and an audio device. Optional desktop voice/GUI modes have their own dependencies and are not required for the four web apps. The actual audio device and SMTP delivery must be confirmed separately.
- Chat enforces invitation-only membership and encrypts message bodies at rest. It is not end-to-end encrypted or independently security-audited. A real HTTPS host and persistent disk are required for remote access; see the Chat deployment guide.
- Do not store personal credentials in this repository or enter sensitive material in demos.

See [testing and verification](docs/TESTING.md) and [demo checklist](docs/DEMO_CHECKLIST.md).


## Running the browser checks

Serve the browser editions locally with `python -m http.server 8093 --bind 127.0.0.1 --directory docs`. With Chrome installed and Playwright available via `python -m pip install playwright`, run `python tests/pages_smoke.py` in a second terminal. This checks a phone-sized viewport and uses a weather fixture for reproducibility.

For a live chat test, open Threadline and select **Open second tab**. Send a message in each direction. To try another device, choose **Connect online** in the original tab, copy the invitation and have the guest open it and choose **Connect online**. The peer connection requires external signaling and compatible networks. There is no TURN relay or guaranteed remote connectivity. Browser messages do not persist. The Flask implementation has separate account, storage and room features.

## Demonstrations and public project notes

| Task | Interactive edition | Screen recording | LinkedIn |
|---|---|---|---|
| 1 | [Echo](https://adityambb.github.io/OIBSIP/?app=voice) | [Watch](https://adityambb.github.io/OIBSIP/demos/Aditya_Kumar_Task1.mp4) | [Project notes](https://www.linkedin.com/feed/update/urn:li:activity:7542694726655688704/) |
| 2 | [Index](https://adityambb.github.io/OIBSIP/?app=bmi) | [Watch](https://adityambb.github.io/OIBSIP/demos/Aditya_Kumar_Task2.mp4) | [Project notes](https://www.linkedin.com/feed/update/urn:li:activity:7542694994097229825/) |
| 3 | [Cipher](https://adityambb.github.io/OIBSIP/?app=password) | [Watch](https://adityambb.github.io/OIBSIP/demos/Aditya_Kumar_Task3.mp4) | [Project notes](https://www.linkedin.com/feed/update/urn:li:activity:7542695189711073280/) |
| 4 | [Atmos](https://adityambb.github.io/OIBSIP/?app=weather) | [Watch](https://adityambb.github.io/OIBSIP/demos/Aditya_Kumar_Task4.mp4) | [Project notes](https://www.linkedin.com/feed/update/urn:li:activity:7542695266802425856/) |
| 5 | [Threadline](https://adityambb.github.io/OIBSIP/?app=chat) | [Watch](https://adityambb.github.io/OIBSIP/demos/Aditya_Kumar_Task5.mp4) | [Project notes](https://www.linkedin.com/feed/update/urn:li:activity:7542695337992556544/) |
