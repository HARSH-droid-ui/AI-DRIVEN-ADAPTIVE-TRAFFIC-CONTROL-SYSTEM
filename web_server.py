"""
web_server.py
Flask API server — runs in a background daemon thread.
Exposes REST endpoints + MJPEG video stream + SSE real-time updates
for the React web dashboard.
"""

import json
import time
import threading
import cv2
from flask import Flask, Response, jsonify, request
from flask_cors import CORS

import os

web_dist = os.path.join(os.path.dirname(__file__), "web", "dist")
app = Flask(__name__, static_folder=web_dist, static_url_path="")
CORS(app)

@app.route("/")
def index():
    if os.path.exists(os.path.join(web_dist, "index.html")):
        return app.send_static_file("index.html")
    return "AI Traffic Control Backend API Running."


# ── Shared state (populated by TrafficTerminalApp) ────────────────────────────
_state: dict = {
    "traffic_state":    "GREEN",
    "vehicle_count":    0,
    "pedestrian_count": 0,
    "state_timer":      5,
    "emergency_mode":   False,
    "junction":         "Junction A: MG Road Corridor",
    "citizen_match":    None,
    "violations":       [],      # list of dicts, last 20
    "latest_frame":     None,    # raw BGR numpy frame
    "logs":             [],      # last 50 terminal log strings
}
_state_lock = threading.Lock()

# ── Public helpers called by TrafficTerminalApp ───────────────────────────────

def update_state(**kwargs):
    with _state_lock:
        _state.update(kwargs)

def push_violation(record: dict):
    with _state_lock:
        _state["violations"].insert(0, record)
        _state["violations"] = _state["violations"][:20]

def push_log(msg: str):
    with _state_lock:
        _state["logs"].insert(0, msg)
        _state["logs"] = _state["logs"][:50]

def push_frame(frame):
    """Accept a BGR numpy frame, encode to JPEG, store in state."""
    if frame is None:
        return
    try:
        _, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 70])
        with _state_lock:
            _state["latest_frame"] = buf.tobytes()
    except Exception:
        pass

# ── API endpoints ─────────────────────────────────────────────────────────────

@app.route("/api/status")
def api_status():
    with _state_lock:
        return jsonify({
            "traffic_state":    _state["traffic_state"],
            "vehicle_count":    _state["vehicle_count"],
            "pedestrian_count": _state["pedestrian_count"],
            "state_timer":      _state["state_timer"],
            "emergency_mode":   _state["emergency_mode"],
            "junction":         _state["junction"],
            "citizen_match":    _state["citizen_match"],
        })

@app.route("/api/violations")
def api_violations():
    with _state_lock:
        return jsonify(_state["violations"])

@app.route("/api/logs")
def api_logs():
    with _state_lock:
        return jsonify(_state["logs"])

@app.route("/api/citizens")
def api_citizens():
    try:
        from citizen_db import get_all_citizens
        import os
        citizens = get_all_citizens()
        base = os.path.dirname(__file__)
        for c in citizens:
            face_path = os.path.join(base, c.get("face_image", ""))
            c["has_face"] = os.path.exists(face_path)
        return jsonify(citizens)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/citizens/<int:cid>", methods=["PUT"])
def api_update_citizen(cid):
    try:
        from citizen_db import update_citizen
        data = request.get_json()
        update_citizen(cid, data["name"], data["phone"], data["email"], data["vehicle_type"])
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/emergency", methods=["POST"])
def api_emergency():
    # Returns current emergency state; actual toggle is done by TrafficTerminalApp
    with _state_lock:
        return jsonify({"emergency_mode": _state["emergency_mode"]})

# ── MJPEG video stream ────────────────────────────────────────────────────────

def _mjpeg_generator():
    while True:
        with _state_lock:
            frame_bytes = _state["latest_frame"]
        if frame_bytes:
            yield (b"--frame\r\n"
                   b"Content-Type: image/jpeg\r\n\r\n" +
                   frame_bytes + b"\r\n")
        time.sleep(0.033)   # ~30 fps cap

@app.route("/video_feed")
def video_feed():
    return Response(
        _mjpeg_generator(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )

# ── Server-Sent Events (real-time push) ──────────────────────────────────────

def _sse_generator():
    while True:
        with _state_lock:
            payload = {
                "traffic_state":    _state["traffic_state"],
                "vehicle_count":    _state["vehicle_count"],
                "pedestrian_count": _state["pedestrian_count"],
                "state_timer":      _state["state_timer"],
                "emergency_mode":   _state["emergency_mode"],
                "junction":         _state["junction"],
                "citizen_match":    _state["citizen_match"],
                "violations":       _state["violations"][:5],
                "logs":             _state["logs"][:10],
            }
        yield f"data: {json.dumps(payload)}\n\n"
        time.sleep(0.5)

@app.route("/stream")
def stream():
    return Response(
        _sse_generator(),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        }
    )

# ── Health check ──────────────────────────────────────────────────────────────

@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "timestamp": time.time()})

# ── Start server in background thread ────────────────────────────────────────

def start_server(port: int = 5000):
    """Call this from TrafficTerminalApp to launch Flask in background."""
    t = threading.Thread(
        target=lambda: app.run(host="0.0.0.0", port=port,
                               debug=False, use_reloader=False, threaded=True),
        daemon=True
    )
    t.start()
    print(f"[WEB] Flask API server started → http://localhost:{port}")
    return t
