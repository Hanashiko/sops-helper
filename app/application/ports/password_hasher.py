from typing import Protocol


class AbstractPasswordHasher(Protocol):
    def verify(self, plain: str, hashed: str) -> bool: ...
