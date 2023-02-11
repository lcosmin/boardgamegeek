from pydantic import BaseModel


class BoardGameFamily(BaseModel):
    id: int
    name: str