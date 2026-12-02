"""Render and test the public-funds review only, served locally (no deployment)."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
import threading
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"recovery-audit"/"pd-public-funds-review"
OUT.mkdir(parents=True,exist_ok=True)
http=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
threading.Thread(target=http.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{http.server_port}"
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        for lang,route in (("en","institutional-records"),("es","registros-institucionales")):
            for width,height in ((1280,900),(390,844)):
                page=browser.new_page(viewport={"width":width,"height":height},device_scale_factor=1)
                page.route("**/*",lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
                page.goto(f"{base}/{lang}/{route}/index.html#pd-public-funds-20261202",wait_until="domcontentloaded")
                section=page.locator("#pd-public-funds-20261202")
                assert section.count()==1
                for key in ("chain","timeline","matrix","money","property","access"):
                    assert section.locator("#pdpf-"+key).count()==1
                matrix=section.locator("#pdpf-matrix")
                matrix.locator("[data-pdpf-filter]").wait_for(state="visible")
                assert matrix.locator("[data-pdpf-row]:visible").count()==17
                matrix.locator("[data-pdpf-filter]").select_option("adverse")
                assert 0<matrix.locator("[data-pdpf-row]:visible").count()<17
                matrix.locator("[data-pdpf-filter]").select_option("all")
                matrix.locator("input[type=search]").fill("WB-81")
                assert matrix.locator("[data-pdpf-row]:visible").count()==2
                matrix.locator("input[type=search]").fill("")
                assert matrix.locator("[data-pdpf-row]:visible").count()==17
                box=section.bounding_box()
                assert box and box["width"]<=width+1, (lang,width,box)
                section.locator("#pdpf-money").scroll_into_view_if_needed()
                page.screenshot(path=str(OUT/f"{lang}-{width}-money.png"))
                matrix.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT/f"{lang}-{width}-matrix.png"))
                section.locator("#pdpf-chain").scroll_into_view_if_needed()
                page.screenshot(path=str(OUT/f"{lang}-{width}-chain.png"))
                page.close()
        browser.close()
finally:
    http.shutdown(); http.server_close()
print("Public funds local browser and interaction checks PASS (EN/ES desktop/mobile).")
