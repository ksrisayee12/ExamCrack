import tkinter as tk
import requests
import os
import threading
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import keyboard

API_BASE = "http://127.0.0.1:5050"

# Transparent punch-through colour (must not appear in any text/widget)
TRANSPARENT_KEY = "#010101"

# ─── Theme Definitions ────────────────────────────────────────────
THEMES = {
    "dark": {
        "bg":           "#0d0d0d",
        "titlebar_bg":  "#111111",
        "titlebar_fg":  "#00ff88",
        "winctrls_fg":  "#555555",
        "close_hover":  "#c0392b",
        "min_hover":    "#2a2a2a",
        "answer_bg":    "#0d0d0d",
        "answer_fg":    "#00ff88",
        "label_fg":     "#00ff88",
        "status_fg":    "#555555",
        "log_bg":       "#1a1a1a",
        "log_fg":       "#cccccc",
        "log_hdr_fg":   "#555555",
        "btn_bg":       "#1e1e1e",
        "btn_fg":       "#aaaaaa",
        "trig_bg":      "#00c853",
        "trig_fg":      "#000000",
        "trig_active":  "#00a040",
        "border":       "#2a2a2a",
        "toggle_lbl":   "☀  Light",
    },
    "light": {
        "bg":           "#ffffff",
        "titlebar_bg":  "#ffffff",
        "titlebar_fg":  "#111111",
        "winctrls_fg":  "#888888",
        "close_hover":  "#c0392b",
        "min_hover":    "#e8e8e8",
        "answer_bg":    "#ffffff",
        "answer_fg":    "#0057ff",
        "label_fg":     "#111111",
        "status_fg":    "#aaaaaa",
        "log_bg":       "#f7f7f7",
        "log_fg":       "#333333",
        "log_hdr_fg":   "#aaaaaa",
        "btn_bg":       "#eeeeee",
        "btn_fg":       "#333333",
        "trig_bg":      "#0057ff",
        "trig_fg":      "#ffffff",
        "trig_active":  "#0040cc",
        "border":       "#e0e0e0",
        "toggle_lbl":   "🌙  Dark",
    },
}


