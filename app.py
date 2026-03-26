#!/usr/bin/env python3
"""
app.py - Master Pipeline Launcher
Runs API server + Frontend
"""

import subprocess
import sys
import signal
import time
import os
from pathlib import Path
from multiprocessing import freeze_support   # IMPORTANT FOR EXE

# ================= PATH + PYTHON EXEC FIX =================

if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys.executable).parent   # NOT sys._MEIPASS
    PYTHON_EXEC = sys.executable
else:
    BASE_DIR = Path(__file__).parent
    PYTHON_EXEC = sys.executable


API_SCRIPT = BASE_DIR / "api.py"
FRONTEND_SCRIPT = BASE_DIR / "frontend.py"

# ================= PIPELINE =================

class PipelineLauncher:
    def __init__(self):
        self.api_process = None
        self.frontend_process = None
        self.running = False

    def log(self, message):
        timestamp = time.strftime('%H:%M:%S')
        print(f"[{timestamp}] {message}")

    def start_api(self):
        self.api_process = subprocess.Popen(
            [PYTHON_EXEC, str(API_SCRIPT)],
            cwd=str(BASE_DIR)
        )
        self.log("API Server started")

    def start_frontend(self):
        self.frontend_process = subprocess.Popen(
            [PYTHON_EXEC, str(FRONTEND_SCRIPT)],
            cwd=str(BASE_DIR)
        )
        self.log("Frontend started")

    def signal_handler(self, sig, frame):
        self.log("Shutting down...")
        self.stop_all()
        sys.exit(0)

    def stop_all(self):
        self.running = False
        if self.api_process:
            self.api_process.terminate()
        if self.frontend_process:
            self.frontend_process.terminate()
        self.log("Pipeline stopped")

    def run(self):
        print("=" * 50)
        print("QUIZ PIPELINE LAUNCHER")
        print("=" * 50)

        self.running = True
        signal.signal(signal.SIGINT, self.signal_handler)

        self.start_api()
        time.sleep(2)
        self.start_frontend()

        try:
            while self.running:
                time.sleep(1)
        finally:
            self.stop_all()

# ================= MAIN =================

if __name__ == "__main__":
    freeze_support()  # REQUIRED FOR WINDOWS EXE

    launcher = PipelineLauncher()
    launcher.run()
