"""
run_hybrid_system.py
Hybrid System Launcher — Supports both Web Browser Mode & Desktop App Mode.
"""

import subprocess
import time
import os
import sys
import webbrowser

def launch_hybrid(mode="both"):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    web_dir  = os.path.join(base_dir, "web")

    print("==================================================================")
    print(f" Launching AI Traffic Control System -- Mode: [{mode.upper()}]")
    print("==================================================================")

    # 1. Start Python AI Engine + Flask Web API
    print("[1/2] Launching Python AI Engine & Flask Server (Port 5000)...")
    python_cmd = [sys.executable, os.path.join(base_dir, "traffic_terminal.py")]
    py_proc = subprocess.Popen(python_cmd, cwd=base_dir)

    time.sleep(3)

    # 2. Launch Web or Desktop Window based on mode
    if mode in ["web", "both"]:
        print("[2a] Opening Web Dashboard in default Browser...")
        webbrowser.open("http://localhost:5000")

    if mode in ["desktop", "both"]:
        print("[2b] Launching Electron Desktop Application...")
        electron_cmd = ["npx.cmd" if os.name == "nt" else "npx", "electron", "electron.js"]
        try:
            subprocess.run(electron_cmd, cwd=web_dir)
        except Exception as e:
            print(f"Electron Desktop launch info: {e}")

    try:
        py_proc.wait()
    except KeyboardInterrupt:
        print("\nStopping Hybrid System processes...")
        py_proc.terminate()

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "both"
    launch_hybrid(mode)
