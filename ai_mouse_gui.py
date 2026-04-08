import cv2
import mediapipe as mp
import pyautogui
import pickle
import numpy as np
import time
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import ctypes
import os
import pandas as pd
from PIL import Image, ImageTk
from collections import deque

# Import custom modules
from constants import STRINGS, BG_COLOR, BG_SECONDARY, ACCENT_GREEN, ACCENT_BLUE, ACCENT_ORANGE, ACCENT_RED, TEXT_WHITE, TEXT_GRAY
from core.camera_service import CameraService
from core.utils import extract_features, OneEuroFilter
from core.controller import AIController

class AIMouseGlobalPro:
    def __init__(self, root):
        self.root = root
        self.lang = "vi"
        self.root.title(STRINGS[self.lang]["title"])
        self.root.geometry("1100x820")
        self.root.configure(bg=BG_SECONDARY)
        
        # Core Services
        self.camera_service = CameraService(0)
        self.controller = AIController()
        self.hands = mp.solutions.hands.Hands(
            max_num_hands=1, 
            min_detection_confidence=0.8, 
            min_tracking_confidence=0.8
        )
        
        # State
        self.running = False
        self.collecting = False
        self.collect_class = -1
        self.model = None
        self.sample_counts = {i: 0 for i in range(7)}
        
        # Settings
        self.speed = tk.DoubleVar(value=0.4)
        self.stability = tk.DoubleVar(value=0.015)
        
        self.cur_x, self.cur_y = 0, 0
        self.cur_color = ACCENT_GREEN
        self.cur_gesture_name = ""
        
        self.setup_ui()
        self.setup_halo_overlay()
        self.perform_diagnosis()
        
        # Key Bindings (Moved to __init__ for reliability)
        self.root.bind("<KeyPress>", self.on_key)
        self.root.bind("<KeyRelease>", self.off_key)
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.update_loop()

    def setup_ui(self):
        # Header
        self.header_frame = tk.Frame(self.root, bg=BG_SECONDARY)
        self.header_frame.pack(fill=tk.X, pady=5)
        self.header_lbl = tk.Label(self.header_frame, text=STRINGS[self.lang]["header"], font=("Segoe UI", 20, "bold"), bg=BG_SECONDARY, fg=ACCENT_GREEN)
        self.header_lbl.pack(side=tk.LEFT, padx=20)
        self.lang_btn = tk.Button(self.header_frame, text="EN | VI", bg="#333333", fg=TEXT_WHITE, font=("Segoe UI", 9, "bold"), relief=tk.FLAT, padx=10, command=self.toggle_language)
        self.lang_btn.pack(side=tk.RIGHT, padx=20)
        
        # Tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.tab_ctrl = tk.Frame(self.notebook, bg=BG_COLOR)
        self.tab_guide = tk.Frame(self.notebook, bg=BG_COLOR)
        self.tab_settings = tk.Frame(self.notebook, bg=BG_COLOR)
        self.notebook.add(self.tab_ctrl, text=STRINGS[self.lang]["tab_control"])
        self.notebook.add(self.tab_guide, text=STRINGS[self.lang]["tab_guide"])
        self.notebook.add(self.tab_settings, text=STRINGS[self.lang]["tab_settings"])
        
        self.build_control_tab()
        self.build_guide_tab()
        self.build_settings_tab()
        
        # Log Area
        self.log_area = tk.Text(self.root, height=5, bg="#0A0A0A", fg=ACCENT_GREEN, font=("Consolas", 10), bd=0)
        self.log_area.pack(fill=tk.X, padx=15, pady=10)

    def toggle_language(self):
        self.lang = "en" if self.lang == "vi" else "vi"
        self.refresh_ui_text()

    def build_control_tab(self):
        main = tk.Frame(self.tab_ctrl, bg=BG_COLOR)
        main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Camera
        self.cam_frame = tk.Frame(main, bg="#000000", width=640, height=480)
        self.cam_frame.pack_propagate(False)
        self.cam_frame.pack(side=tk.LEFT, padx=5)
        self.cam_lbl = tk.Label(self.cam_frame, text=STRINGS[self.lang]["cam_standby"], bg="black", fg="#444444", font=("Arial", 12, "bold"))
        self.cam_lbl.pack(fill=tk.BOTH, expand=True)
        
        # Control Panel
        panel = tk.Frame(main, bg=BG_COLOR)
        panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10)
        self.diag_lbl = tk.Label(panel, text=f"{STRINGS[self.lang]['diag']}: ...", font=("Segoe UI", 10, "bold"), bg=BG_COLOR, fg=TEXT_GRAY)
        self.diag_lbl.pack(pady=5)
        
        btns = tk.Frame(panel, bg=BG_COLOR)
        btns.pack(pady=10)
        b_opt = {"font": ("Segoe UI", 11, "bold"), "width": 20, "pady": 10, "relief": tk.FLAT}
        self.btn_collect = tk.Button(btns, text=STRINGS[self.lang]["btn_collect"], bg="#2196F3", fg=TEXT_WHITE, command=self.toggle_collect, **b_opt)
        self.btn_collect.pack(pady=5)
        self.btn_train = tk.Button(btns, text=STRINGS[self.lang]["btn_train"], bg=ACCENT_ORANGE, fg=TEXT_WHITE, command=self.run_train, **b_opt)
        self.btn_train.pack(pady=5)
        self.btn_start = tk.Button(btns, text=STRINGS[self.lang]["btn_start"], bg="#4CAF50", fg=TEXT_WHITE, command=self.toggle_ai, **b_opt)
        self.btn_start.pack(pady=5)
        self.btn_stop = tk.Button(btns, text=STRINGS[self.lang]["btn_stop"], bg=ACCENT_RED, fg=TEXT_WHITE, command=self.stop_all, **b_opt)
        self.btn_stop.pack(pady=5)
        
        # Stats
        self.stats_group = tk.LabelFrame(panel, text=STRINGS[self.lang]["dataset_title"], bg=BG_COLOR, fg=ACCENT_GREEN)
        self.stats_group.pack(fill=tk.X, pady=10)
        self.stat_lbls = {}
        for i in range(7):
            l = tk.Label(self.stats_group, text=f"{STRINGS[self.lang]['gestures'][i]}: 0", bg=BG_COLOR, fg=TEXT_GRAY, font=("Consolas", 9))
            l.pack(anchor=tk.W, padx=10)
            self.stat_lbls[i] = l
        self.btn_clear = tk.Button(self.stats_group, text=STRINGS[self.lang]["btn_clear"], bg="#444444", fg="#FF4444", font=("Segoe UI", 8, "bold"), relief=tk.FLAT, command=self.clear_dataset)
        self.btn_clear.pack(pady=5)

    def build_guide_tab(self):
        self.guide_canvas = tk.Canvas(self.tab_guide, bg=BG_COLOR, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.tab_guide, orient="vertical", command=self.guide_canvas.yview)
        scroll_frame = tk.Frame(self.guide_canvas, bg=BG_COLOR)
        
        scroll_frame.bind("<Configure>", lambda e: self.guide_canvas.configure(scrollregion=self.guide_canvas.bbox("all")))
        self.guide_canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        self.guide_canvas.configure(yscrollcommand=scrollbar.set)
        
        # BIND MOUSE WHEEL FOR INTUITIVE SCROLLING
        self.guide_canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        
        self.guide_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        inner = tk.Frame(scroll_frame, bg=BG_COLOR, padx=30, pady=20)
        inner.pack()
        
        self.guide_header = tk.Label(inner, text=STRINGS[self.lang]["guide_title"], bg=BG_COLOR, fg=ACCENT_GREEN, font=("Segoe UI", 18, "bold"))
        self.guide_header.pack(pady=10)
        self.guide_b1 = tk.Label(inner, text=STRINGS[self.lang]["guide_step1"], bg=BG_COLOR, fg=ACCENT_ORANGE, font=("Segoe UI", 11, "bold"), justify=tk.LEFT)
        self.guide_b1.pack(anchor=tk.W, pady=8)
        self.guide_b2 = tk.Label(inner, text=STRINGS[self.lang]["guide_step2"], bg=BG_COLOR, fg="#4CAF50", font=("Segoe UI", 11, "bold"), justify=tk.LEFT)
        self.guide_b2.pack(anchor=tk.W, pady=8)
        self.guide_b3 = tk.Label(inner, text=STRINGS[self.lang]["guide_step3"], bg=BG_COLOR, fg=ACCENT_BLUE, font=("Segoe UI", 11, "bold"), justify=tk.LEFT)
        self.guide_b3.pack(anchor=tk.W, pady=8)
        self.guide_b4 = tk.Label(inner, text=STRINGS[self.lang]["guide_step4"], bg=BG_COLOR, fg="#E91E63", font=("Segoe UI", 11, "bold"), justify=tk.LEFT)
        self.guide_b4.pack(anchor=tk.W, pady=8)
        
        self.guide_note = tk.Label(inner, text=STRINGS[self.lang]["guide_note"], bg=BG_COLOR, fg="#FF9800", font=("Segoe UI", 10, "bold"), justify=tk.CENTER, wraplength=850)
        self.guide_note.pack(fill=tk.X, pady=20)
        
        self.guide_poses = tk.Label(inner, text=STRINGS[self.lang]["guide_gestat"], bg=BG_SECONDARY, fg=ACCENT_GREEN, font=("Consolas", 10), justify=tk.LEFT, padx=15, pady=15)
        self.guide_poses.pack(fill=tk.X, pady=15)
        
        self.btn_open_doc = tk.Button(inner, text=STRINGS[self.lang]["btn_open_doc"], bg=ACCENT_BLUE, fg=TEXT_WHITE, font=("Segoe UI", 11, "bold"), relief=tk.FLAT, pady=10, command=self.open_guide)
        self.btn_open_doc.pack(fill=tk.X, pady=15)
        
        self.guide_pro = tk.Label(inner, text=STRINGS[self.lang]["pro_tip"], bg=BG_COLOR, fg=TEXT_GRAY, font=("Segoe UI", 10, "italic"))
        self.guide_pro.pack(pady=10)

    def build_settings_tab(self):
        self.st_inner = tk.Frame(self.tab_settings, bg=BG_COLOR, padx=40, pady=30)
        self.st_inner.pack(fill=tk.BOTH, expand=True)
        self.st_header = tk.Label(self.st_inner, text=STRINGS[self.lang]["settings_title"], font=("Segoe UI", 16, "bold"), bg=BG_COLOR, fg=ACCENT_GREEN)
        self.st_header.pack(pady=15)
        self.st_speed_lbl = tk.Label(self.st_inner, text=STRINGS[self.lang]["param_speed"], bg=BG_COLOR, fg=TEXT_WHITE, font=("Segoe UI", 11))
        self.st_speed_lbl.pack(anchor=tk.W)
        tk.Scale(self.st_inner, from_=0.1, to=2.0, resolution=0.1, variable=self.speed, orient=tk.HORIZONTAL, bg=BG_COLOR, fg=TEXT_WHITE, highlightthickness=0).pack(fill=tk.X, pady=5)
        self.st_stab_lbl = tk.Label(self.st_inner, text=STRINGS[self.lang]["param_stability"], bg=BG_COLOR, fg=TEXT_WHITE, font=("Segoe UI", 11))
        self.st_stab_lbl.pack(anchor=tk.W)
        tk.Scale(self.st_inner, from_=0.005, to=0.08, resolution=0.005, variable=self.stability, orient=tk.HORIZONTAL, bg=BG_COLOR, fg=TEXT_WHITE, highlightthickness=0).pack(fill=tk.X, pady=5)
        btns = tk.Frame(self.st_inner, bg=BG_COLOR)
        btns.pack(pady=30)
        self.btn_preset_std = tk.Button(btns, text=STRINGS[self.lang]["preset_std"], bg="#333333", fg=TEXT_WHITE, padx=15, command=lambda: self.apply_preset(0.4, 0.015))
        self.btn_preset_std.pack(side=tk.LEFT, padx=5)
        self.btn_preset_prec = tk.Button(btns, text=STRINGS[self.lang]["preset_prec"], bg="#333333", fg=TEXT_WHITE, padx=15, command=lambda: self.apply_preset(0.2, 0.005))
        self.btn_preset_prec.pack(side=tk.LEFT, padx=5)
        self.btn_reset = tk.Button(self.st_inner, text=STRINGS[self.lang]["btn_reset"], bg=ACCENT_RED, fg=TEXT_WHITE, font=("Segoe UI", 10, "bold"), relief=tk.FLAT, pady=10, command=self.restore_defaults)
        self.btn_reset.pack(fill=tk.X, pady=10)

    def refresh_ui_text(self):
        s = STRINGS[self.lang]
        self.root.title(s["title"])
        self.header_lbl.config(text=s["header"])
        self.notebook.tab(0, text=s["tab_control"])
        self.notebook.tab(1, text=s["tab_guide"])
        self.notebook.tab(2, text=s["tab_settings"])
        
        self.btn_collect.config(text=s["btn_stop_collect"] if self.collecting else s["btn_collect"])
        self.btn_train.config(text=s["btn_train"])
        self.btn_start.config(text=s["btn_stop_ai"] if self.running else s["btn_start"])
        self.btn_stop.config(text=s["btn_stop"])
        self.btn_clear.config(text=s["btn_clear"])
        self.stats_group.config(text=s["dataset_title"])
        self.guide_header.config(text=s["guide_title"])
        self.guide_b1.config(text=s["guide_step1"])
        self.guide_b2.config(text=s["guide_step2"])
        self.guide_b3.config(text=s["guide_step3"])
        self.guide_b4.config(text=s["guide_step4"])
        self.guide_note.config(text=s["guide_note"])
        self.guide_poses.config(text=s["guide_gestat"])
        self.guide_pro.config(text=s["pro_tip"])
        self.btn_open_doc.config(text=s["btn_open_doc"])
        self.st_header.config(text=s["settings_title"])
        self.st_speed_lbl.config(text=s["param_speed"])
        self.st_stab_lbl.config(text=s["param_stability"])
        self.btn_preset_std.config(text=s["preset_std"])
        self.btn_preset_prec.config(text=s["preset_prec"])
        self.btn_reset.config(text=s["btn_reset"])
        self.perform_diagnosis()

    def clear_dataset(self):
        if messagebox.askyesno("CONFIRM", STRINGS[self.lang]["confirm_clear"]):
            if os.path.exists('dataset.csv'): os.remove('dataset.csv')
            self.sample_counts = {i: 0 for i in range(7)}
            self.refresh_ui_text()
            self.log("SYSTEM: Dataset cleared.")

    def open_guide(self):
        doc_path = "HUONG_DAN.docx"
        if os.path.exists(doc_path):
            try:
                os.startfile(doc_path)
            except Exception as e:
                messagebox.showerror("Error", f"Cannot open document: {e}")
        else:
            messagebox.showwarning("Warning", f"File '{doc_path}' not found!")

    def _on_mousewheel(self, event):
        """Enable mouse wheel scrolling for the guide canvas"""
        if self.notebook.index(self.notebook.select()) == 1: # Only scroll if on Guide Tab
            self.guide_canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def apply_preset(self, spd, stb): self.speed.set(spd); self.stability.set(stb)
    def restore_defaults(self): self.apply_preset(0.4, 0.015)
    
    def setup_halo_overlay(self):
        self.halo_root = tk.Toplevel(self.root)
        self.halo_root.overrideredirect(True)
        self.halo_root.attributes("-topmost", True, "-alpha", 0.7)
        self.halo_root.config(bg="black")
        self.halo_root.wm_attributes("-transparentcolor", "black")
        hwnd = int(self.halo_root.wm_frame(), 16)
        ctypes.windll.user32.SetWindowLongW(hwnd, -20, ctypes.windll.user32.GetWindowLongW(hwnd, -20) | 0x80000 | 0x20)
        
        self.halo_canvas = tk.Canvas(self.halo_root, width=120, height=80, bg="black", highlightthickness=0)
        self.halo_canvas.pack()
        self.halo_circle = self.halo_canvas.create_oval(35, 5, 85, 55, outline=ACCENT_GREEN, width=4)
        self.halo_label = tk.Label(self.halo_root, text="", font=("Segoe UI", 10, "bold"), bg="black", fg=ACCENT_GREEN)
        self.halo_label.pack()
        self.halo_root.withdraw()

    def perform_diagnosis(self):
        iss = []
        if not os.path.exists('dataset.csv'): iss.append("DATA")
        if not os.path.exists('gesture_model.pkl'): iss.append("MODEL")
        st = "OK" if not iss else " / ".join(iss)
        self.diag_lbl.config(text=f"{STRINGS[self.lang]['diag']}: {st}", fg=ACCENT_GREEN if st=="OK" else "#F44336")
        if st=="OK": self.load_model()
        self.update_stats_from_file()

    def log(self, m): self.log_area.insert(tk.END, f"> {m}\n"); self.log_area.see(tk.END)
    
    def load_model(self):
        if os.path.exists('gesture_model.pkl'):
            with open('gesture_model.pkl', 'rb') as f: self.model = pickle.load(f)

    def update_stats_from_file(self):
        if os.path.exists('dataset.csv'):
            try:
                df = pd.read_csv('dataset.csv', header=None)
                cs = df.iloc[:, -1].value_counts().to_dict()
                s = STRINGS[self.lang]
                for i in range(7):
                    count = int(cs.get(i, 0))
                    self.sample_counts[i] = count
                    if count < 500: status, color = s["stat_low"], "#F44336"
                    elif count < 1000: status, color = s["stat_mid"], "#FFC107"
                    else: status, color = s["stat_high"], ACCENT_GREEN
                    self.stat_lbls[i].config(text=f"{s['gestures'][i]}: {count} {s['sample_unit']} [{status}]", fg=color)
            except: pass

    def on_key(self, event):
        if event.char and event.char.isdigit() and event.char in '0123456':
            self.collect_class = int(event.char)

    def off_key(self, event):
        self.collect_class = -1

    def toggle_collect(self):
        if self.running: self.toggle_ai()
        self.collecting = not self.collecting
        self.refresh_ui_text()

    def toggle_ai(self):
        if not self.model: 
            messagebox.showwarning("Error", "Train model first!")
            return
        if self.collecting: self.toggle_collect()
        self.running = not self.running
        if self.running:
            self.halo_root.deiconify()
            threading.Thread(target=self.ai_engine_task, daemon=True).start()
        else:
            self.halo_root.withdraw()
        self.refresh_ui_text()

    def run_train(self):
        self.log("AI: Training...")
        # Sử dụng py -3.11 để tương thích
        os.system("py -3.11 train_model.py")
        self.perform_diagnosis()

    def stop_all(self):
        self.running, self.collecting = False, False
        self.halo_root.withdraw()
        self.refresh_ui_text()

    def on_closing(self):
        self.running = False
        self.collecting = False
        self.camera_service.release()
        self.root.destroy()

    def ai_engine_task(self):
        screen_w, screen_h = pyautogui.size()
        cam_w, cam_h = 640, 480
        f_x = OneEuroFilter(self.stability.get(), self.speed.get())
        f_y = OneEuroFilter(self.stability.get(), self.speed.get())
        
        r_x_buf, r_y_buf = deque(maxlen=6), deque(maxlen=6)
        g_buffer = deque(maxlen=3)
        l_time = time.time()
        lx, ly = 0, 0
        
        while self.running:
            ret, img = self.camera_service.get_frame()
            if not ret or img is None: 
                time.sleep(0.01)
                continue
                
            dt = time.time() - l_time
            l_time = time.time()
            
            img_rgb = cv2.cvtColor(cv2.flip(img, 1), cv2.COLOR_BGR2RGB)
            res = self.hands.process(img_rgb)
            
            if res.multi_hand_landmarks:
                for hl in res.multi_hand_landmarks:
                    feats = extract_features(hl)
                    probs = self.model.predict_proba([feats])[0]
                    pred = np.argmax(probs) if max(probs) > 0.7 else 0
                    
                    g_buffer.append(pred)
                    final_g = max(set(g_buffer), key=g_buffer.count)
                    
                    idx = hl.landmark[8]
                    r_x_buf.append(idx.x * cam_w)
                    r_y_buf.append(idx.y * cam_h)
                    
                    six, siy = sum(r_x_buf)/len(r_x_buf), sum(r_y_buf)/len(r_y_buf)
                    tx = np.interp(six, (140, 500), (-250, screen_w+250))
                    ty = np.interp(siy, (100, 350), (-150, screen_h+150))
                    
                    cx = np.clip(f_x(tx, dt), 0, screen_w-1)
                    cy = np.clip(f_y(ty, dt), 0, screen_w-1)
                    
                    if abs(cx-lx)<1.5 and abs(cy-ly)<1.5: cx, cy = lx, ly
                    lx, ly = cx, cy; self.cur_x, self.cur_y = cx, cy
                    
                    status, color = self.controller.process_click(final_g, cx, cy)
                    if not status:
                        if final_g == 1: pyautogui.moveTo(cx, cy, _pause=False)
                        elif final_g == 3: pyautogui.rightClick(); g_buffer.clear()
                        elif final_g in [4, 5]: pyautogui.scroll(-30 if final_g==4 else 30)
                        
                        self.cur_color = ["#FFFFFF", ACCENT_GREEN, "#FF0000", "#0000FF", "#FFFF00", "#FFFF00", "#FF00FF"][final_g]
                        self.cur_gesture_name = STRINGS[self.lang]["gestures"][final_g]
                    else: 
                        self.cur_color = color
                        self.cur_gesture_name = status
            time.sleep(0.001)

    def update_loop(self):
        try:
            ret, frame = self.camera_service.get_frame()
            if ret and frame is not None:
                frame = cv2.flip(frame, 1)
                img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                res = self.hands.process(img_rgb)
                
                if res.multi_hand_landmarks:
                    for hl in res.multi_hand_landmarks:
                        mp.solutions.drawing_utils.draw_landmarks(frame, hl, mp.solutions.hands.HAND_CONNECTIONS)
                        
                        wrist = hl.landmark[0]
                        mcp = hl.landmark[9]
                        pixel_dist = np.sqrt((wrist.x - mcp.x)**2 + (wrist.y - mcp.y)**2) * 640
                        
                        d_cat, d_col = ("XA - QUÁ XA", (0,0,255)) if pixel_dist < 60 else (("VỪA - LÝ TƯỞNG", (0,255,0)) if pixel_dist < 110 else ("GẦN - QUÁ GẦN", (0,255,255)))
                        
                        if self.collecting and self.collect_class != -1:
                            feats = extract_features(hl)
                            with open('dataset.csv', 'a') as file:
                                file.write(",".join(map(str, feats)) + f",{self.collect_class}\n")
                            
                            self.sample_counts[self.collect_class] += 1
                            count = self.sample_counts[self.collect_class]
                            s = STRINGS[self.lang]
                            
                            if count < 500: status, color = s["stat_low"], "#F44336"
                            elif count < 1000: status, color = s["stat_mid"], "#FFC107"
                            else: status, color = s["stat_high"], ACCENT_GREEN
                            
                            self.stat_lbls[self.collect_class].config(text=f"{s['gestures'][self.collect_class]}: {count} {s['sample_unit']} [{status}]", fg=color)
                            
                            # Draw Collection Feedback
                            cv2.putText(frame, f"{s['recording']}: {s['gestures'][self.collect_class]}", (20, 50), 1, 1.8, (0, 255, 0), 2)
                            cv2.putText(frame, f"{s['samples']}: {count}", (20, 130), 1, 1.5, (255, 255, 255), 2)
                            cv2.putText(frame, f"{s['dist']}: {d_cat}", (20, 90), 1, 1.5, d_col, 2)
                            cv2.rectangle(frame, (10, 10), (630, 470), d_col, 3 if "VỪA" in d_cat else 1)
                
                # Update GUI Camera only when active
                if self.running or self.collecting:
                    img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                    imgtk = ImageTk.PhotoImage(image=img)
                    self.cam_lbl.imgtk = imgtk
                    self.cam_lbl.configure(image=imgtk)
                else:
                    self.cam_lbl.configure(image="", text=STRINGS[self.lang]["cam_standby"])
            
            # Update Halo Overlay Position
            if self.running: 
                self.halo_root.geometry(f"120x80+{int(self.cur_x - 60)}+{int(self.cur_y - 30)}")
                self.halo_canvas.itemconfig(self.halo_circle, outline=self.cur_color)
                self.halo_label.config(text=self.cur_gesture_name, fg=self.cur_color)
                
            self.root.after(10, self.update_loop)
        except Exception as e:
            # print(f"DEBUG: {e}")
            self.root.after(10, self.update_loop)

if __name__ == "__main__":
    root = tk.Tk()
    app = AIMouseGlobalPro(root)
    root.mainloop()
