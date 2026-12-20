import re
import sqlite3
import pytest
from app import create_app

@pytest.fixture
def chat(tmp_path):
    return create_app({"TESTING":True,"SECRET_KEY":"test-only-secret","DATABASE":str(tmp_path/"test.sqlite3")})

def token(client,path="/"):
    result=re.search(r'name="csrf"\s+value="([^"]+)"',client.get(path).get_data(as_text=True))
    if result:return result.group(1)
    return re.search(r'data-csrf="([^"]+)"',client.get(path).get_data(as_text=True)).group(1)
def user(app,name):
    c=app.test_client()
    assert c.post("/register",data={"csrf":token(c,"/register"),"username":name,"password":"TestPass123!"}).status_code==302
    assert c.post("/login",data={"csrf":token(c,"/login"),"username":name,"password":"TestPass123!"}).status_code==302
    return c
def post(c,path,data):
    return c.post(path,json=data,headers={"X-CSRF-Token":token(c)})
def invite(c,room,username):
    return post(c,f"/api/conversations/{room}/invite",{"username":username})
def accept(c,choice=True):
    invites=c.get("/api/invitations").json
    assert len(invites)==1
    return post(c,f"/api/invitations/{invites[0]['id']}",{"accept":choice})
def events(socket,name):
    return [e["args"][0] for e in socket.get_received() if e["name"]==name]

def test_auth(chat):
    app,io=chat;c=app.test_client()
    assert c.get("/api/conversations").status_code==401
    assert c.post("/register",data={"username":"a"}).status_code==400
    assert not io.test_client(app,flask_test_client=c).is_connected()
    alice=user(app,"alice")
    assert alice.get("/").status_code==200
    assert alice.get("/api/conversations").json==[]
    assert alice.post("/api/conversations",json={"kind":"group","name":"Room"}).status_code==400
    with sqlite3.connect(app.config["DATABASE"]) as db:password=db.execute("SELECT password_hash FROM users").fetchone()[0]
    assert password!="TestPass123!" and "scrypt" in password

def test_direct_invitation_and_real_time(chat):
    app,io=chat;alice=user(app,"alice");bob=user(app,"bob");mallory=user(app,"mallory")
    a=io.test_client(app,flask_test_client=alice);b=io.test_client(app,flask_test_client=bob);m=io.test_client(app,flask_test_client=mallory)
    rid=post(alice,"/api/conversations",{"kind":"direct","name":"bob"}).json["id"]
    assert alice.get("/api/conversations").json[0]["name"]=="bob"
    assert bob.get("/api/conversations").json==[]
    invitation=bob.get("/api/invitations").json[0]
    assert post(mallory,f"/api/invitations/{invitation['id']}",{"accept":True}).status_code==404
    assert mallory.get("/api/invitations").json==[]
    for sock in (b,m):
        sock.emit("join",{"room_id":rid})
        assert events(sock,"error_message")[0]["message"]=="Conversation unavailable."
    a.emit("join",{"room_id":rid});a.get_received()
    a.emit("message_send",{"room_id":rid,"text":"not yet"})
    assert events(a,"error_message")
    assert accept(bob).status_code==200
    b.emit("join",{"room_id":rid})
    assert events(b,"history")[0]["messages"]==[]
    a.get_received();b.get_received();m.get_received()
    a.emit("message_send",{"room_id":rid,"text":"hello :wave:"})
    message=events(b,"message_new")[0]
    assert message["body"]=="hello 👋" and message["username"]=="alice"
    assert not events(m,"message_new")
    assert mallory.get("/api/conversations").json==[]
    assert invite(bob,rid,"mallory").status_code==403
    assert post(alice,"/api/conversations",{"kind":"direct","name":"bob"}).json["id"]==rid
    with sqlite3.connect(app.config["DATABASE"]) as db:
        stored=db.execute("SELECT body FROM private_messages").fetchone()[0]
    assert stored.startswith("gAAAA") and "hello" not in stored
    a.get_received();b.disconnect()
    assert any("disconnected" in e["text"] for e in events(a,"presence"))
    a.disconnect();m.disconnect()

def test_group_membership_and_departure(chat):
    app,io=chat;alice=user(app,"alice");bob=user(app,"bob");carol=user(app,"carol")
    room=post(alice,"/api/conversations",{"kind":"group","name":"Project team"}).json["id"]
    assert invite(alice,room,"bob").status_code==200;assert accept(bob).status_code==200
    assert invite(bob,room,"carol").status_code==403
    assert invite(alice,room,"carol").status_code==200;assert accept(carol).status_code==200
    clients=[io.test_client(app,flask_test_client=c) for c in (alice,bob,carol)]
    for sock in clients:sock.emit("join",{"room_id":room});sock.get_received()
    a,b,c=clients
    assert post(carol,f"/api/conversations/{room}/leave",{}).status_code==200
    c.get_received();a.emit("message_send",{"room_id":room,"text":"private after departure"})
    assert events(b,"message_new")[0]["body"]=="private after departure"
    assert not events(c,"message_new")
    c.emit("join",{"room_id":room});assert events(c,"error_message")
    assert carol.get("/api/conversations").json==[]
    for sock in clients:sock.disconnect()

