from qa_core.api.base.base_api import BaseAPI
from qa_core.api.betting.betting_api_root import BettingApiRoot


class BettingAPI(BaseAPI):
    @property
    def safe(self) -> BettingApiRoot:
        return BettingApiRoot(self._env, self._auth, validate=True)

    @property
    def raw(self) -> BettingApiRoot:
        return BettingApiRoot(self._env, self._auth, validate=False)
