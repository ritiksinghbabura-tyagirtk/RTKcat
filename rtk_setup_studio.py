#!/usr/bin/env python3
import json
import os
import threading
import webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "setup_ui.json"
PORT = 8765

DEFAULT = {
    "brand": "RTK TELEGRAM MANAGER",
    "subtitle": "Secure device management",
    "step1": {
        "heading": "Developer Authentication",
        "description": "Enter your authorized developer key to verify the application configuration and continue with setup.",
        "field": "Developer Key",
        "button": "VERIFY & CONTINUE"
    },
    "step2": {
        "heading": "Set Up Your Environment",
        "description": "Review the permissions required by the features you choose to use. Android will request access through its official system dialogs.",
        "permission_heading": "Permission Management",
        "permission_description": "Review and grant the permissions needed for the selected application features.",
        "permission_button": "GRANT ALL PERMISSIONS",
        "device_heading": "Device Management Status",
        "device_description": "Review Device Owner, administrator and uninstall protection status. Device management requires authorized Android provisioning.",
        "device_refresh": "REFRESH MANAGEMENT STATUS",
        "device_check": "CHECK DEVICE MANAGEMENT",
        "notification_heading": "Notification Access",
        "notification_description": "Manage notification access through Android system settings.",
        "notification_button": "OPEN NOTIFICATION SETTINGS",
        "complete_button": "COMPLETE SETUP"
    },
    "theme": {
        "background": "#050807",
        "surface": "#101915",
        "primary": "#39FF88",
        "secondary": "#12B76A",
        "text": "#F2FFF7",
        "muted": "#9CB5A5",
        "border": "#24533A",
        "glow": "#39FF88"
    }
}

def load_config():
    if not CONFIG.exists():
        return DEFAULT.copy()
    try:
        data = json.loads(CONFIG.read_text(encoding="utf-8"))
        return merge(DEFAULT, data)
    except Exception:
        return DEFAULT.copy()

def merge(default, custom):
    result = dict(default)
    for key, value in custom.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge(result[key], value)
        elif key in result:
            result[key] = value
    return result

