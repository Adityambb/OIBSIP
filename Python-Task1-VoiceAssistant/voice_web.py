"""Flask UI for the shared Python command engine, intended for local use."""
from collections import deque
import secrets
from threading import Lock
from flask import Flask, render_template, jsonify, request, session
from voice_core import Assistant

def create_app(config=None):
    app=Flask(__name__)
    app.config.update(SECRET_KEY=secrets.token_hex(32),MAX_CONTENT_LENGTH=4096,SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE="Strict")
    if config: app.config.update(config)
    assistants={}; lock=Lock()
    def state():
        sid=session.setdefault("sid",secrets.token_urlsafe(24))
        with lock:
            if sid not in assistants:
                notes=deque(maxlen=30); links=[]
                assistant=Assistant(speak=notes.append,opener=links.append,
                                    config=app.config.get("COMMAND_CONFIG"))
                assistants[sid]=(assistant,notes,links)
            return assistants[sid]
    @app.get("/")
    def index():
        state()
        return render_template("voice.html")
    @app.post("/api/command")
    def command():
        data=request.get_json(silent=True)
        query=data.get("command","") if isinstance(data,dict) else ""
        if not isinstance(query,str) or not 1<=len(query.strip())<=500:
            return jsonify(error="Enter a command of 1–500 characters."),400
        assistant,notes,links=state()
        links.clear()
        reply=assistant.handle(query)
        # Normal replies are synchronous; the reminders endpoint returns only reminders.
        return jsonify(reply=reply,search_url=links[-1] if links else None)
    @app.get("/api/reminders")
    def reminders():
        _,notes,_=state()
        result=[]
        while notes:
            note=notes.popleft()
            if note.startswith("Reminder: "): result.append(note)
        return jsonify(reminders=result)
    return app

app=create_app()
if __name__=="__main__": app.run(host="127.0.0.1",port=5002,threaded=True)