def test_decline_invitation(chat):
    app,_=chat;alice=user(app,"alice");bob=user(app,"bob")
    rid=post(alice,"/api/conversations",{"kind":"direct","name":"bob"}).json["id"]
    assert accept(bob,False).status_code==200
    assert bob.get("/api/conversations").json==[]
    assert bob.get("/api/invitations").json==[]
    assert post(alice,"/api/conversations",{"kind":"direct","name":"bob"}).json["id"]==rid
    assert len(bob.get("/api/invitations").json)==1

def test_persistent_encrypted_history(tmp_path):
    db=str(tmp_path/"persist.sqlite3")
    app,io=create_app({"TESTING":True,"DATABASE":db})
    alice=user(app,"alice");bob=user(app,"bob")
    rid=post(alice,"/api/conversations",{"kind":"direct","name":"bob"}).json["id"];accept(bob)
    a=io.test_client(app,flask_test_client=alice)
    a.emit("join",{"room_id":rid});a.emit("message_send",{"room_id":rid,"text":"stored safely"});a.disconnect()
    # New app instance, same SQLite database and persistent encryption key.
    restored,io2=create_app({"TESTING":True,"DATABASE":db})
    c=restored.test_client()
    assert c.post("/login",data={"csrf":token(c,"/login"),"username":"alice","password":"TestPass123!"}).status_code==302
    a2=io2.test_client(restored,flask_test_client=c);a2.emit("join",{"room_id":rid})
    assert events(a2,"history")[0]["messages"][0]["body"]=="stored safely"
    a2.disconnect()

def test_invalid_login(chat):
    app,_=chat;user(app,"alice");c=app.test_client()
    assert c.post("/login",data={"csrf":token(c,"/login"),"username":"alice","password":"wrong"},follow_redirects=True).status_code==200
    assert c.get("/api/conversations").status_code==401

def test_malformed_socket_and_rate_limit(chat):
    app,io=chat;alice=user(app,"alice");bob=user(app,"bob")
    rid=post(alice,"/api/conversations",{"kind":"direct","name":"bob"}).json["id"];accept(bob)
    a=io.test_client(app,flask_test_client=alice);b=io.test_client(app,flask_test_client=bob)
    for payload in (None,[],{"room_id":123},{"room_id":"invalid"}):
        a.emit("join",payload);assert events(a,"error_message")
    a.emit("join",{"room_id":rid});a.get_received()
    for payload in (None,[],{"room_id":rid,"text":123},{"room_id":"other","text":"hello"},{"room_id":rid,"text":"x"*1001}):
        a.emit("message_send",payload);assert events(a,"error_message")
    a.get_received();b.get_received()
    for i in range(60):a.emit("message_send",{"room_id":rid,"text":f"burst {i}"})
    sent=[e for e in a.get_received() if e["name"]=="message_new"]
    assert len(sent)==55 # five invalid sends already consumed rate allowance
    assert a.is_connected() and b.is_connected()
    with sqlite3.connect(app.config["DATABASE"]) as db:
        assert db.execute("SELECT COUNT(*) FROM private_messages").fetchone()[0]==55
    a.disconnect();b.disconnect()

def test_production_configuration(tmp_path,monkeypatch):
    from cryptography.fernet import Fernet
    monkeypatch.setenv("CHAT_ENV","production")
    monkeypatch.delenv("CHAT_SECRET",raising=False)
    monkeypatch.delenv("CHAT_DATA_KEY",raising=False)
    with pytest.raises(RuntimeError,match="CHAT_SECRET"):create_app({"DATABASE":str(tmp_path/"p.sqlite3")})
    monkeypatch.setenv("CHAT_SECRET","a"*64)
    with pytest.raises(RuntimeError,match="CHAT_DATA_KEY"):create_app({"DATABASE":str(tmp_path/"p.sqlite3")})
    monkeypatch.setenv("CHAT_DATA_KEY",Fernet.generate_key().decode())
    app,_=create_app({"DATABASE":str(tmp_path/"p.sqlite3"),"TESTING":True})
    r=app.test_client().get("/login",base_url="https://chat.example.test")
    cookie=r.headers.get("Set-Cookie","")
    assert "Secure" in cookie and "HttpOnly" in cookie and "SameSite=Lax" in cookie
    assert r.headers["Strict-Transport-Security"]=="max-age=31536000"