HTML = r"""
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>RTK Setup UI Studio</title>
<style>
:root {
 --bg:#050807; --panel:#101915; --green:#39ff88;
 --muted:#9cb5a5; --border:#24533a; --glow:#39ff88;
 --text:#f2fff7;
}
*{box-sizing:border-box}
body{
 margin:0;background:radial-gradient(circle at top,#12301f,var(--bg) 55%);
 color:var(--text);font:14px system-ui,sans-serif;
}
.wrap{width:min(1100px,calc(100% - 24px));margin:22px auto 50px}
header,.card{
 background:linear-gradient(145deg,#14231b,#0b100d);
 border:1px solid var(--border);border-radius:18px;
 box-shadow:0 0 22px #39ff8810;
}
header{padding:24px;margin-bottom:16px}
h1{margin:0 0 8px;font-size:26px}
h2{font-size:17px;margin:0 0 6px}
p{color:var(--muted);line-height:1.6}
.card{padding:19px;margin:14px 0}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:13px}
label{display:block;color:#b7d7c2;font-size:12px;font-weight:700;margin:12px 0 6px}
input,textarea{
 width:100%;background:#070d09;color:white;border:1px solid #31533e;
 border-radius:10px;padding:12px;font:inherit;outline:none;
}
textarea{min-height:75px;resize:vertical}
input:focus,textarea:focus{border-color:var(--green);box-shadow:0 0 12px #39ff8830}
.color{height:44px;padding:4px}
.preview{
 background:var(--bg);border:1px solid var(--border);border-radius:18px;
 padding:20px;box-shadow:0 0 25px #39ff8812;
}
.preview .inner{
 background:var(--panel);border:1px solid var(--border);
 border-radius:15px;padding:18px;margin-top:14px;
}
.preview h2{color:var(--green);font-size:21px}
.preview p{color:var(--muted)}
.preview .fake{
 display:block;width:100%;padding:13px;margin-top:12px;
 border:0;border-radius:10px;background:linear-gradient(90deg,var(--green),var(--secondary));
 color:#041109;font-weight:900;
}
.actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
button{
 border:1px solid var(--green);border-radius:10px;padding:13px 18px;
 background:#102719;color:var(--green);font-weight:900;cursor:pointer;
}
button.primary{background:linear-gradient(100deg,var(--green),var(--secondary));color:#041109}
#message{color:var(--green);min-height:22px;margin-top:12px}
.small{font-size:12px}
@media(max-width:650px){.grid{grid-template-columns:1fr}.wrap{margin-top:10px}header{padding:18px}}
</style>
</head>
<body>
<div class="wrap">
<header>
 <div style="color:var(--green);font-weight:900;letter-spacing:3px">RTK DESIGN SYSTEM</div>
 <h1>Setup UI Studio</h1>
 <p>Edit setup headings, descriptions, button labels and colors. Preview changes and save them to this device.</p>
 <div class="small">LOCAL EDITOR • 127.0.0.1 • NO APK BUILD</div>
</header>

<div class="card">
 <h2>Brand & Introduction</h2>
 <div class="grid">
  <div><label>Application Heading</label><input data-path="brand"></div>
  <div><label>Subtitle</label><input data-path="subtitle"></div>
 </div>
</div>

<div class="card">
 <h2>Step 01 — Developer Authentication</h2>
 <label>Heading</label><input data-path="step1.heading">
 <label>Description</label><textarea data-path="step1.description"></textarea>
 <label>Developer Key Field Label</label><input data-path="step1.field">
 <label>Button Text</label><input data-path="step1.button">
</div>

<div class="card">
 <h2>Step 02 — Permissions & Device Management</h2>
 <label>Main Heading</label><input data-path="step2.heading">
 <label>Main Description</label><textarea data-path="step2.description"></textarea>

 <div class="grid">
  <div><label>Permission Section Heading</label><input data-path="step2.permission_heading"></div>
  <div><label>Permission Button</label><input data-path="step2.permission_button"></div>
 </div>
 <label>Permission Description</label><textarea data-path="step2.permission_description"></textarea>

 <label>Device Management Heading</label><input data-path="step2.device_heading">
 <label>Device Management Description</label><textarea data-path="step2.device_description"></textarea>
 <div class="grid">
  <div><label>Refresh Button</label><input data-path="step2.device_refresh"></div>
  <div><label>Check Status Button</label><input data-path="step2.device_check"></div>
 </div>

 <label>Notification Section Heading</label><input data-path="step2.notification_heading">
 <label>Notification Description</label><textarea data-path="step2.notification_description"></textarea>
 <label>Notification Button</label><input data-path="step2.notification_button">
 <label>Complete Setup Button</label><input data-path="step2.complete_button">
</div>

<div class="card">
 <h2>Theme & Colors</h2>
 <div class="grid">
  <div><label>Background</label><input class="color" type="color" data-path="theme.background"></div>
  <div><label>Card Surface</label><input class="color" type="color" data-path="theme.surface"></div>
  <div><label>Primary Neon</label><input class="color" type="color" data-path="theme.primary"></div>
  <div><label>Secondary Green</label><input class="color" type="color" data-path="theme.secondary"></div>
  <div><label>Main Text</label><input class="color" type="color" data-path="theme.text"></div>
  <div><label>Muted Text</label><input class="color" type="color" data-path="theme.muted"></div>
  <div><label>Border</label><input class="color" type="color" data-path="theme.border"></div>
  <div><label>Neon Glow</label><input class="color" type="color" data-path="theme.glow"></div>
 </div>
</div>

<div class="card">
 <h2>Live Preview</h2>
 <div class="preview" id="preview">
  <div id="pvBrand" style="font-weight:900;letter-spacing:2px">RTK TELEGRAM MANAGER</div>
  <p id="pvSubtitle"></p>
  <div class="inner">
   <div class="small">STEP 01 / 02</div>
   <h2 id="pvHeading"></h2>
   <p id="pvDescription"></p>
   <div id="pvField" class="small"></div>
   <button class="fake" id="pvButton"></button>
  </div>
  <div class="inner">
   <div class="small">STEP 02 / 02</div>
   <h2 id="pvHeading2"></h2>
   <p id="pvDescription2"></p>
   <button class="fake" id="pvButton2"></button>
  </div>
 </div>
 <div class="actions">
  <button class="primary" id="save">SAVE CONFIGURATION</button>
  <button id="reset">RESET DEFAULTS</button>
  <button id="reload">RELOAD SAVED</button>
 </div>
 <div id="message"></div>
 <p class="small">Save writes setup_ui.json only. It does not edit Kotlin files or build an APK.</p>
</div>
</div>

<script>
const defaults = __DEFAULT__;
let config = structuredClone(defaults);

function setPath(obj,path,value){
 const keys=path.split(".");
 let target=obj;
 for(const k of keys.slice(0,-1)) target=target[k];
 target[keys.at(-1)]=value;
}
function getPath(obj,path){
 return path.split(".").reduce((o,k)=>o?.[k],obj);
}
function fill(){
 document.querySelectorAll("[data-path]").forEach(el=>{
  const v=getPath(config,el.dataset.path);
  if(v!==undefined) el.value=v;
 });
 render();
}
function collect(){
 document.querySelectorAll("[data-path]").forEach(el=>{
  setPath(config,el.dataset.path,el.value);
 });
}
function render(){
 const t=config.theme;
 document.documentElement.style.setProperty("--bg",t.background);
 document.documentElement.style.setProperty("--panel",t.surface);
 document.documentElement.style.setProperty("--green",t.primary);
 document.documentElement.style.setProperty("--secondary",t.secondary);
 document.documentElement.style.setProperty("--text",t.text);
 document.documentElement.style.setProperty("--muted",t.muted);
 document.documentElement.style.setProperty("--border",t.border);
 document.documentElement.style.setProperty("--glow",t.glow);
 document.getElementById("pvBrand").textContent=config.brand;
 document.getElementById("pvSubtitle").textContent=config.subtitle;
 document.getElementById("pvHeading").textContent=config.step1.heading;
 document.getElementById("pvDescription").textContent=config.step1.description;
 document.getElementById("pvField").textContent=config.step1.field;
 document.getElementById("pvButton").textContent=config.step1.button;
 document.getElementById("pvHeading2").textContent=config.step2.heading;
 document.getElementById("pvDescription2").textContent=config.step2.description;
 document.getElementById("pvButton2").textContent=config.step2.complete_button;
}
document.querySelectorAll("[data-path]").forEach(el=>{
 el.addEventListener("input",()=>{collect();render();});
});
async function loadSaved(){
 const r=await fetch("/config");
 config=await r.json();
 fill();
 document.getElementById("message").textContent="Saved configuration loaded.";
}
document.getElementById("save").onclick=async()=>{
 collect();
 const r=await fetch("/save",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(config)});
 const d=await r.json();
 document.getElementById("message").textContent=d.message||"Saved.";
};
document.getElementById("reset").onclick=()=>{
 if(!confirm("Restore all default UI settings?")) return;
 config=structuredClone(defaults);fill();
 document.getElementById("message").textContent="Defaults loaded. Press Save Configuration to save them.";
};
document.getElementById("reload").onclick=loadSaved;
loadSaved();
</script>
</body>
</html>
"""

