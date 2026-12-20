"""Threadline: local-first invitation-only messaging, with server-side membership checks."""
from collections import defaultdict, deque
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from threading import RLock
from time import monotonic
import os, re, secrets, sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort, jsonify
from flask_socketio import SocketIO, join_room, leave_room, emit
from werkzeug.security import generate_password_hash, check_password_hash
from cryptography.fernet import Fernet, InvalidToken

def create_app(config=None):
    app=Flask(__name__)
    production=os.getenv("CHAT_ENV")=="production"
    secret=os.getenv("CHAT_SECRET")
    if production and (not secret or len(secret)<32):
        raise RuntimeError("Production requires CHAT_SECRET of at least 32 characters.")
    app.config.update(SECRET_KEY=secret or secrets.token_hex(32),
        DATABASE=os.getenv("CHAT_DB",str(Path(__file__).with_name("chat.sqlite3"))),
        SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE="Lax",SESSION_COOKIE_SECURE=production,
        MAX_CONTENT_LENGTH=16_384,PRODUCTION=production,DATA_KEY=os.getenv("CHAT_DATA_KEY"))
    if config: app.config.update(config)
    # Production key lives outside the database. Local mode uses a persistent private file.
    data_key=app.config.get("DATA_KEY")
    if not data_key:
        if production: raise RuntimeError("Production requires CHAT_DATA_KEY (Fernet key).")
        key_path=Path(app.config["DATABASE"]).with_suffix(".key")
        try:
            fd=os.open(key_path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
            with os.fdopen(fd,"wb") as file:file.write(Fernet.generate_key())
        except FileExistsError: pass
        data_key=key_path.read_bytes().strip()
    cipher=Fernet(data_key)
    def encrypt(text):return cipher.encrypt(text.encode("utf-8")).decode("ascii")
    def decrypt(text):return cipher.decrypt(text.encode("ascii")).decode("utf-8")
    socketio=SocketIO(app,async_mode="threading",max_http_buffer_size=8192)
    active={}; mutex=RLock(); limits=defaultdict(deque)

    def connect_db():
        db=sqlite3.connect(app.config["DATABASE"],timeout=5)
        db.row_factory=sqlite3.Row;db.execute("PRAGMA foreign_keys=ON")
        return db

    with closing(connect_db()) as db,db:
        db.executescript("""PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,username TEXT UNIQUE COLLATE NOCASE NOT NULL,password_hash TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS private_rooms(id TEXT PRIMARY KEY,name TEXT NOT NULL,kind TEXT NOT NULL CHECK(kind IN('direct','group')),owner_id INTEGER NOT NULL REFERENCES users(id),dm_key TEXT UNIQUE);
        CREATE TABLE IF NOT EXISTS memberships(room_id TEXT NOT NULL REFERENCES private_rooms(id) ON DELETE CASCADE,user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,PRIMARY KEY(room_id,user_id));
        CREATE TABLE IF NOT EXISTS invitations(id TEXT PRIMARY KEY,room_id TEXT NOT NULL REFERENCES private_rooms(id) ON DELETE CASCADE,inviter INTEGER NOT NULL REFERENCES users(id),invitee INTEGER NOT NULL REFERENCES users(id),UNIQUE(room_id,invitee));
        CREATE TABLE IF NOT EXISTS private_messages(id INTEGER PRIMARY KEY,room_id TEXT NOT NULL REFERENCES private_rooms(id) ON DELETE CASCADE,user_id INTEGER NOT NULL REFERENCES users(id),body TEXT NOT NULL,created TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS private_message_room ON private_messages(room_id,id);
        CREATE INDEX IF NOT EXISTS invitation_user ON invitations(invitee);""")

    def rate(key,maximum,window=60):
        now=monotonic()
        with mutex:
            # Bound memory, evict inactive keys first.
            if len(limits)>10000:
                for k in list(limits):
                    if not limits[k] or now-limits[k][-1]>600: del limits[k]
                if len(limits)>10000 and key not in limits: return False
            q=limits[key]
            while q and now-q[0]>=window:q.popleft()
            if len(q)>=maximum:return False
            q.append(now);return True
    def csrf():
        if "csrf" not in session:session["csrf"]=secrets.token_urlsafe(24)
        return session["csrf"]
    @app.context_processor
    def tokens():return {"csrf_token":csrf()}
    def guard():
        supplied=request.headers.get("X-CSRF-Token") or request.form.get("csrf","")
        if not secrets.compare_digest(str(supplied),str(session.get("csrf","!"))):abort(400)
    def current_uid():return session.get("uid")
    def authorized(db,room,uid):
        return bool(db.execute("SELECT 1 FROM memberships WHERE room_id=? AND user_id=?",(room,uid)).fetchone())
    def api_user():
        uid=current_uid()
        if not uid:abort(401)
        return uid
    def body():
        data=request.get_json(silent=True)
        return data if isinstance(data,dict) else {}
    def push_updates(*uids):
        for uid in set(uids):socketio.emit("conversations_updated",{},to=f"user:{uid}")
    def legal_username(name):return re.fullmatch(r"[A-Za-z0-9_]{3,24}",name) is not None
    def json_error(message,status=400):return jsonify(error=message),status

    @app.after_request
    def security_headers(response):
        response.headers["X-Content-Type-Options"]="nosniff"
        response.headers["X-Frame-Options"]="DENY"
        response.headers["Referrer-Policy"]="no-referrer"
        response.headers["Content-Security-Policy"]="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self' ws: wss:; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
        if not request.path.startswith("/static/"):response.headers["Cache-Control"]="no-store"
        if production:response.headers["Strict-Transport-Security"]="max-age=31536000"
        return response

    @app.get("/")
    def index():
        return render_template("chat.html",username=session["username"]) if current_uid() else redirect(url_for("login"))
    @app.route("/login",methods=["GET","POST"])
    def login():
        if request.method=="POST":
            guard()
            if not rate(("login",request.remote_addr),12,300):return "Too many attempts; try again later.",429
            name=request.form.get("username","").strip();password=request.form.get("password","")
            with closing(connect_db()) as db:row=db.execute("SELECT * FROM users WHERE username=?",(name,)).fetchone()
            if row and 1<=len(password)<=128 and check_password_hash(row["password_hash"],password):
                session.clear();session.update(uid=row["id"],username=row["username"]);return redirect(url_for("index"))
            flash("Incorrect username or password.")
        return render_template("auth.html",mode="Login")
    @app.route("/register",methods=["GET","POST"])
    def register():
        if request.method=="POST":
            guard()
            if not rate(("register",request.remote_addr),10,3600):return "Too many registrations; try again later.",429
            name=request.form.get("username","").strip();password=request.form.get("password","")
            if not legal_username(name) or not 12<=len(password)<=128:flash("Use a 3–24 character username (letters, numbers, underscore) and 12–128 character password.")
            else:
                try:
                    with closing(connect_db()) as db,db:
                        db.execute("INSERT INTO users(username,password_hash) VALUES(?,?)",(name,generate_password_hash(password)))
                    flash("Account created. Sign in to begin.");return redirect(url_for("login"))
                except sqlite3.IntegrityError:flash("Username is already taken.")
        return render_template("auth.html",mode="Register")
    @app.post("/logout")
    def logout():
        guard()
        with mutex:sids=[sid for sid,(uid,_) in active.items() if uid==current_uid()]
        for sid in sids:socketio.server.disconnect(sid,namespace="/")
        session.clear();return redirect(url_for("login"))

    @app.get("/api/conversations")
    def conversations():
        uid=api_user()
        with closing(connect_db()) as db:
            rows=db.execute("""SELECT r.id,r.name,r.kind,r.owner_id,
                (SELECT u.username FROM memberships mm JOIN users u ON u.id=mm.user_id WHERE mm.room_id=r.id AND mm.user_id!=? LIMIT 1) AS peer,
                (SELECT u.username FROM invitations i JOIN users u ON u.id=i.invitee WHERE i.room_id=r.id LIMIT 1) AS pending_peer,
                (SELECT COUNT(*) FROM memberships mm WHERE mm.room_id=r.id) AS member_count
                FROM private_rooms r JOIN memberships m ON m.room_id=r.id WHERE m.user_id=? ORDER BY r.rowid DESC LIMIT 100""",(uid,uid)).fetchall()
            result=[{"id":r["id"],"kind":r["kind"],"name":(r["peer"] or r["pending_peer"] or "Direct message") if r["kind"]=="direct" else r["name"],"can_invite":r["kind"]=="group" and r["owner_id"]==uid,"members":r["member_count"]} for r in rows]
        return jsonify(result)

    @app.get("/api/invitations")
    def invitations():
        uid=api_user()
        with closing(connect_db()) as db:
            rows=db.execute("""SELECT i.id,r.name,r.kind,u.username AS inviter FROM invitations i JOIN private_rooms r ON r.id=i.room_id JOIN users u ON u.id=i.inviter WHERE i.invitee=? LIMIT 100""",(uid,)).fetchall()
        return jsonify([dict(r) for r in rows])
    @app.post("/api/conversations")
    def new_conversation():
        uid=api_user();guard();data=body()
        if not rate(("create",uid),20,300):return json_error("Too many requests.",429)
        kind=data.get("kind","group");name=str(data.get("name","")).strip()
        if kind not in ("group","direct"):return json_error("Invalid conversation type.")
        if kind=="group" and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _-]{0,39}",name):return json_error("Use 1–40 letters, numbers, spaces or dashes.")
        rid=secrets.token_urlsafe(18);target=None
        with mutex,closing(connect_db()) as db,db:
            if kind=="direct":
                peer=db.execute("SELECT id FROM users WHERE username=?",(name,)).fetchone()
                if not peer or peer["id"]==uid:return json_error("Enter another registered username.")
                target=peer["id"];key=":".join(map(str,sorted((uid,target))))
                existing=db.execute("SELECT id FROM private_rooms WHERE dm_key=?",(key,)).fetchone()
                if existing:
                    rid=existing["id"]
                    if not authorized(db,rid,uid):return json_error("Accept the direct-message invitation first.",403)
                    # Reissue an invitation only when it was declined or membership ended.
                    if not authorized(db,rid,target):
                        db.execute("INSERT OR IGNORE INTO invitations VALUES(?,?,?,?)",(secrets.token_urlsafe(16),rid,uid,target))
                else:
                    db.execute("INSERT INTO private_rooms VALUES(?,?,?,?,?)",(rid,"Direct message",kind,uid,key))
                    db.execute("INSERT INTO memberships VALUES(?,?)",(rid,uid))
                    db.execute("INSERT INTO invitations VALUES(?,?,?,?)",(secrets.token_urlsafe(16),rid,uid,target))
            else:
                db.execute("INSERT INTO private_rooms VALUES(?,?,?,?,?)",(rid,name,kind,uid,None))
                db.execute("INSERT INTO memberships VALUES(?,?)",(rid,uid))
        push_updates(uid,*([target] if target else []))
        return jsonify(id=rid),201
    @app.post("/api/conversations/<rid>/invite")
    def invite(rid):
        uid=api_user();guard();name=str(body().get("username","")).strip()
        if not rate(("invite",uid),20,300):return json_error("Too many invitations.",429)
        with closing(connect_db()) as db,db:
            room=db.execute("SELECT * FROM private_rooms WHERE id=?",(rid,)).fetchone()
            if not room or room["owner_id"]!=uid or room["kind"]!="group" or not authorized(db,rid,uid):return json_error("You're not allowed to invite people to this conversation.",403)
            peer=db.execute("SELECT id FROM users WHERE username=?",(name,)).fetchone()
            if not peer or peer["id"]==uid:return json_error("Enter another registered username.")
            target=peer["id"]
            if authorized(db,rid,target):return json_error("That person is already a member.")
            db.execute("INSERT OR IGNORE INTO invitations VALUES(?,?,?,?)",(secrets.token_urlsafe(16),rid,uid,target))
        push_updates(target)
        return jsonify(ok=True)
    @app.post("/api/invitations/<iid>")
    def respond(iid):
        uid=api_user();guard();accept=body().get("accept")
        if not isinstance(accept,bool):return json_error("Choose accept or decline.")
        with closing(connect_db()) as db,db:
            row=db.execute("SELECT * FROM invitations WHERE id=? AND invitee=?",(iid,uid)).fetchone()
            if not row:return json_error("Invitation not found.",404)
            if accept:db.execute("INSERT OR IGNORE INTO memberships VALUES(?,?)",(row["room_id"],uid))
            db.execute("DELETE FROM invitations WHERE id=?",(iid,))
        push_updates(uid,row["inviter"])
        return jsonify(ok=True,room_id=row["room_id"] if accept else None)
    @app.post("/api/conversations/<rid>/leave")
    def leave(rid):
        uid=api_user();guard()
        with mutex:
            with closing(connect_db()) as db,db:
                if not authorized(db,rid,uid):return json_error("Conversation unavailable.",403)
                db.execute("DELETE FROM memberships WHERE room_id=? AND user_id=?",(rid,uid))
                db.execute("DELETE FROM invitations WHERE room_id=? AND inviter=?",(rid,uid))
                remaining=db.execute("SELECT user_id FROM memberships WHERE room_id=?",(rid,)).fetchall()
            # Remove live sockets before issuing any future messages.
            for sid,(user,room) in list(active.items()):
                if user==uid and room==rid:
                    socketio.server.leave_room(sid,"room:"+rid,namespace="/");active[sid]=(uid,None)
        push_updates(uid,*[row["user_id"] for row in remaining])
        return jsonify(ok=True)

    @socketio.on("connect")
    def connected(auth=None):
        uid=current_uid()
        if not uid:return False
        if not rate(("connect",uid),30,60):return False
        with mutex:active[request.sid]=(uid,None)
        join_room(f"user:{uid}")
    def error(message):emit("error_message",{"message":message})
    @socketio.on("join")
    def join(data):
        with mutex:current=active.get(request.sid)
        if not current:return error("Sign in first.")
        rid=data.get("room_id") if isinstance(data,dict) else None
        if not isinstance(rid,str) or len(rid)>50:return error("Invalid conversation.")
        uid,old=current
        with mutex,closing(connect_db()) as db:
            if not authorized(db,rid,uid):return error("Conversation unavailable.")
            history=db.execute("""SELECT m.id,u.username,m.body,m.created FROM private_messages m JOIN users u ON m.user_id=u.id WHERE m.room_id=? ORDER BY m.id DESC LIMIT 100""",(rid,)).fetchall()
            if old and old!=rid:
                leave_room("room:"+old);socketio.emit("presence",{"room_id":old,"text":session["username"]+" left the conversation."},to="room:"+old)
            join_room("room:"+rid);active[request.sid]=(uid,rid)
            try:
                messages=[{**dict(row),"body":decrypt(row["body"])} for row in reversed(history)]
            except InvalidToken:return error("Message history cannot be decrypted; check server data key.")
            emit("history",{"room_id":rid,"messages":messages})
            emit("presence",{"room_id":rid,"text":session["username"]+" joined."},to="room:"+rid,include_self=False)

    @socketio.on("message_send")
    def send(data):
        with mutex:current=active.get(request.sid)
        if not current or not current[1]:return error("Open a conversation first.")
        uid,rid=current
        if not rate(("message",uid),60,60):return error("You're sending messages too quickly.")
        if not isinstance(data,dict) or data.get("room_id")!=rid:return error("Conversation mismatch.")
        text=data.get("text")
        if not isinstance(text,str) or not 1<=len(text.strip())<=1000:return error("Messages must be 1–1000 characters.")
        text=text.strip().replace(":smile:","😊").replace(":thumbsup:","👍").replace(":heart:","❤️").replace(":wave:","👋")
        timestamp=datetime.now(timezone.utc).isoformat(timespec="seconds")
        with mutex,closing(connect_db()) as db,db:
            if not authorized(db,rid,uid):return error("Conversation unavailable.")
            if db.execute("SELECT COUNT(*) FROM memberships WHERE room_id=?",(rid,)).fetchone()[0]<2:return error("Invite someone and wait for them to accept first.")
            cur=db.execute("INSERT INTO private_messages(room_id,user_id,body,created) VALUES(?,?,?,?)",(rid,uid,encrypt(text),timestamp));mid=cur.lastrowid
            recipients=db.execute("SELECT user_id FROM memberships WHERE room_id=?",(rid,)).fetchall()
            # Commit before notifying. Target only current verified members (all their sessions).
            db.commit()
            payload={"room_id":rid,"id":mid,"username":session["username"],"body":text,"created":timestamp}
            for recipient in recipients:socketio.emit("message_new",payload,to=f"user:{recipient['user_id']}")
    @socketio.on("disconnect")
    def disconnected(reason=None):
        with mutex:current=active.pop(request.sid,None)
        if current and current[1]:
            socketio.emit("presence",{"room_id":current[1],"text":session.get("username","A user")+" disconnected."},to="room:"+current[1])
    return app,socketio

if __name__=="__main__":
    app,socketio=create_app()
    socketio.run(app,host="127.0.0.1",port=5000,allow_unsafe_werkzeug=True)
