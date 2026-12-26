"""Run with Playwright and Chromium while serving docs on localhost:8093."""
from playwright.sync_api import sync_playwright
import shutil

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"))
    page = browser.new_page(viewport={"width":375, "height":812})
    page.set_default_timeout(8000)
    errors = []
    page.on("pageerror",lambda e: errors.append(str(e)))
    def open_app(app):
        page.goto("http://127.0.0.1:8093/?app=" + app)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), app

    open_app("")
    assert page.locator("article").count()==5
    open_app("voice")
    page.click("text=Time")
    page.fill("#query","Remind me in 1 second to test")
    page.press("#query","Enter")
    page.get_by_text("Reminder · test").wait_for()
    open_app("bmi")
    page.fill("#kg","70")
    page.fill("#m","1.75")
    page.get_by_role("button", name="Calculate", exact=True).click()
    assert "22.86" in page.inner_text("#score")
    open_app("password")
    assert len(page.inner_text("#pw"))==20
    page.uncheck("#g0")
    page.uncheck("#g1")
    page.uncheck("#g2")
    assert page.is_disabled("#copy")
    days=["2026-12-0"+str(i) for i in range(1,7)]
    fixture=dict(current=dict(time=days[0]+"T00:15",temperature_2m=20,weather_code=0,relative_humidity_2m=40,wind_speed_10m=8),
                 daily=dict(time=days,weather_code=[0]*6,temperature_2m_min=[15]*6,temperature_2m_max=[25]*6),
                 hourly=dict(time=[days[0]+"T0"+str(i)+":00" for i in range(8)],temperature_2m=[18]*8))
    page.route("https://geocoding-api.open-meteo.com/**",lambda r:r.fulfill(json={"results":[dict(name="Example",latitude=0,longitude=0)]}))
    page.route("https://api.open-meteo.com/**",lambda r:r.fulfill(json=fixture))
    open_app("weather")
    page.get_by_text("Five-day forecast",exact=False).wait_for()
    page.click("#unit")
    assert "68.0" in page.inner_text("#now")
    open_app("chat")
    with page.context.expect_page() as popup:
        page.click("#tab")
    other=popup.value
    other.wait_for_selector("#text")
    for a,b in [(page,other),(other,page)]:
        a.fill("#text","Hi from "+a.input_value("#name"))
        a.press("#text","Enter")
        b.get_by_text("Hi from "+a.input_value("#name")).wait_for()
    assert not errors,errors
    print("All five browser demos passed. Weather fixture only.")
    browser.close()
