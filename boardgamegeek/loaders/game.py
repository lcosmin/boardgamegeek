import logging
import html
import datetime
from typing import List, TYPE_CHECKING


from ..new_objects.games import BoardGame, ItemType
from ..new_objects.polls import SuggestedNumplayersPoll, SuggestedPlayerAgePoll
from ..new_objects.polls import LanguageDependencePoll
from ..new_objects.polls import (
    NumplayersPollResult,
    PollResult,
    LanguageDependencePollResult,
)
from ..new_objects.families import BoardGameFamily
from ..new_objects.expansions import BoardGameExpandee, BoardGameExpansion
from ..new_objects.videos import BoardGameVideo
from ..new_objects.versions import BoardGameVersion
from ..new_objects.categories import BoardGameCategory
from ..new_objects.mechanics import BoardGameMechanic
from ..new_objects.artists import BoardGameArtist
from ..new_objects.designers import BoardGameDesigner
from ..new_objects.publishers import BoardGamePublisher
from ..new_objects.implementations import BoardGameImplementation
from ..new_objects.stats import BoardGameRank, BoardGameStats


from ..exceptions import BGGApiError
from ..utils import (
    xml_subelement_attr_list,
    xml_subelement_text,
    xml_subelement_attr,
    xml_float_attr,
    xml_int_attr,
    optional_int,
    get_board_game_version_from_element,
    fix_url,
)
from ..utils import xml_subelement_attr_by_attr


if TYPE_CHECKING:
    from xml.etree.ElementTree import Element


log = logging.getLogger("boardgamegeek.loaders.game")


