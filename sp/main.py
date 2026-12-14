"""Student Study Planner - run with:  python main.py"""
import tkinter as tk

from core import database, theme
from core.widgets import Refreshable
from features.calendar_view import CalendarPage
from features.dashboard import DashboardPage
from features.study_sessions import SessionsPage
from features.subjects import SubjectsPage
from features.tasks import TasksPage

# Lab 5: dispatch table - page name -> page class. The sidebar is built from it.
PAGES = {
    "Dashboard": DashboardPage,
    "Subjects": SubjectsPage,
    "Tasks": TasksPage,
    "Study Sessions": SessionsPage,
    "Calendar": CalendarPage,
}


class App:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title("Student Study Planner")
        root.geometry("1150x720")
        root.minsize(950, 620)
        theme.apply_style(root)

        sidebar = tk.Frame(root, bg=theme.SIDEBAR, width=200)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text="Study Planner", bg=theme.SIDEBAR, fg="white",
                 font=(theme.FONT, 16, "bold")).pack(anchor="w", padx=18, pady=(26, 22))

        content = tk.Frame(root, bg=theme.BG)
        content.pack(side="right", fill="both", expand=True)
        content.rowconfigure(0, weight=1)
        content.columnconfigure(0, weight=1)

        self.pages: dict[str, Refreshable] = {}
        self.buttons: dict[str, tk.Button] = {}
        for name, page_class in PAGES.items():
            page = page_class(content)             # Lab 6: duck typing - every page has refresh()
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[name] = page

            # Lab 5: closure - lambda n=name remembers which page THIS button opens
            button = tk.Button(sidebar, text=name, anchor="w", bg=theme.SIDEBAR, fg="white",
                               activebackground=theme.SIDEBAR_HOVER, activeforeground="white",
                               relief="flat", font=theme.BODY, padx=16, pady=8,
                               command=lambda n=name: self.show(n))     # Lab 5: callback
            button.pack(fill="x", padx=10, pady=2)
            self.buttons[name] = button

        self.show("Dashboard")

    def show(self, name: str) -> None:
        for button_name, button in self.buttons.items():
            button.configure(bg=theme.PRIMARY if button_name == name else theme.SIDEBAR)
        page = self.pages[name]
        page.refresh()
        page.tkraise()


if __name__ == "__main__":
    database.init_db()
    root = tk.Tk()
    App(root)
    root.mainloop()
