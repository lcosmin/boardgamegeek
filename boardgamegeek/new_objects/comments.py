from pydantic import BaseModel


class BoardGameComment(BaseModel):
    username: str
    comment: str        # TODO: escaping, something?
    rating: int         # FIXME: ???