def create_game_from_xml(xml_root: "Element", game_id: int):
    try:
        game_type = ItemType(xml_root.attrib["type"])
    except KeyError:
        raise BGGApiError("missing item type")
    except ValueError:
        raise BGGApiError("item has an unsupported type")

    data = {
        # "id": game_id,
        "id": xml_int_attr(xml_root, "id"),
        "name": xml_subelement_attr(xml_root, "name[@type='primary']"),
        "alternative_names": xml_subelement_attr_list(
            xml_root, "name[@type='alternate']"
        ),
        "expansion": game_type == ItemType.BOARD_GAME_EXPANSION,
        "accessory": game_type
        == ItemType.BOARD_GAME_ACCESSORY,  # is this game an accessory?
        "description": xml_subelement_text(
            xml_root, "description", convert=html.unescape, quiet=True
        ),
        "thumbnail": xml_subelement_text(xml_root, "thumbnail", convert=fix_url),
        "image": xml_subelement_text(xml_root, "image", convert=fix_url),
    }

    # categories
    categories: List[BoardGameCategory] = []
    for category in xml_root.findall("link[@type='boardgamecategory']"):
        categories.append(
            BoardGameCategory(
                id=xml_int_attr(category, "id"), name=category.attrib["value"]
            )
        )
    data["categories"] = categories

    # families
    families: List[BoardGameFamily] = []

    for family in xml_root.findall("link[@type='boardgamefamily']"):
        families.append(
            BoardGameFamily(id=xml_int_attr(family, "id"), name=family.attrib["value"])
        )
    data["families"] = families

    # mechanics
    mechanics: List[BoardGameMechanic] = []
    for mechanic in xml_root.findall("link[@type='boardgamemechanic']"):
        mechanics.append(
            BoardGameMechanic(
                id=xml_int_attr(mechanic, "id"), name=mechanic.attrib["value"]
            )
        )
    data["mechanics"] = mechanics

    # artists
    artists: List[BoardGameArtist] = []
    for artist in xml_root.findall("link[@type='boardgameartist']"):
        artists.append(
            BoardGameArtist(id=xml_int_attr(artist, "id"), name=artist.attrib["value"])
        )
    data["artists"] = artists

    # designers
    designers: List[BoardGameDesigner] = []
    for designer in xml_root.findall("link[@type='boardgamedesigner']"):
        designers.append(
            BoardGameDesigner(
                id=xml_int_attr(designer, "id"), name=designer.attrib["value"]
            )
        )
    data["designers"] = designers

    # publishers
    publishers: List[BoardGamePublisher] = []
    for publisher in xml_root.findall("link[@type='boardgamepublisher']"):
        publishers.append(
            BoardGamePublisher(
                id=xml_int_attr(publisher, "id"), name=publisher.attrib["value"]
            )
        )
    data["publishers"] = publishers

    # implementations
    implementations: List[BoardGameImplementation] = []
    for implementation in xml_root.findall("link[@type='boardgameimplementation']"):
        implementations.append(
            BoardGameImplementation(
                id=xml_int_attr(implementation, "id"),
                name=implementation.attrib["value"],
            )
        )
    data["implementations"] = implementations

    # expands and expandsions
    expands: List[BoardGameExpandee] = []
    expansions: List[BoardGameExpansion] = []

    for e in xml_root.findall("link[@type='boardgameexpansion']"):
        try:
            item = {"id": e.attrib["id"], "name": e.attrib["value"]}
        except KeyError:
            raise BGGApiError("malformed XML element ('link type=boardgameexpansion')")

        if e.attrib.get("inbound", "false").lower()[0] == "t":
            # this is an item expanded by game_id
            expands.append(BoardGameExpandee(**item))
        else:
            expansions.append(BoardGameExpansion(**item))

    data["expansions"] = expansions
    data["expands"] = expands

    # These XML elements have a numberic value, attempt to convert them to integers
    for i in [
        "yearpublished",
        "minplayers",
        "maxplayers",
        "playingtime",
        "minplaytime",
        "maxplaytime",
        "minage",
    ]:
        try:
            data[i] = xml_subelement_attr(xml_root, i, convert=int, quiet=False)
        except Exception as e:
            log.error(f"error converting board game field '{i}' to int: {e}")
            data[i] = None

    # Look for the videos
    # TODO: The BGG API doesn't take the page=NNN parameter into account for videos; when it does, paginate them too
    videos = xml_root.find("videos")
    if videos is not None:
        vid_list: List[BoardGameVideo] = []
        for vid in videos.findall("video"):
            # process the postdate
            try:
                date = vid.attrib.get("postdate")
                postdate = datetime.datetime.strptime(date[:-6], "%Y-%m-%dT%H:%M:%S")
            except Exception as e:
                log.error(f"malformed video postdate: {e}")
                postdate = None

            try:
                video = BoardGameVideo(
                    id=xml_int_attr(vid, "id"),
                    name=vid.attrib["title"],
                    category=vid.attrib["category"],
                    language=vid.attrib["language"],
                    link=vid.attrib["link"],
                    username=vid.attrib["username"],
                    userid=xml_int_attr(vid, "userid"),
                    postdate=postdate,
                )

                vid_list.append(video)
            except KeyError:
                raise BGGApiError("malformed XML element ('video')")
            except Exception as e:
                # TODO: this is mostly to figure out what data can be missing. Remove after that..
                log.exception(f"error creating BoardGameVideo: {e}")

        data["videos"] = vid_list

    # look for the versions
    versions = xml_root.find("versions")
    if versions is not None:
        ver_list: List[BoardGameVersion] = []

        for version in versions.findall("item[@type='boardgameversion']"):
            try:
                v = BoardGameVersion(**get_board_game_version_from_element(version))
                ver_list.append(v)
            except KeyError:
                raise BGGApiError("malformed XML element ('versions')")

        data["versions"] = ver_list

    # look for the statistics
    stats = xml_root.find("statistics/ratings")
    if stats is not None:
        sd = {
            "usersrated": xml_subelement_attr(
                stats, "usersrated", convert=int, quiet=True
            ),
            "average": xml_subelement_attr(stats, "average", convert=float, quiet=True),
            "bayesaverage": xml_subelement_attr(
                stats, "bayesaverage", convert=float, quiet=True
            ),
            "stddev": xml_subelement_attr(stats, "stddev", convert=float, quiet=True),
            "median": xml_subelement_attr(stats, "median", convert=float, quiet=True),
            "owned": xml_subelement_attr(stats, "owned", convert=int, quiet=True),
            "trading": xml_subelement_attr(stats, "trading", convert=int, quiet=True),
            "wanting": xml_subelement_attr(stats, "wanting", convert=int, quiet=True),
            "wishing": xml_subelement_attr(stats, "wishing", convert=int, quiet=True),
            "numcomments": xml_subelement_attr(
                stats, "numcomments", convert=int, quiet=True
            ),
            "numweights": xml_subelement_attr(
                stats, "numweights", convert=int, quiet=True
            ),
            "averageweight": xml_subelement_attr(
                stats, "averageweight", convert=float, quiet=True
            ),
            "ranks": [],
        }

        bgg_rank = None

        for rank in stats.findall("ranks/rank"):
            # Also look for the bgg_rank (aka type == "subtype" and id == 1)
            bg_rank = BoardGameRank(
                id=xml_int_attr(rank, "id"),
                name=rank.attrib["name"],
                type=rank.attrib["type"],
                friendlyname=rank.attrib["friendlyname"],
                value=optional_int(rank.attrib["value"]),
                bayesaverage=xml_float_attr(rank, "bayesaverage", default=0.0),
            )

            if bg_rank.type == "subtype" and bg_rank.id == 1:
                bgg_rank = bg_rank.value

            sd["ranks"].append(bg_rank)

        sd["bgg_rank"] = bgg_rank

        data["stats"] = sd

        suggested_numplayers = xml_root.find("poll[@name='suggested_numplayers']")
        if suggested_numplayers is not None:
            d = {
                "name": "suggested_numplayers",
                "title": suggested_numplayers.attrib["title"],
                "totalvotes": xml_int_attr(suggested_numplayers, "totalvotes"),
            }
            np_results: List[NumplayersPollResult] = []

            for result in suggested_numplayers.findall("results"):
                best = xml_subelement_attr_by_attr(
                    result,
                    "result",
                    filter_attr="value",
                    filter_value="Best",
                    attribute="numvotes",
                    convert=int,
                    default=0,
                )

                recommended = xml_subelement_attr_by_attr(
                    result,
                    "result",
                    filter_attr="value",
                    filter_value="Recommended",
                    attribute="numvotes",
                    convert=int,
                    default=0,
                )

                not_recommended = xml_subelement_attr_by_attr(
                    result,
                    "result",
                    filter_attr="value",
                    filter_value="Not Recommended",
                    attribute="numvotes",
                    convert=int,
                    default=0,
                )

                np_results.append(
                    NumplayersPollResult(
                        numplayers=result.attrib["numplayers"],
                        best=best,
                        recommended=recommended,
                        not_recommended=not_recommended,
                    )
                )

            d["results"] = np_results
            data["suggested_numplayers"] = SuggestedNumplayersPoll(**d)

        suggested_player_age = xml_root.find("poll[@name='suggested_playerage']")
        if suggested_player_age is not None:
            d = {
                "name": "suggested_playerage",
                "title": suggested_player_age.attrib["title"],
                "totalvotes": xml_int_attr(suggested_player_age, "totalvotes"),
            }

            pa_results: List[PollResult] = []

            for result in suggested_player_age.findall("results/result"):
                pa_results.append(
                    PollResult(
                        value=result.attrib["value"],
                        numvotes=xml_int_attr(result, "numvotes"),
                    )
                )

            d["results"] = pa_results

            data["suggested_playerage"] = SuggestedPlayerAgePoll(**d)

        language_dependence = xml_root.find("poll[@name='language_dependence']")
        if language_dependence is not None:
            d = {
                "name": "language_dependence",
                "title": language_dependence.attrib["title"],
                "totalvotes": xml_int_attr(language_dependence, "totalvotes"),
            }

            ld_results: List[LanguageDependencePollResult] = []

            for result in language_dependence.findall("results/result"):
                ld_results.append(
                    LanguageDependencePollResult(
                        value=result.attrib["value"],
                        numvotes=xml_int_attr(result, "numvotes"),
                        level=xml_int_attr(result, "level"),
                    )
                )
            d["results"] = ld_results
            data["language_dependence"] = LanguageDependencePoll(**d)

    return BoardGame(**data)


# FIXME: what to do with this ??
def add_game_comments_from_xml(game, xml_root):
    added_items = False
    total_comments = 0

    comments = xml_root.find("comments")
    if comments is not None:
        total_comments = int(comments.attrib["totalitems"])

        for comm in xml_root.findall("comments/comment"):
            comment = {
                "username": comm.attrib["username"],
                "rating": comm.attrib.get("rating", "n/a").lower(),
                "comment": comm.attrib.get("value", "n/a"),
            }
            added_items = True
            game.add_comment(comment)

    return added_items, total_comments
