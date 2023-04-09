from pydantic import BaseModel


class BoardGamePublisher(BaseModel):
    id: int
    name: str