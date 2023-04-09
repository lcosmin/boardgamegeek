from typing import Any
from pydantic import BaseModel


class Thing(BaseModel):
    id: int
    name: str

    def __eq__(self, other: Any) -> bool:
        # Allow direct comparison to strings
        if isinstance(other, str):
            return self.name == other
        return super().__eq__(other)