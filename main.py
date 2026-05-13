from __future__ import annotations

from pathlib import Path

from database.db import init_db
from ui.app import ExpenseTrackerApp
from utils.assets import ensure_assets


def main() -> None:
    root = Path(__file__).resolve().parent
    ensure_assets(root)
    init_db()
    app = ExpenseTrackerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
