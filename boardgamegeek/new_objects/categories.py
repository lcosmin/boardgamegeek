from pydantic import BaseModel


class BoardGameCategory(BaseModel):
    id: int
    name: str