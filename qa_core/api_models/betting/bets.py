from dataclasses import dataclass
from typing import Optional, Union

from qa_core.api_models.common import BaseDataclass


@dataclass
class PlaceBetRequest(BaseDataclass):
    matchId: str
    selection: str  # "HOME" | "DRAW" | "AWAY"
    stake: Union[int, float]


@dataclass
class PlaceBetResponse(BaseDataclass):
    message: str
    matchId: str
    selection: str
    stake: Union[int, float]
    odds: Union[int, float]
    payout: Union[int, float]
    balance: Union[int, float]
    currency: str


@dataclass
class ErrorResponse(BaseDataclass):
    error: str
    message: Optional[str] = None
