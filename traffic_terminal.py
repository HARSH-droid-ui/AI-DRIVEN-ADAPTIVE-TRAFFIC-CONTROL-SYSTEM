import os
import time
from datetime import datetime
import csv
import tkinter as tk
from tkinter import scrolledtext, filedialog, messagebox
from PIL import Image, ImageTk
import cv2
import numpy as np
from ultralytics import YOLO
import pyttsx3
import threading

# ── Project modules ───────────────────────────────────────────────────────────
from citizen_db import (init_database, find_citizen_by_face, get_random_citizen,
                        save_citizen_face, get_all_citizens, update_citizen)
from alert_engine import send_violation_alert
import web_server

class TrafficTerminalApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI-Driven Adaptive Traffic Control & Law Enforcement Terminal")
        self.root.geometry("1450x920")
        self.root.configure(bg="#090d16") # Deep professional dark slate

        # Ensure Desktop Traffic_Violations directory exists
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        self.violation_dir = os.path.join(desktop, "Traffic_Violations")
        os.makedirs(self.violation_dir, exist_ok=True)

        # Analytics Storage List for CSV Report Export
        self.analytics_data = []

        # Initialize AI Voice Synthesizer (Feature 2)
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', 155) # Speed
            self.tts_active = True
        except Exception:
            self.tts_active = False

        # Initialize UI state variables FIRST
        self.junction_var = tk.StringVar(value="Junction A: MG Road Corridor")
        self.traffic_state = "GREEN" 
        self.state_timer = 5         
        self.vehicle_count = 0
        self.pedestrian_count = 0
        self.emergency_mode = False
        self.ambulance_detected_frames = 0 
        self.pedestrian_violation_frames = 0
        self.stop_line_y = 300
        self.violation_cooldown = {} 
        self.previous_centroids = {} 
        self.cloud_sync_status = True
        self.cloud_blink = 0
        self.citizen_last_match = None  # Holds last identified citizen dict
        self.demo_mode = tk.BooleanVar(value=False)  # Demo mode: random citizen on no-match

        # Initialise citizen database + face images on startup
        try:
            init_database()
        except Exception as _db_err:
            print(f"[DB] Warning: {_db_err}")

        # Setup Professional GUI Dashboard Layout
        self.setup_ui()

        # 1. Load YOLO model core cleanly inside initialization
        self.log_terminal("Loading YOLO11x model (Latest & Strongest — Auto-downloading if needed)...")
        try:
            self.model = YOLO("yolo11x.pt")  # YOLO11x: Latest strongest Ultralytics model
            self.log_terminal("✅ YOLO11x (Latest Ultralytics) model loaded successfully. Max detection power active.")
            self.speak("System initialized successfully. All AI vision modules active with maximum detection power.")
        except Exception as e:
            self.log_terminal(f"CRITICAL ERROR loading YOLO model: {e}")

        # Threading setup for non-blocking background inference
        self.inference_lock = threading.Lock()
        self.inference_frame = None
        self.latest_results = []
        self.frame_counter = 0
        threading.Thread(target=self._run_inference, daemon=True).start()
        self.log_terminal("THREAD: Background inference engine started (non-blocking mode).")

        # 2. Open default local webcam stream
        self.source_type = "webcam"
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self.log_terminal("ERROR: Could not open local webcam stream (cv2.VideoCapture(0)).")

        # Start non-blocking execution cycles
        self.update_timer()
        self.update_frame()

        # Start Flask web API server + open browser dashboard
        web_server.start_server(port=5000)
        self.log_terminal("🌐 WEB: Flask API started → http://localhost:5000")
        self.log_terminal("🌐 WEB: React dashboard → http://localhost:5173  (run: cd web && npm run dev)")
        import webbrowser, time as _t
        threading.Thread(target=lambda: (_t.sleep(2), webbrowser.open("http://localhost:5173")), daemon=True).start()

    def speak(self, text):
        """Non-blocking text-to-speech background thread handler"""
        if self.tts_active:
            def run_speech():
                try:
                    engine = pyttsx3.init()
                    engine.setProperty('rate', 155)
                    engine.say(text)
                    engine.runAndWait()
                except Exception:
                    pass
            threading.Thread(target=run_speech, daemon=True).start()

    def setup_ui(self):
        # Top Header Bar (Cloud Sync & Multi-Junction Selector)
        top_header = tk.Frame(self.root, bg="#111827", height=50, bd=1, relief="solid")
        top_header.pack(side=tk.TOP, fill=tk.X, padx=12, pady=(12, 0))
        top_header.pack_propagate(False)

        tk.Label(top_header, text="🌐 Active Junction:", bg="#111827", fg="#94a3b8", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT, padx=10)
        
        junction_dropdown = tk.OptionMenu(top_header, self.junction_var, 
                                          "Junction A: MG Road Corridor", 
                                          "Junction B: Tech Park Gate", 
                                          "Junction C: Airport Expressway", 
                                          command=self.on_junction_change)
        junction_dropdown.config(bg="#1f2937", fg="#38bdf8", font=("Segoe UI", 9, "bold"), highlightthickness=0, relief="flat")
        junction_dropdown.pack(side=tk.LEFT, padx=5)

        # IoT Cloud Sync Indicator Badge
        self.lbl_cloud = tk.Label(top_header, text="☁️ Cloud Sync: SECURE", bg="#052e16", fg="#22c55e", font=("Segoe UI", 9, "bold"), padx=10, pady=4)
        self.lbl_cloud.pack(side=tk.RIGHT, padx=15, pady=8)

        # Main Content Layout Containers
        content_frame = tk.Frame(self.root, bg="#090d16")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        left_frame = tk.Frame(content_frame, bg="#111827", bd=1, relief="solid")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))

        right_frame = tk.Frame(content_frame, bg="#111827", bd=1, relief="solid", width=450)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(6, 0))
        right_frame.pack_propagate(False)

        # --- LEFT FRAME: LIVE CAMERA STREAM ---
        header_cam = tk.Frame(left_frame, bg="#1f2937", height=40)
        header_cam.pack(fill=tk.X, padx=5, pady=5)
        lbl_cam_title = tk.Label(header_cam, text="LIVE AI COMPUTER VISION STREAM & SPEED RADAR ZONE", bg="#1f2937", fg="#38bdf8", font=("Segoe UI", 11, "bold"))
        lbl_cam_title.pack(pady=8)

        self.video_label = tk.Label(left_frame, bg="#000000")
        self.video_label.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        # --- RIGHT SIDEBAR FRAME: PROFESSIONAL CONTROL PANEL ---
        header_panel = tk.Frame(right_frame, bg="#1f2937", height=45)
        header_panel.pack(fill=tk.X, padx=5, pady=5)
        lbl_sidebar_title = tk.Label(header_panel, text="TRAFFIC COMMAND & CONTROL TERMINAL", bg="#1f2937", fg="#38bdf8", font=("Segoe UI", 11, "bold"))
        lbl_sidebar_title.pack(pady=10)

        # Video Source Selection Panel
        source_frame = tk.LabelFrame(right_frame, text=" HYBRID STREAM SOURCE ", bg="#111827", fg="#94a3b8", font=("Segoe UI", 9, "bold"), bd=2, relief="groove")
        source_frame.pack(pady=5, padx=10, fill=tk.X)

        btn_box = tk.Frame(source_frame, bg="#111827")
        btn_box.pack(pady=6, padx=6, fill=tk.X)

        self.btn_webcam = tk.Button(btn_box, text="📷 Webcam", bg="#0284c7", fg="white", font=("Segoe UI", 9, "bold"), relief="flat", command=self.set_webcam_source)
        self.btn_webcam.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=3, ipady=3)

        self.btn_upload = tk.Button(btn_box, text="📁 Upload Video", bg="#334155", fg="white", font=("Segoe UI", 9, "bold"), relief="flat", command=self.set_video_source)
        self.btn_upload.pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=3, ipady=3)

        # Traffic Light Housing Panel
        light_panel_frame = tk.LabelFrame(right_frame, text=" SIGNAL HOUSING PANEL ", bg="#111827", fg="#94a3b8", font=("Segoe UI", 9, "bold"), bd=2, relief="groove")
        light_panel_frame.pack(pady=6, padx=10, fill=tk.X)

        bulbs_frame = tk.Frame(light_panel_frame, bg="#090d16", bd=2, relief="sunken")
        bulbs_frame.pack(pady=6, padx=10)

        self.red_bulb = tk.Canvas(bulbs_frame, width=45, height=45, bg="#090d16", highlightthickness=0)
        self.red_bulb.pack(pady=2, padx=8)
        self.red_circle = self.red_bulb.create_oval(4, 4, 41, 41, fill="#450a0a", outline="#ef4444", width=3)

        self.yellow_bulb = tk.Canvas(bulbs_frame, width=45, height=45, bg="#090d16", highlightthickness=0)
        self.yellow_bulb.pack(pady=2, padx=8)
        self.yellow_circle = self.yellow_bulb.create_oval(4, 4, 41, 41, fill="#422006", outline="#f59e0b", width=3)

        self.green_bulb = tk.Canvas(bulbs_frame, width=45, height=45, bg="#090d16", highlightthickness=0)
        self.green_bulb.pack(pady=2, padx=8)
        self.green_circle = self.green_bulb.create_oval(4, 4, 41, 41, fill="#052e16", outline="#22c55e", width=3)

        # Info Panel Metrics
        metrics_frame = tk.LabelFrame(right_frame, text=" REAL-TIME METRICS ", bg="#111827", fg="#94a3b8", font=("Segoe UI", 9, "bold"), bd=2, relief="groove")
        metrics_frame.pack(pady=6, padx=10, fill=tk.X)

        self.lbl_vehicle_count = tk.Label(metrics_frame, text="Vehicles Count: 0", bg="#111827", fg="#f8fafc", font=("Segoe UI", 10, "bold"))
        self.lbl_vehicle_count.pack(anchor="w", padx=12, pady=2)

        self.lbl_pedestrian_count = tk.Label(metrics_frame, text="Pedestrians Detected: 0", bg="#111827", fg="#f8fafc", font=("Segoe UI", 10, "bold"))
        self.lbl_pedestrian_count.pack(anchor="w", padx=12, pady=2)

        self.lbl_traffic_state = tk.Label(metrics_frame, text="Traffic Flow State: GREEN", bg="#111827", fg="#22c55e", font=("Segoe UI", 10, "bold"))
        self.lbl_traffic_state.pack(anchor="w", padx=12, pady=2)

        self.lbl_timer = tk.Label(metrics_frame, text="Dynamic Phase Timer: 5s", bg="#111827", fg="#38bdf8", font=("Segoe UI", 10))
        self.lbl_timer.pack(anchor="w", padx=12, pady=2)

        # Control Action Buttons
        action_box = tk.Frame(right_frame, bg="#111827")
        action_box.pack(pady=6, padx=10, fill=tk.X)

        self.btn_emergency = tk.Button(action_box, text="🚨 Emergency Override", bg="#dc2626", fg="white", font=("Segoe UI", 9, "bold"), relief="flat", command=self.toggle_emergency)
        self.btn_emergency.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2, ipady=4)

        self.btn_export = tk.Button(action_box, text="📊 Export CSV Report", bg="#0284c7", fg="white", font=("Segoe UI", 9, "bold"), relief="flat", command=self.export_analytics_csv)
        self.btn_export.pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=2, ipady=4)

        # View Database button row
        db_row = tk.Frame(right_frame, bg="#111827")
        db_row.pack(pady=(0, 4), padx=10, fill=tk.X)
        tk.Button(db_row, text="🗄️  View Citizens Database", bg="#0f766e", fg="white",
                  font=("Segoe UI", 9, "bold"), relief="flat",
                  command=self.open_database_viewer).pack(fill=tk.X, ipady=4)

        # ── Citizen Identification Panel ──────────────────────────────────────
        citizen_frame = tk.LabelFrame(right_frame, text=" 🧑 CITIZEN IDENTIFICATION ",
                                      bg="#111827", fg="#a78bfa",
                                      font=("Segoe UI", 9, "bold"), bd=2, relief="groove")
        citizen_frame.pack(pady=5, padx=10, fill=tk.X)

        self.lbl_cit_name    = tk.Label(citizen_frame, text="👤 Name    : —",
                                         bg="#111827", fg="#f8fafc", font=("Segoe UI", 9), anchor="w")
        self.lbl_cit_name.pack(fill=tk.X, padx=10, pady=1)

        self.lbl_cit_phone   = tk.Label(citizen_frame, text="📱 Phone   : —",
                                         bg="#111827", fg="#f8fafc", font=("Segoe UI", 9), anchor="w")
        self.lbl_cit_phone.pack(fill=tk.X, padx=10, pady=1)

        self.lbl_cit_email   = tk.Label(citizen_frame, text="📧 Email   : —",
                                         bg="#111827", fg="#f8fafc", font=("Segoe UI", 9), anchor="w")
        self.lbl_cit_email.pack(fill=tk.X, padx=10, pady=1)

        self.lbl_cit_vehicle = tk.Label(citizen_frame, text="🚗 Vehicle : —",
                                         bg="#111827", fg="#f8fafc", font=("Segoe UI", 9), anchor="w")
        self.lbl_cit_vehicle.pack(fill=tk.X, padx=10, pady=1)

        self.lbl_cit_status  = tk.Label(citizen_frame, text="📡 Alert   : AWAITING DETECTION",
                                         bg="#111827", fg="#64748b",
                                         font=("Segoe UI", 9, "bold"), anchor="w")
        self.lbl_cit_status.pack(fill=tk.X, padx=10, pady=(1, 4))

        # Demo Mode toggle + Register Citizen button
        cit_btn_row = tk.Frame(citizen_frame, bg="#111827")
        cit_btn_row.pack(fill=tk.X, padx=8, pady=(0, 6))

        self.demo_chk = tk.Checkbutton(
            cit_btn_row, text="🎲 Demo Mode", variable=self.demo_mode,
            bg="#111827", fg="#f59e0b", selectcolor="#1f2937",
            activebackground="#111827", activeforeground="#f59e0b",
            font=("Segoe UI", 8, "bold")
        )
        self.demo_chk.pack(side=tk.LEFT, padx=(0, 4))

        tk.Button(
            cit_btn_row, text="📷 Register Face", bg="#7c3aed", fg="white",
            font=("Segoe UI", 8, "bold"), relief="flat",
            command=self.open_citizen_register
        ).pack(side=tk.RIGHT, ipady=2, padx=2)

        # Live Terminal Logging Box
        log_label_frame = tk.LabelFrame(right_frame, text=" ACTIVE OPERATIONS LOGS ", bg="#111827", fg="#94a3b8", font=("Segoe UI", 9, "bold"), bd=2, relief="groove")
        log_label_frame.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)
        
        self.terminal_box = scrolledtext.ScrolledText(log_label_frame, height=7, bg="#05080f", fg="#38bdf8", font=("Consolas", 8), insertbackground="white")
        self.terminal_box.pack(padx=6, pady=6, fill=tk.BOTH, expand=True)

        self.update_signal_bulbs()

    def on_junction_change(self, selected_junction):
        self.log_terminal(f"NETWORK: Switched active control focus to [{selected_junction}]")
        self.speak(f"Switched control to {selected_junction}")

    def set_webcam_source(self):
        if self.cap:
            self.cap.release()
        self.cap = cv2.VideoCapture(0)
        self.source_type = "webcam"
        self.btn_webcam.config(bg="#0284c7")
        self.btn_upload.config(bg="#334155")
        self.log_terminal("SUCCESS: Switched stream source to Hardware Webcam (0).")
        self.speak("Hardware webcam stream activated.")

    def set_video_source(self):
        file_path = filedialog.askopenfilename(
            title="Select Traffic Video File",
            filetypes=[("Video Files", "*.mp4 *.avi *.mov *.mkv *.webm")]
        )
        if file_path:
            if self.cap:
                self.cap.release()
            self.cap = cv2.VideoCapture(file_path)
            self.source_type = "video"
            self.btn_upload.config(bg="#0284c7")
            self.btn_webcam.config(bg="#334155")
            filename = os.path.basename(file_path)
            self.log_terminal(f"SUCCESS: Switched stream source to video file: {filename}")
            self.speak("Traffic video simulation file loaded.")

    def log_terminal(self, message):
        timestamp = datetime.now().strftime("[%H:%M:%S]")
        log_msg = f"{timestamp} {message}\n"
        if hasattr(self, 'terminal_box'):
            self.terminal_box.insert(tk.END, log_msg)
            self.terminal_box.see(tk.END)
        print(log_msg.strip())

        web_server.push_log(f"{timestamp} {message}")

        if hasattr(self, 'junction_var'):
            self.analytics_data.append({
                "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Junction": self.junction_var.get(),
                "TrafficState": self.traffic_state,
                "VehicleCount": self.vehicle_count,
                "PedestrianCount": self.pedestrian_count,
                "LogMessage": message
            })

    def export_analytics_csv(self):
        try:
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            csv_path = os.path.join(desktop, f"Traffic_Analytics_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
            
            with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["Timestamp", "Junction", "TrafficState", "VehicleCount", "PedestrianCount", "LogMessage"])
                writer.writeheader()
                for row in self.analytics_data:
                    writer.writerow(row)

            messagebox.showinfo("Export Successful", f"Analytics CSV Report saved successfully to your Desktop!\n\nPath:\n{csv_path}")
            self.log_terminal("REPORT: Analytics session data exported successfully to CSV.")
            self.speak("Analytics report exported to CSV.")
        except Exception as e:
            messagebox.showerror("Export Failed", f"Could not export CSV: {e}")

    def open_citizen_register(self):
        """Opens a live webcam window to capture and register a citizen's face."""
        win = tk.Toplevel(self.root)
        win.title("📷 Register Citizen Face")
        win.geometry("820x530")
        win.configure(bg="#090d16")
        win.resizable(False, False)

        # Header
        tk.Label(win, text="📷  CITIZEN FACE REGISTRATION", bg="#1f2937", fg="#a78bfa",
                 font=("Segoe UI", 12, "bold")).pack(fill=tk.X, ipady=8)

        body = tk.Frame(win, bg="#090d16")
        body.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)

        # ── Left: citizen list ────────────────────────────────────────────────
        left = tk.Frame(body, bg="#111827", width=240, bd=1, relief="solid")
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 8))
        left.pack_propagate(False)

        tk.Label(left, text="Select Citizen", bg="#111827", fg="#38bdf8",
                 font=("Segoe UI", 10, "bold")).pack(pady=(8, 4))

        citizens = get_all_citizens()
        selected_id = tk.IntVar(value=citizens[0]["id"] if citizens else 1)

        scroll_f = tk.Frame(left, bg="#111827")
        scroll_f.pack(fill=tk.BOTH, expand=True, padx=4)

        for c in citizens:
            rb = tk.Radiobutton(
                scroll_f, text=f"[{c['id']}] {c['name']}\n     {c['vehicle_type']}",
                variable=selected_id, value=c["id"],
                bg="#111827", fg="#f8fafc", selectcolor="#1e3a5f",
                activebackground="#111827", activeforeground="#38bdf8",
                font=("Segoe UI", 8), justify="left", anchor="w"
            )
            rb.pack(anchor="w", padx=6, pady=3, fill=tk.X)

        # ── Right: webcam preview + capture ──────────────────────────────────
        right = tk.Frame(body, bg="#090d16")
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        cam_lbl = tk.Label(right, bg="#000000", text="Starting camera...",
                           fg="#64748b", font=("Segoe UI", 10))
        cam_lbl.pack(fill=tk.BOTH, expand=True, pady=(0, 6))

        status_lbl = tk.Label(right, text="👆 Select a citizen then click Capture",
                              bg="#090d16", fg="#94a3b8", font=("Segoe UI", 9))
        status_lbl.pack()

        cap_reg = cv2.VideoCapture(0)
        running = [True]

        def _update():
            if not running[0]:
                return
            ret, frm = cap_reg.read()
            if ret:
                frm_rgb = cv2.cvtColor(frm, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frm_rgb).resize((540, 400))
                imgtk = ImageTk.PhotoImage(image=img)
                cam_lbl.imgtk = imgtk
                cam_lbl.config(image=imgtk)
            if win.winfo_exists():
                win.after(30, _update)

        def _capture():
            ret, frm = cap_reg.read()
            if ret:
                cid = selected_id.get()
                save_citizen_face(cid, frm)
                citizen_name = next((c["name"] for c in citizens if c["id"] == cid), f"ID {cid}")
                status_lbl.config(text=f"✅ Face saved for {citizen_name}!", fg="#22c55e")
                self.log_terminal(f"✅ REGISTER: Face captured & saved for [{citizen_name}]")
                self.speak(f"Face registered for {citizen_name.split()[0]}.")
            else:
                status_lbl.config(text="❌ Could not capture frame. Check webcam.", fg="#ef4444")

        def _close():
            running[0] = False
            cap_reg.release()
            win.destroy()

        tk.Button(right, text="📸  Capture & Register Face", bg="#7c3aed", fg="white",
                  font=("Segoe UI", 10, "bold"), relief="flat", command=_capture,
                  pady=6).pack(fill=tk.X, padx=4, pady=(4, 2))

        tk.Button(right, text="✖  Close", bg="#334155", fg="white",
                  font=("Segoe UI", 9), relief="flat", command=_close,
                  pady=4).pack(fill=tk.X, padx=4)

        win.protocol("WM_DELETE_WINDOW", _close)
        _update()

    def open_database_viewer(self):
        """Opens an interactive SQLite citizen database viewer with face photos and edit support."""
        from tkinter import ttk

        win = tk.Toplevel(self.root)
        win.title("🗄️ Citizens Database Viewer")
        win.geometry("980x600")
        win.configure(bg="#090d16")
        win.resizable(True, True)

        # ── Header ────────────────────────────────────────────────────────────
        tk.Label(win, text="🗄️  CITIZENS DATABASE  —  SQLite Viewer & Editor",
                 bg="#1f2937", fg="#38bdf8",
                 font=("Segoe UI", 12, "bold")).pack(fill=tk.X, ipady=9)

        body = tk.Frame(win, bg="#090d16")
        body.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)

        # ── Left: Treeview Table ──────────────────────────────────────────────
        left = tk.Frame(body, bg="#111827", bd=1, relief="solid")
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        tk.Label(left, text="📋  All Registered Citizens", bg="#1f2937", fg="#94a3b8",
                 font=("Segoe UI", 9, "bold")).pack(fill=tk.X, ipady=5)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("DB.Treeview",
                        background="#0f172a", foreground="#f8fafc",
                        fieldbackground="#0f172a", font=("Segoe UI", 9),
                        rowheight=28)
        style.configure("DB.Treeview.Heading",
                        background="#1e3a5f", foreground="#38bdf8",
                        font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("DB.Treeview",
                  background=[("selected", "#1e40af")],
                  foreground=[("selected", "#ffffff")])

        cols = ("id", "name", "phone", "email", "vehicle", "face")
        tree = ttk.Treeview(left, columns=cols, show="headings",
                            style="DB.Treeview", selectmode="browse")

        tree.heading("id",      text="ID",      anchor="center")
        tree.heading("name",    text="Name")
        tree.heading("phone",   text="Phone")
        tree.heading("email",   text="Email")
        tree.heading("vehicle", text="Vehicle", anchor="center")
        tree.heading("face",    text="Face",    anchor="center")

        tree.column("id",      width=40,  anchor="center", stretch=False)
        tree.column("name",    width=140, anchor="w")
        tree.column("phone",   width=135, anchor="w")
        tree.column("email",   width=200, anchor="w")
        tree.column("vehicle", width=70,  anchor="center", stretch=False)
        tree.column("face",    width=90,  anchor="center", stretch=False)

        vsb = ttk.Scrollbar(left, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y, pady=5)
        tree.pack(fill=tk.BOTH, expand=True, padx=(5, 0), pady=5)

        # Populate rows
        citizens_data = get_all_citizens()
        for c in citizens_data:
            face_path = os.path.join(os.path.dirname(__file__), c["face_image"])
            face_status = "✅ Registered" if os.path.exists(face_path) else "❌ Missing"
            tree.insert("", tk.END, iid=str(c["id"]),
                        values=(c["id"], c["name"], c["phone"],
                                c["email"], c["vehicle_type"], face_status))

        # ── Right: Details + Edit Panel ───────────────────────────────────────
        right = tk.Frame(body, bg="#111827", width=290, bd=1, relief="solid")
        right.pack(side=tk.RIGHT, fill=tk.Y)
        right.pack_propagate(False)

        tk.Label(right, text="👤  Citizen Details", bg="#1f2937", fg="#a78bfa",
                 font=("Segoe UI", 10, "bold")).pack(fill=tk.X, ipady=7)

        # Face photo display
        face_canvas = tk.Label(right, bg="#090d16",
                               text="Select a citizen\nto view details",
                               fg="#64748b", font=("Segoe UI", 9),
                               width=22, height=9)
        face_canvas.pack(pady=(8, 4), padx=10)

        separator = tk.Frame(right, bg="#1f2937", height=1)
        separator.pack(fill=tk.X, padx=10, pady=4)

        # Editable fields
        fields_frame = tk.Frame(right, bg="#111827")
        fields_frame.pack(fill=tk.X, padx=10)
        fields_frame.columnconfigure(1, weight=1)

        def _field(label_text, row):
            tk.Label(fields_frame, text=label_text, bg="#111827", fg="#94a3b8",
                     font=("Segoe UI", 8, "bold"), anchor="w").grid(
                         row=row, column=0, sticky="w", pady=3, padx=(0, 6))
            var = tk.StringVar()
            e = tk.Entry(fields_frame, textvariable=var, bg="#0f172a", fg="#f8fafc",
                         font=("Segoe UI", 9), relief="flat",
                         insertbackground="white", bd=4)
            e.grid(row=row, column=1, sticky="ew", pady=3)
            return var

        var_name    = _field("Name:",    0)
        var_phone   = _field("Phone:",   1)
        var_email   = _field("Email:",   2)
        var_vehicle = _field("Vehicle:", 3)

        selected_cid = [None]

        def _on_select(event):
            sel = tree.selection()
            if not sel:
                return
            cid = int(sel[0])
            selected_cid[0] = cid
            c = next((x for x in citizens_data if x["id"] == cid), None)
            if not c:
                return

            var_name.set(c["name"])
            var_phone.set(c["phone"])
            var_email.set(c["email"])
            var_vehicle.set(c["vehicle_type"])

            # Load & display face image
            face_path = os.path.join(os.path.dirname(__file__), c["face_image"])
            if os.path.exists(face_path):
                try:
                    img = cv2.imread(face_path)
                    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                    pil_img = Image.fromarray(img_rgb).resize((160, 160))
                    imgtk = ImageTk.PhotoImage(image=pil_img)
                    face_canvas.imgtk = imgtk
                    face_canvas.config(image=imgtk, text="")
                except Exception:
                    face_canvas.config(image="", text="⚠️ Could not\nload image", fg="#f59e0b")
            else:
                face_canvas.config(image="", text="❌ No face\nregistered yet", fg="#ef4444")

        tree.bind("<<TreeviewSelect>>", _on_select)

        def _save():
            cid = selected_cid[0]
            if cid is None:
                messagebox.showwarning("No Selection", "Select a citizen row first.", parent=win)
                return
            update_citizen(cid, var_name.get(), var_phone.get(),
                           var_email.get(), var_vehicle.get())
            # Update in-memory list and treeview
            for c in citizens_data:
                if c["id"] == cid:
                    c["name"] = var_name.get()
                    c["phone"] = var_phone.get()
                    c["email"] = var_email.get()
                    c["vehicle_type"] = var_vehicle.get()
            face_path = os.path.join(os.path.dirname(__file__), f"faces/citizen_{cid}.jpg")
            face_status = "✅ Registered" if os.path.exists(face_path) else "❌ Missing"
            tree.item(str(cid), values=(cid, var_name.get(), var_phone.get(),
                                        var_email.get(), var_vehicle.get(), face_status))
            self.log_terminal(f"✅ DB EDIT: Citizen [{var_name.get()}] updated in database.")
            messagebox.showinfo("Saved ✅", f"Citizen [{var_name.get()}] saved successfully!", parent=win)

        def _register_face():
            win.withdraw()
            self.open_citizen_register()
            win.deiconify()

        btn_frame = tk.Frame(right, bg="#111827")
        btn_frame.pack(fill=tk.X, padx=10, pady=8)

        tk.Button(btn_frame, text="💾  Save Changes", bg="#0284c7", fg="white",
                  font=("Segoe UI", 9, "bold"), relief="flat",
                  command=_save, pady=6).pack(fill=tk.X, pady=(0, 4))

        tk.Button(btn_frame, text="📷  Register Face", bg="#7c3aed", fg="white",
                  font=("Segoe UI", 9, "bold"), relief="flat",
                  command=_register_face, pady=4).pack(fill=tk.X, pady=(0, 4))

        tk.Button(btn_frame, text="🔄  Refresh Table", bg="#334155", fg="white",
                  font=("Segoe UI", 9), relief="flat", pady=4,
                  command=lambda: [tree.delete(*tree.get_children()),
                                   citizens_data.clear(),
                                   citizens_data.extend(get_all_citizens()),
                                   [tree.insert("", tk.END, iid=str(c["id"]),
                                    values=(c["id"], c["name"], c["phone"], c["email"],
                                            c["vehicle_type"],
                                            "✅ Registered" if os.path.exists(
                                                os.path.join(os.path.dirname(__file__),
                                                             c["face_image"])) else "❌ Missing"))
                                    for c in citizens_data]]
                  ).pack(fill=tk.X)

    def update_signal_bulbs(self):


        self.red_bulb.itemconfig(self.red_circle, fill="#450a0a")
        self.yellow_bulb.itemconfig(self.yellow_circle, fill="#422006")
        self.green_bulb.itemconfig(self.green_circle, fill="#052e16")

        if self.emergency_mode:
            self.green_bulb.itemconfig(self.green_circle, fill="#22c55e")
            self.lbl_traffic_state.config(text="Traffic Flow State: EMERGENCY PRIORITY", fg="#dc2626")
            return

        if self.traffic_state == "GREEN":
            self.green_bulb.itemconfig(self.green_circle, fill="#22c55e")
            self.lbl_traffic_state.config(text="Traffic Flow State: GREEN (Clear Flow)", fg="#22c55e")
        elif self.traffic_state == "YELLOW":
            self.yellow_bulb.itemconfig(self.yellow_circle, fill="#f59e0b")
            self.lbl_traffic_state.config(text="Traffic Flow State: YELLOW", fg="#f59e0b")
        elif self.traffic_state == "RED":
            self.red_bulb.itemconfig(self.red_circle, fill="#ef4444")
            self.lbl_traffic_state.config(text="Traffic Flow State: RED (Heavy Congestion)", fg="#ef4444")

    def toggle_emergency(self):
        self.emergency_mode = not self.emergency_mode
        if self.emergency_mode:
            self.btn_emergency.config(text="🛑 Clear Emergency", bg="#16a34a")
            self.log_terminal("ALERT: Emergency Override Engaged! Forcing continuous GREEN corridor.")
            self.speak("Emergency ambulance override engaged. Green corridor opened.")
        else:
            self.btn_emergency.config(text="🚨 Emergency Override", bg="#dc2626")
            self.log_terminal("INFO: Emergency override cleared. Resuming congestion control loop.")
            self.speak("Emergency override cleared. Resuming standard AI control.")
        self.update_signal_bulbs()

    def _run_inference(self):
        """Background thread: runs YOLO inference without blocking the UI thread."""
        target_classes = [0, 2, 3, 5, 7]
        while True:
            with self.inference_lock:
                frame = self.inference_frame
                self.inference_frame = None
            if frame is None:
                time.sleep(0.008)  # Yield CPU while waiting for next frame
                continue
            try:
                results = self.model(frame, classes=target_classes, verbose=False, conf=0.35, imgsz=640)
                with self.inference_lock:
                    self.latest_results = results
            except Exception:
                pass

    def update_timer(self):
        if not self.emergency_mode:
            
            self.cloud_blink = (self.cloud_blink + 1) % 2
            if self.cloud_blink == 0:
                self.lbl_cloud.config(fg="#22c55e")
            else:
                self.lbl_cloud.config(fg="#38bdf8")

            # --- CONGESTION RULE ENGINE ---
            if self.vehicle_count <= 1:
                if self.traffic_state != "GREEN":
                    self.log_terminal("AI CONGESTION: Low traffic volume detected. Maintaining GREEN signal for smooth flow.")
                self.traffic_state = "GREEN"
                self.state_timer = 5
            elif self.vehicle_count >= 3:
                if self.traffic_state != "RED":
                    self.log_terminal(f"AI CONGESTION: Heavy traffic bottleneck detected (Count: {self.vehicle_count}). Switching signal to RED.")
                    self.speak("Heavy traffic congestion detected. Switching signal to red.")
                self.traffic_state = "RED"
                self.state_timer = 10
            else:
                self.state_timer -= 1
                if self.state_timer <= 0:
                    if self.traffic_state == "GREEN":
                        self.traffic_state = "YELLOW"
                        self.state_timer = 3
                    elif self.traffic_state == "YELLOW":
                        self.traffic_state = "RED"
                        self.state_timer = 8
                    elif self.traffic_state == "RED":
                        self.traffic_state = "GREEN"
                        self.state_timer = 5

            self.lbl_timer.config(text=f"Dynamic Phase Timer: {self.state_timer}s")
            self.update_signal_bulbs()

        web_server.update_state(
            traffic_state=self.traffic_state,
            vehicle_count=self.vehicle_count,
            pedestrian_count=self.pedestrian_count,
            state_timer=self.state_timer,
            emergency_mode=self.emergency_mode,
            junction=self.junction_var.get() if hasattr(self, 'junction_var') else "Junction A",
            citizen_match=self.citizen_last_match
        )

        self.root.after(1000, self.update_timer)

    def update_frame(self):
        if self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            
            if not ret and self.source_type == "video":
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = self.cap.read()

            if ret:
                frame = cv2.resize(frame, (640, 480))
                
                detected_ambulance_in_frame = False
                pedestrian_on_road = False

                # Queue every 2nd frame for background inference (halves CPU load)
                self.frame_counter += 1
                if self.frame_counter % 2 == 0:
                    with self.inference_lock:
                        self.inference_frame = frame.copy()

                try:
                    # Get latest cached results from background inference thread (non-blocking)
                    with self.inference_lock:
                        results = list(self.latest_results)
                    current_vehicle_count = 0
                    current_pedestrian_count = 0
                    current_frame_centroids = {}
                    
                    for r in results:
                        boxes = r.boxes
                        for box in boxes:
                            xyxy = box.xyxy.tolist()[0]
                            x1, y1, x2, y2 = map(int, xyxy)
                            cls_id = int(box.cls[0])
                            conf = float(box.conf[0])
                            
                            midpoint_y = int((y1 + y2) / 2)
                            center_x, center_y = int((x1 + x2) / 2), int((y1 + y2) / 2)
                            obj_id = f"{cls_id}_{x1//30}_{y1//30}" 

                            speed_kmh = 0
                            if obj_id in self.previous_centroids:
                                prev_x, prev_y = self.previous_centroids[obj_id]
                                pixel_distance = np.sqrt((center_x - prev_x)**2 + (center_y - prev_y)**2)
                                speed_kmh = int(pixel_distance * 3.6 * 1.2)
                            current_frame_centroids[obj_id] = (center_x, center_y)

                            if cls_id == 0:
                                current_pedestrian_count += 1
                                c_name = "Pedestrian"
                                box_color = (255, 140, 0)

                                if midpoint_y >= self.stop_line_y:
                                    pedestrian_on_road = True
                                    # Pedestrian Jaywalking Law Infraction Trigger
                                    obj_key = f"ped_{x1}_{y1}_{x2}_{y2}"
                                    current_time_sec = time.time()
                                    if current_time_sec - self.violation_cooldown.get(obj_key, 0) > 5.0:
                                        self.violation_cooldown[obj_key] = current_time_sec
                                        infraction_type = "PEDESTRIAN_JAYWALKING"
                                        fine_amount = 1500
                                        # Crop face region from bounding box for citizen ID
                                        face_crop = frame[max(0, y1):min(frame.shape[0], y2),
                                                         max(0, x1):min(frame.shape[1], x2)]
                                        self.trigger_violation_penalty(
                                            frame.copy(), "Pedestrian", 0,
                                            infraction_type, fine_amount, face_crop=face_crop
                                        )
                            else:
                                current_vehicle_count += 1
                                class_names = {2: "Car", 3: "Bike", 5: "Bus", 7: "Truck"}
                                c_name = class_names.get(cls_id, "Vehicle")
                                box_color = (0, 255, 204)

                                # Automatic Ambulance Detection
                                if c_name in ["Car", "Truck", "Bus"]:
                                    roi = frame[max(0, y1):min(frame.shape[0], y2), max(0, x1):min(frame.shape[1], x2)]
                                    if roi.shape[0] > 30 and roi.shape[1] > 30:
                                        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
                                        lower_red1 = np.array([0, 120, 120])
                                        upper_red1 = np.array([10, 255, 255])
                                        lower_red2 = np.array([170, 120, 120])
                                        upper_red2 = np.array([180, 255, 255])
                                        red_mask = cv2.bitwise_or(cv2.inRange(hsv, lower_red1, upper_red1), cv2.inRange(hsv, lower_red2, upper_red2))
                                        
                                        if (np.count_nonzero(red_mask) / (roi.shape[0] * roi.shape[1])) > 0.025:
                                            detected_ambulance_in_frame = True
                                            c_name = "AMBULANCE"
                                            box_color = (0, 0, 255)

                                # Law Enforcement Breach & Overspeeding Fine Calculation (Feature 3)
                                is_red_phase = (self.traffic_state == "RED") and not self.emergency_mode
                                is_overspeeding = (speed_kmh > 65) 
                                
                                if (is_red_phase and midpoint_y >= self.stop_line_y and c_name != "AMBULANCE") or is_overspeeding:
                                    obj_key = f"{x1}_{y1}_{x2}_{y2}"
                                    current_time_sec = time.time()
                                    if current_time_sec - self.violation_cooldown.get(obj_key, 0) > 5.0:
                                        self.violation_cooldown[obj_key] = current_time_sec
                                        infraction_type = "RED_LIGHT_BREACH" if is_red_phase else "OVERSPEEDING"
                                        fine_amount = 3500 if is_red_phase else (2000 if speed_kmh > 80 else 1000)
                                        # Crop face region from bounding box for citizen ID
                                        face_crop = frame[max(0, y1):min(frame.shape[0], y2),
                                                         max(0, x1):min(frame.shape[1], x2)]
                                        self.trigger_violation_penalty(frame.copy(), c_name, speed_kmh, infraction_type, fine_amount, face_crop=face_crop)

                            cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)
                            label_text = f"{c_name} {speed_kmh}km/h" if cls_id != 0 else f"{c_name}"
                            cv2.putText(frame, label_text, (x1, max(y1 - 8, 12)), 
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, box_color, 1, cv2.LINE_AA)

                    self.previous_centroids = current_frame_centroids
                    self.vehicle_count = current_vehicle_count
                    self.pedestrian_count = current_pedestrian_count
                    self.lbl_vehicle_count.config(text=f"Vehicles Count: {self.vehicle_count}")
                    self.lbl_pedestrian_count.config(text=f"Pedestrians Detected: {self.pedestrian_count}")

                    # Pedestrian Safety Rule
                    if pedestrian_on_road:
                        self.pedestrian_violation_frames += 1
                        if self.pedestrian_violation_frames >= 2 and not self.emergency_mode:
                            if self.traffic_state != "RED":
                                self.traffic_state = "RED"
                                self.state_timer = 10
                                self.log_terminal("🛡️ SAFETY OVERRIDE: Pedestrian on road! Turning signal to RED.")
                                self.speak("Pedestrian detected on roadway. Halt traffic.")
                                self.update_signal_bulbs()
                    else:
                        if self.pedestrian_violation_frames > 0:
                            self.pedestrian_violation_frames -= 1

                    # Automatic Ambulance Priority Corridor Preemption
                    if detected_ambulance_in_frame:
                        self.ambulance_detected_frames += 1
                        if self.ambulance_detected_frames >= 3 and not self.emergency_mode:
                            self.emergency_mode = True
                            self.btn_emergency.config(text="🛑 Clear Emergency", bg="#16a34a")
                            self.log_terminal("🚨 AI SENSOR: Automatic Ambulance Detected! Locking GREEN priority corridor.")
                            self.speak("Emergency ambulance detected. Opening priority green corridor.")
                            self.update_signal_bulbs()
                    else:
                        if self.ambulance_detected_frames > 0:
                            self.ambulance_detected_frames -= 1
                            if self.ambulance_detected_frames == 0 and self.emergency_mode:
                                self.emergency_mode = False
                                self.btn_emergency.config(text="🚨 Emergency Override", bg="#dc2626")
                                self.log_terminal("INFO: Ambulance passed. Restoring AI congestion control loop.")
                                self.speak("Ambulance passed. Restoring AI traffic control.")
                                self.update_signal_bulbs()

                except Exception:
                    pass

                # Draw Virtual Enforcement Stop-Line at Y=300
                line_color = (0, 0, 255) if (self.traffic_state == "RED" and not self.emergency_mode) else (0, 255, 255)
                cv2.line(frame, (0, self.stop_line_y), (640, self.stop_line_y), line_color, 2)
                cv2.putText(frame, "VIRTUAL ENFORCEMENT STOP-LINE", (15, self.stop_line_y - 8), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.55, line_color, 2, cv2.LINE_AA)

                # Emergency / Pedestrian Overlay Banners
                if self.emergency_mode:
                    overlay = frame.copy()
                    cv2.rectangle(overlay, (0, 0), (640, 50), (0, 0, 255), -1)
                    cv2.addWeighted(overlay, 0.65, frame, 0.35, 0, frame)
                    cv2.putText(frame, "🚨 AMBULANCE PRIORITY CORRIDOR ACTIVE 🚨", (35, 32), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2, cv2.LINE_AA)
                elif pedestrian_on_road:
                    overlay = frame.copy()
                    cv2.rectangle(overlay, (0, 0), (640, 50), (200, 100, 0), -1)
                    cv2.addWeighted(overlay, 0.65, frame, 0.35, 0, frame)
                    cv2.putText(frame, "🛡️ PEDESTRIAN CROSSING SAFETY RED SIGNAL 🛡️", (25, 32), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2, cv2.LINE_AA)

                img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img_pil = Image.fromarray(img_rgb)
                img_tk = ImageTk.PhotoImage(image=img_pil)
                
                self.video_label.img_tk = img_tk
                self.video_label.config(image=img_tk)

                # Stream current frame to web dashboard
                web_server.push_frame(frame)

        self.root.after(30, self.update_frame)

    def trigger_violation_penalty(self, snapshot_frame, obj_type, speed, infraction_type, fine_amount, face_crop=None):
        try:
            self.root.bell()
        except Exception:
            pass

        timestamp_str = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"Violation_{infraction_type}_{obj_type}_{timestamp_str}.jpg"
        filepath = os.path.join(self.violation_dir, filename)

        cv2.putText(snapshot_frame, f"INFRACTION: {infraction_type} | FINE: Rs.{fine_amount}", (15, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2, cv2.LINE_AA)
        cv2.putText(snapshot_frame, f"Speed: {speed} km/h | Target: {obj_type} | {timestamp_str}", (15, 65),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1, cv2.LINE_AA)

        cv2.imwrite(filepath, snapshot_frame)
        self.log_terminal(f"🚨 LAW INFRACTION LOGGED! [{infraction_type}] by {obj_type} | Fine: ₹{fine_amount} INR. Saved to Desktop.")
        self.speak("Traffic violation recorded. Automated fine generated.")

        # ── Background: face match + alert send ───────────────────────────────
        def _identify_and_alert():
            citizen = None
            if face_crop is not None and face_crop.size > 0:
                self.log_terminal("🔍 FACE ID: Scanning citizen database...")
                citizen = find_citizen_by_face(face_crop)

            # Demo Mode: assign a random citizen if no real match
            if citizen is None and self.demo_mode.get():
                citizen = get_random_citizen()
                if citizen:
                    self.log_terminal(f"🎲 DEMO MODE: Randomly assigned citizen [{citizen['name']}]")

            # Final fallback: use last matched citizen
            if citizen is None:
                citizen = self.citizen_last_match

            if citizen:
                self.citizen_last_match = citizen
                # Update sidebar panel (thread-safe via after())
                def _update_ui():
                    self.lbl_cit_name.config(   text=f"👤 Name    : {citizen['name']}")
                    self.lbl_cit_phone.config(  text=f"📱 Phone   : {citizen['phone']}")
                    self.lbl_cit_email.config(  text=f"📧 Email   : {citizen['email']}")
                    self.lbl_cit_vehicle.config(text=f"🚗 Vehicle : {citizen['vehicle_type']}")
                    self.lbl_cit_status.config( text="📡 Alert   : SENDING...", fg="#f59e0b")
                self.root.after(0, _update_ui)

                self.log_terminal(f"✅ CITIZEN IDENTIFIED: {citizen['name']} | {citizen['phone']}")

                # Send Email + SMS
                results = send_violation_alert(
                    citizen        = citizen,
                    infraction_type= infraction_type,
                    fine_amount    = fine_amount,
                    vehicle_type   = obj_type,
                    speed_kmh      = speed,
                    snapshot_path  = filepath,
                )
                status_parts = []
                if results.get("email"): status_parts.append("EMAIL ✅")
                else:                    status_parts.append("EMAIL ❌")
                if results.get("sms"):   status_parts.append("SMS ✅")
                else:                    status_parts.append("SMS ❌")
                status_str = " | ".join(status_parts)

                self.log_terminal(f"📨 ALERT SENT to {citizen['name']}: {status_str}")
                self.speak(f"Citizen identified. Alert sent to {citizen['name'].split()[0]}.")

                # Push violation record to web UI
                web_server.push_violation({
                    "type": infraction_type,
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "vehicle": obj_type,
                    "fine": fine_amount,
                    "citizen": citizen['name'],
                })
                web_server.update_state(citizen_match={
                    **citizen,
                    "alert_status": f"EMAIL + SMS ({status_str})"
                })

                def _done_ui():
                    self.lbl_cit_status.config(text=f"📡 Alert   : {status_str}", fg="#22c55e")
                self.root.after(0, _done_ui)
            else:
                self.log_terminal("⚠️ FACE ID: No citizen match found. Alert skipped.")
                def _unknown_ui():
                    self.lbl_cit_name.config(   text="👤 Name    : UNKNOWN")
                    self.lbl_cit_phone.config(  text="📱 Phone   : —")
                    self.lbl_cit_email.config(  text="📧 Email   : —")
                    self.lbl_cit_vehicle.config(text="🚗 Vehicle : —")
                    self.lbl_cit_status.config( text="📡 Alert   : UNIDENTIFIED", fg="#ef4444")
                self.root.after(0, _unknown_ui)

        threading.Thread(target=_identify_and_alert, daemon=True).start()

    def __del__(self):
        if hasattr(self, 'cap') and self.cap.isOpened():
            self.cap.release()

if __name__ == "__main__":
    root = tk.Tk()
    app = TrafficTerminalApp(root)
    root.mainloop()