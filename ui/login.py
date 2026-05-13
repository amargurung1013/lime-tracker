from __future__ import annotations

import customtkinter as ctk

from services.auth_service import AuthService
from ui.components.widgets import PrimaryButton
from utils.theme import BACKGROUND, GRAY, LIME, TEXT_DARK, WHITE


class LoginPage(ctk.CTkFrame):
    def __init__(self, master, on_login, show_signup):
        super().__init__(master, fg_color=BACKGROUND)
        self.auth = AuthService()
        self.on_login = on_login
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        panel = ctk.CTkFrame(self, fg_color=WHITE, corner_radius=26, border_width=1, border_color="#E7EDF2")
        panel.grid(row=0, column=0, sticky="", padx=24, pady=24)
        panel.configure(width=430, height=520)
        panel.grid_propagate(False)

        ctk.CTkLabel(panel, text="LimeLedger", text_color=TEXT_DARK, font=("Inter", 34, "bold")).pack(pady=(42, 4))
        ctk.CTkLabel(panel, text="Premium expense intelligence", text_color=GRAY, font=("Inter", 14)).pack(pady=(0, 28))
        self.email = ctk.CTkEntry(panel, placeholder_text="Email", width=330, height=46, corner_radius=14)
        self.email.pack(pady=8)
        self.password = ctk.CTkEntry(panel, placeholder_text="Password", show="*", width=330, height=46, corner_radius=14)
        self.password.pack(pady=8)
        self.remember = ctk.CTkCheckBox(panel, text="Remember me", checkbox_width=20, checkbox_height=20, fg_color=LIME, text_color=TEXT_DARK)
        self.remember.pack(anchor="w", padx=50, pady=(6, 16))
        self.message = ctk.CTkLabel(panel, text="", text_color="#D64545")
        self.message.pack()
        PrimaryButton(panel, text="Login", width=330, command=self.login).pack(pady=10)
        ctk.CTkButton(panel, text="Create account", fg_color="transparent", hover_color="#EEF5E8", text_color=TEXT_DARK, command=show_signup).pack()

    def login(self) -> None:
        ok, message, user = self.auth.login(self.email.get(), self.password.get(), bool(self.remember.get()))
        self.message.configure(text=message, text_color="#1D7A32" if ok else "#D64545")
        if ok and user:
            self.on_login(user)
