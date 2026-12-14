import customtkinter as ctk

BG = "#F5F6FA"
SIDEBAR = "#1F2937"
SIDEBAR_HOVER = "#374151"
CARD = "#FFFFFF"
PRIMARY = "#4F46E5"
PRIMARY_HOVER = "#4338CA"
PRIMARY_LIGHT = "#EEF2FF"
TEXT = "#111827"
MUTED = "#6B7280"
BORDER = "#E5E7EB"
DANGER = "#DC2626"
DANGER_LIGHT = "#FEE2E2"
SUCCESS = "#16A34A"

SUBJECT_COLORS = ["#4F46E5", "#0EA5E9", "#10B981", "#F59E0B",
                  "#EF4444", "#EC4899", "#8B5CF6", "#14B8A6"]
PRIORITY_COLORS = {"High": "#DC2626", "Medium": "#F59E0B", "Low": "#10B981"}

# Fonts are plain tuples: (family, size, style)
FONT = "Segoe UI"
TITLE = (FONT, 26, "bold")
HEADING = (FONT, 16, "bold")
BODY = (FONT, 14)
BOLD = (FONT, 14, "bold")
SMALL = (FONT, 12)
DONE = (FONT, 14, "bold overstrike")   # crossed-out text for finished tasks


def apply_theme():
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
