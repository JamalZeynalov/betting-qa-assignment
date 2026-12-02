from dataclasses import dataclass
from typing import Union

from qa_core.api_models.common import BaseDataclass


@dataclass
class PlaceBetRequest(BaseDataclass):
    matchId: str
    selection: str  # "HOME" | "DRAW" | "AWAY"
    stake: Union[int, float]
