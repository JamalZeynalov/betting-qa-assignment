from dataclasses import dataclass


@dataclass
class Resources:
    """Is dedicated to have a single parent class for all resources"""

    base: str


@dataclass
class BettingApiResources(Resources):
    """Resources for Betting API"""

    matches: str
    balance: str
    place_bet: str
    reset_balance: str


BETTING_API_RESOURCES = BettingApiResources(
    base="/api",
    matches="/matches",
    balance="/balance",
    place_bet="/place-bet",
    reset_balance="/reset-balance",
)
