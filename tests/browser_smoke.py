"""Real browser smoke tests. Run with Playwright installed and a Chromium binary.
Optional --record captures private demo video files, clearly identifying typed-only voice mode.
"""
import argparse
from pathlib import Path
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
import html
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[1]
FOLDERS={
    "voice":("Python-Task1-VoiceAssistant","voice_web.py",5002),
    "password":("Python-Task3-PasswordGenerator","password_web.py",5003),
    "weather":("Python-Task4-WeatherApp","weather_web.py",5001),
    "chat":("Python-Task5-ChatApplication","app.py",5000),
}
def launch(key,python,work):
    folder,entry,port=FOLDERS[key]
    env=dict(os.environ)
    if key=="chat":
        command=[python,"-c",f"from app import create_app; a,s=create_app({{'DATABASE':{str(work/'chat.db')!r}}}); s.run(a,host='127.0.0.1',port={port},allow_unsafe_werkzeug=True)"]
    else:
        command=[python,entry]
    log=open(work/f"{key}.log","w")
    p=subprocess.Popen(command,cwd=ROOT/folder,env=env,stdout=log,stderr=subprocess.STDOUT)
    url=f"http://127.0.0.1:{port}"
    try:
        for _ in range(100):
            if p.poll() is not None: raise RuntimeError(f"{key} server failed; inspect {work/key}.log")
            try:
                with urllib.request.urlopen(url,timeout=.3): return p,url,log
            except OSError: time.sleep(.15)
        raise TimeoutError(key)
    except Exception:
        p.terminate(); log.close(); raise

def title(page,task,subtitle):
    page.set_content(f"""<!doctype html><html><head><style>body{{margin:0;background:#14382e;color:#f5fff7;font-family:system-ui;display:grid;place-items:center;height:100vh}}article{{max-width:850px;text-align:center;padding:40px}}h1{{font-size:54px;margin:15px 0}}p{{font-size:26px;color:#c6e8d8}}small{{font-size:20px;letter-spacing:3px}}</style></head><body><article><small>OASIS INFOBYTE • PYTHON PROGRAMMING</small><h1>{html.escape(task)}</h1><p>Aditya Kumar</p><p>{html.escape(subtitle)}</p></article></body></html>""")
    page.wait_for_timeout(2500)

def evidence(page,key,filename):
    d=ROOT/FOLDERS[key][0]/"evidence"
    d.mkdir(exist_ok=True)
    page.screenshot(path=str(d/filename),full_page=True)

def pause(page,ms=1100): page.wait_for_timeout(ms)

def voice(page,url):
    title(page,"Task 1 — Echo Voice Assistant","Typed-command demonstration · voice hardware not verified")
    page.goto(url);page.locator("#speech").uncheck()
    for command,expected in [("What time is it?","The time is"),("What is Python?","high-level programming language"),("Search for Flask tutorials","Opening search results")]:
        page.locator("#command").fill(command);pause(page,350);page.get_by_role("button",name="Send",exact=True).click()
        expect(page.locator("#conversation")).to_contain_text(expected);pause(page)
    page.locator("#command").fill("Remind me in 2 seconds to check the demo");page.get_by_role("button",name="Send",exact=True).click()
    expect(page.locator("#conversation")).to_contain_text("Reminder: check the demo",timeout=7000)
    evidence(page,"voice","typed-commands.png");pause(page,2000)

def password(page,url):
    title(page,"Task 3 — Cipher Password Generator","Demo-only passwords · never reuse these strings")
    page.goto(url)
    page.locator("#length").fill("24");expect(page.locator("#size")).to_have_text("24")
    page.get_by_role("button",name="Generate & copy").click()
    expect(page.locator("#strength")).to_have_text("Strong")
    value=page.locator("#password").inner_text(); assert len(value)==24
    assert set(value).isdisjoint(set("0OolI1|"))
    expect(page.locator("#status")).to_contain_text("Copied")
    copied=page.evaluate("navigator.clipboard.readText()");assert copied==value
    pause(page,1400)
    page.get_by_role("button",name="Generate & copy").click();expect(page.locator("#history li")).to_have_count(2)
    assert page.locator("#password").inner_text()!=value
    evidence(page,"password","generated-demo.png");pause(page,1800)
    page.get_by_role("button",name="Clear").click();expect(page.locator("#history li")).to_have_count(0)
    expect(page.locator("#status")).to_contain_text("cleared");pause(page,1000)

def weather(page,url):
    title(page,"Task 4 — Atmos Weather Dashboard","Live Open-Meteo data · React + Python Flask")
    page.goto(url);page.get_by_role("button",name="Get weather").click()
    expect(page.locator("#result")).to_be_visible(timeout=30000)
    expect(page.locator("#place")).to_contain_text("Kolkata")
    expect(page.locator("#hours .tile")).to_have_count(6);expect(page.locator("#days .day")).to_have_count(5)
    expect(page.locator("#temperature")).to_contain_text("°C");evidence(page,"weather","live-celsius.png")
    pause(page,1800);page.locator("#days").scroll_into_view_if_needed();pause(page,1800);page.locator("#unit").scroll_into_view_if_needed();page.locator("#unit").select_option("F")
    expect(page.locator("#temperature")).to_contain_text("°F");evidence(page,"weather","live-fahrenheit.png");pause(page,1800)
    page.locator("#days").scroll_into_view_if_needed();pause(page,1500)
    page.set_viewport_size({"width":390,"height":844});pause(page,350);assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1");page.set_viewport_size({"width":1280,"height":900})
    page.locator("#location").fill("zzzzzzinvalidcityxyz");page.get_by_role("button",name="Get weather").click()
    expect(page.locator("#notice")).to_contain_text("Location not found",timeout=30000)
    pause(page,1600)

