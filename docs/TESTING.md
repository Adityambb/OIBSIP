# Browser edition checks • 27 December 2026

 
[Validation run](https://github.com/Adityambb/OIBSIP/actions/runs/52007233005) passed all 35 Python tests, the React builds and the five browser checks. The automated forecast test uses a fixture. The manual check used live data.
Checked on GitHub Pages in Chrome. Echo delivered a typed five-second reminder. Index returned 22.86 for 70 kg and 1.75 m. Cipher generated distinct 20-character examples. Atmos retrieved Kolkata conditions, hourly data and a five-day forecast and converted 19 °C to 66.2 °F. Threadline delivered a message and reply between tabs. The online host obtained an invitation, but the guest connection timed out in the cloud browser. Use the second-tab demo for a reproducible test. Microphone capture, desktop BMI plotting and SMTP require separate checks.

The Python BMI tests cover boundaries, input errors and per-profile SQLite history. See the repository README for the browser test command.

# Verification report — 21 December 2026

Local environment: Python 3.12, Flask, Flask-SocketIO, SQLite/WAL, Python Fernet authenticated encryption, React production bundles compiled via esbuild, Chromium automated real browser sessions.

## Automated tests

- Python test suite: **32 passed** (validation, password properties, command routing, reminders, live-weather parsing/error responses, chat login, invitation authorization, malicious/invalid input, membership isolation, encrypted storage, persistence across app restart, rate limiting and secure production cookie/configuration checks).
- React production build: completed for Weather and Chat.
- Browser smoke tests: four projects passed on real Chromium. Each also passed a mobile-viewport horizontal overflow smoke check. Voice typed commands and timed reminder; password generation, clipboard verification and clearing; live weather lookup, forecast units, invalid location; chat two independent accounts, invite/accept, real-time messages, group separation, history after refresh and disconnect.
- Live weather request: successful for Kolkata, West Bengal, India; response included current temperature, six future hourly entries and five daily entries.
- Browser microphone/audio and test SMTP service: require device/service testing; no email was sent. The recorded voice demo explicitly uses typed commands rather than pretending microphone input was tested.
- Actual remote chat deployment and HTTPS domain, Docker environment, resource/load benchmarks and independent penetration testing are not verified; use the supplied deployment instructions. Chat encrypts message bodies at rest, but not end-to-end.

Re-run `python -m pytest -q` and `npm ci && npm run build` from the root. Optional real-browser test: install Playwright and Chromium, then run `python tests/browser_smoke.py --python /path/to/venv/python --chromium /path/to/chromium`. The browser test calls the real weather provider and requires internet access.

Screenshots in the task-specific `evidence/` folders were captured from running browser applications, using demo-only accounts/passwords. GitHub CI is configured; only claim a hosted workflow passed once a successful run is visible.

