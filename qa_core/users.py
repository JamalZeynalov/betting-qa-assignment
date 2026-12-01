from dataclasses import dataclass


@dataclass
class UserCredentials:
    verbose_name: str
    user_id: str

    def __repr__(self):
        return self.verbose_name
