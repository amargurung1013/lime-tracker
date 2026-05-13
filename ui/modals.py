from __future__ import annotations

from datetime import date

import customtkinter as ctk
from tkinter import TclError, messagebox

try:
    from tkcalendar import DateEntry
except Exception:  # pragma: no cover
    DateEntry = None

from ui.components.widgets import PrimaryButton
from utils.theme import CATEGORIES, LINE, PAYMENT_METHODS, TEXT_DARK, WHITE


class TransactionModal(ctk.CTkToplevel):
    def __init__(self, master, title: str, on_save, initial: dict | None = None, mode: str = "expense"):
        super().__init__(master)
        self.title(title)
        self.geometry("520x760")
        self.configure(fg_color=WHITE)
        self.resizable(False, False)
        self.on_save = on_save
        self.mode = mode
        self.initial = initial or {}
        self.transient(master)
        self.protocol("WM_DELETE_WINDOW", self.close)

        container = ctk.CTkScrollableFrame(
            self,
            fg_color="#FBFCFD",
            corner_radius=22,
            border_width=1,
            border_color=LINE,
            scrollbar_button_color="#DDE5EA",
            scrollbar_button_hover_color="#C8D3DB",
        )
        container.pack(fill="both", expand=True, padx=22, pady=22)
        ctk.CTkLabel(container, text=title, text_color=TEXT_DARK, font=("Inter", 23, "bold")).pack(anchor="w", padx=22, pady=(22, 12))
        ctk.CTkLabel(
            container,
            text="This entry updates your dashboard balance and charts as soon as you save.",
            text_color="#6E767D",
            font=("Inter", 12),
            wraplength=420,
            justify="left",
        ).pack(anchor="w", padx=22, pady=(0, 10))

        self.title_entry = self._entry(container, "Title")
        self.amount = self._entry(container, "Amount in rupees")
        self.category = ctk.CTkOptionMenu(
            container,
            values=(["Salary", "Side Income", "Investment", "Gift", "Other"] if mode == "income" else CATEGORIES),
            height=44,
            fg_color=WHITE,
            button_color="#A3FF12",
            button_hover_color="#7DDB00",
            text_color=TEXT_DARK,
            dropdown_text_color=TEXT_DARK,
            dropdown_fg_color=WHITE,
        )
        self.method = ctk.CTkOptionMenu(
            container,
            values=PAYMENT_METHODS,
            height=44,
            fg_color=WHITE,
            button_color="#A3FF12",
            button_hover_color="#7DDB00",
            text_color=TEXT_DARK,
            dropdown_text_color=TEXT_DARK,
            dropdown_fg_color=WHITE,
        )
        for label, widget in (
            ("Name", self.title_entry),
            ("Amount", self.amount),
            ("Category", self.category),
        ):
            self._add_label(container, label)
            widget.pack(fill="x", padx=22, pady=(0, 7))
        if mode == "expense":
            self._add_label(container, "Payment Method")
            self.method.pack(fill="x", padx=22, pady=(0, 7))

        self._add_label(container, "Date")
        if DateEntry:
            self.date_entry = DateEntry(container, date_pattern="yyyy-mm-dd")
            self.date_entry.pack(fill="x", padx=22, pady=(0, 7), ipady=8)
        else:
            self.date_entry = self._entry(container, "YYYY-MM-DD")
            self.date_entry.pack(fill="x", padx=22, pady=(0, 7))
            self.date_entry.insert(0, date.today().isoformat())

        self.tags = self._entry(container, "Tags")
        self.notes = ctk.CTkTextbox(
            container,
            height=120,
            corner_radius=12,
            fg_color=WHITE,
            text_color=TEXT_DARK,
            border_width=1,
            border_color=LINE,
        )
        if mode == "expense":
            self._add_label(container, "Tags")
            self.tags.pack(fill="x", padx=22, pady=(0, 7))
        self._add_label(container, "Text / Notes")
        self.notes.pack(fill="x", padx=22, pady=(0, 7))
        self.recurring = ctk.CTkCheckBox(container, text="Recurring monthly", text_color=TEXT_DARK)
        if mode == "expense":
            self.recurring.pack(anchor="w", padx=22, pady=8)
        PrimaryButton(container, text="Save", command=self.save).pack(fill="x", padx=22, pady=(12, 18))

        self._hydrate()
        self.after(80, self._activate_modal)

    def _add_label(self, master, text: str) -> None:
        ctk.CTkLabel(master, text=text, text_color="#56616A", font=("Inter", 12, "bold")).pack(anchor="w", padx=24, pady=(3, 3))

    def _entry(self, master, placeholder: str) -> ctk.CTkEntry:
        return ctk.CTkEntry(
            master,
            placeholder_text=placeholder,
            height=44,
            corner_radius=12,
            fg_color=WHITE,
            text_color=TEXT_DARK,
            placeholder_text_color="#8A8A8A",
            border_color=LINE,
        )

    def _activate_modal(self) -> None:
        self.update_idletasks()
        self.deiconify()
        self.lift()
        self.focus_force()
        self.title_entry.focus_set()
        try:
            self.grab_set()
        except TclError:
            self.after(80, self._activate_modal)

    def _hydrate(self) -> None:
        data = self.initial
        self.title_entry.insert(0, data.get("title", ""))
        self.amount.insert(0, str(data.get("amount", "")))
        if data.get("category"):
            self.category.set(data["category"])
        if data.get("payment_method"):
            self.method.set(data["payment_method"])
        if DateEntry and data.get("date"):
            self.date_entry.set_date(data["date"])
        elif data.get("date"):
            self.date_entry.delete(0, "end")
            self.date_entry.insert(0, data["date"])
        self.tags.insert(0, data.get("tags", ""))
        self.notes.insert("1.0", data.get("notes", ""))
        if data.get("recurring_status"):
            self.recurring.select()

    def save(self) -> None:
        try:
            amount = float(self.amount.get())
            if amount < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid amount", "Enter a positive amount.")
            return
        item_date = self.date_entry.get_date().isoformat() if DateEntry else self.date_entry.get()
        data = {
            "title": self.title_entry.get().strip(),
            "amount": amount,
            "category": self.category.get(),
            "payment_method": self.method.get(),
            "date": item_date,
            "notes": self.notes.get("1.0", "end").strip(),
            "tags": self.tags.get().strip(),
            "recurring_status": bool(self.recurring.get()),
        }
        if not data["title"]:
            messagebox.showerror("Missing title", "Please enter a title.")
            return
        self.on_save(data)
        self.close()

    def close(self) -> None:
        try:
            self.grab_release()
        except TclError:
            pass
        self.destroy()
