from __future__ import annotations

from datetime import date

import customtkinter as ctk

from services.expense_service import ExpenseService
from ui.components.widgets import Card, PrimaryButton, ScrollFrame
from utils.theme import CATEGORIES, TEXT_DARK, money


class BudgetPage(ScrollFrame):
    def __init__(self, master, user: dict):
        super().__init__(master)
        self.user = user
        self.service = ExpenseService()
        self.list = ctk.CTkFrame(self, fg_color="transparent")
        self._build()
        self.refresh()

    def _build(self):
        ctk.CTkLabel(self, text="Budgets", text_color=TEXT_DARK, font=("Inter", 28, "bold")).pack(anchor="w", padx=24, pady=(22, 12))
        form = Card(self)
        form.pack(fill="x", padx=24, pady=8)
        self.month = ctk.CTkEntry(form, width=130)
        self.category = ctk.CTkOptionMenu(form, values=CATEGORIES)
        self.amount = ctk.CTkEntry(form, placeholder_text="Budget amount")
        self.month.insert(0, date.today().strftime("%Y-%m"))
        for widget in (self.month, self.category, self.amount):
            widget.pack(side="left", padx=10, pady=18)
        PrimaryButton(form, text="Save Budget", command=self.save).pack(side="left", padx=10)
        self.list.pack(fill="both", expand=True, padx=24, pady=12)

    def save(self):
        self.service.set_budget(self.user["id"], self.month.get(), self.category.get(), float(self.amount.get() or 0))
        self.refresh()

    def refresh(self):
        for child in self.list.winfo_children():
            child.destroy()
        month = self.month.get() or date.today().strftime("%Y-%m")
        totals = self.service.totals(self.user["id"], month)
        currency = self.service.settings(self.user["id"]).get("currency", "INR")
        for budget in self.service.budgets(self.user["id"], month):
            spent = sum(item["amount"] for item in self.service.list_transactions(self.user["id"], {"category": budget["category"], "month": month}))
            pct = min(1, spent / budget["amount"]) if budget["amount"] else 0
            card = Card(self.list)
            card.pack(fill="x", pady=8)
            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=18, pady=(14, 6))
            ctk.CTkLabel(top, text=budget["category"], font=("Inter", 16, "bold"), text_color=TEXT_DARK).pack(side="left")
            ctk.CTkLabel(top, text=f"{money(spent, currency)} / {money(budget['amount'], currency)}", text_color=TEXT_DARK).pack(side="right")
            ctk.CTkProgressBar(card, progress_color="#A3FF12").pack(fill="x", padx=18, pady=(0, 14))
            card.winfo_children()[-1].set(pct)
        rec = "Recommendation: keep flexible categories below 70% by mid-month."
        if totals["budget"] and totals["expense"] > totals["budget"]:
            rec = "Overspending alert: pause non-essential purchases until income or budget changes."
        ctk.CTkLabel(self.list, text=rec, text_color=TEXT_DARK, font=("Inter", 14, "bold")).pack(anchor="w", pady=12)
