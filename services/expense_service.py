from __future__ import annotations

import shutil
from datetime import date, datetime
from pathlib import Path

import pandas as pd

from database.db import DB_PATH, execute, execute_many, query
from utils.theme import CATEGORIES


class ExpenseService:
    def add_expense(self, user_id: int, data: dict) -> int:
        expense_id = execute(
            """
            INSERT INTO expenses(user_id, title, amount, category, payment_method, date, notes, tags, recurring_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                user_id,
                data["title"],
                float(data["amount"]),
                data["category"],
                data["payment_method"],
                data["date"],
                data.get("notes", ""),
                data.get("tags", ""),
                int(data.get("recurring_status", 0)),
            ],
        )
        if data.get("recurring_status"):
            execute(
                """
                INSERT INTO recurring_expenses(user_id, expense_id, title, amount, category, payment_method, frequency, next_due_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [user_id, expense_id, data["title"], float(data["amount"]), data["category"], data["payment_method"], "Monthly", data["date"]],
            )
        return expense_id

    def update_expense(self, expense_id: int, user_id: int, data: dict) -> None:
        execute(
            """
            UPDATE expenses
            SET title = ?, amount = ?, category = ?, payment_method = ?, date = ?, notes = ?, tags = ?,
                recurring_status = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ? AND user_id = ?
            """,
            [
                data["title"],
                float(data["amount"]),
                data["category"],
                data["payment_method"],
                data["date"],
                data.get("notes", ""),
                data.get("tags", ""),
                int(data.get("recurring_status", 0)),
                expense_id,
                user_id,
            ],
        )

    def delete_expense(self, expense_id: int, user_id: int) -> None:
        execute("DELETE FROM expenses WHERE id = ? AND user_id = ?", [expense_id, user_id])

    def add_income(self, user_id: int, data: dict) -> int:
        return execute(
            "INSERT INTO income(user_id, title, amount, category, date, notes) VALUES (?, ?, ?, ?, ?, ?)",
            [user_id, data["title"], float(data["amount"]), data["category"], data["date"], data.get("notes", "")],
        )

    def list_transactions(self, user_id: int, filters: dict | None = None) -> list[dict]:
        filters = filters or {}
        sql = "SELECT *, 'expense' AS kind FROM expenses WHERE user_id = ?"
        params: list = [user_id]
        if filters.get("search"):
            sql += " AND (title LIKE ? OR category LIKE ? OR tags LIKE ? OR notes LIKE ?)"
            term = f"%{filters['search']}%"
            params.extend([term, term, term, term])
        if filters.get("category") and filters["category"] != "All":
            sql += " AND category = ?"
            params.append(filters["category"])
        if filters.get("month"):
            sql += " AND strftime('%Y-%m', date) = ?"
            params.append(filters["month"])
        if filters.get("min_amount"):
            sql += " AND amount >= ?"
            params.append(float(filters["min_amount"]))
        if filters.get("max_amount"):
            sql += " AND amount <= ?"
            params.append(float(filters["max_amount"]))
        sort = filters.get("sort", "date DESC")
        allowed = {"date DESC", "date ASC", "amount DESC", "amount ASC", "category ASC"}
        sql += f" ORDER BY {sort if sort in allowed else 'date DESC'}"
        return [dict(row) for row in query(sql, params)]

    def list_income(self, user_id: int) -> list[dict]:
        return [dict(row) for row in query("SELECT *, 'income' AS kind FROM income WHERE user_id = ? ORDER BY date DESC", [user_id])]

    def list_activity(self, user_id: int, limit: int | None = None) -> list[dict]:
        sql = """
            SELECT id, title, amount, category, payment_method, date, notes, tags,
                   recurring_status, 'expense' AS kind
            FROM expenses
            WHERE user_id = ?
            UNION ALL
            SELECT id, title, amount, category, 'Income' AS payment_method, date, notes,
                   '' AS tags, 0 AS recurring_status, 'income' AS kind
            FROM income
            WHERE user_id = ?
            ORDER BY date DESC, id DESC
        """
        params: list = [user_id, user_id]
        if limit:
            sql += " LIMIT ?"
            params.append(limit)
        return [dict(row) for row in query(sql, params)]

    def totals(self, user_id: int, month: str | None = None) -> dict:
        clause = "user_id = ?"
        params: list = [user_id]
        if month:
            clause += " AND strftime('%Y-%m', date) = ?"
            params.append(month)
        expenses = query(f"SELECT COALESCE(SUM(amount), 0) total FROM expenses WHERE {clause}", params)[0]["total"]
        income = query(f"SELECT COALESCE(SUM(amount), 0) total FROM income WHERE {clause}", params)[0]["total"]
        budgets = query("SELECT COALESCE(SUM(amount), 0) total FROM budgets WHERE user_id = ? AND month = ?", [user_id, month or date.today().strftime("%Y-%m")])[0]["total"]
        return {"expense": float(expenses), "income": float(income), "balance": float(income) - float(expenses), "budget": float(budgets)}

    def set_budget(self, user_id: int, month: str, category: str, amount: float) -> None:
        execute(
            """
            INSERT INTO budgets(user_id, month, category, amount)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, month, category) DO UPDATE SET amount = excluded.amount, updated_at = CURRENT_TIMESTAMP
            """,
            [user_id, month, category, float(amount)],
        )

    def budgets(self, user_id: int, month: str) -> list[dict]:
        return [dict(row) for row in query("SELECT * FROM budgets WHERE user_id = ? AND month = ? ORDER BY category", [user_id, month])]

    def save_setting(self, user_id: int, key: str, value) -> None:
        if key not in {"theme_mode", "currency", "notifications_enabled", "auto_backup", "primary_color"}:
            raise ValueError("Unsupported setting")
        execute(f"UPDATE settings SET {key} = ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ?", [value, user_id])

    def settings(self, user_id: int) -> dict:
        rows = query("SELECT * FROM settings WHERE user_id = ?", [user_id])
        if not rows:
            execute("INSERT INTO settings(user_id) VALUES (?)", [user_id])
            rows = query("SELECT * FROM settings WHERE user_id = ?", [user_id])
        settings = dict(rows[0])
        if not settings.get("currency"):
            self.save_setting(user_id, "currency", "INR")
            settings["currency"] = "INR"
        return settings

    def export_transactions(self, user_id: int, path: Path) -> None:
        df = pd.DataFrame(self.list_transactions(user_id))
        if path.suffix.lower() == ".xlsx":
            df.to_excel(path, index=False)
        else:
            df.to_csv(path, index=False)

    def import_csv(self, user_id: int, path: Path) -> int:
        df = pd.read_csv(path)
        required = {"title", "amount", "category", "payment_method", "date"}
        missing = required.difference(df.columns)
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
        rows = []
        for _, row in df.iterrows():
            category = row.get("category", "Other")
            rows.append(
                [
                    user_id,
                    str(row["title"]),
                    float(row["amount"]),
                    category if category in CATEGORIES else "Other",
                    str(row.get("payment_method", "Card")),
                    str(row["date"]),
                    str(row.get("notes", "")),
                    str(row.get("tags", "")),
                    int(row.get("recurring_status", 0) or 0),
                ]
            )
        execute_many(
            """
            INSERT INTO expenses(user_id, title, amount, category, payment_method, date, notes, tags, recurring_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        return len(rows)

    def backup_database(self, destination: Path) -> Path:
        destination.mkdir(parents=True, exist_ok=True)
        target = destination / f"expense_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        shutil.copy2(DB_PATH, target)
        return target

    def restore_database(self, source: Path) -> None:
        shutil.copy2(source, DB_PATH)
