from pydantic import BaseModel


class BoardGameImplementation(BaseModel):
    id: int
    name: str