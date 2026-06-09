import os
import time
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

DEVICE_TOKEN = os.environ.get("DEVICE_TOKEN", "change-this-token")

state = {
    "light": 0,
    "auto": 1,
    "door": 0,
    "corridor_motion": 0,
    "door_motion": 0,
    "raw": "STAT,L=0,A=1,D=0,C=0,P=0",
    "last_seen": 0,
}

pending_command = "NONE"


def parse_status(raw):
    parsed = {}
    for part in raw.split(","):
        if "=" not in part:
            continue
        key, value = part.split("=", 1)
        parsed[key.strip()] = value.strip()

    state["raw"] = raw
    state["light"] = int(parsed.get("L", state["light"]))
    state["auto"] = int(parsed.get("A", state["auto"]))
    state["door"] = int(parsed.get("D", state["door"]))
    state["corridor_motion"] = int(parsed.get("C", state["corridor_motion"]))
    state["door_motion"] = int(parsed.get("P", state["door_motion"]))
    state["last_seen"] = int(time.time())


def valid_token(req):
    return req.values.get("token") == DEVICE_TOKEN


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/status")
def api_status():
    age = int(time.time()) - state["last_seen"] if state["last_seen"] else None
    return jsonify({**state, "age": age})


@app.route("/api/command", methods=["POST"])
def api_command():
    global pending_command
    cmd = request.form.get("cmd", "").lower()
    if cmd not in {"l", "d", "a", "s"}:
        return jsonify({"ok": False, "error": "invalid command"}), 400

    pending_command = cmd
    return jsonify({"ok": True, "pending": pending_command})


@app.route("/api/device/update", methods=["POST"])
def api_device_update():
    if not valid_token(request):
        return "forbidden", 403

    raw = request.form.get("status", "")
    if raw.startswith("STAT,"):
        parse_status(raw)
    return "OK"


@app.route("/api/device/command")
def api_device_command():
    global pending_command
    if not valid_token(request):
        return "forbidden", 403

    cmd = pending_command
    pending_command = "NONE"
    return cmd


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
