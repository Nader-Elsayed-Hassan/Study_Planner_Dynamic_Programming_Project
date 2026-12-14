from datetime import date, timedelta
from tkinter import BooleanVar
import customtkinter as ctk

from core import database as db
from core import theme
from core.widgets import Card, StatCard, format_duration, page_title


def one(sql, params=()):
    """Run a query that returns a single number."""
    return db.query(sql, params)[0][0]


class DashboardPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        page_title(self, "Dashboard")

        # Four stat cards
        stats = ctk.CTkFrame(self, fg_color="transparent")
        stats.pack(fill="x", padx=30)
        self.cards = {}
        for col, (key, title, color) in enumerate([
                ("subjects", "Subjects", theme.PRIMARY),
                ("pending", "Pending tasks", "#F59E0B"),
                ("completed", "Completed tasks", theme.SUCCESS),
                ("today", "Studied today", "#0EA5E9")]):
            stats.grid_columnconfigure(col, weight=1, uniform="stat")
            self.cards[key] = StatCard(stats, title, color)
            self.cards[key].grid(row=0, column=col, sticky="nsew", padx=6)

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=30, pady=16)
        body.grid_columnconfigure(0, weight=1)
        body.grid_rowconfigure(0, weight=1)

        # Left: today's tasks
        today_card = Card(body)
        today_card.grid(row=0, column=0, sticky="nsew", padx=(6, 8))
        self.today_title = ctk.CTkLabel(today_card, text="Today's tasks", font=theme.HEADING,
                                        text_color=theme.TEXT)
        self.today_title.pack(anchor="w", padx=16, pady=(14, 4))
        self.today_list = ctk.CTkScrollableFrame(today_card, fg_color="transparent")
        self.today_list.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # Right: progress
        progress = Card(body, width=300)
        progress.grid(row=0, column=1, sticky="ns", padx=(8, 6))
        progress.pack_propagate(False)
        ctk.CTkLabel(progress, text="Progress", font=theme.HEADING, text_color=theme.TEXT).pack(
            anchor="w", padx=16, pady=(14, 8))
        self.bar = ctk.CTkProgressBar(progress, progress_color=theme.SUCCESS)
        self.bar.pack(fill="x", padx=16)
        self.bar_text = ctk.CTkLabel(progress, text="", font=theme.SMALL, text_color=theme.MUTED)
        self.bar_text.pack(anchor="w", padx=16, pady=(6, 16))
        ctk.CTkLabel(progress, text="Study time", font=theme.BOLD, text_color=theme.TEXT).pack(
            anchor="w", padx=16)
        self.study_text = ctk.CTkLabel(progress, text="", font=theme.SMALL, text_color=theme.MUTED,
                                       justify="left")
        self.study_text.pack(anchor="w", padx=16, pady=(4, 0))

    def refresh(self):
        today = date.today().isoformat()
        week_start = (date.today() - timedelta(days=6)).isoformat()

        pending = one("SELECT COUNT(*) FROM tasks WHERE is_done = 0")
        completed = one("SELECT COUNT(*) FROM tasks WHERE is_done = 1")
        overdue = one("SELECT COUNT(*) FROM tasks WHERE is_done = 0 AND due_date < ?", (today,))
        study = "SELECT COALESCE(SUM(duration_seconds), 0) FROM study_sessions"
        studied_today = one(study + " WHERE started_at LIKE ?", (today + "%",))
        studied_week = one(study + " WHERE started_at >= ?", (week_start,))
        studied_all = one(study)

        self.cards["subjects"].set(one("SELECT COUNT(*) FROM subjects"))
        self.cards["pending"].set(pending)
        self.cards["completed"].set(completed)
        self.cards["today"].set(format_duration(studied_today))

        total = pending + completed
        self.bar.set(completed / total if total else 0)
        self.bar_text.configure(text=f"{completed} of {total} tasks completed")
        self.study_text.configure(text=f"Today: {format_duration(studied_today)}\n"
                                       f"Last 7 days: {format_duration(studied_week)}\n"
                                       f"All time: {format_duration(studied_all)}")

        self.today_title.configure(text="Today's tasks" + (f"  ·  {overdue} overdue" if overdue else ""))
        for widget in self.today_list.winfo_children():
            widget.destroy()
        tasks = db.query(
            """SELECT t.*, s.name AS subject_name, s.color AS subject_color
               FROM tasks t LEFT JOIN subjects s ON s.id = t.subject_id
               WHERE t.due_date = ? ORDER BY t.is_done""", (today,))
        if not tasks:
            ctk.CTkLabel(self.today_list, text="Nothing due today.", text_color=theme.MUTED).pack(pady=30)
        for task in tasks:
            done = bool(task["is_done"])
            row = ctk.CTkFrame(self.today_list, fg_color="transparent")
            row.pack(fill="x", pady=3)
            done_var = BooleanVar(value=done)
            ctk.CTkCheckBox(row, text="", variable=done_var, width=24,
                            command=lambda t=task, v=done_var: self.toggle(t["id"], v.get())
                            ).pack(side="left", padx=(8, 4))
            ctk.CTkLabel(row, text=task["title"], font=theme.DONE if done else theme.BODY,
                         text_color=theme.MUTED if done else theme.TEXT).pack(side="left")
            ctk.CTkLabel(row, text=task["subject_name"] or "", font=theme.SMALL,
                         text_color=task["subject_color"] or theme.MUTED).pack(side="right", padx=8)

    def toggle(self, task_id, done):
        db.execute("UPDATE tasks SET is_done = ? WHERE id = ?", (int(done), task_id))
        self.refresh()
