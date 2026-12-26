"""Explicit personal live Codex browser check on one new fictional demo database."""
import json, os, sys, tempfile, threading, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if "--run-codex-demo" not in sys.argv:raise SystemExit("Explicitly pass --run-codex-demo for one fictional subscription review.")
RUN=Path(tempfile.mkdtemp(prefix="assurance-demo-codex-",dir=ROOT/"data"))
os.environ.update(HVAC_DB=str(RUN/"assurance.db"),HVAC_TEST="1",HVAC_CODEX_DEMO="1",HVAC_AI_PROVIDER="fallback")
sys.path.insert(0,str(ROOT))
from app.assurance_demo import prepare
prepare()
from app.main import app
from app.db import connect,one
from werkzeug.serving import make_server
from playwright.sync_api import sync_playwright
server=make_server("127.0.0.1",0,app,threaded=True)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}"
evidence={"database":str(RUN/"assurance.db"),"url":url,"page_errors":[],"outside_browser_requests":[],"status":"NOT RUN"}
try:
    with connect() as c:before=one(c,"SELECT count(*) n FROM interactions")["n"]
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",headless=True)
        page=browser.new_page(viewport={"width":1366,"height":768})
        page.on("pageerror",lambda e:evidence["page_errors"].append(str(e)))
        def block(r):
            if r.request.url.startswith(url):r.continue_()
            else:evidence["outside_browser_requests"].append(r.request.url);r.abort()
        page.route("**/*",block)
        page.goto(url+"/?view=assurance");page.get_by_role("button",name="Start session",exact=True).click()
        page.locator("#raSearch").fill("Q0000")
        page.get_by_role("button",name="Review Q0000",exact=True).click()
        button=page.locator("[data-ra=codex-analyze]")
        button.wait_for();page.once("dialog",lambda d:d.dismiss())
        button.click();page.wait_for_timeout(200)
        assert page.get_by_role("heading",name="codex-demo recommendation").count()==0
        page.once("dialog",lambda d:d.accept())
        t=time.perf_counter();button.click()
        page.get_by_role("heading",name="codex-demo recommendation",exact=True).wait_for(timeout=105000)
        evidence["seconds"]=round(time.perf_counter()-t,3)
        evidence["status"]="PASS"
        page.screenshot(path=str(RUN/"codex-terra-ui.png"),full_page=True)
        assert not evidence["page_errors"] and not evidence["outside_browser_requests"]
        browser.close()
    with connect() as c:assert one(c,"SELECT count(*) n FROM interactions")["n"]==before
finally:
    server.shutdown()
    (RUN/"browser-evidence.json").write_text(json.dumps(evidence,indent=2),encoding="utf-8")
    print(json.dumps(evidence,indent=2))
