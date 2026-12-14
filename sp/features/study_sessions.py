import time
from datetime import date, datetime
from tkinter import ttk

from core import database as db
from core import theme
from core.widgets import Page, Table, format_clock, format_duration, show_errors

NO_SUBJECT = "No subject"


class SessionsPage(Page):                          # Lab 6: inheritance
    title = "Study Sessions"

    def __init__(self, parent):
        super().__init__(parent)
        self.start_time: float | None = None       # None = timer is not running
        self.timer_job = None
        self.subject_ids: dict[str, int | None] = {NO_SUBJECT: None}

        timer = ttk.Frame(self, style="Card.TFrame", padding=20)
        timer.pack(fill="x")
        self.subject_box = ttk.Combobox(timer, values=[NO_SUBJECT], state="readonly", width=28)
        self.subject_box.set(NO_SUBJECT)
        self.subject_box.pack()
        self.time_label = ttk.Label(timer, text="00:00:00", style="Card.TLabel", font=(theme.FONT, 40, "bold"))
        self.time_label.pack(pady=8)
        self.button = ttk.Button(timer, text="Start", style="Accent.TButton", command=self.toggle_timer)
        self.button.pack()

        self.today_label = ttk.Label(self, text="", font=theme.BOLD)
        self.today_label.pack(anchor="w", pady=(14, 4))
        self.table = Table(self, {"Started": 160, "Subject": 220, "Duration": 120})
        self.table.pack(fill="both", expand=True)

    def refresh(self) -> None:
        if self.start_time is None:                # keep the drop-down as is while timing
            subjects = db.query("SELECT id, name FROM subjects ORDER BY name")
            self.subject_ids = {NO_SUBJECT: None}
            self.subject_ids.update({s["name"]: s["id"] for s in subjects})
            self.subject_box.configure(values=list(self.subject_ids))
            if self.subject_box.get() not in self.subject_ids:
                self.subject_box.set(NO_SUBJECT)

        today = date.today().isoformat()
        total = db.scalar("SELECT COALESCE(SUM(duration_seconds), 0) FROM study_sessions "
                          "WHERE started_at LIKE ?", (today + "%",))
        self.today_label.configure(text=f"Studied today: {format_duration(total)}")

        self.table.clear()
        sessions = db.query(
            """SELECT ss.*, s.name AS subject_name, s.color AS subject_color
               FROM study_sessions ss LEFT JOIN subjects s ON s.id = ss.subject_id
               ORDER BY ss.id DESC LIMIT 50""")
        for session in sessions:
            self.table.add(session["id"],
                           (session["started_at"], session["subject_name"] or NO_SUBJECT,
                            format_duration(session["duration_seconds"])),
                           session["subject_color"])

    def toggle_timer(self) -> None:
        if self.start_time is None:
            self.start_time = time.time()
            self.subject_box.configure(state="disabled")
            self.button.configure(text="Stop & save")
            self.tick()
        else:
            self.stop_timer()

    def tick(self) -> None:
        self.time_label.configure(text=format_clock(int(time.time() - self.start_time)))
        self.timer_job = self.after(500, self.tick)     # Lab 5: callback - runs again in 0.5 s

    @show_errors                                   # Lab 5: decorator
    def stop_timer(self) -> None:
        self.after_cancel(self.timer_job)
        seconds = int(time.time() - self.start_time)
        if seconds > 0:
            started = datetime.fromtimestamp(self.start_time).strftime("%Y-%m-%d %H:%M")
            db.execute("INSERT INTO study_sessions (subject_id, started_at, duration_seconds) VALUES (?,?,?)",
                       (self.subject_ids.get(self.subject_box.get()), started, seconds))
        self.start_time = None
        self.time_label.configure(text="00:00:00")
        self.subject_box.configure(state="readonly")
        self.button.configure(text="Start")
        self.refresh()
