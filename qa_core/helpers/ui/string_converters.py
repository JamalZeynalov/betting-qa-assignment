def format_money(amount: float) -> str:
    """Format an amount the same way as the UI does (1 -> "€1.00")"""
    return f"€{amount:,.2f}"
