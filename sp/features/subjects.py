import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from core import database as db
from core import theme
from core.widgets import Page, Table, show_errors


class SubjectsPage(Page):                          # Lab 6: inheritance
    title = "Subjects"

    def __init__(self, parent):
        super().__init__(parent)
        self.editing_id: int | None = None         # None = adding a new subject
        self.color = theme.SUBJECT_COLORS[0]

        # One form for both Add and Edit
        form = ttk.Frame(self, style="Card.TFrame", padding=12)
        form.pack(fill="x")
        ttk.Label(form, text="Name", style="Card.TLabel").pack(side="left")
        self.name_entry = ttk.Entry(form, width=24)
        self.name_entry.pack(side="left", padx=8)
        self.color_buttons = {}
        for color in theme.SUBJECT_COLORS:
            # Lab 5: closure - lambda c=color remembers THIS color for each button
            button = tk.Button(form, bg=color, width=2, relief="flat",
                               command=lambda c=color: self.pick_color(c))   # Lab 5: callback
            button.pack(side="left", padx=2)
            self.color_buttons[color] = button
        self.save_button = ttk.Button(form, text="Add", style="Accent.TButton", command=self.save)
        self.save_button.pack(side="right")
        ttk.Button(form, text="Clear", command=self.clear_form).pack(side="right", padx=6)

        self.error = ttk.Label(self, text="", foreground=theme.DANGER)
        self.error.pack(anchor="w", pady=(6, 0))

        self.table = Table(self, {"Name": 280, "Tasks": 80})
        self.table.pack(fill="both", expand=True, pady=(6, 8))
        buttons = ttk.Frame(self)
        buttons.pack(anchor="w")
        ttk.Button(buttons, text="Edit", command=self.edit).pack(side="left")
        ttk.Button(buttons, text="Delete", command=self.delete).pack(side="left", padx=6)
        self.pick_color(self.color)

    def refresh(self) -> None:
        self.table.clear()
        subjects = db.query(
            """SELECT s.*, (SELECT COUNT(*) FROM tasks WHERE subject_id = s.id) AS task_count
               FROM subjects s ORDER BY s.name""")
        for subject in subjects:
            self.table.add(subject["id"], (subject["name"], subject["task_count"]), subject["color"])

    def pick_color(self, color: str) -> None:
        self.color = color
        for c, button in self.color_buttons.items():
            button.configure(relief="solid" if c == color else "flat", borderwidth=3 if c == color else 1)

    def clear_form(self) -> None:
        self.editing_id = None
        self.name_entry.delete(0, "end")
        self.pick_color(theme.SUBJECT_COLORS[0])
        self.save_button.configure(text="Add")
        self.error.configure(text="")

    def edit(self) -> None:
        subject_id = self.table.selected_id()
        if subject_id is None:
            self.error.configure(text="Select a subject first.")
            return
        subject = db.query("SELECT * FROM subjects WHERE id = ?", (subject_id,))[0]
        self.clear_form()
        self.editing_id = subject_id
        self.name_entry.insert(0, subject["name"])
        self.pick_color(subject["color"])
        self.save_button.configure(text="Save")

    @show_errors                                   # Lab 5: decorator
    def save(self) -> None:
        name = self.name_entry.get().strip()
        if not name:
            self.error.configure(text="Please enter a name.")
            return
        try:
            if self.editing_id:
                db.execute("UPDATE subjects SET name = ?, color = ? WHERE id = ?",
                           (name, self.color, self.editing_id))
            else:
                db.execute("INSERT INTO subjects (name, color) VALUES (?, ?)", (name, self.color))
        except sqlite3.IntegrityError:             # Ch2: runtime error handled, no crash
            self.error.configure(text="This subject already exists.")
            return
        self.clear_form()
        self.refresh()

    @show_errors
    def delete(self) -> None:
        subject_id = self.table.selected_id()
        if subject_id is None:
            self.error.configure(text="Select a subject first.")
            return
        if messagebox.askyesno("Delete subject", "Delete this subject and all its tasks?"):
            db.execute("DELETE FROM subjects WHERE id = ?", (subject_id,))
            self.clear_form()
            self.refresh()