class QuizFrontend(tk.Tk, FileSystemEventHandler):
    def __init__(self):
        super().__init__()
        self.current_theme = "dark"
        self.current_answer = ""
        self.ghost_mode = False
        self._drag_x = 0
        self._drag_y = 0

        # Remove native title bar
        self.overrideredirect(True)
        self.geometry("460x390+60+60")
        self.attributes("-topmost", True)
        self.attributes("-alpha", 0.96)
        self.withdraw()  # start hidden

        self.build_ui()
        self.apply_theme(self.current_theme)

        # Watch answer.txt
        self.observer = Observer()
        self.observer.schedule(self, path=".", recursive=False)
        self.observer.start()

        # Global hotkeys
        keyboard.add_hotkey('9', self.toggle_visibility)
        keyboard.add_hotkey('0', self.trigger_pipeline)
        keyboard.add_hotkey('8', self.toggle_ghost)   # ← Ghost mode
        keyboard.add_hotkey('7', self.toggle_theme)   # ← Theme toggle

        print("Frontend ready. '7'=theme  '8'=ghost  '9'=show/hide  '0'=trigger")

    # ─── Build UI ─────────────────────────────────────────────────
    def build_ui(self):
        # ── Custom title bar ──
        self.titlebar = tk.Frame(self, height=34)
        self.titlebar.pack(fill="x", side="top")
        self.titlebar.pack_propagate(False)
        self.titlebar.bind("<ButtonPress-1>", self._drag_start)
        self.titlebar.bind("<B1-Motion>",      self._drag_motion)

        self.title_lbl = tk.Label(self.titlebar, text="⬡  QUIZ CRACKER",
                                  font=("Consolas", 10, "bold"), cursor="fleur")
        self.title_lbl.pack(side="left", padx=10)
        self.title_lbl.bind("<ButtonPress-1>", self._drag_start)
        self.title_lbl.bind("<B1-Motion>",      self._drag_motion)

        # Window controls (right → left order)
        self.close_btn = tk.Label(self.titlebar, text="  ✕  ",
                                  font=("Consolas", 10), cursor="hand2")
        self.close_btn.pack(side="right")
        self.close_btn.bind("<Button-1>", lambda e: self.destroy())

        self.min_wc_btn = tk.Label(self.titlebar, text="  ─  ",
                                   font=("Consolas", 10), cursor="hand2")
        self.min_wc_btn.pack(side="right")
        self.min_wc_btn.bind("<Button-1>", lambda e: self.minimize())

        # 👻 Ghost toggle button in title bar
        self.ghost_btn = tk.Button(self.titlebar, text="👻 Ghost",
                                   font=("Consolas", 8), relief="flat",
                                   cursor="hand2", width=8,
                                   bd=0, padx=4,
                                   command=self.toggle_ghost)
        self.ghost_btn.pack(side="right", padx=(0, 4), pady=5)

        # Theme toggle button
        self.theme_btn = tk.Button(self.titlebar, text="☀  Light",
                                   font=("Consolas", 8), relief="flat",
                                   cursor="hand2", width=9,
                                   bd=0, padx=4,
                                   command=self.toggle_theme)
        self.theme_btn.pack(side="right", padx=(0, 2), pady=5)

        # Accent line
        self.accent_line = tk.Frame(self, height=2)
        self.accent_line.pack(fill="x")

        # ── Answer panel ──
        self.answer_frame = tk.Frame(self, pady=10, padx=12)
        self.answer_frame.pack(fill="x")

        self.answer_header = tk.Label(self.answer_frame, text="Answer:",
                                      font=("Consolas", 10, "bold"), anchor="w")
        self.answer_header.pack(fill="x")

        self.answer_label = tk.Label(self.answer_frame, text="Waiting...",
                                     font=("Consolas", 18, "bold"),
                                     anchor="w", wraplength=430, justify="left")
        self.answer_label.pack(fill="x", pady=(2, 0))

        # ── Status bar ──
        self.status_label = tk.Label(self, text="Ready — Press '0' to trigger",
                                     font=("Consolas", 9), anchor="w")
        self.status_label.pack(fill="x", padx=12)

        # ── Separator ──
        self.sep = tk.Frame(self, height=1)
        self.sep.pack(fill="x", padx=10, pady=(6, 0))

        # ── Log terminal ──
        self.log_outer = tk.Frame(self, padx=10, pady=6)
        self.log_outer.pack(fill="both", expand=True)

        self.log_header = tk.Label(self.log_outer, text="Pipeline Logs",
                                   font=("Consolas", 9, "bold"), anchor="w")
        self.log_header.pack(fill="x")

        self.log_text = tk.Text(self.log_outer, height=7, wrap="word",
                                state="disabled", relief="flat",
                                font=("Consolas", 9), borderwidth=0,
                                highlightthickness=1)
        self.log_text.pack(fill="both", expand=True, pady=(4, 0))

        # ── Bottom buttons ──
        self.btn_frame = tk.Frame(self, padx=10, pady=8)
        self.btn_frame.pack(fill="x")

        self.trig_btn = tk.Button(self.btn_frame, text="▶  Trigger Pipeline  (0)",
                                  font=("Consolas", 10, "bold"),
                                  relief="flat", cursor="hand2",
                                  command=self.trigger_pipeline)
        self.trig_btn.pack(side="left", ipadx=8, ipady=4)

        self.hide_btn = tk.Button(self.btn_frame, text="Hide  (9)",
                                  font=("Consolas", 9),
                                  relief="flat", cursor="hand2",
                                  command=self.minimize)
        self.hide_btn.pack(side="right", ipadx=6, ipady=4)

    # ─── Drag to move ─────────────────────────────────────────────
    def _drag_start(self, event):
        self._drag_x = event.x_root - self.winfo_x()
        self._drag_y = event.y_root - self.winfo_y()

    def _drag_motion(self, event):
        self.geometry(f"+{event.x_root - self._drag_x}+{event.y_root - self._drag_y}")

    # ─── Ghost / Transparent Mode ─────────────────────────────────
    def toggle_ghost(self):
        self.ghost_mode = not self.ghost_mode
        if self.ghost_mode:
            self._enter_ghost()
            threading.Thread(target=self._call_api, daemon=True).start()
        else:
            self._exit_ghost()

    def _enter_ghost(self):
        """Show ONLY the answer text — everything else vanishes."""
        # Punch out the background with transparent colour
        self.configure(bg=TRANSPARENT_KEY)
        self.attributes("-transparentcolor", TRANSPARENT_KEY)
        self.attributes("-alpha", 1.0)

        # Hide all panels except answer frame
        self.titlebar.pack_forget()
        self.accent_line.pack_forget()
        self.status_label.pack_forget()
        self.sep.pack_forget()
        self.log_outer.pack_forget()
        self.btn_frame.pack_forget()

        # Answer frame — tight, transparent, no extra padding
        self.answer_frame.configure(bg=TRANSPARENT_KEY, pady=4, padx=8)
        self.answer_header.configure(bg=TRANSPARENT_KEY, fg=TRANSPARENT_KEY)  # invisible
        self.answer_label.configure(
            bg=TRANSPARENT_KEY,
            fg="#00ff88" if self.current_theme == "dark" else "#0057ff",
            font=("Consolas", 20, "bold"),
            wraplength=480,
            justify="left",
            anchor="w",
        )

        # Auto-size window to fit the text
        self._ghost_resize()

        # Drag ghost window by clicking the text
        self.answer_label.bind("<ButtonPress-1>", self._drag_start)
        self.answer_label.bind("<B1-Motion>",      self._drag_motion)
        self.answer_frame.bind("<ButtonPress-1>",  self._drag_start)
        self.answer_frame.bind("<B1-Motion>",       self._drag_motion)

    def _ghost_resize(self):
        """Auto-fit window height to the answer text."""
        self.update_idletasks()  # let Tk compute label height
        lbl_h = self.answer_label.winfo_reqheight()
        h = max(lbl_h + 20, 50)   # min 50px, +20 for answer_frame padding
        x = self.winfo_x()
        y = self.winfo_y()
        self.geometry(f"500x{h}+{x}+{y}")

    def _exit_ghost(self):
        """Restore full UI."""
        self.attributes("-transparentcolor", "")
        self.attributes("-alpha", 0.96)
        self.geometry("460x390+60+60")

        # Re-pack panels in order
        self.titlebar.pack(fill="x", side="top")
        self.accent_line.pack(fill="x")
        self.answer_frame.pack(fill="x")
        self.status_label.pack(fill="x", padx=12)
        self.sep.pack(fill="x", padx=10, pady=(6, 0))
        self.log_outer.pack(fill="both", expand=True)
        self.btn_frame.pack(fill="x")

        # Restore theme colours
        self.apply_theme(self.current_theme)

        # Unbind drag from answer label
        self.answer_label.unbind("<ButtonPress-1>")
        self.answer_label.unbind("<B1-Motion>")
        self.answer_frame.unbind("<ButtonPress-1>")
        self.answer_frame.unbind("<B1-Motion>")

    # ─── Theme Engine ─────────────────────────────────────────────
    def apply_theme(self, name):
        if self.ghost_mode:
            return  # don't re-theme while ghost is active
        t = THEMES[name]
        self.configure(bg=t["bg"])

        # Title bar
        self.titlebar.configure(bg=t["titlebar_bg"])
        self.title_lbl.configure(bg=t["titlebar_bg"], fg=t["titlebar_fg"])
        self.close_btn.configure(bg=t["titlebar_bg"], fg=t["winctrls_fg"])
        self.min_wc_btn.configure(bg=t["titlebar_bg"], fg=t["winctrls_fg"])
        self.theme_btn.configure(bg=t["titlebar_bg"], fg=t["winctrls_fg"],
                                 activebackground=t["min_hover"],
                                 activeforeground=t["titlebar_fg"],
                                 text=t["toggle_lbl"])
        self.ghost_btn.configure(bg=t["titlebar_bg"], fg=t["winctrls_fg"],
                                 activebackground=t["min_hover"],
                                 activeforeground=t["titlebar_fg"])
        self.accent_line.configure(bg=t["trig_bg"])

        # Hover effects
        self.close_btn.bind("<Enter>",  lambda e: self.close_btn.config(bg=t["close_hover"], fg="#fff"))
        self.close_btn.bind("<Leave>",  lambda e: self.close_btn.config(bg=t["titlebar_bg"], fg=t["winctrls_fg"]))
        self.min_wc_btn.bind("<Enter>", lambda e: self.min_wc_btn.config(bg=t["min_hover"], fg=t["titlebar_fg"]))
        self.min_wc_btn.bind("<Leave>", lambda e: self.min_wc_btn.config(bg=t["titlebar_bg"], fg=t["winctrls_fg"]))

        # Content
        self.answer_frame.configure(bg=t["answer_bg"])
        self.answer_header.configure(bg=t["answer_bg"], fg=t["label_fg"])
        self.answer_label.configure(bg=t["answer_bg"], fg=t["answer_fg"],
                                    font=("Consolas", 18, "bold"))
        self.status_label.configure(bg=t["bg"], fg=t["status_fg"])
        self.sep.configure(bg=t["border"])
        self.log_outer.configure(bg=t["bg"])
        self.log_header.configure(bg=t["bg"], fg=t["log_hdr_fg"])
        self.log_text.configure(bg=t["log_bg"], fg=t["log_fg"],
                                insertbackground=t["log_fg"],
                                highlightbackground=t["border"],
                                highlightcolor=t["trig_bg"])
        self.btn_frame.configure(bg=t["bg"])
        self.trig_btn.configure(bg=t["trig_bg"], fg=t["trig_fg"],
                                activebackground=t["trig_active"],
                                activeforeground=t["trig_fg"])
        self.hide_btn.configure(bg=t["btn_bg"], fg=t["btn_fg"],
                                activebackground=t["border"])

    def toggle_theme(self):
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        self.apply_theme(self.current_theme)

    # ─── Logging ──────────────────────────────────────────────────
    def log(self, message):
        self.log_text.config(state="normal")
        self.log_text.insert("end", f"{time.strftime('%H:%M:%S')} | {message}\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")

    # ─── Answer Polling ───────────────────────────────────────────
    def update_answer(self):
        if os.path.exists("answer.txt"):
            try:
                with open("answer.txt", "r", encoding="utf-8") as f:
                    answer = f.read().strip()
                if answer != self.current_answer:
                    self.current_answer = answer
                    self.answer_label.config(text=answer)
                    if self.ghost_mode:
                        self.after(50, self._ghost_resize)  # resize to fit new text
                    else:
                        self.log(f"🔥 New answer: {answer}")
            except:
                pass
        self.after(1000, self.update_answer)

    # ─── Visibility ───────────────────────────────────────────────
    def toggle_visibility(self):
        if self.winfo_viewable():
            self.withdraw()
        else:
            self.deiconify()
            self.lift()

    def minimize(self):
        self.withdraw()

    # ─── Pipeline Trigger ─────────────────────────────────────────
    def trigger_pipeline(self):
        if not self.ghost_mode:
            self.log("🚀 Triggering pipeline...")
            self.status_label.config(text="Pipeline running...")
        threading.Thread(target=self._call_api, daemon=True).start()

    def _call_api(self):
        try:
            resp = requests.post(f"{API_BASE}/api/trigger", timeout=5)
            if resp.status_code == 200:
                if not self.ghost_mode:
                    self.log("✅ Pipeline started via API")
                    self.after(0, lambda: self.status_label.config(
                        text="Pipeline running — wait for answer..."))
            else:
                if not self.ghost_mode:
                    self.log(f"❌ API error: {resp.status_code}")
        except Exception as e:
            if not self.ghost_mode:
                self.log(f"❌ API failed: {e}")

    # ─── Watchdog ─────────────────────────────────────────────────
    def on_modified(self, event):
        if event.src_path.endswith("answer.txt"):
            self.after(0, self.update_answer)

    def destroy(self):
        self.observer.stop()
        self.observer.join()
        super().destroy()


if __name__ == "__main__":
    app = QuizFrontend()
    app.update_answer()
    app.mainloop()
