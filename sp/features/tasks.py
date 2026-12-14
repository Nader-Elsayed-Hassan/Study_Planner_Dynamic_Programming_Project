import tkinter as tk
from datetime import date, datetime
from tkinter import messagebox, ttk

from core import database as db
from core import theme
from core.widgets import Page, Table, show_errors

PRIORITIES = ["High", "Medium", "Low"]


class TasksPage(Page):                             # Lab 6: inheritance
    title = "Tasks"

    # Lab 5: dispatch table - the chosen filter name picks the SQL (no if/elif chain)
    FILTER_SQL = {
        "All": "",
        "Pending": "WHERE t.is_done = 0",
        "Completed": "WHERE t.is_done = 1",
    }

    def __init__(self, parent):
        super().__init__(parent)
        self.editing_id: int | None = None         # None = adding a new task
        self.subject_ids: dict[str, int] = {}      # subject name -> id
        self.filter_var = tk.StringVar(value="All")

        # One form for both Add and Edit
        form = ttk.Frame(self, style="Card.TFrame", padding=12)
        form.pack(fill="x")
        form.columnconfigure(0, weight=1)
        for col, text in enumerate(["Title", "Subject", "Due date (YYYY-MM-DD)", "Priority"]):
            ttk.Label(form, text=text, style="CardMuted.TLabel").grid(row=0, column=col, sticky="w", padx=4)
        self.title_entry = ttk.Entry(form)
        self.title_entry.grid(row=1, column=0, sticky="ew", padx=4)
        self.subject_box = ttk.Combobox(form, state="readonly", width=16)
        self.subject_box.grid(row=1, column=1, padx=4)
        self.date_entry = ttk.Entry(form, width=14)
        self.date_entry.grid(row=1, column=2, padx=4)
        self.priority_box = ttk.Combobox(form, values=PRIORITIES, state="readonly", width=9)
        self.priority_box.grid(row=1, column=3, padx=4)
        self.save_button = ttk.Button(form, text="Add", style="Accent.TButton", command=self.save)
        self.save_button.grid(row=1, column=5, padx=(8, 0))
        ttk.Button(form, text="Clear", command=self.clear_form).grid(row=1, column=4, padx=(8, 0))

        self.error = ttk.Label(self, text="", foreground=theme.DANGER)
        self.error.pack(anchor="w", pady=(6, 0))

        filters = ttk.Frame(self)
        filters.pack(anchor="w")
        for name in self.FILTER_SQL:
            ttk.Radiobutton(filters, text=name, value=name, variable=self.filter_var,
                            command=self.refresh).pack(side="left", padx=(0, 12))   # Lab 5: callback

        self.table = Table(self, {"Done": 50, "Title": 300, "Subject": 140, "Due": 130, "Priority": 80})
        self.table.pack(fill="both", expand=True, pady=(6, 8))
        buttons = ttk.Frame(self)
        buttons.pack(anchor="w")
        ttk.Button(buttons, text="Mark done / undone", command=self.toggle).pack(side="left")
        ttk.Button(buttons, text="Edit", command=self.edit).pack(side="left", padx=6)
        ttk.Button(buttons, text="Delete", command=self.delete).pack(side="left")
        self.clear_form()

    def refresh(self) -> None:
        # Subject drop-down
        subjects = db.query("SELECT id, name FROM subjects ORDER BY name")
        self.subject_ids = {s["name"]: s["id"] for s in subjects}
        self.subject_box.configure(values=list(self.subject_ids))
        if self.subject_box.get() not in self.subject_ids:
            self.subject_box.set(next(iter(self.subject_ids), ""))

        # Task list, filtered through the dispatch table
        where = self.FILTER_SQL[self.filter_var.get()]
        tasks = db.query(
            f"""SELECT t.*, s.name AS subject_name, s.color AS subject_color
                FROM tasks t LEFT JOIN subjects s ON s.id = t.subject_id
                {where} ORDER BY t.is_done, t.due_date""")
        today = date.today().isoformat()
        self.table.clear()
        for task in tasks:
            done = bool(task["is_done"])
            overdue = not done and task["due_date"] < today
            due = ("Overdue · " if overdue else "") + task["due_date"]
            self.table.add(task["id"],
                           ("✓" if done else "", task["title"], task["subject_name"] or "-", due, task["priority"]),
                           theme.MUTED if done else task["subject_color"])

    def clear_form(self) -> None:
        self.editing_id = None
        self.title_entry.delete(0, "end")
        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, date.today().isoformat())
        self.priority_box.set("Medium")
        self.save_button.configure(text="Add")
        self.error.configure(text="")

    def edit(self) -> None:
        task_id = self.table.selected_id()
        if task_id is None:
            self.error.configure(text="Select a task first.")
            return
        task = db.query("""SELECT t.*, s.name AS subject_name FROM tasks t
                           LEFT JOIN subjects s ON s.id = t.subject_id WHERE t.id = ?""", (task_id,))[0]
        self.clear_form()
        self.editing_id = task_id
        self.title_entry.insert(0, task["title"])
        if task["subject_name"] in self.subject_ids:
            self.subject_box.set(task["subject_name"])
        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, task["due_date"])
        self.priority_box.set(task["priority"])
        self.save_button.configure(text="Save")

    @show_errors                                   # Lab 5: decorator
    def save(self) -> None:
        title = self.title_entry.get().strip()
        due = self.date_entry.get().strip()
        subject_id = self.subject_ids.get(self.subject_box.get())
        if not title:
            self.error.configure(text="Please enter a title.")
            return
        if subject_id is None:
            self.error.configure(text="Add a subject first (Subjects page).")
            return
        try:
            datetime.strptime(due, "%Y-%m-%d")
        except ValueError:                         # Ch2: bad input handled, no crash
            self.error.configure(text="Date must look like 2026-12-31.")
            return

        priority = self.priority_box.get()
        if self.editing_id:
            db.execute("UPDATE tasks SET title=?, subject_id=?, due_date=?, priority=? WHERE id=?",
                       (title, subject_id, due, priority, self.editing_id))
        else:
            db.execute("INSERT INTO tasks (title, subject_id, due_date, priority) VALUES (?,?,?,?)",
                       (title, subject_id, due, priority))
        self.clear_form()
        self.refresh()

    @show_errors
    def toggle(self) -> None:
        task_id = self.table.selected_id()
        if task_id is None:
            self.error.configure(text="Select a task first.")
            return
        db.execute("UPDATE tasks SET is_done = 1 - is_done WHERE id = ?", (task_id,))
        self.refresh()

    @show_errors
    def delete(self) -> None:
        task_id = self.table.selected_id()
        if task_id is None:
            self.error.configure(text="Select a task first.")
            return
        if messagebox.askyesno("Delete task", "Delete this task?"):
            db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            self.refresh()

