import json
import threading
import subprocess
import sys
from pathlib import Path
from flask import Flask, request, jsonify
from flask_cors import CORS

BASE_DIR = Path(__file__).parent

app = Flask(__name__)
CORS(app)

def run_pipeline_background():
    """Exact main.py pipeline"""
    print(">>> API: Starting screenshot_capture.py → ocr_extract.py → agent_answer.py")
    try:
        subprocess.run([sys.executable, "screenshot_capture.py"], cwd=str(BASE_DIR), capture_output=False)
        subprocess.run([sys.executable, "ocr_extract.py"], cwd=str(BASE_DIR), capture_output=False)
        subprocess.run([sys.executable, "agent_answer.py"], cwd=str(BASE_DIR), capture_output=False)
        print(">>> API: Pipeline complete!")
    except Exception as e:
        print(f">>> API Pipeline error: {e}")

@app.route("/api/trigger", methods=["POST"])
def api_trigger():
    """Frontend triggers full pipeline"""
    threading.Thread(target=run_pipeline_background, daemon=True).start()
    return jsonify({"status": "started", "message": "Pipeline triggered"})

@app.route("/api/status", methods=["GET"])
def api_status():
    """Frontend polls progress (placeholder for now)"""
    return jsonify({"status": "running", "step": "agent", "progress": 100})

@app.route("/api/health", methods=["GET"])
def api_health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    print("🚀 API Server running on http://127.0.0.1:5050")
    app.run(host="127.0.0.1", port=5050, debug=False, use_reloader=False)
