from pydantic import BaseModel


class BoardGameExpansion(BaseModel):
    id: int
    name: str


# TODO: is 'expandee' a word?!
class BoardGameExpandee(BaseModel):
    id: int
    name: str