from requests.auth import AuthBase

from qa_core.api.betting.betting_api_balance import BettingApiBalance
from qa_core.api.betting.betting_api_bets import BettingApiBets
from qa_core.api.betting.betting_api_matches import BettingApiMatches
from qa_core.environment import Environment


class BettingApiRoot:
    """Groups of requests to Betting API"""

    def __init__(self, env: Environment, auth: AuthBase, validate: bool):
        self.matches = BettingApiMatches(env, auth, validate)
        self.balance = BettingApiBalance(env, auth, validate)
        self.bets = BettingApiBets(env, auth, validate)
