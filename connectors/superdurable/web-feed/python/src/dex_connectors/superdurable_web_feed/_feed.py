# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Parse RSS, RDF, Atom and JSON Feed syndication documents."""

import hashlib
import html
import json
from collections.abc import Iterable
from dataclasses import replace
from email.utils import parseaddr
from typing import Any

from lxml import etree

from ._document import bounded, field, link, node_text, parse_xml, timestamp
from ._html import fragment_text
from .models import Feed, FeedItem, ReadFeedInput

_DC = "{http://purl.org/dc/elements/1.1/}"
_CONTENT = "{http://purl.org/rss/1.0/modules/content/}"
_ATOM = "{http://www.w3.org/2005/Atom}"
_RDF = "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"
_XML_BASE = "{http://www.w3.org/XML/1998/namespace}base"


def _names(values: Iterable[str]) -> tuple[str, ...]:
    names: dict[str, None] = {}
    for value in values:
        if name := bounded(value, 200):
            names[name] = None
        if len(names) == 20:
            break
    return tuple(names)


def _digest(*values: str) -> str:
    return "sha256:" + hashlib.sha256("\0".join(values).encode()).hexdigest()


def _finish(item: FeedItem) -> FeedItem:
    identifier = item.id.strip() or item.link
    if len(identifier.encode()) > 2048:
        identifier = _digest(identifier)
    if not identifier:
        identifier = _digest(item.title, item.published_at or "", item.updated_at or "", item.summary)
    return replace(item, id=identifier, title=bounded(item.title, 500))


def _json_authors(record: dict[str, Any]) -> tuple[str, ...]:
    authors = record.get("authors") or [record.get("author") or {}]
    return _names(author.get("name") or author.get("url") or "" for author in authors)


def _json_feed(body: bytes, url: str, limit: int, summary_limit: int) -> Feed:
    try:
        record = json.loads(body)
        if not isinstance(record, dict) or not str(record.get("version", "")).startswith(
            "https://jsonfeed.org/version/1"
        ):
            raise ValueError("the JSON document does not declare a JSON Feed 1.x version")
        items = record.get("items") or []
        if not isinstance(items, list):
            raise TypeError
        feed_authors = _json_authors(record)
        parsed = []
        for item in items[:limit]:
            identifier = item.get("id")
            parsed.append(
                _finish(
                    FeedItem(
                        id=str(identifier) if type(identifier) in (str, int, float) else "",
                        title=item.get("title") or "",
                        link=link(url, item.get("url") or "") or link(url, item.get("external_url") or ""),
                        published_at=timestamp(item.get("date_published") or ""),
                        updated_at=timestamp(item.get("date_modified") or ""),
                        summary=bounded(
                            item.get("summary")
                            or item.get("content_text")
                            or fragment_text(item.get("content_html") or ""),
                            summary_limit,
                        ),
                        authors=_json_authors(item) or feed_authors,
                        categories=_names(item.get("tags") or []),
                    )
                )
            )
        return Feed(
            format="json",
            title=bounded(record.get("title") or "", 500),
            site_url=link(url, record.get("home_page_url") or ""),
            description=bounded(record.get("description") or "", 1000),
            items=tuple(parsed),
            item_count=len(items),
            has_more=len(items) > limit,
        )
    except (AttributeError, TypeError, RecursionError, json.JSONDecodeError, UnicodeError) as error:
        raise ValueError("the JSON Feed document is malformed") from error


def _base(node: etree._Element, parent: str) -> str:
    return link(parent, node.get(_XML_BASE, "")) or parent


