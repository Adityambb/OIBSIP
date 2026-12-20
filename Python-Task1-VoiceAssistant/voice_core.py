"""Injectable command router; no microphone, browser, or mail side effects on import."""
from datetime import datetime
from pathlib import Path
from urllib.parse import quote_plus
import json
import re
import threading
import webbrowser
import os
import smtplib
from email.message import EmailMessage

KNOWLEDGE = {
    "capital of india": "New Delhi is the capital of India.",
    "what is python": "Python is a high-level programming language.",
    "what is an api": "An API is an interface that allows software systems to communicate.",
    "speed of light": "The speed of light in a vacuum is 299,792,458 metres per second.",
}
HELP = "Try hello, what time is it, today's date, search for Python, weather in Kolkata, remind me in 10 seconds, or what is Python. Say exit to finish."

def live_weather(city):
    import requests
    r = requests.get("https://geocoding-api.open-meteo.com/v1/search",
                     params={"name": city, "count": 1}, timeout=8)
    r.raise_for_status()
    places = r.json().get("results", [])
    if not places:
        return "I could not find that location."
    p = places[0]
    r = requests.get("https://api.open-meteo.com/v1/forecast",
                     params={"latitude": p["latitude"], "longitude": p["longitude"],
                             "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
                             "timezone": "auto"}, timeout=8)
    r.raise_for_status()
    w = r.json()["current"]
    return f"In {p['name']}, it is {w['temperature_2m']} degrees Celsius, with {w['relative_humidity_2m']} percent humidity and wind at {w['wind_speed_10m']} kilometres per hour."

def send_test_mail(message):
    """Only send to an explicitly configured test mailbox; no real account by default."""
    host, sender, recipient = (os.environ.get(i) for i in
                               ("OIB_SMTP_HOST", "OIB_SMTP_FROM", "OIB_SMTP_TEST_TO"))
    if not all((host, sender, recipient)):
        return "Test email is not configured. See README; nothing was sent."
    port = int(os.getenv("OIB_SMTP_PORT", "587"))
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = sender, recipient, "OIBSIP voice assistant test"
    msg.set_content(message)
    if host in {"localhost", "127.0.0.1"}:
        with smtplib.SMTP(host, port, timeout=8) as smtp:
            smtp.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=8) as smtp:
            smtp.starttls()
            username, password = os.getenv("OIB_SMTP_USER"), os.getenv("OIB_SMTP_PASSWORD")
            if username and password:
                smtp.login(username, password)
            smtp.send_message(msg)
    return "Test email sent to the configured test recipient."

class Assistant:
    def __init__(self, speak=print, opener=webbrowser.open, weather=live_weather,
                 mail=send_test_mail, now=datetime.now, config=None, timer=threading.Timer):
        self.speak, self.opener, self.weather, self.mail = speak, opener, weather, mail
        self.now, self.timer = now, timer
        self.config = Path(config) if config else Path(__file__).with_name("commands.local.json")
        try:
            source = self.config if self.config.exists() else Path(__file__).with_name("commands.json")
            self.custom = json.loads(source.read_text(encoding="utf-8"))
            if not isinstance(self.custom, dict):
                self.custom = {}
        except (OSError, ValueError):
            self.custom = {}
        self.timers = []

    def handle(self, raw):
        def say(message):
            self.speak(message)
            return message

        query = " ".join(raw.strip().lower().split()).rstrip("?.!")
        if not query:
            return say("I did not understand. Please repeat.")
        if query in self.custom and isinstance(self.custom[query], str):
            return say(self.custom[query])
        # Phrase-level intent extraction rather than exact commands.
        if query in {"quit", "exit", "goodbye", "stop assistant"}:
            return say("Goodbye.")
        if query.startswith(("hello", "hi ", "hey ")) or query in {"hi", "hey"}:
            return say("Hello! How can I help you?")
        if re.search(r"\b(?:time|clock)\b", query) and not re.search(r"\b(?:remind|weather|search)\b", query):
            return say("The time is " + self.now().strftime("%I:%M %p").lstrip("0") + ".")
        if re.search(r"\b(?:date|day|today)\b", query) and not re.search(r"\b(?:weather|search|remind)\b", query):
            return say("Today is " + self.now().strftime("%A, %d %B %Y") + ".")
        match = re.search(r"(?:search(?: the web)?(?: for)?|look up|google)\s+(.+)", query)
        if match:
            self.opener("https://www.google.com/search?q=" + quote_plus(match.group(1)))
            return say("Opening search results for " + match.group(1) + ".")
        match = re.search(r"(?:weather(?: update)?\s+(?:in|for|at)|forecast\s+(?:in|for))\s+(.+)", query)
        if match:
            try:
                return say(self.weather(match.group(1)))
            except Exception:
                return say("Weather is unavailable right now. Please check your connection and try again.")
        match = re.search(r"remind me in\s+(\d+)\s*(second|minute|hour)s?(?:\s+to\s+(.+))?", query)
        if match:
            duration = int(match.group(1)) * {"second": 1, "minute": 60, "hour": 3600}[match.group(2)]
            if not 1 <= duration <= 86400:
                return say("Choose a reminder between one second and 24 hours.")
            label = match.group(3) or "your reminder"
            t = self.timer(duration, lambda: self.speak("Reminder: " + label + "."))
            t.daemon = True
            t.start()
            self.timers.append(t)
            return say("Reminder set for " + str(duration) + " seconds.")
        match = re.search(r"send (?:a )?test email(?: saying| with message)?\s+(.+)", query)
        if match:
            try:
                return say(self.mail(match.group(1)))
            except Exception:
                return say("The test email could not be sent. Check the test SMTP configuration.")
        match = re.match(r"add command (.+?) (?:respond with|says) (.+)", query)
        if match:
            key, response = match.groups()
            if key in {"exit", "quit", "stop assistant", "help"}:
                return say("That is a reserved command.")
            try:
                self.custom[key] = response
                self.config.write_text(json.dumps(self.custom, indent=2), encoding="utf-8")
                return say("Custom command saved: " + key + ".")
            except OSError:
                return say("Could not save your custom command.")
        for phrase, answer in KNOWLEDGE.items():
            if phrase in query:
                return say(answer)
        return say(HELP)
