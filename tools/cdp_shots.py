#!/usr/bin/env python3
import json, time, base64, urllib.request, subprocess, os, signal
from pathlib import Path

OUT = Path("/workspace/mumei-prototype/screenshots")
OUT.mkdir(parents=True, exist_ok=True)

proc = subprocess.Popen([
    "/usr/bin/google-chrome",
    "--headless=new",
    "--no-sandbox",
    "--disable-gpu",
    "--remote-debugging-port=9222",
    "--window-size=1280,800",
    "about:blank",
], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.5)

try:
    import websocket
except Exception:
    subprocess.check_call(["pip", "install", "websocket-client", "-q"])
    import websocket

try:
    with urllib.request.urlopen("http://127.0.0.1:9222/json/new?" + urllib.parse.quote("http://127.0.0.1:8765/index.html", safe="")) as r:
        info = json.loads(r.read().decode())
except Exception:
    import urllib.parse
    url = "http://127.0.0.1:9222/json/new?http://127.0.0.1:8765/index.html"
    with urllib.request.urlopen(url) as r:
        info = json.loads(r.read().decode())

ws_url = info["webSocketDebuggerUrl"]
print("ws", ws_url)
ws = websocket.create_connection(ws_url)
msg_id = 0

def send(method, params=None):
    global msg_id
    msg_id += 1
    payload = {"id": msg_id, "method": method}
    if params:
        payload["params"] = params
    ws.send(json.dumps(payload))
    while True:
        data = json.loads(ws.recv())
        if data.get("id") == msg_id:
            return data

def eval_js(expression):
    return send("Runtime.evaluate", {"expression": expression, "returnByValue": True})

def shot(name):
    data = send("Page.captureScreenshot", {"format": "png"})
    b64 = data["result"]["data"]
    path = OUT / name
    path.write_bytes(base64.b64decode(b64))
    print("saved", path, path.stat().st_size)

try:
    send("Page.enable")
    send("Runtime.enable")
    time.sleep(1.2)
    shot("01_title.png")

    eval_js("document.getElementById('start').click()")
    time.sleep(0.6)
    shot("02_map.png")

    eval_js("window.alert = function(m){ window.__lastAlert = m; }")
    eval_js("(function(){ var b=document.querySelector('.node:not([disabled])'); if(b) b.click(); })()")
    time.sleep(0.7)
    phase = eval_js("phase")
    print("phase", phase.get("result", {}).get("result", {}).get("value"))
    shot("03_after_node.png")

    eval_js("startCombat(false,false,'bg_forest')")
    time.sleep(0.5)
    shot("04_combat.png")

    eval_js("startEvent()")
    time.sleep(0.5)
    shot("05_event.png")

    eval_js("phase='map'; render()")
    time.sleep(0.4)
    shot("02b_map.png")
    print("done")
finally:
    try:
        ws.close()
    except Exception:
        pass
    proc.send_signal(signal.SIGTERM)
    try:
        proc.wait(timeout=3)
    except Exception:
        proc.kill()
