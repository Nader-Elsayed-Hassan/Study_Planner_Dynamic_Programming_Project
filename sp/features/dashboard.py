from datetime import date, timedelta
from tkinter import ttk

from core import database as db
from core import theme
from core.widgets import Page, Table, format_duration, show_errors


class DashboardPage(Page):                         # Lab 6: inheritance
    title = "Dashboard"

    def __init__(self, parent):
        super().__init__(parent)

        # Four number cards
        stats = ttk.Frame(self)
        stats.pack(fill="x")
        self.cards: dict[str, ttk.Label] = {}
        for col, (key, text, color) in enumerate([
                ("subjects", "Subjects", theme.PRIMARY),
                ("pending", "Pending tasks", "#F59E0B"),
                ("completed", "Completed tasks", theme.SUCCESS),
                ("studied", "Studied today", "#0EA5E9")]):
            stats.columnconfigure(col, weight=1, uniform="stat")
            card = ttk.Frame(stats, style="Card.TFrame", padding=14)
            card.grid(row=0, column=col, sticky="ew", padx=(0, 10))
            value = ttk.Label(card, text="0", style="Stat.TLabel", foreground=color)
            value.pack(anchor="w")
            ttk.Label(card, text=text, style="CardMuted.TLabel").pack(anchor="w")
            self.cards[key] = value

        body = ttk.Frame(self)
        body.pack(fill="both", expand=True, pady=(14, 0))

        # Left: today's tasks
        left = ttk.Frame(body)
        left.pack(side="left", fill="both", expand=True)
        self.today_label = ttk.Label(left, text="Today's tasks", font=theme.HEADING)
        self.today_label.pack(anchor="w", pady=(0, 6))
        self.table = Table(left, {"Done": 50, "Title": 300, "Subject": 140})
        self.table.pack(fill="both", expand=True)
        ttk.Button(left, text="Mark done / undone", command=self.toggle).pack(anchor="w", pady=(8, 0))

        # Right: progress
        right = ttk.Frame(body, style="Card.TFrame", padding=14)
        right.pack(side="right", fill="y", padx=(14, 0))
        ttk.Label(right, text="Progress", style="Card.TLabel", font=theme.HEADING).pack(anchor="w")
        self.bar = ttk.Progressbar(right, length=240, maximum=100)
        self.bar.pack(pady=(8, 2))
        self.bar_text = ttk.Label(right, text="", style="CardMuted.TLabel")
        self.bar_text.pack(anchor="w", pady=(0, 16))
        ttk.Label(right, text="Study time", style="Card.TLabel", font=theme.BOLD).pack(anchor="w")
        self.study_text = ttk.Label(right, text="", style="Card.TLabel", justify="left")
        self.study_text.pack(anchor="w", pady=(4, 0))

    def refresh(self) -> None:
        today = date.today().isoformat()
        week_start = (date.today() - timedelta(days=6)).isoformat()

        pending = db.scalar("SELECT COUNT(*) FROM tasks WHERE is_done = 0")
        completed = db.scalar("SELECT COUNT(*) FROM tasks WHERE is_done = 1")
        overdue = db.scalar("SELECT COUNT(*) FROM tasks WHERE is_done = 0 AND due_date < ?", (today,))
        study = "SELECT COALESCE(SUM(duration_seconds), 0) FROM study_sessions"
        studied_today = db.scalar(study + " WHERE started_at LIKE ?", (today + "%",))
        studied_week = db.scalar(study + " WHERE started_at >= ?", (week_start,))
        studied_all = db.scalar(study)

        self.cards["subjects"].configure(text=db.scalar("SELECT COUNT(*) FROM subjects"))
        self.cards["pending"].configure(text=pending)
        self.cards["completed"].configure(text=completed)
        self.cards["studied"].configure(text=format_duration(studied_today))

        total = pending + completed
        self.bar.configure(value=100 * completed / total if total else 0)
        self.bar_text.configure(text=f"{completed} of {total} tasks completed")
        self.study_text.configure(text=f"Today: {format_duration(studied_today)}\n"
                                       f"Last 7 days: {format_duration(studied_week)}\n"
                                       f"All time: {format_duration(studied_all)}")

        self.today_label.configure(text="Today's tasks" + (f"   ·   {overdue} overdue" if overdue else ""))
        self.table.clear()
        tasks = db.query(
            """SELECT t.*, s.name AS subject_name, s.color AS subject_color
               FROM tasks t LEFT JOIN subjects s ON s.id = t.subject_id
               WHERE t.due_date = ? ORDER BY t.is_done""", (today,))
        for task in tasks:
            done = bool(task["is_done"])
            self.table.add(task["id"], ("✓" if done else "", task["title"], task["subject_name"] or "-"),
                           theme.MUTED if done else task["subject_color"])

    @show_errors                                   # Lab 5: decorator
    def toggle(self) -> None:
        task_id = self.table.selected_id()
        if task_id is not None:
            db.execute("UPDATE tasks SET is_done = 1 - is_done WHERE id = ?", (task_id,))
            self.refresh()
