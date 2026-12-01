from dataclasses import dataclass
from typing import Union

from qa_core.api_models.common import BaseDataclass


@dataclass
class OddsModel(BaseDataclass):
    home: Union[int, float]
    draw: Union[int, float]
    away: Union[int, float]


@dataclass
class MatchResponse(BaseDataclass):
    id: str
    competition: str
    kickoffDate: str
    homeTeam: str
    awayTeam: str
    odds: OddsModel
