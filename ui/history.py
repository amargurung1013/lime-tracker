from __future__ import annotations

from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from services.expense_service import ExpenseService
from ui.components.widgets import Card, GhostButton, PrimaryButton, ScrollFrame
from ui.modals import TransactionModal
from utils.theme import CATEGORIES, TEXT_DARK, money


class HistoryPage(ScrollFrame):
    def __init__(self, master, user: dict, refresh_all):
        super().__init__(master)
        self.user = user
        self.refresh_all = refresh_all
        self.service = ExpenseService()
        self.selected: dict | None = None
        self.rows = ctk.CTkFrame(self, fg_color="transparent")
        self._build()
        self.refresh()

    def _build(self):
        ctk.CTkLabel(self, text="Transaction History", text_color=TEXT_DARK, font=("Inter", 28, "bold")).pack(anchor="w", padx=24, pady=(22, 12))
        filters = Card(self)
        filters.pack(fill="x", padx=24, pady=8)
        filters.grid_columnconfigure(0, weight=1)
        filters.grid_columnconfigure(1, weight=0)
        fields = ctk.CTkFrame(filters, fg_color="transparent")
        fields.grid(row=0, column=0, sticky="ew", padx=14, pady=14)
        buttons = ctk.CTkFrame(filters, fg_color="transparent")
        buttons.grid(row=0, column=1, sticky="e", padx=14, pady=14)
        self.search = ctk.CTkEntry(fields, placeholder_text="Search title, notes, tags", height=40)
        self.category = ctk.CTkOptionMenu(fields, values=["All"] + CATEGORIES, height=40)
        self.month = ctk.CTkEntry(fields, placeholder_text="YYYY-MM", width=108, height=40)
        self.sort = ctk.CTkOptionMenu(fields, values=["date DESC", "date ASC", "amount DESC", "amount ASC", "category ASC"], height=40)
        fields.grid_columnconfigure(0, weight=1)
        for col, widget in enumerate((self.search, self.category, self.month, self.sort)):
            widget.grid(row=0, column=col, sticky="ew", padx=6)
        PrimaryButton(buttons, text="Apply", width=86, command=self.refresh).pack(side="left", padx=4)
        GhostButton(buttons, text="Import CSV", width=104, command=self.import_csv).pack(side="left", padx=4)
        GhostButton(buttons, text="Export", width=86, command=self.export).pack(side="left", padx=4)

        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(fill="x", padx=24, pady=4)
        PrimaryButton(actions, text="+ Expense", width=110, command=self.add_expense).pack(side="left", padx=(0, 8))
        GhostButton(actions, text="+ Income", width=100, command=self.add_income).pack(side="left")
        GhostButton(actions, text="Edit Selected", width=120, command=self.edit_selected).pack(side="right", padx=8)
        GhostButton(actions, text="Delete Selected", width=130, command=self.delete_selected).pack(side="right")
        self.rows.pack(fill="both", expand=True, padx=24, pady=8)

    def filters(self) -> dict:
        return {"search": self.search.get(), "category": self.category.get(), "month": self.month.get(), "sort": self.sort.get()}

    def refresh(self):
        for child in self.rows.winfo_children():
            child.destroy()
        currency = self.service.settings(self.user["id"]).get("currency", "INR")
        transactions = self.service.list_transactions(self.user["id"], self.filters())
        income = self.service.list_income(self.user["id"])
        items = sorted(transactions + income, key=lambda row: row["date"], reverse=True)
        for item in items:
            row = Card(self.rows, fg_color="#FFFFFF")
            row.pack(fill="x", pady=5)
            row.bind("<Button-1>", lambda _, data=item, frame=row: self.select(data, frame))
            for text, width in [
                (item["date"], 100),
                (item["title"], 210),
                (item["category"], 130),
                (item.get("payment_method", "Income"), 130),
                (money(item["amount"], currency), 130),
                (item["kind"], 90),
            ]:
                label = ctk.CTkLabel(row, text=text, width=width, anchor="w", text_color=TEXT_DARK)
                label.pack(side="left", padx=10, pady=12)
                label.bind("<Button-1>", lambda _, data=item, frame=row: self.select(data, frame))

    def select(self, item: dict, frame):
        self.selected = item
        for child in self.rows.winfo_children():
            child.configure(border_color="#E9EEF2")
        frame.configure(border_color="#A3FF12")

    def add_expense(self):
        TransactionModal(self, "Add Expense", lambda data: self._add_expense(data), mode="expense")

    def _add_expense(self, data):
        self.service.add_expense(self.user["id"], data)
        self.refresh_all()

    def add_income(self):
        TransactionModal(self, "Add Income", lambda data: self._add_income(data), mode="income")

    def _add_income(self, data):
        self.service.add_income(self.user["id"], data)
        self.refresh_all()

    def edit_selected(self):
        if not self.selected or self.selected["kind"] != "expense":
            messagebox.showinfo("Select an expense", "Only expenses can be edited in this view.")
            return
        TransactionModal(self, "Edit Expense", lambda data: self._update(data), initial=self.selected, mode="expense")

    def _update(self, data):
        self.service.update_expense(self.selected["id"], self.user["id"], data)
        self.refresh_all()

    def delete_selected(self):
        if not self.selected or self.selected["kind"] != "expense":
            messagebox.showinfo("Select an expense", "Only expenses can be deleted in this view.")
            return
        if messagebox.askyesno("Delete expense", "Delete the selected expense?"):
            self.service.delete_expense(self.selected["id"], self.user["id"])
            self.selected = None
            self.refresh_all()

    def export(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv"), ("Excel", "*.xlsx")])
        if path:
            self.service.export_transactions(self.user["id"], Path(path))
            messagebox.showinfo("Export complete", f"Saved to {path}")

    def import_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
        if path:
            count = self.service.import_csv(self.user["id"], Path(path))
            messagebox.showinfo("Import complete", f"Imported {count} expenses.")
            self.refresh_all()
