import re


def money_to_float(text: str) -> float:
    """Convert a money label to a number ("Balance: €1,120.50" -> 1120.5)"""
    found = re.search(r"-?\d[\d,]*(\.\d+)?", text)
    assert found, f"No amount found in text: '{text}'"

    return float(found.group(0).replace(",", ""))


def format_money(amount: float) -> str:
    """Format an amount the same way as the UI does (1 -> "€1.00")"""
    return f"€{amount:,.2f}"
