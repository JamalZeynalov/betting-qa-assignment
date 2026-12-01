from datetime import date
from typing import List

from qa_core.api_models.betting.matches import MatchResponse
from qa_core.reporting.allure_annotations import decor_given, empty_step


@decor_given("User picks the first upcoming match from the catalog")
def given_first_upcoming_match(matches: List[MatchResponse]) -> MatchResponse:
    """Pick a match with a kickoff date after today.

    Args:
        matches: Match catalog (module-level fixture).

    Returns:
        The first upcoming match of the catalog.
    """
    today = date.today().isoformat()
    upcoming = [match for match in matches if match.kickoffDate > today]
    assert upcoming, f"There are no upcoming matches in the catalog (today is {today})"

    match = upcoming[0]
    empty_step(
        f"Match: '{match.homeTeam} vs {match.awayTeam}' ({match.id}, {match.kickoffDate})"
    )

    return match
