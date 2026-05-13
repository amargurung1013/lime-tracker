from __future__ import annotations

import secrets
from datetime import datetime, timedelta
from typing import Optional

import bcrypt

from database.db import execute, query


class AuthService:
    def register(self, full_name: str, email: str, password: str) -> tuple[bool, str]:
        if len(password) < 8:
            return False, "Password must be at least 8 characters."
        if "@" not in email:
            return False, "Enter a valid email address."
        if query("SELECT id FROM users WHERE email = ?", [email.lower().strip()]):
            return False, "This email is already registered."

        hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
        user_id = execute(
            "INSERT INTO users(full_name, email, password_hash) VALUES (?, ?, ?)",
            [full_name.strip(), email.lower().strip(), hashed],
        )
        execute("INSERT INTO settings(user_id, currency) VALUES (?, ?)", [user_id, "INR"])
        return True, "Account created. You can log in now."

    def login(self, email: str, password: str, remember_me: bool) -> tuple[bool, str, Optional[dict]]:
        rows = query("SELECT * FROM users WHERE email = ?", [email.lower().strip()])
        if not rows:
            return False, "Invalid email or password.", None
        user = dict(rows[0])
        if not bcrypt.checkpw(password.encode("utf-8"), user["password_hash"]):
            return False, "Invalid email or password.", None
        token = secrets.token_urlsafe(32)
        expires = datetime.now() + (timedelta(days=30) if remember_me else timedelta(hours=8))
        execute(
            "INSERT INTO sessions(user_id, token, remember_me, expires_at) VALUES (?, ?, ?, ?)",
            [user["id"], token, int(remember_me), expires.isoformat(timespec="seconds")],
        )
        user["session_token"] = token
        return True, "Welcome back.", user

    def resume_session(self) -> Optional[dict]:
        rows = query(
            """
            SELECT users.*, sessions.token AS session_token
            FROM sessions
            JOIN users ON users.id = sessions.user_id
            WHERE datetime(sessions.expires_at) > datetime('now')
            ORDER BY sessions.created_at DESC
            LIMIT 1
            """
        )
        return dict(rows[0]) if rows else None

    def logout(self, token: str) -> None:
        execute("DELETE FROM sessions WHERE token = ?", [token])

    def update_profile(self, user_id: int, full_name: str, email: str, income_goal: float) -> None:
        execute(
            """
            UPDATE users
            SET full_name = ?, email = ?, monthly_income_goal = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            [full_name.strip(), email.lower().strip(), income_goal, user_id],
        )

    def get_user(self, user_id: int) -> dict:
        return dict(query("SELECT * FROM users WHERE id = ?", [user_id])[0])
