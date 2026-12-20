from voice_web import create_app
from password_web import app as password
from password_core import SETS, AMBIGUOUS

def test_voice_web(tmp_path):
    app=create_app({"TESTING":True,"COMMAND_CONFIG":tmp_path/"custom.json"})
    c=app.test_client()
    assert c.get("/").status_code==200
    assert c.post("/api/command",json={"command":"hello"}).json["reply"].startswith("Hello")
    result=c.post("/api/command",json={"command":"search for Python"}).json
    assert result["search_url"]=="https://www.google.com/search?q=python"
    assert c.post("/api/command",json={"command":""}).status_code==400
    assert c.get("/api/reminders").json=={"reminders":[]}

def test_voice_web_sessions(tmp_path):
    app=create_app({"TESTING":True,"COMMAND_CONFIG":tmp_path/"custom.json"})
    a,b=app.test_client(),app.test_client()
    a.get("/"); b.get("/")
    a.post("/api/command",json={"command":"remind me in 1 second to demo"})
    import time
    time.sleep(1.1)
    assert b.get("/api/reminders").json=={"reminders":[]}
    assert a.get("/api/reminders").json=={"reminders":["Reminder: demo."]}
    assert a.get("/api/reminders").json=={"reminders":[]}

def test_password_web():
    c=password.test_client()
    assert c.get("/").status_code==200
    r=c.post("/api/generate",json={"length":24,"types":list(SETS),"exclude_ambiguous":True})
    assert r.status_code==200 and r.headers["Cache-Control"]=="no-store"
    p=r.json["password"]
    assert len(p)==24 and not set(p)&AMBIGUOUS
    assert all(set(p)&set(s) for s in SETS.values())
    assert r.json["strength"]=="Strong"
    assert c.post("/api/generate",json={"length":7,"types":["numbers","lowercase"]}).status_code==400
    assert c.post("/api/generate",json={"length":16,"types":[{}]}).status_code==400
