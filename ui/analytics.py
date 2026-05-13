from __future__ import annotations

import customtkinter as ctk
from matplotlib.figure import Figure

from services.analytics_service import AnalyticsService
from ui.components.widgets import ChartCard, ScrollFrame
from utils.theme import BACKGROUND, GRAY, LIME, TEXT_DARK


class AnalyticsPage(ScrollFrame):
    def __init__(self, master, user: dict):
        super().__init__(master)
        self.user = user
        self.analytics = AnalyticsService()
        self.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkLabel(self, text="Analytics", text_color=TEXT_DARK, font=("Inter", 28, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", padx=24, pady=(22, 12))
        self.pie = ChartCard(self, "Category Analysis")
        self.line = ChartCard(self, "Monthly Comparisons")
        self.heat = ChartCard(self, "Spending Heatmap")
        self.savings = ChartCard(self, "Savings Trends")
        self.pie.grid(row=1, column=0, sticky="nsew", padx=(24, 10), pady=10)
        self.line.grid(row=1, column=1, sticky="nsew", padx=(10, 24), pady=10)
        self.heat.grid(row=2, column=0, sticky="nsew", padx=(24, 10), pady=10)
        self.savings.grid(row=2, column=1, sticky="nsew", padx=(10, 24), pady=10)
        self.refresh()

    def refresh(self) -> None:
        self._pie()
        self._compare()
        self._heat()
        self._savings()

    def _pie(self):
        data = self.analytics.category_totals(self.user["id"])
        fig = Figure(figsize=(5, 3.2), dpi=100)
        ax = fig.add_subplot(111)
        if data.empty:
            ax.text(0.5, 0.5, "No category data", ha="center", color=GRAY)
        else:
            ax.pie(data.values, labels=data.index, autopct="%1.0f%%", colors=["#A3FF12", "#7DDB00", "#D7F9AA", "#1E1E1E", "#8A8A8A", "#CFE7F5"])
        fig.tight_layout()
        self.pie.draw(fig)

    def _compare(self):
        df = self.analytics.monthly_compare(self.user["id"])
        fig = Figure(figsize=(5, 3.2), dpi=100)
        ax = fig.add_subplot(111)
        if df.empty:
            ax.text(0.5, 0.5, "No monthly data", ha="center", color=GRAY)
        else:
            df.plot(kind="bar", ax=ax, color=[LIME, "#1E1E1E"])
            ax.legend(frameon=False)
            ax.tick_params(axis="x", rotation=25)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        self.line.draw(fig)

    def _heat(self):
        data = self.analytics.heatmap_data(self.user["id"])
        fig = Figure(figsize=(5, 3.2), dpi=100)
        ax = fig.add_subplot(111)
        if data.empty:
            ax.text(0.5, 0.5, "No heatmap data", ha="center", color=GRAY)
        else:
            im = ax.imshow(data.values, cmap="YlGn")
            ax.set_yticks(range(len(data.index)), data.index)
            ax.set_xticks(range(len(data.columns)), data.columns)
            fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        fig.tight_layout()
        self.heat.draw(fig)

    def _savings(self):
        df = self.analytics.monthly_compare(self.user["id"])
        fig = Figure(figsize=(5, 3.2), dpi=100)
        ax = fig.add_subplot(111)
        if df.empty:
            ax.text(0.5, 0.5, "No savings data", ha="center", color=GRAY)
        else:
            savings = df["income"] - df["expenses"]
            ax.fill_between(savings.index, savings.values, color="#D7F9AA")
            ax.plot(savings.index, savings.values, color="#7DDB00", linewidth=2.5)
            ax.tick_params(axis="x", rotation=25)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        self.savings.draw(fig)
