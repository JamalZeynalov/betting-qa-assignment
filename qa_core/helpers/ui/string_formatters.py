import re


def camelcase_name_to_words(name: str) -> str:
    """Convert class name to human-readable words ("BetSlipBlock" -> "Bet Slip Block")"""
    return re.sub(r"(?<!^)(?=[A-Z])", " ", name)