def page():
    return HTML.replace("__DEFAULT__", json.dumps(DEFAULT))

class Handler(BaseHTTPRequestHandler):
    def send_json(self, obj, status=200):
        data = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            data = page().encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif self.path == "/config":
            self.send_json(load_config())
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/save":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 2 or length > 100_000:
                raise ValueError("Invalid configuration size.")
            incoming = json.loads(self.rfile.read(length))
            if not isinstance(incoming, dict):
                raise ValueError("Configuration must be a JSON object.")
            data = merge(DEFAULT, incoming)
            # Restrict all values to strings and reasonable lengths.
            def check(obj):
                for k, v in obj.items():
                    if isinstance(v, dict):
                        check(v)
                    elif not isinstance(v, str) or len(v) > 500:
                        raise ValueError("Invalid value for " + k)
            check(data)
            payload = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
            assets_config = ROOT / "app" / "src" / "main" / "assets" / "setup_ui.json"
            assets_config.parent.mkdir(parents=True, exist_ok=True)

            root_temp = CONFIG.with_suffix(".json.tmp")
            assets_temp = assets_config.with_suffix(".json.tmp")

            root_temp.write_text(payload, encoding="utf-8")
            assets_temp.write_text(payload, encoding="utf-8")

            os.replace(root_temp, CONFIG)
            os.replace(assets_temp, assets_config)

            self.send_json({
                "ok": True,
                "message": "Saved setup_ui.json and Android assets successfully."
            })
        except Exception as exc:
            self.send_json({"ok": False, "message": str(exc)}, 400)

    def log_message(self, fmt, *args):
        pass

def main():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}"
    print("RTK Setup UI Studio")
    print("Project:", ROOT)
    print("Editor:", url)
    print("Config:", CONFIG)
    print("Localhost only. No APK build is performed.")
    try:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    except Exception:
        pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStudio stopped.")
    finally:
        server.server_close()

if __name__ == "__main__":
    main()
