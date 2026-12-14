import calendar
from datetime import date
import customtkinter as ctk

from core import database as db
from core import theme
from core.widgets import link_button, page_title

FIRST_WEEKDAY = calendar.MONDAY   # use calendar.SATURDAY if you prefer


class CalendarPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.year = date.today().year
        self.month = date.today().month
        self.grid_frame = None

        page_title(self, "Calendar")
        nav = ctk.CTkFrame(self, fg_color="transparent")
        nav.pack(fill="x", padx=30)
        link_button(nav, "<", lambda: self.change_month(-1), width=36).pack(side="left")
        self.month_label = ctk.CTkLabel(nav, text="", width=170, font=theme.HEADING, text_color=theme.TEXT)
        self.month_label.pack(side="left")
        link_button(nav, ">", lambda: self.change_month(1), width=36).pack(side="left")
        link_button(nav, "Today", self.go_today).pack(side="left", padx=10)

        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=30, pady=(10, 20))

    def change_month(self, step):
        months = self.year * 12 + (self.month - 1) + step
        self.year, self.month = months // 12, months % 12 + 1
        self.refresh()

    def go_today(self):
        self.year, self.month = date.today().year, date.today().month
        self.refresh()

    def refresh(self):
        self.month_label.configure(text=f"{calendar.month_name[self.month]} {self.year}")

        # Tasks of this month, grouped by day number
        tasks = db.query(
            """SELECT t.*, s.color AS subject_color
               FROM tasks t LEFT JOIN subjects s ON s.id = t.subject_id
               WHERE t.due_date LIKE ? ORDER BY t.is_done""",
            (f"{self.year:04d}-{self.month:02d}-%",))
        tasks_by_day = {}
        for task in tasks:
            tasks_by_day.setdefault(int(task["due_date"][8:10]), []).append(task)

        # Draw a fresh grid
        if self.grid_frame:
            self.grid_frame.destroy()
        self.grid_frame = ctk.CTkFrame(self.body, fg_color="transparent")
        self.grid_frame.pack(fill="both", expand=True)

        cal = calendar.Calendar(FIRST_WEEKDAY)
        for col, weekday in enumerate(cal.iterweekdays()):
            self.grid_frame.grid_columnconfigure(col, weight=1, uniform="day")
            ctk.CTkLabel(self.grid_frame, text=calendar.day_abbr[weekday], font=theme.SMALL,
                         text_color=theme.MUTED).grid(row=0, column=col, pady=(0, 4))

        for row, week in enumerate(cal.monthdayscalendar(self.year, self.month), start=1):
            self.grid_frame.grid_rowconfigure(row, weight=1, uniform="week")
            for col, day in enumerate(week):
                if day:
                    self.draw_day(row, col, day, tasks_by_day.get(day, []))

    def draw_day(self, row, col, day, tasks):
        is_today = date(self.year, self.month, day) == date.today()
        cell = ctk.CTkFrame(self.grid_frame, corner_radius=8, fg_color=theme.CARD,
                            border_width=2 if is_today else 1,
                            border_color=theme.PRIMARY if is_today else theme.BORDER)
        cell.grid(row=row, column=col, sticky="nsew", padx=2, pady=2)
        ctk.CTkLabel(cell, text=str(day), font=theme.SMALL, text_color=theme.TEXT).pack(
            anchor="w", padx=6, pady=(4, 0))
        for task in tasks[:3]:
            ctk.CTkLabel(cell, text=task["title"][:16], height=18, anchor="w", corner_radius=4,
                         font=(theme.FONT, 10), text_color="white",
                         fg_color=task["subject_color"] or theme.MUTED).pack(fill="x", padx=4, pady=1)
        if len(tasks) > 3:
            ctk.CTkLabel(cell, text=f"+{len(tasks) - 3} more", font=(theme.FONT, 10),
                         text_color=theme.MUTED).pack(anchor="w", padx=6)
