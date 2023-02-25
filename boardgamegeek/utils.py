# coding: utf-8
"""
:mod:`boardgamegeek.utils` - Generic helper functions
=====================================================

.. module:: boardgamegeek.utils
   :platform: Unix, Windows
   :synopsis: generic helper functions

.. moduleauthor:: Cosmin Luță <q4break@gmail.com>

"""
import logging
import datetime
import urllib.parse as urlparse
from typing import TYPE_CHECKING, Optional, Any, Callable

from .exceptions import BGGApiError, BGGError, BGGApiTimeoutError, BGGItemNotFoundError

log = logging.getLogger("boardgamegeek.utils")

if TYPE_CHECKING:
    from xml.etree.ElementTree import Element


class DictObject:
    """
    Just a fancy wrapper over a dictionary
    """

    def __init__(self, data):
        self._data = data

    def __getattr__(self, item):
        # allow accessing user's variables using .attribute
        try:
            return self._data[item]
        except:
            raise AttributeError

    # TODO: remove this ? Turn to property ?
    def data(self):
        """
        Access to the internal data dictionary, for easy dumping
        :return: the internal data dictionary
        """
        return self._data


def xml_subelement_attr_by_attr(
    xml_element: "Element",
    subelement: str,
    filter_attr: str,
    filter_value: str,
    convert=None,
    attribute="value",
    default=None,
    quiet=False,
):
    """
    Search for a sub-element having an attribute ``filter_attr`` set to ``filter_value``

    For the following XML document:

    .. code-block:: xml

        <xml_elem>
            <subelement filter="this" value="THIS" />
        </xml_elem>

    a call to ``xml_subelement_attr(xml_elem, "subelement", "filter", "this")`` would return ``"THIS"``


    :param xml_elem: search the children nodes of this element
    :param subelement: Name of the sub-element to search for
    :param filter_attr: Name of the attribute the sub-element must contain
    :param filter_value: Value of the attribute
    :param convert: if not None, a callable to perform the conversion of this attribute to a certain object type
    :param attribute: name of the attribute to get
    :param default: default value if the subelement or attribute is not found
    :param quiet: if True, don't raise exception from conversions, return default instead
    :return: value of the attribute or ``None`` in error cases

    """
    # FIXME: can it be none ?
    if xml_element is None or not subelement:
        return None

    for subel in xml_element.findall(
        './/{}[@{}="{}"]'.format(subelement, filter_attr, filter_value)
    ):
        value = subel.attrib.get(attribute)
        if value is None:
            value = default
        elif convert:
            try:
                value = convert(value)
            except:
                if quiet:
                    value = default
                else:
                    raise
        return value
    return default


def xml_subelement_attr_str(
    xml_element: "Element",
    subelement: str,
    attribute: str = "value",
    default: str = "",
    convert: Callable = str,
    quiet: bool = False,
) -> str:
    return str(
        xml_subelement_attr(
            xml_element=xml_element,
            subelement=subelement,
            attribute=attribute,
            default=default,
            convert=convert,
            quiet=quiet,
        )
    )


def xml_subelement_attr_int(
    xml_element: "Element",
    subelement: str,
    attribute: str = "value",
    default: int = 0,
    quiet: bool = False,
) -> int:
    return int(
        xml_subelement_attr(
            xml_element=xml_element,
            subelement=subelement,
            attribute=attribute,
            default=default,
            convert=int,
            quiet=quiet)
    )


def xml_subelement_attr(
    xml_element: "Element",
    subelement: str,
    convert: Optional[Callable] = None,
    attribute: str = "value",
    default: Optional[Any] = None,
    quiet: bool = False,
):
    """
    Search for a sub-element and return the value of its attribute.

    For the following XML document:

    .. code-block:: xml

        <xml_elem>
            <subelement value="THIS" />
        </xml_elem>

    a call to ``xml_subelement_attr(xml_elem, "subelement")`` would return ``"THIS"``


    :param xml_elem: search the children nodes of this element
    :param subelement: Name of the sub-element to search for
    :param convert: if not None, a callable to perform the conversion of this attribute to a certain object type
    :param attribute: name of the attribute to get
    :param default: default value if the subelement or attribute is not found
    :param quiet: if True, don't raise exception from conversions, return default instead
    :return: value of the attribute

    """
    if xml_element is None:
        raise TypeError("invalid xml_element")

    if not subelement:
        return default

    subel = xml_element.find(subelement)
    if subel is None:
        return default

    value = subel.attrib.get(attribute)

    if value is None:
        return default

    if convert:
        try:
            value = convert(value)
        except:
            if quiet:
                return default
            raise

    return value


