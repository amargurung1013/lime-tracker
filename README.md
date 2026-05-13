# LimeLedger Expense Tracker

A modern desktop expense tracker built with Python, CustomTkinter, SQLite, Matplotlib, Pandas, Pillow, bcrypt, tkcalendar, and python-dotenv.

## Features

- Secure signup/login with bcrypt password hashing
- Session persistence and remember-me support
- Dashboard cards, recent transactions, pie charts, trend charts, and spending insights
- Expense and income management
- Search, filters, sorting, edit/delete, notes, tags, recurring expense capture
- Monthly and category budgets with progress bars and overspending alerts
- Analytics: category pie chart, income vs expense, heatmap, savings trends
- CSV/Excel export, CSV import, database backup and restore
- Settings for light/dark mode, Indian currency defaults, notifications, and backup preference
- Profile editing with zero starting balances for new accounts

## Setup

```bash
cd expense_tracker
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

If your system command is `python` instead of `python3.12`, use that as long as it is Python 3.12 or newer.

## Starting Balance

New accounts start from ₹0.00. Add income, expenses, recurring items, and budgets from the Dashboard or Transaction History screens.

## CSV Import Format

Required columns:

```text
title,amount,category,payment_method,date
```

Optional columns:

```text
notes,tags,recurring_status
```

Dates should use `YYYY-MM-DD`.