def register(page,url,name):
    page.goto(url+"/register")
    page.get_by_label("Username").fill(name);page.get_by_label("Password").fill("DemoOnlyPassword123!")
    page.get_by_role("button",name="Register",exact=True).click();expect(page.get_by_text("Account created. Sign in to begin.")).to_be_visible()
    pause(page,500)
    page.get_by_label("Username").fill(name);page.get_by_label("Password").fill("DemoOnlyPassword123!")
    page.get_by_role("button",name="Login",exact=True).click()
    expect(page.locator("#connection")).to_have_text("Connected")

def chat(page,url,browser):
    title(page,"Task 5 — Threadline Private Chat","Invitation-only conversations · React + Flask-SocketIO + encrypted SQLite storage")
    register(page,url,"DemoAlice")
    peer_context=browser.new_context(viewport={"width":1280,"height":900})
    try:
        peer=peer_context.new_page();register(peer,url,"DemoBob")
        page.bring_to_front();page.locator("#new-room").fill("DemoBob")
        page.get_by_role("button",name="Start",exact=True).click()
        expect(page.locator("#room-title")).to_have_text("DemoBob")
        expect(page.locator("#messages")).to_contain_text("Waiting for someone")
        expect(peer.get_by_role("button",name="Accept",exact=True)).to_be_visible()
        pause(page,1000);peer.get_by_role("button",name="Accept",exact=True).click()
        expect(peer.locator("#room-title")).to_have_text("DemoAlice")
        expect(page.locator("#send")).to_be_enabled();expect(peer.locator("#send")).to_be_enabled()
        page.locator("#message").fill("Hello, Bob! Can you see this?")
        page.locator("#send").click();expect(peer.locator("#messages")).to_contain_text("Hello, Bob!")
        peer.locator("#message").fill("Yes, Alice! Our private chat works. :thumbsup:")
        peer.locator("#send").click();expect(page.locator("#messages")).to_contain_text("Yes, Alice! Our private chat works. 👍")
        page.bring_to_front();evidence(page,"chat","two-users.png");pause(page,1800)
        page.locator("#room-type").select_option("group");page.locator("#new-room").fill("Project team");page.get_by_role("button",name="Start",exact=True).click()
        expect(page.locator("#room-title")).to_have_text("Project team")
        page.locator("#invite-name").fill("DemoBob");page.get_by_role("button",name="Invite",exact=True).click()
        expect(page.locator("#notice")).to_contain_text("Invitation sent")
        expect(peer.get_by_role("button",name="Accept",exact=True)).to_be_visible()
        peer.get_by_role("button",name="Accept",exact=True).click()
        expect(peer.locator("#room-title")).to_have_text("Project team");expect(page.locator("#send")).to_be_enabled()
        page.locator("#message").fill("Project room test");page.locator("#send").click();expect(peer.locator("#messages")).to_contain_text("Project room test")
        peer.get_by_role("navigation",name="Private conversations").get_by_role("button",name=re.compile("DemoAlice")).click()
        expect(peer.locator("#messages")).not_to_contain_text("Project room test")
        page.reload();expect(page.locator("#connection")).to_have_text("Connected")
        page.get_by_role("navigation",name="Private conversations").get_by_role("button",name=re.compile("Project team")).click()
        expect(page.locator("#messages")).to_contain_text("Project room test")
        evidence(page,"chat","room-history.png");pause(page,1800)
        page.get_by_role("navigation",name="Private conversations").get_by_role("button",name=re.compile("DemoBob")).click()
        expect(page.locator("#messages")).to_contain_text("Yes, Alice!")
        peer_context.close();expect(page.locator("#messages")).to_contain_text("DemoBob disconnected",timeout=10000);pause(page,1800)
    finally:
        try: peer_context.close()
        except Exception: pass

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--python",default=sys.executable)
    p.add_argument("--chromium",default=os.environ.get("CHROMIUM_PATH"))
    p.add_argument("--record",type=Path)
    p.add_argument("--only",choices=list(FOLDERS),nargs="+")
    args=p.parse_args()
    if args.record: args.record.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="oibsip-browser-") as temp, sync_playwright() as pw:
        work=Path(temp); servers=[]
        browser=pw.chromium.launch(executable_path=args.chromium,args=["--no-sandbox","--disable-dev-shm-usage","--disable-gpu"])
        try:
            for key in (args.only or FOLDERS):
                process,url,log=launch(key,args.python,work);servers.append((process,log))
                options={"viewport":{"width":1280,"height":900},"permissions":["clipboard-read","clipboard-write"]}
                if args.record: options.update(record_video_dir=args.record,record_video_size={"width":1280,"height":900})
                context=browser.new_context(**options);page=context.new_page()
                errors=[];page.on("pageerror",lambda err:errors.append(str(err)))
                try:
                    action=globals()[key]
                    action(page,url,browser) if key=="chat" else action(page,url)
                    assert not errors,errors
                    print(f"PASS {key}: real browser flow",flush=True)
                    # Mobile layout smoke test: no document horizontal overflow.
                    page.set_viewport_size({"width":390,"height":844});pause(page,350)
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),key+" mobile overflow"
                    print(f"PASS {key}: mobile viewport",flush=True)
                finally:
                    context.close()
                    if args.record and page.video:
                        original=Path(page.video.path());target=args.record/f"{key}.webm"
                        if original!=target:original.replace(target)
            print("ALL SELECTED BROWSER FLOWS PASSED",flush=True)
        finally:
            browser.close()
            for process,log in servers:
                process.terminate()
                try:process.wait(timeout=4)
                except subprocess.TimeoutExpired:process.kill()
                log.close()
if __name__=="__main__": main()
