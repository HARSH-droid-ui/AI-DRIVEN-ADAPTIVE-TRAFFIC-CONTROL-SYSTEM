"""
launch_app.py
Launches the full AI Traffic Control system:
1. Python Backend + YOLO11x Engine + Flask API
2. Electron.js Native Desktop App Window
"""

import subprocess
import time
import os
import sys

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    web_dir  = os.path.join(base_dir, "web")

    print("==================================================================")
    print(" 🚀 Launching AI Traffic Control & Law Enforcement Desktop App...")
    print("==================================================================")

    # 1. Start Python Backend (YOLO11x + Flask API on port 5000)
    print("[1/2] Starting Python AI Engine & Flask API Server...")
    python_cmd = [sys.executable, os.path.join(base_dir, "traffic_terminal.py")]
    py_proc = subprocess.Popen(python_cmd, cwd=base_dir)

    time.sleep(3)  # Wait for Flask & YOLO initialization

    # 2. Launch Electron Desktop App Window
    print("[2/2] Launching Electron Native Desktop Window...")
    electron_cmd = ["npx.cmd" if os.name == "nt" else "npx", "electron", "electron.js"]
    try:
        electron_proc = subprocess.run(electron_cmd, cwd=web_dir)
    except Exception as e:
        print(f"Error starting Electron window: {e}")
    finally:
        print("Shutting down AI Engine background process...")
        py_proc.terminate()

if __name__ == "__main__":
    main()
