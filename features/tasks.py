from datetime import date, datetime
from tkinter import BooleanVar
import customtkinter as ctk

from core import database as db
from core import theme
from core.widgets import Card, ask_confirm, link_button, page_title, primary_button

PRIORITIES = ["High", "Medium", "Low"]


class TasksPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.editing_id = None   # None = adding a new task
        self.subject_ids = {}    # subject name -> id

        page_title(self, "Tasks")

        # The form at the top is used for both adding and editing
        form = Card(self)
        form.pack(fill="x", padx=30)
        top = ctk.CTkFrame(form, fg_color="transparent")
        top.pack(fill="x", padx=16, pady=(14, 6))
        self.title_entry = ctk.CTkEntry(top, placeholder_text="Task title")
        self.title_entry.pack(side="left", fill="x", expand=True)
        self.subject_menu = ctk.CTkOptionMenu(top, values=["-"], width=180)
        self.subject_menu.pack(side="left", padx=(10, 0))

        bottom = ctk.CTkFrame(form, fg_color="transparent")
        bottom.pack(fill="x", padx=16, pady=(0, 14))
        self.date_entry = ctk.CTkEntry(bottom, width=120)   # YYYY-MM-DD
        self.date_entry.pack(side="left")
        self.priority_menu = ctk.CTkOptionMenu(bottom, values=PRIORITIES, width=110)
        self.priority_menu.pack(side="left", padx=10)
        self.save_button = primary_button(bottom, "Add task", self.save)
        self.save_button.pack(side="right")
        link_button(bottom, "Clear", self.clear_form).pack(side="right", padx=6)

        self.error = ctk.CTkLabel(self, text="", text_color=theme.DANGER)
        self.error.pack(anchor="w", padx=30)

        self.filter_buttons = ctk.CTkSegmentedButton(
            self, values=["All", "Pending", "Completed"], command=lambda _: self.refresh())
        self.filter_buttons.set("All")
        self.filter_buttons.pack(anchor="w", padx=30, pady=(0, 8))
        self.list = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.list.pack(fill="both", expand=True, padx=26, pady=(0, 20))

        self.clear_form()

    def refresh(self):
        # Subject drop-down
        subjects = db.query("SELECT id, name FROM subjects ORDER BY name")
        self.subject_ids = {s["name"]: s["id"] for s in subjects}
        names = list(self.subject_ids) or ["(add a subject first)"]
        self.subject_menu.configure(values=names)
        if self.subject_menu.get() not in names:
            self.subject_menu.set(names[0])

        # Task list (filtered)
        for widget in self.list.winfo_children():
            widget.destroy()
        where = {"Pending": "WHERE t.is_done = 0",
                 "Completed": "WHERE t.is_done = 1"}.get(self.filter_buttons.get(), "")
        tasks = db.query(
            f"""SELECT t.*, s.name AS subject_name, s.color AS subject_color
                FROM tasks t LEFT JOIN subjects s ON s.id = t.subject_id
                {where} ORDER BY t.is_done, t.due_date""")
        if not tasks:
            ctk.CTkLabel(self.list, text="No tasks here.", text_color=theme.MUTED).pack(pady=30)
        for task in tasks:
            self.add_row(task)

    def add_row(self, task):
        done = bool(task["is_done"])
        overdue = not done and task["due_date"] < date.today().isoformat()

        row = Card(self.list)
        row.pack(fill="x", pady=4)
        done_var = BooleanVar(value=done)
        ctk.CTkCheckBox(row, text="", variable=done_var, width=24,
                        command=lambda: self.toggle(task["id"], done_var.get())
                        ).pack(side="left", padx=(16, 4), pady=14)

        info = ctk.CTkFrame(row, fg_color="transparent")
        info.pack(side="left", padx=6, pady=8)
        ctk.CTkLabel(info, text=task["title"], font=theme.DONE if done else theme.BOLD,
                     text_color=theme.MUTED if done else theme.TEXT).pack(anchor="w")
        ctk.CTkLabel(info, text=task["subject_name"] or "No subject", font=theme.SMALL,
                     text_color=task["subject_color"] or theme.MUTED).pack(anchor="w")

        link_button(row, "Delete", lambda: self.delete(task), color=theme.DANGER,
                    hover=theme.DANGER_LIGHT).pack(side="right", padx=(0, 12))
        link_button(row, "Edit", lambda: self.edit(task)).pack(side="right")
        ctk.CTkLabel(row, text=task["priority"], font=(theme.FONT, 11, "bold"), text_color="white",
                     fg_color=theme.PRIORITY_COLORS[task["priority"]], corner_radius=8,
                     width=64, height=22).pack(side="right", padx=8)
        ctk.CTkLabel(row, text=("Overdue · " if overdue else "") + task["due_date"],
                     font=theme.SMALL, text_color=theme.DANGER if overdue else theme.MUTED
                     ).pack(side="right", padx=8)

    def clear_form(self):
        self.editing_id = None
        self.title_entry.delete(0, "end")
        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, date.today().isoformat())
        self.priority_menu.set("Medium")
        self.save_button.configure(text="Add task")
        self.error.configure(text="")

    def edit(self, task):
        self.clear_form()
        self.editing_id = task["id"]
        self.title_entry.insert(0, task["title"])
        if task["subject_name"] in self.subject_ids:
            self.subject_menu.set(task["subject_name"])
        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, task["due_date"])
        self.priority_menu.set(task["priority"])
        self.save_button.configure(text="Save")

    def save(self):
        title = self.title_entry.get().strip()
        due = self.date_entry.get().strip()
        subject_id = self.subject_ids.get(self.subject_menu.get())
        if not title:
            self.error.configure(text="Please enter a title.")
            return
        if subject_id is None:
            self.error.configure(text="Add a subject first (Subjects page).")
            return
        try:
            datetime.strptime(due, "%Y-%m-%d")
        except ValueError:
            self.error.configure(text="Date must look like 2026-12-31.")
            return

        priority = self.priority_menu.get()
        if self.editing_id:
            db.execute("UPDATE tasks SET title=?, subject_id=?, due_date=?, priority=? WHERE id=?",
                       (title, subject_id, due, priority, self.editing_id))
        else:
            db.execute("INSERT INTO tasks (title, subject_id, due_date, priority) VALUES (?,?,?,?)",
                       (title, subject_id, due, priority))
        self.clear_form()
        self.refresh()

    def toggle(self, task_id, done):
        db.execute("UPDATE tasks SET is_done = ? WHERE id = ?", (int(done), task_id))
        self.refresh()

    def delete(self, task):
        if ask_confirm("Delete task", f'Delete "{task["title"]}"?'):
            db.execute("DELETE FROM tasks WHERE id = ?", (task["id"],))
            self.refresh()
