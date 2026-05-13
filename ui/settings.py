from __future__ import annotations

from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from services.expense_service import ExpenseService
from ui.components.widgets import Card, GhostButton, PrimaryButton, ScrollFrame
from utils.theme import CURRENCIES, TEXT_DARK


class SettingsPage(ScrollFrame):
    def __init__(self, master, user: dict, apply_theme, refresh_all):
        super().__init__(master)
        self.user = user
        self.apply_theme = apply_theme
        self.refresh_all = refresh_all
        self.service = ExpenseService()
        self.settings = self.service.settings(user["id"])
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="Settings", text_color=TEXT_DARK, font=("Inter", 28, "bold")).pack(anchor="w", padx=24, pady=(22, 12))
        card = Card(self)
        card.pack(fill="x", padx=24, pady=8)
        self.theme = ctk.CTkSwitch(card, text="Dark mode", command=self.save_theme)
        self.theme.pack(anchor="w", padx=18, pady=14)
        if self.settings.get("theme_mode") == "Dark":
            self.theme.select()
        ctk.CTkLabel(card, text="Currency", text_color=TEXT_DARK).pack(anchor="w", padx=18)
        self.currency = ctk.CTkOptionMenu(card, values=CURRENCIES, command=self.save_currency)
        self.currency.set(self.settings.get("currency", "INR"))
        self.currency.pack(anchor="w", padx=18, pady=(4, 14))
        self.notifications = ctk.CTkSwitch(card, text="Notifications enabled", command=self.save_notifications)
        self.notifications.pack(anchor="w", padx=18, pady=10)
        if self.settings.get("notifications_enabled"):
            self.notifications.select()
        self.backup = ctk.CTkSwitch(card, text="Auto backup", command=self.save_backup)
        self.backup.pack(anchor="w", padx=18, pady=(0, 16))
        if self.settings.get("auto_backup"):
            self.backup.select()

        data = Card(self)
        data.pack(fill="x", padx=24, pady=12)
        ctk.CTkLabel(data, text="Data", text_color=TEXT_DARK, font=("Inter", 18, "bold")).pack(anchor="w", padx=18, pady=(16, 8))
        PrimaryButton(data, text="Backup Database", command=self.backup_db).pack(anchor="w", padx=18, pady=6)
        GhostButton(data, text="Restore Database", command=self.restore_db).pack(anchor="w", padx=18, pady=(6, 18))

    def save_theme(self):
        value = "Dark" if self.theme.get() else "Light"
        self.service.save_setting(self.user["id"], "theme_mode", value)
        self.apply_theme(value)

    def save_currency(self, value):
        self.service.save_setting(self.user["id"], "currency", value)
        self.refresh_all()

    def save_notifications(self):
        self.service.save_setting(self.user["id"], "notifications_enabled", int(self.notifications.get()))

    def save_backup(self):
        self.service.save_setting(self.user["id"], "auto_backup", int(self.backup.get()))

    def backup_db(self):
        target = self.service.backup_database(Path(__file__).resolve().parents[1] / "backups")
        messagebox.showinfo("Backup complete", f"Saved backup to {target}")

    def restore_db(self):
        path = filedialog.askopenfilename(filetypes=[("SQLite Database", "*.db")])
        if path and messagebox.askyesno("Restore database", "The app will use this database copy immediately. Continue?"):
            self.service.restore_database(Path(path))
            messagebox.showinfo("Restore complete", "Database restored. Restart the app to reload all data.")
