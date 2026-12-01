from dataclasses import dataclass
from typing import Union

from qa_core.api_models.common import BaseDataclass


@dataclass
class BalanceResponse(BaseDataclass):
    balance: Union[int, float]
    currency: str


@dataclass
class ResetBalanceResponse(BaseDataclass):
    message: str
    balance: Union[int, float]
    currency: str
