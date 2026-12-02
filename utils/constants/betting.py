from enum import StrEnum


class Selection(StrEnum):
    """Bet selection values accepted by the API"""

    HOME = "HOME"
    DRAW = "DRAW"
    AWAY = "AWAY"


ODDS_BUTTON_LABELS = {
    Selection.HOME: "1",
    Selection.DRAW: "X",
    Selection.AWAY: "2",
}
