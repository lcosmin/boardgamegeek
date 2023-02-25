import logging
from typing import TYPE_CHECKING, List

from ..utils import xml_int_attr, xml_subelement_attr_int
from ..utils import xml_subelement_attr, fix_unsigned_negative
from ..exceptions import BGGApiError
from ..new_objects.search import SearchResult, SearchItemType


if TYPE_CHECKING:
    from xml.etree.ElementTree import Element


log = logging.getLogger("boardgamegeek.loaders.search")


def create_search_results_from_xml(xml_root: "Element") -> List[SearchResult]:

    # TODO: there's a 'total' in the <items> root node, do something with it?

    results = []
    for item in xml_root.findall("item"):
        kwargs = {
            "id": xml_int_attr(item, "id"),
            "name": xml_subelement_attr(item, "name"),
            "name_type": xml_subelement_attr(item, "name", attribute="type"),
            "yearpublished": fix_unsigned_negative(
                xml_subelement_attr_int(
                    item,
                    "yearpublished",
                    default=0,
                    quiet=True
                )
            ),
        }

        item_type = item.attrib["type"]

        try:
            kwargs["type"] = SearchItemType(item_type)
        except ValueError as e:
            # log error and ignore
            raise BGGApiError(f"invalid search item type: {e}")


        results.append(SearchResult(**kwargs))

    return results