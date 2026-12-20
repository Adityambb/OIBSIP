from datetime import datetime
from pathlib import Path
import pytest
from password_core import Generator, SETS, AMBIGUOUS, strength
from voice_core import Assistant, send_test_mail

@pytest.mark.parametrize("length",[8,16,128])
def test_password(length):
    g=Generator()
    for _ in range(10):
        p=g.generate(length,list(SETS),True)
        assert len(p)==length
        assert not set(p)&AMBIGUOUS
        assert all(set(p)&set(s) for s in SETS.values())

@pytest.mark.parametrize("length,types",[(7,["numbers","lowercase"]),(129,["numbers","lowercase"]),("x",["numbers","lowercase"]),(12,["numbers"]),(12,["numbers","invalid"]),(12.5,["numbers","lowercase"])])
def test_password_invalid(length,types):
    with pytest.raises(ValueError): Generator().generate(length,types)

def test_password_session_history():
    g=Generator()
    generated=[g.generate(20,list(SETS)) for _ in range(8)]
    assert list(g.history)==list(reversed(generated[-5:]))
    assert not Generator().history
    assert strength(16,4)=="Strong"

def test_voice_commands(tmp_path):
    spoken=[]; opened=[]
    a=Assistant(speak=spoken.append, opener=opened.append, now=lambda:datetime(2026,12,21,9,30),
                weather=lambda city:f"Weather for {city}",mail=lambda msg:"Test email: "+msg,config=tmp_path/"commands.json")
    assert "Hello" in a.handle("hello")
    assert "9:30 AM" in a.handle("what time is it?")
    assert "21 December 2026" in a.handle("today's date")
    assert "Opening search" in a.handle("search the web for Python programming")
    assert opened==["https://www.google.com/search?q=python+programming"]
    assert a.handle("weather in Kolkata")=="Weather for kolkata"
    assert a.handle("send test email saying hello")=="Test email: hello"
    assert "high-level" in a.handle("what is Python?")
    assert "did not understand" in a.handle("")
    assert "Try hello" in a.handle("unrecognized")
    assert "saved" in a.handle("add command welcome says welcome back")
    assert Assistant(config=tmp_path/"commands.json",speak=lambda _:None).handle("welcome")=="welcome back"
    assert a.handle("exit")=="Goodbye."

def test_voice_reminder(tmp_path):
    class FakeTimer:
        def __init__(self,seconds,cb): self.seconds=seconds; self.cb=cb
        def start(self): self.cb()
    spoken=[]
    a=Assistant(speak=spoken.append,config=tmp_path/"commands.json",timer=FakeTimer)
    assert "120 seconds" in a.handle("remind me in 2 minutes to study")
    assert "Reminder: study." in spoken
    assert "Choose a reminder" in a.handle("remind me in 0 seconds")

def test_voice_weather_error(tmp_path):
    def fail(_): raise RuntimeError("offline")
    a=Assistant(speak=lambda _:None,weather=fail,config=tmp_path/"cmd.json")
    assert "unavailable" in a.handle("weather in Mumbai")

def test_email_default(monkeypatch):
    for key in ("OIB_SMTP_HOST","OIB_SMTP_FROM","OIB_SMTP_TEST_TO"): monkeypatch.delenv(key,raising=False)
    assert "nothing was sent" in send_test_mail("test")
