from __future__ import annotations

from tkinter import messagebox

import customtkinter as ctk

from services.auth_service import AuthService
from ui.components.widgets import Card, PrimaryButton, ScrollFrame
from utils.theme import TEXT_DARK


class ProfilePage(ScrollFrame):
    def __init__(self, master, user: dict, on_update):
        super().__init__(master)
        self.user = user
        self.on_update = on_update
        self.auth = AuthService()
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="Profile", text_color=TEXT_DARK, font=("Inter", 28, "bold")).pack(anchor="w", padx=24, pady=(22, 12))
        card = Card(self)
        card.pack(fill="x", padx=24, pady=8)
        self.name = ctk.CTkEntry(card, placeholder_text="Full name", height=42)
        self.email = ctk.CTkEntry(card, placeholder_text="Email", height=42)
        self.goal = ctk.CTkEntry(card, placeholder_text="Monthly income goal", height=42)
        self.name.insert(0, self.user.get("full_name", ""))
        self.email.insert(0, self.user.get("email", ""))
        self.goal.insert(0, str(self.user.get("monthly_income_goal") or 0))
        for widget in (self.name, self.email, self.goal):
            widget.pack(fill="x", padx=18, pady=8)
        PrimaryButton(card, text="Save Profile", command=self.save).pack(anchor="w", padx=18, pady=(8, 18))

    def save(self):
        self.auth.update_profile(self.user["id"], self.name.get(), self.email.get(), float(self.goal.get() or 0))
        self.user.update(self.auth.get_user(self.user["id"]))
        self.on_update(self.user)
        messagebox.showinfo("Profile saved", "Your profile has been updated.")
