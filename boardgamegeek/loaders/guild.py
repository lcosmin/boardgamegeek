import logging
import html

from typing import TYPE_CHECKING, Tuple

from ..new_objects.guilds import Guild, GuildMember
from ..exceptions import BGGMalformedResponseError, BGGItemNotFoundError, BGGApiError
from ..utils import xml_subelement_text, parse_date


if TYPE_CHECKING:
    from xml.etree.ElementTree import Element


log = logging.getLogger("boardgamegeek.loaders.guild")


def create_guild_from_xml(xml_root: "Element") -> Guild:

    # If the guild is not found, the returned XML contains an
    # <error>...</error> message
    err_msg = xml_subelement_text(xml_root, "error", quiet=True)
    if err_msg:
        if "not found" in err_msg:
            raise BGGItemNotFoundError

        log.error(f"error returned from the API while processing guild data: {err_msg}")

        # FIXME: make sure the exceptions are consistent
        raise BGGApiError(err_msg)

    try:
        data = {"name": xml_root.attrib["name"],
                "created": xml_root.attrib.get("created"),
                "id": int(xml_root.attrib["id"]),
                "members": [],
                "category": xml_subelement_text(xml_root, "category"),
                "website": xml_subelement_text(xml_root, "website"),
                "manager": xml_subelement_text(xml_root, "manager"),
                "description": xml_subelement_text(xml_root, "description", convert=html.unescape, quiet=True)}
    except KeyError as e:
        raise BGGMalformedResponseError(f"'{e}' missing from the XML")
    except Exception as e:
        raise BGGMalformedResponseError(f"invalid XML: {e}")

    # Grab location info
    location = xml_root.find("location")
    if location is not None:
        data.update({"city": xml_subelement_text(location, "city"),
                     "country": xml_subelement_text(location, "country"),
                     "postalcode": xml_subelement_text(location, "postalcode"),
                     "addr1": xml_subelement_text(location, "addr1"),
                     "addr2": xml_subelement_text(location, "addr2"),
                     "stateorprovince": xml_subelement_text(location, "stateorprovince")})

    members = xml_root.find("members")
    if members is not None:
        data["member_count"] = int(members.attrib["count"])

    return Guild(**data)


def add_guild_members_from_xml(guild: Guild, xml_root: "Element") -> Tuple[Guild, bool]:
    """
    Processes the XML and adds members to ``guild``
    :param guild: the :py:class:`boardgamegeek.Guild` object to add members to
    :param xml_root: XML node
    :return: True if at least a member was added, False otherwise
    """

    data = guild.dict()

    added_members = False

    for member in xml_root.findall(".//member"):
        added_members = True
        m = GuildMember(name=member.attrib["name"],
                        date=parse_date(member.attrib["date"]))
        data["members"].append(m)

    if added_members:
        return Guild(**data), True
    else:
        return guild, False
