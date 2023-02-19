from typing import TYPE_CHECKING, List

from ..new_objects.hotitems import HotItems, HotItem
from ..utils import (
    xml_subelement_attr_str,
    xml_subelement_attr,
    fix_url,
    xml_int_attr,
)


if TYPE_CHECKING:
    from xml.etree.ElementTree import Element


def create_hot_items_from_xml(xml_root: "Element") -> HotItems:
    items: List[HotItem] = []

    for item in xml_root.findall("item"):
        i = HotItem(
            id=xml_int_attr(item, "id"),
            name=xml_subelement_attr_str(item, "name"),
            rank=xml_int_attr(item, "rank"),
            yearpublished=xml_subelement_attr(item, "yearpublished", convert=int, quiet=True),
            thumbnail=xml_subelement_attr_str(item, "thumbnail", convert=fix_url),
        )
        items.append(i)

    return HotItems(items=items)
