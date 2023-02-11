from pydantic import BaseModel


class BoardGameDesigner(BaseModel):
    id: int
    name: str