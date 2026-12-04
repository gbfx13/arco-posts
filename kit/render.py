#!/usr/bin/env python3
"""Render an ARCO Instagram post from a JSON spec.

Usage:
    python3 kit/render.py SPEC.json OUT.jpg

SPEC.json can be anywhere; OUT.jpg is a 1080x1350 (4:5) JPEG, the format the
Instagram API accepts. Prints the fit result; exits 1 if the text overflowed.
"""
import functools, http.server, json, os, shutil, sys, tempfile, threading

from playwright.sync_api import sync_playwright

KIT = os.path.dirname(os.path.abspath(__file__))


def main():
    spec_path, out = sys.argv[1], sys.argv[2]
    json.load(open(spec_path, encoding="utf-8"))  # fail early on bad JSON
    tmp = tempfile.mkdtemp()
    shutil.copy(spec_path, os.path.join(tmp, "spec.json"))
    # serve the kit + the spec from one origin
    root = tempfile.mkdtemp()
    for name in ("template.html", "fonts", "assets"):
        os.symlink(os.path.join(KIT, name), os.path.join(root, name))
    os.symlink(os.path.join(tmp, "spec.json"), os.path.join(root, "spec.json"))
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k):
            pass
    handler = functools.partial(Quiet, directory=root)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]

    chrome = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--font-render-hinting=none"]) if chrome else p.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 1500}, device_scale_factor=0.9375)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(f"http://127.0.0.1:{port}/template.html?spec=spec.json")
        pg.wait_for_function("window.READY===true", timeout=30000)
        pg.wait_for_timeout(250)
        fit = pg.evaluate("window.FIT||null")
        err = pg.evaluate("window.ERR||null")
        pg.locator("#post").screenshot(path=out, type="jpeg", quality=92)
        b.close()
    srv.shutdown()
    print(json.dumps({"out": out, "fit": fit, "error": err, "page_errors": errs}))
    if err or errs or (fit and fit.get("overflow")):
        sys.exit(1)


if __name__ == "__main__":
    main()
