from pydantic import BaseModel


class BoardGameArtist(BaseModel):
    id: int
    name: str