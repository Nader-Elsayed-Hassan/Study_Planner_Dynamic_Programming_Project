import sqlite3
import customtkinter as ctk

from core import database as db
from core import theme
from core.widgets import Card, ColorPicker, ask_confirm, link_button, page_title, primary_button


class SubjectsPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.editing_id = None   # None = adding a new subject

        page_title(self, "Subjects")

        # The form at the top is used for both adding and editing
        form = Card(self)
        form.pack(fill="x", padx=30)
        self.name_entry = ctk.CTkEntry(form, placeholder_text="Subject name", width=220)
        self.name_entry.pack(side="left", padx=16, pady=16)
        self.picker = ColorPicker(form)
        self.picker.pack(side="left")
        self.save_button = primary_button(form, "Add", self.save)
        self.save_button.pack(side="right", padx=16)
        link_button(form, "Clear", self.clear_form).pack(side="right")

        self.error = ctk.CTkLabel(self, text="", text_color=theme.DANGER)
        self.error.pack(anchor="w", padx=30)
        self.list = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.list.pack(fill="both", expand=True, padx=26, pady=(0, 20))

    def refresh(self):
        for widget in self.list.winfo_children():
            widget.destroy()
        subjects = db.query(
            """SELECT s.*, (SELECT COUNT(*) FROM tasks WHERE subject_id = s.id) AS task_count
               FROM subjects s ORDER BY s.name""")
        if not subjects:
            ctk.CTkLabel(self.list, text="No subjects yet.", text_color=theme.MUTED).pack(pady=30)
        for subject in subjects:
            row = Card(self.list)
            row.pack(fill="x", pady=4)
            ctk.CTkFrame(row, width=14, height=14, corner_radius=7,
                         fg_color=subject["color"]).pack(side="left", padx=(16, 10), pady=16)
            ctk.CTkLabel(row, text=subject["name"], font=theme.BOLD,
                         text_color=theme.TEXT).pack(side="left")
            ctk.CTkLabel(row, text=f'{subject["task_count"]} tasks', font=theme.SMALL,
                         text_color=theme.MUTED).pack(side="left", padx=12)
            link_button(row, "Delete", lambda s=subject: self.delete(s),
                        color=theme.DANGER, hover=theme.DANGER_LIGHT).pack(side="right", padx=(0, 12))
            link_button(row, "Edit", lambda s=subject: self.edit(s)).pack(side="right")

    def clear_form(self):
        self.editing_id = None
        self.name_entry.delete(0, "end")
        self.picker.select(theme.SUBJECT_COLORS[0])
        self.save_button.configure(text="Add")
        self.error.configure(text="")

    def edit(self, subject):
        self.clear_form()
        self.editing_id = subject["id"]
        self.name_entry.insert(0, subject["name"])
        self.picker.select(subject["color"])
        self.save_button.configure(text="Save")

    def save(self):
        name = self.name_entry.get().strip()
        if not name:
            self.error.configure(text="Please enter a name.")
            return
        try:
            if self.editing_id:
                db.execute("UPDATE subjects SET name = ?, color = ? WHERE id = ?",
                           (name, self.picker.selected, self.editing_id))
            else:
                db.execute("INSERT INTO subjects (name, color) VALUES (?, ?)",
                           (name, self.picker.selected))
        except sqlite3.IntegrityError:
            self.error.configure(text="This subject already exists.")
            return
        self.clear_form()
        self.refresh()

    def delete(self, subject):
        if ask_confirm("Delete subject", f'Delete "{subject["name"]}" and all its tasks?'):
            db.execute("DELETE FROM subjects WHERE id = ?", (subject["id"],))
            self.clear_form()
            self.refresh()
