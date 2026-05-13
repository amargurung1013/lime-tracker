LIME = "#A3FF12"
DARK_LIME = "#7DDB00"
WHITE = "#FFFFFF"
BACKGROUND = "#F5F7F9"
SURFACE = "#FBFCFD"
TEXT_DARK = "#1E1E1E"
GRAY = "#8A8A8A"
PANEL = "#FFFFFF"
LINE = "#E6EBEF"
DARK_BG = "#151716"
DARK_PANEL = "#20231F"

CATEGORIES = [
    "Food",
    "Transport",
    "Housing",
    "Shopping",
    "Health",
    "Entertainment",
    "Bills",
    "Education",
    "Travel",
    "Other",
]

PAYMENT_METHODS = ["Card", "Cash", "Bank Transfer", "Wallet", "UPI", "Other"]
CURRENCIES = ["INR", "USD", "EUR", "GBP", "JPY", "CAD", "AUD"]


def money(value: float, currency: str = "INR") -> str:
    symbols = {"USD": "$", "INR": "₹", "EUR": "€", "GBP": "£", "JPY": "¥"}
    return f"{symbols.get(currency, currency + ' ')}{value:,.2f}"
