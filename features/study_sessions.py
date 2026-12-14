import time
from datetime import date, datetime
import customtkinter as ctk

from core import database as db
from core import theme
from core.widgets import Card, format_clock, format_duration, page_title, primary_button

NO_SUBJECT = "No subject"


class SessionsPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.start_time = None    # None = timer not running
        self.timer_job = None
        self.subject_ids = {NO_SUBJECT: None}

        page_title(self, "Study Sessions")

        timer = Card(self)
        timer.pack(fill="x", padx=30, pady=(0, 16))
        self.subject_menu = ctk.CTkOptionMenu(timer, values=[NO_SUBJECT], width=240)
        self.subject_menu.pack(pady=(20, 6))
        self.time_label = ctk.CTkLabel(timer, text="00:00:00", font=(theme.FONT, 52, "bold"),
                                       text_color=theme.TEXT)
        self.time_label.pack(pady=6)
        self.button = primary_button(timer, "Start", self.toggle_timer, width=160)
        self.button.pack(pady=(6, 20))

        self.today_label = ctk.CTkLabel(self, text="", font=theme.BOLD, text_color=theme.TEXT)
        self.today_label.pack(anchor="w", padx=30)
        self.list = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.list.pack(fill="both", expand=True, padx=26, pady=(6, 20))

    def refresh(self):
        if self.start_time is None:   # keep the drop-down as is while timing
            subjects = db.query("SELECT id, name FROM subjects ORDER BY name")
            self.subject_ids = {NO_SUBJECT: None}
            self.subject_ids.update({s["name"]: s["id"] for s in subjects})
            self.subject_menu.configure(values=list(self.subject_ids))
            if self.subject_menu.get() not in self.subject_ids:
                self.subject_menu.set(NO_SUBJECT)

        today = date.today().isoformat()
        total = db.query("SELECT COALESCE(SUM(duration_seconds), 0) FROM study_sessions "
                         "WHERE started_at LIKE ?", (today + "%",))[0][0]
        self.today_label.configure(text=f"Studied today: {format_duration(total)}")

        for widget in self.list.winfo_children():
            widget.destroy()
        sessions = db.query(
            """SELECT ss.*, s.name AS subject_name, s.color AS subject_color
               FROM study_sessions ss LEFT JOIN subjects s ON s.id = ss.subject_id
               ORDER BY ss.id DESC LIMIT 50""")
        if not sessions:
            ctk.CTkLabel(self.list, text="No sessions yet.", text_color=theme.MUTED).pack(pady=30)
        for session in sessions:
            row = Card(self.list)
            row.pack(fill="x", pady=3)
            ctk.CTkFrame(row, width=12, height=12, corner_radius=6,
                         fg_color=session["subject_color"] or theme.MUTED
                         ).pack(side="left", padx=(16, 8), pady=14)
            ctk.CTkLabel(row, text=session["subject_name"] or NO_SUBJECT, font=theme.BOLD,
                         text_color=theme.TEXT).pack(side="left")
            ctk.CTkLabel(row, text=format_duration(session["duration_seconds"]), font=theme.BOLD,
                         text_color=theme.PRIMARY).pack(side="right", padx=16)
            ctk.CTkLabel(row, text=session["started_at"], font=theme.SMALL,
                         text_color=theme.MUTED).pack(side="right", padx=8)

    def toggle_timer(self):
        if self.start_time is None:
            self.start_time = time.time()
            self.subject_menu.configure(state="disabled")
            self.button.configure(text="Stop & save", fg_color=theme.DANGER, hover_color="#B91C1C")
            self.tick()
        else:
            self.stop_timer()

    def tick(self):
        self.time_label.configure(text=format_clock(int(time.time() - self.start_time)))
        self.timer_job = self.after(500, self.tick)

    def stop_timer(self):
        self.after_cancel(self.timer_job)
        seconds = int(time.time() - self.start_time)
        if seconds > 0:
            db.execute(
                "INSERT INTO study_sessions (subject_id, started_at, duration_seconds) VALUES (?,?,?)",
                (self.subject_ids.get(self.subject_menu.get()),
                 datetime.fromtimestamp(self.start_time).strftime("%Y-%m-%d %H:%M"), seconds))
        self.start_time = None
        self.time_label.configure(text="00:00:00")
        self.subject_menu.configure(state="normal")
        self.button.configure(text="Start", fg_color=theme.PRIMARY, hover_color=theme.PRIMARY_HOVER)
        self.refresh()
