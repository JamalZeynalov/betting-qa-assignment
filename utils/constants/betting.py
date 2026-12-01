from enum import StrEnum


class Selection(StrEnum):
    """Bet selection values accepted by the API"""

    HOME = "HOME"
    DRAW = "DRAW"
    AWAY = "AWAY"


# Labels of the odds buttons on a match card
ODDS_BUTTON_LABELS = {
    Selection.HOME: "1",
    Selection.DRAW: "X",
    Selection.AWAY: "2",
}

# Selection names shown to the user ("Match Winner: Home")
SELECTION_NAMES = {
    Selection.HOME: "Home",
    Selection.DRAW: "Draw",
    Selection.AWAY: "Away",
}