def _rss(root: etree._Element, url: str, limit: int, summary_limit: int, is_rdf: bool) -> Feed:
    namespace = etree.QName(root).namespace
    ns = "{" + namespace + "}" if namespace else ""
    if is_rdf:
        ns = (
            "{http://purl.org/rss/1.0/}"
            if root.find("{http://purl.org/rss/1.0/}channel") is not None
            else "{http://my.netscape.com/rdf/simple/0.9/}"
        )
    channel = root.find(ns + "channel")
    if channel is None:
        channel = etree.Element("channel")
    base = _base(channel, _base(root, url))
    nodes = channel.findall(ns + "item") or root.findall(ns + "item")
    results = []
    for node in nodes[:limit]:
        entry_base = _base(node, base)
        location = link(entry_base, field(node, ns + "link"))
        identifier = node.get(_RDF + "about", "") if is_rdf else field(node, ns + "guid")
        guid = node.find(ns + "guid")
        if guid is not None and not location and guid.get("isPermaLink", "").lower() != "false":
            location = link(entry_base, identifier)
        authors = []
        for author in node.iterfind(ns + "author"):
            raw = node_text(author)
            name, address = parseaddr(raw)
            authors.append(name or (address if "@" in address else raw))
        authors.extend(node_text(creator) for creator in node.iterfind(_DC + "creator"))
        results.append(
            _finish(
                FeedItem(
                    id=identifier,
                    title=bounded(html.unescape(field(node, ns + "title")), 500),
                    link=location,
                    published_at=timestamp(field(node, ns + "pubDate", _DC + "date")),
                    updated_at=timestamp(field(node, _ATOM + "updated")),
                    summary=bounded(
                        fragment_text(field(node, ns + "description", _CONTENT + "encoded")), summary_limit
                    ),
                    authors=_names(authors),
                    categories=_names(
                        node_text(category)
                        for tag in (ns + "category", _DC + "subject")
                        for category in node.iterfind(tag)
                    ),
                )
            )
        )
    return Feed(
        format="rdf" if is_rdf else "rss",
        title=bounded(html.unescape(field(channel, ns + "title")), 500),
        site_url=link(base, field(channel, ns + "link")),
        description=bounded(fragment_text(field(channel, ns + "description")), 1000),
        updated_at=timestamp(field(channel, ns + "lastBuildDate", ns + "pubDate", _DC + "date")),
        items=tuple(results),
        item_count=len(nodes),
        has_more=len(nodes) > limit,
    )


def _atom_text(element: etree._Element | None) -> str:
    if element is None:
        return ""
    value = node_text(element)
    if (
        element.get("type", "").lower() in {"html", "text/html", "escaped"}
        or element.get("mode") == "escaped"
    ):
        return fragment_text(value)
    return " ".join(value.split())


def _alternate(node: etree._Element, ns: str, base: str) -> str:
    fallback = ""
    for item in node.iterfind(ns + "link"):
        if item.get("rel", "").strip() in ("", "alternate"):
            location = link(_base(item, base), item.get("href", ""))
            if location and item.get("type", "").lower() in ("", "text/html", "application/xhtml+xml"):
                return location
            fallback = fallback or location
    return fallback


def _atom_authors(node: etree._Element, ns: str) -> tuple[str, ...]:
    return _names(field(author, ns + "name", ns + "email") for author in node.iterfind(ns + "author"))


def read_feed(body: bytes, charset: str, url: str, selection: ReadFeedInput) -> Feed:
    body = body.removeprefix(b"\xef\xbb\xbf").strip()
    limit = selection.limit or 50
    summary_limit = selection.max_summary_characters or 500
    if not body:
        raise ValueError("the feed document is empty")
    if body.startswith((b"{", b"[")):
        return _json_feed(body, url, limit, summary_limit)
    if body.lower().startswith(b"<!doctype html"):
        raise ValueError("the URL serves an HTML page, not a feed; find its feeds with discoverFeeds")
    root = parse_xml(body, charset)
    name = etree.QName(root).localname
    if name.lower() == "html":
        raise ValueError("the URL serves an HTML page, not a feed; find its feeds with discoverFeeds")
    if name in ("rss", "RDF"):
        return _rss(root, url, limit, summary_limit, name == "RDF")
    if name != "feed":
        raise ValueError("the XML document is not an RSS, RDF, or Atom feed")
    namespace = etree.QName(root).namespace
    if namespace not in ("http://www.w3.org/2005/Atom", "http://purl.org/atom/ns#"):
        raise ValueError("the feed element is not in the Atom namespace")
    ns = "{" + namespace + "}"
    base = _base(root, url)
    feed_authors = _atom_authors(root, ns)
    entries = root.findall(ns + "entry")
    items = []
    for entry in entries[:limit]:
        items.append(
            _finish(
                FeedItem(
                    id=field(entry, ns + "id"),
                    title=_atom_text(entry.find(ns + "title")),
                    link=_alternate(entry, ns, _base(entry, base)),
                    published_at=timestamp(field(entry, ns + "published", ns + "issued", ns + "created")),
                    updated_at=timestamp(field(entry, ns + "updated", ns + "modified")),
                    authors=_atom_authors(entry, ns) or feed_authors,
                    categories=_names(
                        category.get("term") or category.get("label") or ""
                        for category in entry.iterfind(ns + "category")
                    ),
                    summary=bounded(
                        _atom_text(entry.find(ns + "summary")) or _atom_text(entry.find(ns + "content")),
                        summary_limit,
                    ),
                )
            )
        )
    return Feed(
        format="atom",
        title=bounded(_atom_text(root.find(ns + "title")), 500),
        site_url=_alternate(root, ns, base),
        description=bounded(
            _atom_text(root.find(ns + "subtitle")) or _atom_text(root.find(ns + "tagline")), 1000
        ),
        updated_at=timestamp(field(root, ns + "updated", ns + "modified")),
        items=tuple(items),
        item_count=len(entries),
        has_more=len(entries) > limit,
    )
