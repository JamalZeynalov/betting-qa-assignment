import inspect
from dataclasses import asdict, dataclass
from typing import Type, TypeVar

from dacite import Config, from_dict

T = TypeVar("T")

_STRICT = Config(strict=True)


def to_model(model: Type[T], data: dict) -> T:
    """Parse *data* into a dataclass *model* using ``dacite`` with strict mode.

    Always enforces ``Config(strict=True)`` so that any unexpected key in the
    response raises ``UnexpectedDataError`` immediately — catching API contract
    drift at parse time rather than at assertion time.
    """
    return from_dict(data_class=model, data=data, config=_STRICT)


@dataclass
class BaseDataclass:
    """All dataclasses should be inherited from this base class.

    Preferred deserialization: use the module-level ``to_model`` helper::

        from qa_core.api_models.common import to_model
        match = to_model(MatchResponse, response)
    """

    @property
    def dict(self) -> dict:
        """Dataclass data as dict"""
        return asdict(self)

    @classmethod
    def from_dict(cls, source_dict: dict):
        """Creates the dataclass from dictionary
        without raising errors on passing extra arguments
        """
        return cls(
            **{
                k: v
                for k, v in source_dict.items()
                if k in inspect.signature(cls).parameters
            }
        )

    def __repr__(self):
        return str(self.__dict__.items())