def xml_subelement_attr_list(
    xml_element: "Element",
    subelement: str,
    convert=None,
    attribute: str = "value",
    default=None,
    quiet: bool = False,
):
    """
    Search for sub-elements and return a list of the specified attribute.

    .. code-block:: xml

        <xml_elem>
            <subelement value="THIS" />
            <subelement value="THIS2" />
            ...
        </xml_elem>

    For the above document, ["THIS", "THIS2"] will be returned

    :param xml_elem: search the children nodes of this element
    :param subelement: name of the sub-element to search for
    :param convert: if not None, a callable used to perform the conversion of this attribute to a certain object type
    :param attribute: name of the attribute to get
    :param default: default value to use if an attribute is missing
    :param quiet: if True, don't raise exceptions from conversions, instead use the default value
    :return: list containing the values of the attributes or ``None`` in error cases
    """
    if xml_element is None or not subelement:
        return None

    subel = xml_element.findall(subelement)
    res = []
    for e in subel:
        value = e.attrib.get(attribute)
        if value is None:
            value = default
        elif convert:
            try:
                value = convert(value)
            except:
                if quiet:
                    value = default
                else:
                    raise
        res.append(value)

    return res


def xml_subelement_text(
    xml_element: "Element",
    subelement: str,
    convert=None,
    default=None,
    quiet: bool = False,
) -> Optional[str]:
    """
    Return the text of the specified subelement

    For the document below:

    .. code-block:: xml

        <xml_elem>
            <subelement>text</subelement>
        </xml_elem>

    ``"text"`` will be returned

    :param xml_elem: search the children nodes of this element
    :param subelement: name of the subelement whose text will be retrieved
    :param convert: if not None, a callable used to perform the conversion of the text to a certain object type
    :param default: default value if subelement is not found
    :param quiet: if True, don't raise exceptions from conversions, instead use the default value
    :return: The text associated with the sub-element or ``None`` in case of error
    """
    if xml_element is None or not subelement:
        return None

    subel = xml_element.find(subelement)
    if subel is None:
        return default

    text = subel.text
    if text is None:
        text = default
    elif convert:
        try:
            text = convert(text)
        except:
            if quiet:
                text = default
            else:
                raise
    return text


def xml_int_attr(
    xml_element: "Element", attribute: str, default: Optional[int] = None
) -> int:
    try:
        return int(xml_element.attrib[attribute])
    except (ValueError, KeyError):
        if default is not None:
            return default
        raise


def xml_float_attr(
    xml_element: "Element", attribute: str, default: Optional[float] = None
) -> float:
    try:
        return float(xml_element.attrib[attribute])
    except (ValueError, KeyError):
        if default is not None:
            return default
        raise


def xml_date_attr(xml_element: "Element", attribute: str) -> datetime.datetime:
    try:
        return datetime.datetime.strptime(xml_element.attrib[attribute], "%Y-%m-%d")
    except:
        return datetime.datetime.strptime("0001-01-01", "%Y-%m-%d")


def optional_int(s: Any) -> Optional[int]:
    try:
        return int(s)
    except:
        return None


def fix_url(url: str) -> str:
    """
    The BGG API started returning URLs like //cf.geekdo-images.com/images/pic55406.jpg for thumbnails and images.
    This function fixes them.

    :param url: the url to fix
    :return: the fixed url
    """
    if url:
        url = url.strip()
        # FIXME: is this still needed?
        if url.startswith("//"):
            url = "http:{}".format(url)
    return url


def parse_date(str_date: str) -> datetime.datetime:
    try:
        return datetime.datetime.strptime(
            str_date[:-6], "%a, %d %b %Y %H:%M:%S"
        )  # Ignoring the timezone specifier. TODO: This is only valid as long as dates are provided in UTC time zones?
        # example: Sat, 02 Feb 2019 15:13:54 +0000
    except:
        raise ValueError(f"invalid date {str_date}")


def fix_unsigned_negative(value: int) -> int:
    # the BGG api seems to return negative years casted to unsigned ints (32 bit) in search results. This function
    # fixes the values so that they're negative again.
    if value > 0x7FFFFFFF:
        value -= 0x100000000
    return value


def get_board_game_version_from_element(xml_elem: "Element") -> dict:
    data = {
        "id": xml_int_attr(xml_elem, "id"),
        "yearpublished": fix_unsigned_negative(
            xml_subelement_attr_int(
                xml_element=xml_elem, subelement="yearpublished", default=0, quiet=True
            )
        ),
        "language": xml_subelement_attr_by_attr(
            xml_element=xml_elem,
            subelement="link",
            filter_attr="type",
            filter_value="language",
        ),
        "publisher": xml_subelement_attr_by_attr(
            xml_element=xml_elem,
            subelement="link",
            filter_attr="type",
            filter_value="boardgamepublisher",
        ),
        "artist": xml_subelement_attr_by_attr(
            xml_element=xml_elem,
            subelement="link",
            filter_attr="type",
            filter_value="boardgameartist",
        ),
        "thumbnail": xml_subelement_text(
            xml_element=xml_elem, subelement="thumbnail", convert=fix_url
        ),
        "image": xml_subelement_text(
            xml_element=xml_elem, subelement="image", convert=fix_url
        ),
        "name": xml_subelement_attr(xml_element=xml_elem, subelement="name"),
        "productcode": xml_subelement_attr(
            xml_element=xml_elem, subelement="productcode"
        ),
    }

    for item in ["width", "length", "depth", "weight"]:
        # TODO: quiet=False to find out problems in data
        data[item] = xml_subelement_attr(
            xml_elem, item, convert=float, quiet=True, default=0.0
        )

    return data
