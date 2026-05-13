from __future__ import annotations

from datetime import date

import pandas as pd

from database.db import query


class AnalyticsService:
    def expense_frame(self, user_id: int) -> pd.DataFrame:
        rows = [dict(row) for row in query("SELECT * FROM expenses WHERE user_id = ?", [user_id])]
        df = pd.DataFrame(rows)
        if df.empty:
            return pd.DataFrame(columns=["date", "amount", "category", "month"])
        df["date"] = pd.to_datetime(df["date"])
        df["month"] = df["date"].dt.strftime("%Y-%m")
        return df

    def income_frame(self, user_id: int) -> pd.DataFrame:
        rows = [dict(row) for row in query("SELECT * FROM income WHERE user_id = ?", [user_id])]
        df = pd.DataFrame(rows)
        if df.empty:
            return pd.DataFrame(columns=["date", "amount", "category", "month"])
        df["date"] = pd.to_datetime(df["date"])
        df["month"] = df["date"].dt.strftime("%Y-%m")
        return df

    def category_totals(self, user_id: int) -> pd.Series:
        df = self.expense_frame(user_id)
        return df.groupby("category")["amount"].sum().sort_values(ascending=False) if not df.empty else pd.Series(dtype=float)

    def monthly_compare(self, user_id: int) -> pd.DataFrame:
        expenses = self.expense_frame(user_id).groupby("month")["amount"].sum().rename("expenses")
        income = self.income_frame(user_id).groupby("month")["amount"].sum().rename("income")
        return pd.concat([income, expenses], axis=1).fillna(0).tail(12)

    def heatmap_data(self, user_id: int) -> pd.DataFrame:
        df = self.expense_frame(user_id)
        if df.empty:
            return pd.DataFrame()
        df["weekday"] = df["date"].dt.day_name().str[:3]
        df["week"] = df["date"].dt.isocalendar().week.astype(int)
        return df.pivot_table(index="weekday", columns="week", values="amount", aggfunc="sum").fillna(0)

    def insights(self, user_id: int) -> list[str]:
        df = self.expense_frame(user_id)
        inc = self.income_frame(user_id)
        if df.empty:
            return ["Add a few expenses and LimeLedger will start finding patterns."]
        month = date.today().strftime("%Y-%m")
        current = df[df["month"] == month]
        total = float(current["amount"].sum()) if not current.empty else 0
        income_total = float(inc[inc["month"] == month]["amount"].sum()) if not inc.empty else 0
        top = current.groupby("category")["amount"].sum().sort_values(ascending=False)
        ideas = []
        if not top.empty:
            ideas.append(f"{top.index[0]} is your largest category this month at {top.iloc[0]:,.2f}.")
        if income_total:
            rate = max(0, (income_total - total) / income_total)
            ideas.append(f"Your projected savings rate is {rate:.0%}; nudging flexible spending down 5% would improve it.")
        if len(top) >= 2 and top.iloc[0] > top.iloc[1] * 1.8:
            ideas.append(f"Spending is concentrated in {top.index[0]}; set a category budget there first.")
        ideas.append("Recurring charges are grouped separately so subscription creep is easier to spot.")
        return ideas[:4]
