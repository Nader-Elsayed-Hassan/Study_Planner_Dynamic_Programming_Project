import customtkinter as ctk

from core import database, theme
from features.calendar_view import CalendarPage
from features.dashboard import DashboardPage
from features.study_sessions import SessionsPage
from features.subjects import SubjectsPage
from features.tasks import TasksPage

PAGES = [
    ("Dashboard", DashboardPage),
    ("Subjects", SubjectsPage),
    ("Tasks", TasksPage),
    ("Study Sessions", SessionsPage),
    ("Calendar", CalendarPage),
]


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Student Study Planner")
        self.geometry("1150x720")
        self.minsize(950, 620)
        self.configure(fg_color=theme.BG)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        sidebar = ctk.CTkFrame(self, width=210, corner_radius=0, fg_color=theme.SIDEBAR)
        sidebar.grid(row=0, column=0, sticky="nsw")
        sidebar.grid_propagate(False)
        ctk.CTkLabel(sidebar, text="Study Planner", font=(theme.FONT, 20, "bold"),
                     text_color="white").pack(anchor="w", padx=20, pady=(28, 24))

        # Content area: every page sits in the same grid cell, we raise the one we want
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(row=0, column=1, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(0, weight=1)

        self.pages = {}
        self.nav_buttons = {}
        for name, page_class in PAGES:
            page = page_class(content)
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[name] = page

            button = ctk.CTkButton(
                sidebar, text=name, anchor="w", height=40, corner_radius=8,
                fg_color="transparent", hover_color=theme.SIDEBAR_HOVER,
                text_color="white", font=theme.BODY,
                command=lambda n=name: self.show(n))
            button.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[name] = button

        self.show("Dashboard")

    def show(self, name):
        for button_name, button in self.nav_buttons.items():
            button.configure(fg_color=theme.PRIMARY if button_name == name else "transparent")
        page = self.pages[name]
        page.refresh()
        page.tkraise()


if __name__ == "__main__":
    database.init_db()
    theme.apply_theme()
    App().mainloop()
