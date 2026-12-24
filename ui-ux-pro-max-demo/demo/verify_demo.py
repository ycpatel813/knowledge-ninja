"""Real browser end-to-end checks. Install playwright and Chromium first."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os, re
ROOT=Path(__file__).resolve().parent
CAPTURE=Path(os.environ.get("CAPTURE_DIR",ROOT/"captures"))
CAPTURE.mkdir(exist_ok=True)
def shot(page,name): page.screenshot(path=str(CAPTURE/(name+".png")),animations="disabled")
def luminance(c):
    values=[int(c[i:i+2],16)/255 for i in (1,3,5)]
    return sum(w*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)
               for w,x in zip((.2126,.7152,.0722),values))
def contrast(a,b):
    x,y=sorted([luminance(a),luminance(b)])
    return (y+.05)/(x+.05)
url=(ROOT/"index.html").as_uri()
with sync_playwright() as p:
    executable=os.environ.get("CHROMIUM_PATH")
    browser=p.chromium.launch(headless=True, executable_path=executable,
           args=["--disable-dev-shm-usage"])
    page=browser.new_page(viewport={"width":1440,"height":1000},device_scale_factor=1)
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    for theme in ["before","after"]:
        page.goto(url+"?theme="+theme)
        page.wait_for_selector(".shipment")
        page.wait_for_timeout(300)
        assert page.locator(".shipment").count()==8
        assert page.locator("#delayed").inner_text()=="2"
        shot(page,theme)
        print(f"PASS: {theme} — 8 shipments, 2 delayed")
        page.locator("#status").select_option("Delayed")
        assert page.locator(".shipment").count()==2
        assert page.locator("#results").inner_text()=="2 of 8 shipments"
        page.locator("#search").fill("West")
        assert page.locator(".shipment").count()==1
        assert page.locator(".shipment strong").inner_text()=="PP-1043"
        if theme=="after":
            page.locator("#shipments").scroll_into_view_if_needed()
            shot(page,"filter")
        page.locator("#search").fill("Unknown")
        assert page.locator("#list").inner_text().startswith("No shipments")
        if theme=="after": shot(page,"empty")
        page.locator("#reset").click()
        assert page.locator(".shipment").count()==8
        assert page.evaluate("document.activeElement.id")=="search"
        if theme=="after": shot(page,"reset")
        page.locator("#show-delayed").click()
        assert page.locator(".shipment").count()==2
        assert page.evaluate("document.activeElement.id")=="status"
        if theme=="after":
            page.locator("#shipments").scroll_into_view_if_needed()
            shot(page,"delayed")
        print(f"PASS: {theme} — filter, search, empty state, reset, exception shortcut")
    for width in [375,768,1024,1440]:
        page.set_viewport_size({"width":width,"height":850})
        page.goto(url)
        assert page.evaluate("document.documentElement.scrollWidth === window.innerWidth"),width
        assert page.locator("#search").is_visible()
        page.locator("#status").select_option("Delayed")
        assert page.locator(".shipment").count()==2
        page.locator("#reset").click()
        assert page.locator(".shipment").count()==8
        page.evaluate("window.scrollTo(0,0)")
        if width==375: shot(page,"mobile-top")
        if width==768: shot(page,"tablet")
        if width==375:
            page.locator("#shipments").scroll_into_view_if_needed()
            page.locator("#status").select_option("Delayed")
            shot(page,"mobile-filter")
        print(f"PASS: {width}px — no page overflow, filtering and reset")
    page.emulate_media(reduced_motion="reduce")
    assert page.locator("#reset").evaluate("el => getComputedStyle(el).transitionDuration")=="0s"
    print("PASS: reduced motion — transition duration 0s")
    page.locator("#search").focus()
    assert page.locator("#search").evaluate("el=>getComputedStyle(el).outlineStyle")=="solid"
    assert page.evaluate("document.activeElement.id")=="search"
    print("PASS: keyboard focus — visible outline")
    assert errors==[], errors
    print("PASS: no JavaScript runtime errors")
    browser.close()
tokens=dict(re.findall(r'(--color-[a-z-]+):\s*(#[a-fA-F0-9]{6});',(ROOT/"tokens.css").read_text()))
pairs=[("foreground","background"),("card-foreground","card"),("on-primary","primary"),("on-accent","accent"),("muted-foreground","background")]
for a,b in pairs:
    r=contrast(tokens["--color-"+a],tokens["--color-"+b])
    assert r>=4.5
    print(f"PASS: {a}/{b} contrast {r:.2f}:1")
