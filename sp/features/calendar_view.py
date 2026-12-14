import calendar
import tkinter as tk
from datetime import date
from tkinter import ttk

from core import database as db
from core import theme
from core.widgets import Page

FIRST_WEEKDAY = calendar.MONDAY    # use calendar.SATURDAY if you prefer


class CalendarPage(Page):                          # Lab 6: inheritance
    title = "Calendar"

    def __init__(self, parent):
        super().__init__(parent)
        self.year, self.month = date.today().year, date.today().month
        self.grid_frame: ttk.Frame | None = None

        nav = ttk.Frame(self)
        nav.pack(fill="x")
        # Lab 5: closures - each button remembers its own step (-1 or +1)
        ttk.Button(nav, text="<", width=3, command=lambda: self.change_month(-1)).pack(side="left")
        self.month_label = ttk.Label(nav, text="", width=20, anchor="center", font=theme.HEADING)
        self.month_label.pack(side="left")
        ttk.Button(nav, text=">", width=3, command=lambda: self.change_month(1)).pack(side="left")
        ttk.Button(nav, text="Today", command=self.go_today).pack(side="left", padx=10)

        self.body = ttk.Frame(self)
        self.body.pack(fill="both", expand=True, pady=(10, 0))

    def change_month(self, step: int) -> None:
        months = self.year * 12 + (self.month - 1) + step
        self.year, self.month = months // 12, months % 12 + 1
        self.refresh()

    def go_today(self) -> None:
        self.year, self.month = date.today().year, date.today().month
        self.refresh()

    def refresh(self) -> None:
        self.month_label.configure(text=f"{calendar.month_name[self.month]} {self.year}")

        # Tasks of this month, grouped by day number
        tasks = db.query(
            """SELECT t.*, s.color AS subject_color
               FROM tasks t LEFT JOIN subjects s ON s.id = t.subject_id
               WHERE t.due_date LIKE ? ORDER BY t.is_done""",
            (f"{self.year:04d}-{self.month:02d}-%",))
        tasks_by_day: dict[int, list] = {}
        for task in tasks:
            tasks_by_day.setdefault(int(task["due_date"][8:10]), []).append(task)

        # Draw a fresh grid
        if self.grid_frame is not None:
            self.grid_frame.destroy()
        self.grid_frame = ttk.Frame(self.body)
        self.grid_frame.pack(fill="both", expand=True)

        cal = calendar.Calendar(FIRST_WEEKDAY)
        for col, weekday in enumerate(cal.iterweekdays()):
            self.grid_frame.columnconfigure(col, weight=1, uniform="day")
            ttk.Label(self.grid_frame, text=calendar.day_abbr[weekday],
                      style="Muted.TLabel").grid(row=0, column=col, pady=(0, 4))
        for row, week in enumerate(cal.monthdayscalendar(self.year, self.month), start=1):
            self.grid_frame.rowconfigure(row, weight=1, uniform="week")
            for col, day in enumerate(week):
                if day:
                    self.draw_day(row, col, day, tasks_by_day.get(day, []))

    def draw_day(self, row: int, col: int, day: int, tasks: list) -> None:
        is_today = date(self.year, self.month, day) == date.today()
        cell = tk.Frame(self.grid_frame, bg=theme.CARD,
                        highlightthickness=2 if is_today else 1,
                        highlightbackground=theme.PRIMARY if is_today else theme.BORDER)
        cell.grid(row=row, column=col, sticky="nsew", padx=2, pady=2)
        tk.Label(cell, text=str(day), bg=theme.CARD, fg=theme.TEXT, font=theme.SMALL).pack(anchor="w", padx=4)
        for task in tasks[:3]:
            tk.Label(cell, text=task["title"][:14], bg=task["subject_color"] or theme.MUTED, fg="white",
                     font=(theme.FONT, 8), anchor="w").pack(fill="x", padx=3, pady=1)
        if len(tasks) > 3:
            tk.Label(cell, text=f"+{len(tasks) - 3} more", bg=theme.CARD, fg=theme.MUTED,
                     font=(theme.FONT, 8)).pack(anchor="w", padx=4)
