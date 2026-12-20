# Task 3 — Cipher Password Generator

A responsive HTML/CSS/JavaScript UI with a Python Flask backend. Passwords use `secrets.choice` and `secrets.SystemRandom().shuffle`, ensuring every selected character class occurs. Valid length: 8–128, at least two classes. Optional ambiguity exclusion, strength estimate, automatic copy with manual fallback, and five-item in-memory browser history.

## Run

```bash
# Install the root requirements-dev.txt first
cd Python-Task3-PasswordGenerator
python password_web.py
```

Open http://127.0.0.1:5003. Set length, choose character types, then Generate & copy. Clear removes displayed and historical passwords; your system clipboard is separate. No password is stored on disk and the JSON response disables HTTP caching. Password strength is a rough length/diversity estimate, not a guarantee.

Optional native app: install `requirements.txt`, then `python main.py` (Tkinter) or `python main.py --cli`.

The web app is local only, not a cloud password vault. Avoid sending real credentials over an untrusted network, and use a reputable password manager. Clipboard permission may vary by browser.

## Captured browser output

![Actual application screenshot](evidence/generated-demo.png)
