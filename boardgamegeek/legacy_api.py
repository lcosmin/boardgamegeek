import logging
from typing import TYPE_CHECKING

from requests.adapters import Retry


from .client import MemoryCachedLimiterSession

# import xml.etree.ElementTree as ET

from .api import BGGCommon
from .api import BGGValueError
from .loaders import create_geeklist_from_xml, add_geeklist_items_from_xml

log = logging.getLogger("boardgamegeek.legacy_api")


if TYPE_CHECKING:
    from requests import Session


API_ENDPOINT='http://www.boardgamegeek.com/xmlapi'

class BGGClientLegacy(BGGCommon):

    def __init__(
        self,
        client: "Session" = MemoryCachedLimiterSession(),
        timeout: float = 15,
        retry: Retry = Retry(total=5, status_forcelist=[202], allowed_methods=["GET"], backoff_factor=1),
    ):
        super().__init__(
            api_endpoint="https://www.boardgamegeek.com/xmlapi",
            client=client,
            timeout=timeout,
            retry=retry,
        )
        self._geeklist_api_url = API_ENDPOINT + "/geeklist"


    def geeklist(self, listid, comments=False):
        # Parameter validation
        if not listid:
            raise BGGValueError("List Id must be specified")
        log.debug("retrieving list {}".format(listid))

        params = {}
        if comments: params["comments"]= 1
        url = "{}/{}".format(self._geeklist_api_url, listid)
        xml_root = self._request_and_parse_xml(url, params=params)
        # ET.dump(xml_root)

        list = create_geeklist_from_xml(xml_root, listid)
        add_geeklist_items_from_xml(list, xml_root)

        return list
