from pydantic import BaseModel


class BoardGameMechanic(BaseModel):
    id: int
    name: str