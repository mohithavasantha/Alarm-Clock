import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import time
from datetime import datetime
import threading

class ClockApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Python Desktop Clock Suite")
        
        # 🟢 FOR FULL SCREEN: Automatically maximizes the window on launch
        self.state('zoomed') 

        # Theme Database (Light vs Dark hex maps)
        self.themes = {
            "dark": {
                "bg": "#000000", "sidebar_bg": "#0b0b0b", "card_bg": "#1c1c1e",
                "text": "#ffffff", "subtext": "#888888", "accent": "#34c759", "card_text": "#ffffff"
            },
            "light": {
                "bg": "#f2f2f7", "sidebar_bg": "#e5e5ea", "card_bg": "#ffffff",
                "text": "#000000", "subtext": "#636366", "accent": "#007aff", "card_text": "#000000"
            }
        }
        self.current_theme = "dark" 

        # Top Bar Container
        self.top_bar = tk.Frame(self, height=55)
        self.top_bar.pack(side="top", fill="x")
        self.top_bar.pack_propagate(False)

        # Theme Toggle Switch inside Header Control bar
        self.theme_btn = tk.Button(
            self.top_bar, text="☀️ Light Mode", font=("Arial", 10, "bold"),
            bd=0, relief="flat", padx=10, cursor="hand2", command=self.switch_theme
        )
        self.theme_btn.pack(side="left", padx=20, pady=10)

        # Menu Collapse Button 
        self.sidebar_visible = True
        self.menu_btn = tk.Button(
            self.top_bar, text="☰ Menu", font=("Arial", 11, "bold"),
            bd=0, relief="flat", padx=15, pady=6, cursor="hand2", command=self.toggle_sidebar
        )
        self.menu_btn.pack(side="right", padx=20, pady=10)

        # Main Layout Workspace Frame
        self.workspace = tk.Frame(self)
        self.workspace.pack(side="top", fill="both", expand=True)

        self.sidebar = tk.Frame(self.workspace, width=220) # Slightly widened for full-screen layout balance
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.container = tk.Frame(self.workspace)
        self.container.pack(side="right", fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        # Initialize Panels
        self.frames = {}
        for F in (AlarmFrame, WorldClockFrame, StopwatchFrame, TimerFrame):
            frame = F(parent=self.container, controller=self)
            self.frames[F.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.sidebar_buttons = []
        self.create_sidebar_buttons()
        self.apply_theme_colors() 
        self.show_frame("AlarmFrame")

    def create_sidebar_buttons(self):
        tabs = [
            ("⏰ Alarm", "AlarmFrame"),
            ("🌐 World Clock", "WorldClockFrame"),
            ("⏱️ Stopwatch", "StopwatchFrame"),
            ("⏳ Timer", "TimerFrame")
        ]
        for text, frame_name in tabs:
            btn = tk.Button(
                self.sidebar, text=text, font=("Arial", 14), bd=0,
                relief="flat", anchor="w", padx=30, height=2, cursor="hand2",
                command=lambda f=frame_name: self.show_frame(f)
            )
            btn.pack(fill="x", pady=4)
            self.sidebar_buttons.append(btn)

    def switch_theme(self):
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        lbl = "🌙 Dark Mode" if self.current_theme == "light" else "☀️ Light Mode"
        self.theme_btn.configure(text=lbl)
        self.apply_theme_colors()

    def apply_theme_colors(self):
        c = self.themes[self.current_theme]
        
        style = ttk.Style()
        style.theme_use('default')
        style.configure("TSpinbox", fieldbackground=c["card_bg"], background=c["bg"], foreground=c["text"], arrowcolor=c["text"])

        self.configure(bg=c["bg"])
        self.top_bar.configure(bg=c["sidebar_bg"])
        self.sidebar.configure(bg=c["sidebar_bg"])
        self.container.configure(bg=c["bg"])
        self.workspace.configure(bg=c["bg"])

        self.theme_btn.configure(bg=c["card_bg"], fg=c["text"], activebackground=c["bg"], activeforeground=c["text"])
        self.menu_btn.configure(bg=c["card_bg"], fg=c["accent"], activebackground=c["bg"], activeforeground=c["accent"])

        for btn in self.sidebar_buttons:
            btn.configure(bg=c["sidebar_bg"], fg=c["subtext"], activebackground=c["card_bg"], activeforeground=c["text"])

        for frame in self.frames.values():
            frame.refresh_theme(c)

    def toggle_sidebar(self):
        if self.sidebar_visible:
            self.sidebar.pack_forget()
            self.sidebar_visible = False
        else:
            self.sidebar.pack(side="left", fill="y")
            self.container.pack_forget()
            self.container.pack(side="right", fill="both", expand=True)
            self.sidebar_visible = True

    def show_frame(self, frame_name):
        self.frames[frame_name].tkraise()


class AlarmFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.alarms_list = []

        self.title_lbl = tk.Label(self, text="Edit Alarm", font=("Arial", 32, "bold"))
        self.title_lbl.pack(anchor="w", padx=50, pady=(40, 10))

        self.form_card = tk.Frame(self, padx=25, pady=25)
        self.form_card.pack(fill="x", padx=50, pady=10)

        picker_frame = tk.Frame(self.form_card)
        picker_frame.pack(pady=5)

        self.hour_spin = ttk.Spinbox(picker_frame, from_=1, to=12, width=3, font=("Arial", 28, "bold"), justify="center", format="%02.0f")
        self.hour_spin.set("07")
        self.hour_spin.grid(row=0, column=0, padx=5)

        self.divider1 = tk.Label(picker_frame, text=":", font=("Arial", 28))
        self.divider1.grid(row=0, column=1)

        self.min_spin = ttk.Spinbox(picker_frame, from_=0, to=59, width=3, font=("Arial", 28, "bold"), justify="center", format="%02.0f")
        self.min_spin.set("30")
        self.min_spin.grid(row=0, column=2, padx=5)

        self.divider2 = tk.Label(picker_frame, text=":", font=("Arial", 28))
        self.divider2.grid(row=0, column=3)

        self.ampm_spin = ttk.Spinbox(picker_frame, values=("AM", "PM"), width=4, font=("Arial", 24, "bold"), justify="center")
        self.ampm_spin.set("AM")
        self.ampm_spin.grid(row=0, column=4, padx=8)

        self.lbl_frame = tk.Frame(self.form_card)
        self.lbl_frame.pack(fill="x", pady=15)
        self.label_tag = tk.Label(self.lbl_frame, text="✏️ Label:", font=("Arial", 14))
        self.label_tag.pack(side="left", padx=5)
        
        self.desc_entry = tk.Entry(self.lbl_frame, font=("Arial", 14), bd=1, relief="solid")
        self.desc_entry.insert(0, "Good morning")
        self.desc_entry.pack(side="left", fill="x", expand=True, padx=15)

        self.save_btn = tk.Button(self.form_card, text="➕ Add Alarm to List", font=("Arial", 13, "bold"), bd=0, relief="flat", pady=8, command=self.add_new_alarm_item)
        self.save_btn.pack(fill="x", padx=5)

        self.list_container = tk.Canvas(self, bd=0, highlightthickness=0)
        self.list_container.pack(fill="both", expand=True, padx=50, pady=20)

        self.scroll_layout = tk.Frame(self.list_container)
        self.list_container.create_window((0,0), window=self.scroll_layout, anchor="nw")

        threading.Thread(target=self.live_alarm_engine, daemon=True).start()

    def add_new_alarm_item(self):
        h = int(self.hour_spin.get())
        m = int(self.min_spin.get())
        period = self.ampm_spin.get()
        tag = self.desc_entry.get().strip()

        raw_h = h
        if period == "PM" and h != 12: raw_h += 12
        if period == "AM" and h == 12: raw_h = 0
        timestamp_str = f"{raw_h:02d}:{m:02d}:00"

        alarm_data = {
            "id": time.time(), "time_display": f"{h:02d}:{m:02d} {period}",
            "timestamp": timestamp_str, "label": tag, "active": True
        }
        self.alarms_list.append(alarm_data)
        self.render_active_alarm_list()

    def delete_selected_alarm(self, alarm_id):
        self.alarms_list = [a for a in self.alarms_list if a["id"] != alarm_id]
        self.render_active_alarm_list()

    def render_active_alarm_list(self):
        for widget in self.scroll_layout.winfo_children():
            widget.destroy()

        c = self.controller.themes[self.controller.current_theme]

        if not self.alarms_list:
            empty_lbl = tk.Label(self.scroll_layout, text="No scheduled active alarms set", font=("Arial", 14, "italic"), bg=c["bg"], fg=c["subtext"])
            empty_lbl.pack(pady=20)
            return

        for a in self.alarms_list:
            card = tk.Frame(self.scroll_layout, bg=c["card_bg"], width=700, height=75)
            card.pack(fill="x", pady=6)
            card.pack_propagate(False)

            txt_frame = tk.Frame(card, bg=c["card_bg"])
            txt_frame.pack(side="left", padx=20, pady=10)

            tk.Label(txt_frame, text=a["time_display"], font=("Arial", 22, "bold"), bg=c["card_bg"], fg=c["card_text"]).pack(anchor="w")
            tk.Label(txt_frame, text=a["label"], font=("Arial", 12), bg=c["card_bg"], fg=c["subtext"]).pack(anchor="w")

            tk.Button(
                card, text="🗑", font=("Arial", 18), bg=c["card_bg"], fg="#ff453a",
                activebackground=c["card_bg"], bd=0, cursor="hand2", command=lambda aid=a["id"]: self.delete_selected_alarm(aid)
            ).pack(side="right", padx=20)

    def live_alarm_engine(self):
        while True:
            current = datetime.now().strftime("%H:%M:%S")
            for alarm in self.alarms_list:
                if alarm["active"] and alarm["timestamp"] == current:
                    alarm["active"] = False 
                    messagebox.showinfo("Alarm Trigger", f"⏰ {alarm['label']} ({alarm['time_display']})")
                    self.render_active_alarm_list()
            time.sleep(1)

    def refresh_theme(self, c):
        self.configure(bg=c["bg"])
        self.title_lbl.configure(bg=c["bg"], fg=c["text"])
        self.form_card.configure(bg=c["card_bg"])
        self.divider1.configure(bg=c["card_bg"], fg=c["text"])
        self.divider2.configure(bg=c["card_bg"], fg=c["text"])
        self.lbl_frame.configure(bg=c["card_bg"])
        self.label_tag.configure(bg=c["card_bg"], fg=c["text"])
        self.desc_entry.configure(bg=c["bg"], fg=c["text"], insertbackground=c["text"])
        self.save_btn.configure(bg=c["accent"], fg="#ffffff")
        self.list_container.configure(bg=c["bg"])
        self.scroll_layout.configure(bg=c["bg"])
        self.render_active_alarm_list()


class WorldClockFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.title_lbl = tk.Label(self, text="World Clock", font=("Arial", 32, "bold"))
        self.title_lbl.pack(anchor="w", padx=50, pady=(40, 10))
        
        self.clock_lbl = tk.Label(self, text="00:00:00 AM", font=("Arial", 64, "bold"))
        self.clock_lbl.pack(pady=60)

        self.date_lbl = tk.Label(self, text="Local time data", font=("Arial", 18))
        self.date_lbl.pack(pady=5)
        self.update_clock_loop()

    def update_clock_loop(self):
        now = datetime.now()
        self.clock_lbl.configure(text=now.strftime("%I:%M:%S %p"))
        self.date_lbl.configure(text=f"Local Time • {now.strftime('%A, %d %B %Y')}")
        self.after(1000, self.update_clock_loop)

    def refresh_theme(self, c):
        self.configure(bg=c["bg"])
        self.title_lbl.configure(bg=c["bg"], fg=c["text"])
        self.clock_lbl.configure(bg=c["bg"], fg=c["text"])
        self.date_lbl.configure(bg=c["bg"], fg=c["subtext"])


class StopwatchFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.title_lbl = tk.Label(self, text="Stopwatch", font=("Arial", 32, "bold"))
        self.title_lbl.pack(anchor="w", padx=50, pady=(40, 10))

        self.time_display = tk.Label(self, text="00:00.00", font=("Arial", 72, "bold"))
        self.time_display.pack(pady=60)

        self.running = False
        self.elapsed = 0.0

        btn_pane = tk.Frame(self)
        btn_pane.pack(pady=20)

        self.start_btn = tk.Button(btn_pane, text="▶ Start", font=("Arial", 16, "bold"), width=15, bd=0, pady=8, command=self.toggle_state)
        self.start_btn.grid(row=0, column=0, padx=20)

        self.reset_btn = tk.Button(btn_pane, text="🔄 Reset", font=("Arial", 16, "bold"), width=15, bd=0, pady=8, command=self.reset_state)
        self.reset_btn.grid(row=0, column=1, padx=20)

    def toggle_state(self):
        if self.running:
            self.running = False
            self.start_btn.configure(text="▶ Start")
        else:
            self.running = True
            self.start_btn.configure(text="⏸ Pause")
            self.runtime_update()

    def reset_state(self):
        self.running = False
        self.elapsed = 0.0
        self.time_display.configure(text="00:00.00")
        self.start_btn.configure(text="▶ Start")

    def runtime_update(self):
        if self.running:
            self.elapsed += 0.05
            m = int(self.elapsed // 60)
            s = int(self.elapsed % 60)
            ms = int((self.elapsed % 1) * 100)
            self.time_display.configure(text=f"{m:02d}:{s:02d}.{ms:02d}")
            self.after(50, self.runtime_update)

    def refresh_theme(self, c):
        self.configure(bg=c["bg"])
        self.title_lbl.configure(bg=c["bg"], fg=c["text"])
        self.time_display.configure(bg=c["bg"], fg=c["text"])
        self.start_btn.master.configure(bg=c["bg"])
        self.start_btn.configure(bg=c["card_bg"], fg=c["accent"])
        self.reset_btn.configure(bg=c["card_bg"], fg=c["subtext"])


class TimerFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        
        header_frame = tk.Frame(self)
        header_frame.pack(fill="x", padx=50, pady=(40, 15))
        
        self.title_lbl = tk.Label(header_frame, text="Add New Timer", font=("Arial", 32, "bold"))
        self.title_lbl.pack(side="left")
        
        self.delete_btn = tk.Button(header_frame, text="🗑", font=("Arial", 24), bd=0, cursor="hand2", command=self.clear_timer_setup)
        self.delete_btn.pack(side="right", padx=10)

        self.form_card = tk.Frame(self, padx=25, pady=25)
        self.form_card.pack(fill="x", padx=50, pady=10)

        picker_frame = tk.Frame(self.form_card)
        picker_frame.pack(pady=5)

        self.h_spin = ttk.Spinbox(picker_frame, from_=0, to=23, width=3, font=("Arial", 28, "bold"), justify="center", format="%02.0f", command=self.sync_display_to_picker)
        self.h_spin.set("00")
        self.h_spin.grid(row=0, column=0, padx=5)

        self.div1 = tk.Label(picker_frame, text=":", font=("Arial", 28))
        self.div1.grid(row=0, column=1)

        self.m_spin = ttk.Spinbox(picker_frame, from_=0, to=59, width=3, font=("Arial", 28, "bold"), justify="center", format="%02.0f", command=self.sync_display_to_picker)
        self.m_spin.set("04")
        self.m_spin.grid(row=0, column=2, padx=5)

        self.div2 = tk.Label(picker_frame, text=":", font=("Arial", 28))
        self.div2.grid(row=0, column=3)

        self.s_spin = ttk.Spinbox(picker_frame, from_=0, to=59, width=3, font=("Arial", 28, "bold"), justify="center", format="%02.0f", command=self.sync_display_to_picker)
        self.s_spin.set("00")
        self.s_spin.grid(row=0, column=4, padx=5)

        self.h_spin.bind("<KeyRelease>", lambda e: self.sync_display_to_picker())
        self.m_spin.bind("<KeyRelease>", lambda e: self.sync_display_to_picker())
        self.s_spin.bind("<KeyRelease>", lambda e: self.sync_display_to_picker())

        self.lbl_frame = tk.Frame(self.form_card)
        self.lbl_frame.pack(fill="x", pady=15)
        self.name_tag = tk.Label(self.lbl_frame, text="✏️ Timer Name:", font=("Arial", 14))
        self.name_tag.pack(side="left", padx=5)
        
        self.name_entry = tk.Entry(self.lbl_frame, font=("Arial", 14), bd=1, relief="solid")
        self.name_entry.insert(0, "Timer (1)")
        self.name_entry.pack(side="left", fill="x", expand=True, padx=15)

        self.time_display = tk.Label(self, text="00:04:00", font=("Arial", 64, "bold"))
        self.time_display.pack(pady=30)

        control_pane = tk.Frame(self)
        control_pane.pack(pady=10)

        self.start_btn = tk.Button(control_pane, text="▶ Start", font=("Arial", 14, "bold"), width=20, bd=0, pady=8, command=self.toggle_timer)
        self.start_btn.grid(row=0, column=0, padx=8)

        self.remaining_seconds = 240
        self.timer_running = False

    def sync_display_to_picker(self):
        if self.timer_running:
            return
        try:
            h = int(self.h_spin.get() or 0)
            m = int(self.m_spin.get() or 0)
            s = int(self.s_spin.get() or 0)
            self.remaining_seconds = (h * 3600) + (m * 60) + s
            self.time_display.configure(text=f"{h:02d}:{m:02d}:{s:02d}")
        except ValueError:
            pass

    def clear_timer_setup(self):
        self.timer_running = False
        self.remaining_seconds = 0
        self.h_spin.set("00")
        self.m_spin.set("00")
        self.s_spin.set("00")
        self.time_display.configure(text="00:00:00")
        self.start_btn.configure(text="▶ Start")
        messagebox.showinfo("Timer Wiped", "Countdown adjustments have been completely cleared.")

    def toggle_timer(self):
        if self.timer_running:
            self.timer_running = False
            self.start_btn.configure(text="▶ Start")
        else:
            self.sync_display_to_picker()
            if self.remaining_seconds > 0:
                self.timer_running = True
                self.start_btn.configure(text="⏸ Pause")
                self.countdown_loop()

    def countdown_loop(self):
        if self.timer_running and self.remaining_seconds > 0:
            self.remaining_seconds -= 1
            h = self.remaining_seconds // 3600
            m = (self.remaining_seconds % 3600) // 60
            s = self.remaining_seconds % 60
            self.time_display.configure(text=f"{h:02d}:{m:02d}:{s:02d}")
            self.after(1000, self.countdown_loop)
        elif self.remaining_seconds == 0 and self.timer_running:
            self.timer_running = False
            self.start_btn.configure(text="▶ Start")
            messagebox.showinfo("Timer Done", f"⌛ {self.name_entry.get()} finished!")

    def refresh_theme(self, c):
        self.configure(bg=c["bg"])
        self.title_lbl.master.configure(bg=c["bg"])
        self.title_lbl.configure(bg=c["bg"], fg=c["text"])
        self.delete_btn.configure(bg=c["bg"], fg="#ff453a", activebackground=c["bg"])
        self.form_card.configure(bg=c["card_bg"])
        self.form_card.master.configure(bg=c["bg"])
        self.div1.configure(bg=c["card_bg"], fg=c["text"])
        self.div2.configure(bg=c["card_bg"], fg=c["text"])
        self.lbl_frame.configure(bg=c["card_bg"])
        self.name_tag.configure(bg=c["card_bg"], fg=c["text"])
        self.name_entry.configure(bg=c["bg"], fg=c["text"], insertbackground=c["text"])
        self.time_display.configure(bg=c["bg"], fg=c["text"])
        self.start_btn.master.configure(bg=c["bg"])
        self.start_btn.configure(bg=c["card_bg"], fg=c["accent"])


if __name__ == "__main__":
    app = ClockApp()
    app.mainloop()
    