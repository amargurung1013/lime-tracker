from __future__ import annotations

import customtkinter as ctk
from tkinter import messagebox

from services.auth_service import AuthService
from services.expense_service import ExpenseService
from ui.analytics import AnalyticsPage
from ui.budget import BudgetPage
from ui.dashboard import DashboardPage
from ui.history import HistoryPage
from ui.login import LoginPage
from ui.profile import ProfilePage
from ui.settings import SettingsPage
from ui.signup import SignupPage
from utils.theme import BACKGROUND, DARK_BG, DARK_LIME, LIME, TEXT_DARK, WHITE


class ExpenseTrackerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("LimeLedger Expense Tracker")
        self.geometry("1280x820")
        self.minsize(1080, 700)
        self.auth = AuthService()
        self.expense_service = ExpenseService()
        self.user = None
        self.current_page = None
        ctk.set_appearance_mode("Light")
        ctk.set_default_color_theme("green")
        self.show_splash()
        self.after(900, self.start_auth_flow)
        self.bind("<Control-n>", lambda _: self.show_page("History"))
        self.bind("<Control-q>", lambda _: self.logout())

    def show_splash(self):
        self.clear()
        frame = ctk.CTkFrame(self, fg_color=LIME)
        frame.pack(fill="both", expand=True)
        ctk.CTkLabel(frame, text="LimeLedger", text_color=TEXT_DARK, font=("Inter", 48, "bold")).place(relx=0.5, rely=0.46, anchor="center")
        ctk.CTkLabel(frame, text="Loading your finance command center", text_color=TEXT_DARK, font=("Inter", 15)).place(relx=0.5, rely=0.54, anchor="center")
        bar = ctk.CTkProgressBar(frame, width=280, progress_color=TEXT_DARK)
        bar.place(relx=0.5, rely=0.61, anchor="center")
        bar.set(0.72)

    def start_auth_flow(self):
        user = self.auth.resume_session()
        if user:
            self.login_success(user)
        else:
            self.show_login()

    def clear(self):
        for child in self.winfo_children():
            child.destroy()

    def show_login(self):
        self.clear()
        LoginPage(self, self.login_success, self.show_signup).pack(fill="both", expand=True)

    def show_signup(self):
        self.clear()
        SignupPage(self, self.show_login).pack(fill="both", expand=True)

    def login_success(self, user: dict):
        self.user = user
        self.build_shell()

    def build_shell(self):
        self.clear()
        settings = self.expense_service.settings(self.user["id"])
        self.apply_theme(settings.get("theme_mode", "Light"))
        self.sidebar = ctk.CTkFrame(self, width=246, fg_color=WHITE, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.content = ctk.CTkFrame(self, fg_color=BACKGROUND, corner_radius=0)
        self.content.pack(side="right", fill="both", expand=True)
        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=18, pady=(26, 24))
        ctk.CTkFrame(brand, width=42, height=42, corner_radius=14, fg_color=LIME).pack(side="left")
        ctk.CTkLabel(brand, text="LimeLedger", text_color=TEXT_DARK, font=("Inter", 23, "bold")).pack(side="left", padx=10)
        for name in ["Dashboard", "Analytics", "Budget", "History", "Settings", "Profile"]:
            ctk.CTkButton(
                self.sidebar,
                text=name,
                anchor="w",
                fg_color="transparent",
                hover_color="#EAF8D8",
                text_color=TEXT_DARK,
                height=46,
                corner_radius=14,
                font=("Inter", 14, "bold"),
                command=lambda page=name: self.show_page(page),
            ).pack(fill="x", padx=14, pady=4)
        ctk.CTkButton(
            self.sidebar,
            text="Logout",
            anchor="w",
            fg_color="#1E1E1E",
            hover_color=DARK_LIME,
            text_color=WHITE,
            height=44,
            corner_radius=12,
            command=self.logout,
        ).pack(side="bottom", fill="x", padx=14, pady=22)
        self.show_page("Dashboard")

    def show_page(self, name: str):
        if not self.user or not hasattr(self, "content"):
            return
        for child in self.content.winfo_children():
            child.destroy()
        classes = {
            "Dashboard": lambda: DashboardPage(self.content, self.user, self.refresh_current),
            "Analytics": lambda: AnalyticsPage(self.content, self.user),
            "Budget": lambda: BudgetPage(self.content, self.user),
            "History": lambda: HistoryPage(self.content, self.user, self.refresh_current),
            "Settings": lambda: SettingsPage(self.content, self.user, self.apply_theme, self.refresh_current),
            "Profile": lambda: ProfilePage(self.content, self.user, self.profile_updated),
        }
        self.current_page = classes[name]()
        self.current_page.pack(fill="both", expand=True)

    def refresh_current(self):
        if self.current_page and hasattr(self.current_page, "refresh"):
            self.current_page.refresh()

    def profile_updated(self, user: dict):
        self.user = user

    def apply_theme(self, mode: str):
        ctk.set_appearance_mode(mode)
        self.configure(fg_color=DARK_BG if mode == "Dark" else BACKGROUND)

    def logout(self):
        if self.user and self.user.get("session_token"):
            self.auth.logout(self.user["session_token"])
        self.user = None
        self.show_login()

    def report_error(self, exc: Exception):
        messagebox.showerror("LimeLedger", str(exc))
