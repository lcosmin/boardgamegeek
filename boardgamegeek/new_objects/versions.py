from typing import Optional

from pydantic import BaseModel



class BoardGameVersion(BaseModel):

    id: int
    name: str
    thumbnail: Optional[str] = None
    image: Optional[str] = None
    artist: Optional[str] = None
    depth: Optional[float] = None
    length: Optional[float] = None
    width: Optional[float] = None
    weight: Optional[float] = None
    publisher: Optional[str] = None
    language: Optional[str] = None
    productcode: Optional[str] = None
    yearpublished: Optional[int] = None

    # def _format(self, log):
    #     log.info("version id           : {}".format(self.id))
    #     log.info("version name         : {}".format(self.name))
    #     log.info("version language     : {}".format(self.language))
    #     log.info("version publisher    : {}".format(self.publisher))
    #     log.info("version artist       : {}".format(self.artist))
    #     log.info("version product code : {}".format(self.product_code))
    #     log.info("W x L x D            : {} x {} x {}".format(self.width, self.length, self.depth))
    #     log.info("weight               : {}".format(self.weight))
    #     log.info("year                 : {}".format(self.year))