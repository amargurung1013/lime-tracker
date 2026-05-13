from __future__ import annotations

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from utils.theme import BACKGROUND, DARK_LIME, GRAY, LIME, LINE, PANEL, TEXT_DARK, WHITE


class Card(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=kwargs.pop("fg_color", PANEL),
            corner_radius=22,
            border_width=1,
            border_color=kwargs.pop("border_color", LINE),
            **kwargs,
        )


class MetricCard(Card):
    def __init__(self, master, title: str, value: str, subtitle: str = "", **kwargs):
        super().__init__(master, **kwargs)
        self.title = ctk.CTkLabel(self, text=title, text_color=GRAY, font=("Inter", 13))
        self.title.pack(anchor="w", padx=18, pady=(16, 4))
        self.value = ctk.CTkLabel(self, text=value, text_color=TEXT_DARK, font=("Inter", 30, "bold"))
        self.value.pack(anchor="w", padx=18)
        self.subtitle = ctk.CTkLabel(self, text=subtitle, text_color=GRAY, font=("Inter", 12))
        self.subtitle.pack(anchor="w", padx=18, pady=(4, 16))

    def set_value(self, value: str, subtitle: str = "") -> None:
        self.value.configure(text=value)
        self.subtitle.configure(text=subtitle)


class PrimaryButton(ctk.CTkButton):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=LIME,
            hover_color=DARK_LIME,
            text_color=TEXT_DARK,
            corner_radius=14,
            height=44,
            font=("Inter", 13, "bold"),
            **kwargs,
        )


class GhostButton(ctk.CTkButton):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=WHITE,
            hover_color="#EEF5E8",
            text_color=TEXT_DARK,
            border_width=1,
            border_color="#E5EAEF",
            corner_radius=14,
            height=42,
            font=("Inter", 13, "bold"),
            **kwargs,
        )


class ScrollFrame(ctk.CTkScrollableFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color=BACKGROUND, corner_radius=0, **kwargs)


class ChartCard(Card):
    def __init__(self, master, title: str, **kwargs):
        super().__init__(master, **kwargs)
        ctk.CTkLabel(self, text=title, text_color=TEXT_DARK, font=("Inter", 17, "bold")).pack(anchor="w", padx=18, pady=(16, 6))
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.canvas = None

    def draw(self, figure: Figure) -> None:
        if self.canvas:
            self.canvas.get_tk_widget().destroy()
        figure.patch.set_facecolor(PANEL)
        self.canvas = FigureCanvasTkAgg(figure, self.body)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)


def empty_state(master, text: str):
    return ctk.CTkLabel(master, text=text, text_color=GRAY, font=("Inter", 13))
