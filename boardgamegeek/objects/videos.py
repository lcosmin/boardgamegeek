from typing import Optional
from datetime import datetime

from pydantic import BaseModel


class BoardGameVideo(BaseModel):
    """
    Object containing information about a board game video
    """
    id: int
    name: str
    category: Optional[str] = None
    link: Optional[str] = None
    language: Optional[str] = None
    username: Optional[str] = None
    userid: Optional[int] = None
    postdate: Optional[datetime] = None

    # def __init__(self, data):
    #     kw = copy(data)

    #     if "post_date" in kw:
    #         date = kw["post_date"]
    #         if type(date) != datetime.datetime:
    #             try:
    #                 kw["post_date"] = datetime.datetime.strptime(date[:-6], "%Y-%m-%dT%H:%M:%S")
    #             except:
    #                 kw["post_date"] = None

    #     kw["uploader_id"] = int(kw["uploader_id"])

    #     super(BoardGameVideo, self).__init__(kw)


