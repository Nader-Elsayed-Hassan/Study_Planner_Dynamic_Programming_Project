"""Colors, fonts and the ttk style. Change the look of the whole app here."""
from tkinter import ttk

BG = "#F5F6FA"
SIDEBAR = "#1F2937"
SIDEBAR_HOVER = "#374151"
CARD = "#FFFFFF"
PRIMARY = "#4F46E5"
PRIMARY_HOVER = "#4338CA"
TEXT = "#111827"
MUTED = "#6B7280"
BORDER = "#E5E7EB"
DANGER = "#DC2626"
SUCCESS = "#16A34A"

SUBJECT_COLORS = ["#4F46E5", "#0EA5E9", "#10B981", "#F59E0B",
                  "#EF4444", "#EC4899", "#8B5CF6", "#14B8A6"]

FONT = "Segoe UI"
BODY = (FONT, 11)
BOLD = (FONT, 11, "bold")
SMALL = (FONT, 9)
HEADING = (FONT, 13, "bold")


def apply_style(root) -> None:
    style = ttk.Style(root)
    style.theme_use("clam")
    root.configure(background=BG)

    style.configure("TFrame", background=BG)
    style.configure("Card.TFrame", background=CARD, relief="solid", borderwidth=1, bordercolor=BORDER)
    style.configure("TLabel", background=BG, foreground=TEXT, font=BODY)
    style.configure("Title.TLabel", font=(FONT, 20, "bold"))
    style.configure("Muted.TLabel", foreground=MUTED)
    style.configure("Card.TLabel", background=CARD)
    style.configure("CardMuted.TLabel", background=CARD, foreground=MUTED, font=SMALL)
    style.configure("Stat.TLabel", background=CARD, font=(FONT, 22, "bold"))
    style.configure("TButton", font=BODY, padding=(10, 5))
    style.configure("Accent.TButton", background=PRIMARY, foreground="white")
    style.map("Accent.TButton", background=[("active", PRIMARY_HOVER)])
    style.configure("TRadiobutton", background=BG, font=BODY)
    style.configure("Treeview", font=BODY, rowheight=28, background=CARD, fieldbackground=CARD)
    style.configure("Treeview.Heading", font=BOLD)
    style.configure("Horizontal.TProgressbar", background=SUCCESS, troughcolor=BORDER)
