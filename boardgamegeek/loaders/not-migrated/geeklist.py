import datetime

from ..utils import xml_subelement_text, parse_date
from ..objects.geeklist import GeekList


def add_geeklist_comments_from_xml(geeklist_or_item, xml_root):
    added_comments = False
    for comment in xml_root.findall("comment"):
        # initial data for this collection item
        data = {
            "username": comment.attrib["username"],
            "date": parse_date(comment.attrib["date"]) or None,
            "postdate": parse_date(comment.attrib["postdate"]) or None,
            "editdate": parse_date(comment.attrib["editdate"]) or None,
            "thumbs": int(comment.attrib["thumbs"]),
            "text": comment.text.strip()
        }
        listcomment = geeklist_or_item.add_comment(data)
        added_comments = True
    return added_comments


def create_geeklist_from_xml(xml_root, listid):
    data = {
        "id": listid,
        "name": xml_subelement_text(xml_root, 'title'),  # need a name for a thing!
        "postdate": xml_subelement_text(xml_root, 'postdate', parse_date, quiet=True),
        "editdate": xml_subelement_text(xml_root, 'editdate', parse_date, quiet=True),
        "thumbs": xml_subelement_text(xml_root, 'thumbs', int),
        "numitems": xml_subelement_text(xml_root, 'numitems', int),
        "username": xml_subelement_text(xml_root, 'username'),
        "description": xml_subelement_text(xml_root, 'description')
    }
    list = GeekList(data)
    add_geeklist_comments_from_xml(list, xml_root)
    return list


def add_geeklist_items_from_xml(geeklist, xml_root):
    added_items = False
    for item in xml_root.findall("item"):
        # initial data for this geeklist item
        data = {
            "id": item.attrib["id"],
            "username": item.attrib["username"],
            "postdate": parse_date(item.attrib["postdate"]) or None,
            "editdate": parse_date(item.attrib["editdate"]) or None,
            "thumbs": int(item.attrib["thumbs"]),
            "body": xml_subelement_text(item, "body")
        }
        listitem = geeklist.add_item(data)
        object_data = {
            "id": item.attrib["objectid"],
            "name": item.attrib["objectname"],
            "imageid": item.attrib["imageid"],
            "type": item.attrib["objecttype"],
            "subtype": item.attrib["subtype"]
        }
        listitem.set_object(object_data)
        add_geeklist_comments_from_xml(listitem, xml_root)
        added_items = True
    return added_items
