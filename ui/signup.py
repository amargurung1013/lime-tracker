from __future__ import annotations

import customtkinter as ctk

from services.auth_service import AuthService
from ui.components.widgets import PrimaryButton
from utils.theme import BACKGROUND, GRAY, TEXT_DARK, WHITE


class SignupPage(ctk.CTkFrame):
    def __init__(self, master, show_login):
        super().__init__(master, fg_color=BACKGROUND)
        self.auth = AuthService()
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        panel = ctk.CTkFrame(self, fg_color=WHITE, corner_radius=26, border_width=1, border_color="#E7EDF2")
        panel.grid(row=0, column=0, sticky="", padx=24, pady=24)
        panel.configure(width=450, height=560)
        panel.grid_propagate(False)

        ctk.CTkLabel(panel, text="Create your account", text_color=TEXT_DARK, font=("Inter", 29, "bold")).pack(pady=(42, 4))
        ctk.CTkLabel(panel, text="Secure local finance tracking", text_color=GRAY).pack(pady=(0, 26))
        self.name = ctk.CTkEntry(panel, placeholder_text="Full name", width=340, height=46, corner_radius=14)
        self.email = ctk.CTkEntry(panel, placeholder_text="Email", width=340, height=46, corner_radius=14)
        self.password = ctk.CTkEntry(panel, placeholder_text="Password (8+ chars)", show="*", width=340, height=46, corner_radius=14)
        for field in (self.name, self.email, self.password):
            field.pack(pady=8)
        self.message = ctk.CTkLabel(panel, text="", text_color="#D64545", wraplength=330)
        self.message.pack(pady=(6, 0))
        PrimaryButton(panel, text="Sign up", width=340, command=self.signup).pack(pady=12)
        ctk.CTkButton(panel, text="Back to login", fg_color="transparent", hover_color="#EEF5E8", text_color=TEXT_DARK, command=show_login).pack()

    def signup(self) -> None:
        ok, msg = self.auth.register(self.name.get(), self.email.get(), self.password.get())
        self.message.configure(text=msg, text_color="#1D7A32" if ok else "#D64545")
