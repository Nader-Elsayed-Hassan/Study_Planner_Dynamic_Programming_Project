"""Shared pieces used by every page: Page base class, Table, decorator, formatting."""
import tkinter as tk
from functools import wraps
from tkinter import messagebox, ttk
from typing import Protocol

from core import theme


def show_errors(func):
    """Lab 5: decorator (with functools.wraps).
    Ch1/Ch2: a runtime error must show a message, not crash the GUI."""
    @wraps(func)                                   # Lab 5: keep the real __name__ / __doc__
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as error:
            messagebox.showerror("Something went wrong", f"{type(error).__name__}: {error}")
    return wrapper


class Refreshable(Protocol):
    """Lab 6: Protocol = duck typing. Anything with refresh() can be a page."""
    def refresh(self) -> None: ...


class Page(ttk.Frame):
    """Lab 6: base class. Every page inherits from it and overrides refresh()."""
    title = "Page"

    def __init__(self, parent):
        super().__init__(parent, padding=24)
        ttk.Label(self, text=self.title, style="Title.TLabel").pack(anchor="w", pady=(0, 12))

    def refresh(self) -> None:
        """Reload data from the database. Called every time the page is shown."""


class Table(ttk.Frame):
    """A list with columns and a scrollbar (ttk.Treeview). Row id = database id."""

    def __init__(self, parent, columns: dict[str, int]):
        super().__init__(parent)
        self.tree = ttk.Treeview(self, columns=list(columns), show="headings", selectmode="browse")
        for name, width in columns.items():
            self.tree.heading(name, text=name)
            self.tree.column(name, width=width, anchor="w")
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def clear(self) -> None:
        self.tree.delete(*self.tree.get_children())

    def add(self, row_id: int, values: tuple, color: str | None = None) -> None:
        tags = ()
        if color:
            tag = "c" + color.lstrip("#")           # one tag per color
            self.tree.tag_configure(tag, foreground=color)
            tags = (tag,)
        self.tree.insert("", "end", iid=str(row_id), values=values, tags=tags)

    def selected_id(self) -> int | None:
        selection = self.tree.selection()
        return int(selection[0]) if selection else None


def format_clock(seconds: int) -> str:
    h, rest = divmod(seconds, 3600)
    m, s = divmod(rest, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def format_duration(seconds: int) -> str:
    h, rest = divmod(seconds, 3600)
    m, s = divmod(rest, 60)
    if h:
        return f"{h}h {m:02d}m"
    if m:
        return f"{m}m {s:02d}s"
    return f"{s}s"
