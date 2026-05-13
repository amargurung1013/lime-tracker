from __future__ import annotations

from datetime import date
from tkinter import messagebox

import customtkinter as ctk
from matplotlib.figure import Figure

from services.analytics_service import AnalyticsService
from services.expense_service import ExpenseService
from ui.components.widgets import Card, ChartCard, GhostButton, MetricCard, PrimaryButton
from ui.modals import TransactionModal
from utils.theme import BACKGROUND, GRAY, LIME, TEXT_DARK, money


class DashboardPage(ctk.CTkFrame):
    def __init__(self, master, user: dict, refresh_all):
        super().__init__(master, fg_color=BACKGROUND)
        self.user = user
        self.refresh_all = refresh_all
        self.expenses = ExpenseService()
        self.analytics = AnalyticsService()
        self.currency = self.expenses.settings(user["id"]).get("currency", "INR")
        self.grid_columnconfigure((0, 1, 2), weight=1)
        self.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=3, sticky="ew", padx=24, pady=(22, 12))
        ctk.CTkLabel(header, text=f"Welcome, {user['full_name'].split()[0]}", text_color=TEXT_DARK, font=("Inter", 30, "bold")).pack(side="left")
        PrimaryButton(header, text="+ Add Expense", width=150, command=self.open_expense).pack(side="right", padx=(8, 0))
        GhostButton(header, text="+ Add Income", width=140, command=self.open_income).pack(side="right")

        self.balance = MetricCard(self, "Total Balance", "₹0.00", "Income minus expenses")
        self.budget = MetricCard(self, "Monthly Budget", "₹0.00", "Usage this month")
        self.savings = MetricCard(self, "Savings Overview", "₹0.00", "Projected monthly savings")
        self.balance.grid(row=1, column=0, sticky="ew", padx=(24, 10), pady=8)
        self.budget.grid(row=1, column=1, sticky="ew", padx=10, pady=8)
        self.savings.grid(row=1, column=2, sticky="ew", padx=(10, 24), pady=8)

        self.line_chart = ChartCard(self, "Income vs Expense")
        self.pie_chart = ChartCard(self, "Expense Breakdown")
        self.line_chart.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=(24, 10), pady=10)
        self.pie_chart.grid(row=2, column=2, sticky="nsew", padx=(10, 24), pady=10)

        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.grid(row=3, column=0, columnspan=3, sticky="ew", padx=24, pady=(0, 22))
        bottom.grid_columnconfigure((0, 1), weight=1)
        self.recent = Card(bottom)
        self.insights = Card(bottom)
        self.recent.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.insights.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        self.refresh()

    def open_expense(self) -> None:
        TransactionModal(self, "Add Expense", lambda data: self._save_expense(data), mode="expense")

    def open_income(self) -> None:
        TransactionModal(self, "Add Income", lambda data: self._save_income(data), mode="income")

    def _save_expense(self, data: dict) -> None:
        self.expenses.add_expense(self.user["id"], data)
        self.refresh_all()

    def _save_income(self, data: dict) -> None:
        self.expenses.add_income(self.user["id"], data)
        self.refresh_all()

    def refresh(self) -> None:
        month = date.today().strftime("%Y-%m")
        settings = self.expenses.settings(self.user["id"])
        self.currency = settings.get("currency", "INR")
        totals = self.expenses.totals(self.user["id"], month)
        self.balance.set_value(money(totals["balance"], self.currency), "Real-time balance")
        used = (totals["expense"] / totals["budget"] * 100) if totals["budget"] else 0
        self.budget.set_value(money(totals["budget"], self.currency), f"{used:.0f}% used this month")
        self.savings.set_value(money(max(totals["balance"], 0), self.currency), "Keep the green line growing")
        if totals["budget"] and totals["expense"] > totals["budget"]:
            messagebox.showwarning("Budget exceeded", "You have exceeded your total monthly budget.")
        self._draw_line()
        self._draw_pie()
        self._fill_recent()
        self._fill_insights()

    def _draw_line(self) -> None:
        df = self.analytics.monthly_compare(self.user["id"])
        fig = Figure(figsize=(6, 3.1), dpi=100)
        ax = fig.add_subplot(111)
        ax.set_facecolor("#FFFFFF")
        if df.empty:
            ax.text(0.5, 0.5, "No data yet", ha="center", va="center", color=GRAY)
        else:
            ax.plot(df.index, df["income"], color=LIME, marker="o", linewidth=2.5, label="Income")
            ax.plot(df.index, df["expenses"], color="#1E1E1E", marker="o", linewidth=2.5, label="Expenses")
            ax.legend(frameon=False)
            ax.tick_params(axis="x", rotation=25)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        self.line_chart.draw(fig)

    def _draw_pie(self) -> None:
        data = self.analytics.category_totals(self.user["id"])
        fig = Figure(figsize=(4, 3.1), dpi=100)
        ax = fig.add_subplot(111)
        if data.empty:
            ax.text(0.5, 0.5, "No expenses", ha="center", va="center", color=GRAY)
        else:
            ax.pie(data.values, labels=data.index, autopct="%1.0f%%", startangle=90, colors=["#A3FF12", "#7DDB00", "#D7F9AA", "#1E1E1E", "#8A8A8A", "#CFE7F5"])
        fig.tight_layout()
        self.pie_chart.draw(fig)

    def _fill_recent(self) -> None:
        for child in self.recent.winfo_children():
            child.destroy()
        ctk.CTkLabel(self.recent, text="Recent Transactions", font=("Inter", 17, "bold"), text_color=TEXT_DARK).pack(anchor="w", padx=18, pady=(16, 8))
        activity = self.expenses.list_activity(self.user["id"], limit=6)
        if not activity:
            ctk.CTkLabel(
                self.recent,
                text="Start from zero. Add your first income or expense to build your live finance view.",
                text_color=GRAY,
                wraplength=440,
                justify="left",
            ).pack(anchor="w", padx=18, pady=(4, 18))
            return
        for item in activity:
            row = ctk.CTkFrame(self.recent, fg_color="transparent")
            row.pack(fill="x", padx=18, pady=4)
            sign = "+" if item["kind"] == "income" else "-"
            color = "#1D7A32" if item["kind"] == "income" else "#D64545"
            ctk.CTkLabel(row, text=item["title"], text_color=TEXT_DARK).pack(side="left")
            ctk.CTkLabel(row, text=f"{sign}{money(item['amount'], self.currency)}", text_color=color).pack(side="right")

    def _fill_insights(self) -> None:
        for child in self.insights.winfo_children():
            child.destroy()
        ctk.CTkLabel(self.insights, text="AI-like Spending Insights", font=("Inter", 17, "bold"), text_color=TEXT_DARK).pack(anchor="w", padx=18, pady=(16, 8))
        for insight in self.analytics.insights(self.user["id"]):
            ctk.CTkLabel(self.insights, text=f"• {insight}", wraplength=470, justify="left", text_color=TEXT_DARK).pack(anchor="w", padx=18, pady=3)
