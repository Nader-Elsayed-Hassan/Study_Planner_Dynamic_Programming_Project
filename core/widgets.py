import customtkinter as ctk
from tkinter import messagebox

from core import theme


def format_clock(seconds):
    h, rest = divmod(seconds, 3600)
    m, s = divmod(rest, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def format_duration(seconds):
    h, rest = divmod(seconds, 3600)
    m, s = divmod(rest, 60)
    if h:
        return f"{h}h {m:02d}m"
    if m:
        return f"{m}m {s:02d}s"
    return f"{s}s"


def ask_confirm(title, message):
    return messagebox.askyesno(title, message)


def page_title(parent, text):
    ctk.CTkLabel(parent, text=text, font=theme.TITLE, text_color=theme.TEXT).pack(
        anchor="w", padx=30, pady=(24, 10))


class Card(ctk.CTkFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=theme.CARD, corner_radius=12,
                         border_width=1, border_color=theme.BORDER, **kwargs)


class StatCard(Card):
    def __init__(self, parent, title, color):
        super().__init__(parent)
        self.value = ctk.CTkLabel(self, text="0", font=(theme.FONT, 28, "bold"), text_color=color)
        self.value.pack(anchor="w", padx=16, pady=(14, 0))
        ctk.CTkLabel(self, text=title, font=theme.SMALL, text_color=theme.MUTED).pack(
            anchor="w", padx=16, pady=(0, 14))

    def set(self, value):
        self.value.configure(text=str(value))


def primary_button(parent, text, command, width=100):
    return ctk.CTkButton(parent, text=text, command=command, width=width, height=34,
                         fg_color=theme.PRIMARY, hover_color=theme.PRIMARY_HOVER)


def link_button(parent, text, command, color=theme.PRIMARY, hover=theme.PRIMARY_LIGHT, width=60):
    return ctk.CTkButton(parent, text=text, command=command, width=width, height=30,
                         fg_color="transparent", text_color=color, hover_color=hover)


class ColorPicker(ctk.CTkFrame):
    """A row of colored circles. Click one to select it."""

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.buttons = {}
        for color in theme.SUBJECT_COLORS:
            button = ctk.CTkButton(self, text="", width=26, height=26, corner_radius=13,
                                   fg_color=color, hover_color=color, border_color=theme.TEXT,
                                   command=lambda c=color: self.select(c))
            button.pack(side="left", padx=2)
            self.buttons[color] = button
        self.select(theme.SUBJECT_COLORS[0])

    def select(self, color):
        self.selected = color
        for c, button in self.buttons.items():
            button.configure(border_width=3 if c == color else 0)
