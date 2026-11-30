# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Extract advertised feeds, article metadata, and visible HTML text."""

import codecs
import json
from collections.abc import Iterator
from typing import Any, cast
from xml.etree.ElementTree import Element

import html5lib

from ._document import bounded, link, timestamp, truncate
from .models import (
    DiscoveredFeed,
    DiscoveredFeeds,
    OpenGraphMetadata,
    Page,
    PageMetadata,
    StructuredDataMetadata,
)

_BLOCK = set(
    (
        "address article aside blockquote dd details div dl dt figcaption figure footer h1 h2 h3 h4 "
        "h5 h6 header hr img li main nav ol p pre section summary table td th tr ul"
    ).split()
)
_SKIP = set("script style noscript template svg".split())
_BOILERPLATE = _SKIP | set("math iframe title nav header footer aside button select textarea".split())
_ARTICLES = set(
    (
        "Article BlogPosting NewsArticle TechArticle ScholarlyArticle Report LiveBlogPosting "
        "SocialMediaPosting DiscussionForumPosting AnalysisNewsArticle OpinionNewsArticle "
        "ReportageNewsArticle ReviewNewsArticle BackgroundNewsArticle Posting"
    ).split()
)
_FEED_TYPES = {"application/rss+xml", "application/atom+xml", "application/feed+json"}


def html_tree(body: bytes, charset: str) -> Element:
    options = {"override_encoding": charset} if charset else {}
    return cast(Element, html5lib.parse(body, namespaceHTMLElements=False, **options))


def _tag(element: Element) -> str:
    return element.tag.rsplit("}", 1)[-1] if isinstance(element.tag, str) else ""


def _events(root: Element, skipped: set[str]) -> Iterator[tuple[str, str]]:
    stack = [("open", root)]
    while stack:
        event, element = stack.pop()
        tag = _tag(element)
        if event == "close":
            yield "close", tag
            if element.tail:
                yield "text", element.tail
        else:
            yield "open", tag
            stack.append(("close", element))
            if tag and tag not in skipped:
                if element.text:
                    yield "text", element.text
                stack.extend(("open", child) for child in reversed(element))


def fragment_text(fragment: str) -> str:
    if "<" not in fragment and "&" not in fragment:
        return " ".join(fragment.split())
    root = html5lib.parseFragment(fragment, namespaceHTMLElements=False)
    pieces = [
        value if event == "text" else " "
        for event, value in _events(root, _SKIP)
        if event == "text" or value in _BLOCK or value == "br"
    ]
    return " ".join("".join(pieces).split())


def readable(root: Element) -> str:
    regions: dict[str, list[list[str]]] = {"article": [], "main": [], "body": [[]]}
    active: dict[str, int] = {"article": 0, "main": 0}
    words: list[str] = []
    lines: list[str] = []
    for event, value in _events(root, _BOILERPLATE):
        if event == "text":
            words.append(value)
            continue
        if value not in _BLOCK | _BOILERPLATE | {"br", "html"}:
            continue
        line = " ".join("".join(words).split())
        words.clear()
        if line:
            lines.append(line)
        if value == "br":
            continue
        if lines:
            paragraph = "\n".join(lines)
            regions["body"][0].append(paragraph)
            for kind, depth in active.items():
                if depth:
                    regions[kind][-1].append(paragraph)
            lines.clear()
        if value in active:
            if event == "open" and not active[value]:
                regions[value].append([])
            active[value] += 1 if event == "open" else -1
    for candidates in regions.values():
        if text := max(("\n\n".join(parts) for parts in candidates), key=len, default=""):
            return text
    return ""


def _first(value: Any) -> str:
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, dict):
        return _first(value.get("@value"))
    if isinstance(value, list):
        return next((text for item in value if (text := _first(item))), "")
    return ""


def _structured(scripts: list[str]) -> StructuredDataMetadata:
    fallback = None
    visited = 0
    for script in scripts:
        try:
            stack = [(json.loads(script), 0)]
        except (ValueError, RecursionError):
            continue
        while stack and visited < 500:
            node, depth = stack.pop()
            if depth > 8:
                continue
            visited += 1
            if isinstance(node, list):
                stack.extend((item, depth + 1) for item in reversed(node[:500]))
            if isinstance(node, dict):
                types = node.get("@type", [])
                headline = _first(node.get("headline"))
                info = StructuredDataMetadata(
                    _first(types),
                    bounded(headline or _first(node.get("name")), 500),
                    timestamp(_first(node.get("datePublished"))),
                    timestamp(_first(node.get("dateModified"))),
                )
                if any(
                    isinstance(name, str)
                    and name.removeprefix("https://schema.org/").removeprefix("http://schema.org/")
                    in _ARTICLES
                    for name in (types if isinstance(types, list) else [types])
                ):
                    return info
                if fallback is None and (headline or info.date_published):
                    fallback = info
                stack.extend(
                    (node[key], depth + 1)
                    for key in ("mainEntityOfPage", "mainEntity", "@graph")
                    if key in node
                )
    return fallback or StructuredDataMetadata()


class Head:
    def __init__(self, root: Element, url: str) -> None:
        self.url = url
        self.title = ""
        self.links: list[dict[str, str]] = []
        self.meta: dict[str, str] = {}
        self.scripts: list[str] = []
        base = ""
        for node in root.iter():
            attributes = node.attrib
            if node.tag == "title" and not self.title:
                self.title = bounded("".join(node.itertext()), 500)
            elif node.tag == "base" and not base:
                base = attributes.get("href", "")
            elif node.tag == "link" and len(self.links) < 200:
                self.links.append(attributes)
            elif node.tag == "meta" and len(self.meta) < 400:
                for key in ("name", "property"):
                    name = attributes.get(key, "").strip().lower()
                    if name and attributes.get("content", "").strip():
                        self.meta.setdefault(name, attributes["content"].strip())
            elif (
                node.tag == "script"
                and attributes.get("type", "").lower() == "application/ld+json"
                and len(self.scripts) < 20
                and len((node.text or "").encode()) <= 262144
            ):
                self.scripts.append(node.text or "")
        self.base = link(url, base) or url

    def feeds(self, truncated: bool) -> DiscoveredFeeds:
        feeds: dict[str, DiscoveredFeed] = {}
        for item in self.links:
            relations = item.get("rel", "").lower().split()
            media = item.get("type", "").split(";")[0].strip().lower()
            if "alternate" in relations and "stylesheet" not in relations and media in _FEED_TYPES:
                url = link(self.base, item.get("href", "")).split("#")[0]
                if url and len(feeds) < 20:
                    feeds.setdefault(url, DiscoveredFeed(url, bounded(item.get("title", ""), 500), media))
        return DiscoveredFeeds(
            final_url=self.url, page_title=self.title, feeds=tuple(feeds.values()), is_truncated=truncated
        )

    def metadata(self, truncated: bool) -> PageMetadata:
        meta = self.meta
        canonical = next(
            (
                href
                for item in self.links
                if "canonical" in item.get("rel", "").lower().split()
                and (href := link(self.base, item.get("href", "")))
            ),
            "",
        )
        graph = OpenGraphMetadata(
            bounded(meta.get("og:title", ""), 500),
            bounded(meta.get("og:description", ""), 1000),
            link(
                self.base,
                meta.get("og:image") or meta.get("og:image:secure_url") or meta.get("og:image:url", ""),
            ),
            bounded(meta.get("og:type", ""), 200),
            bounded(meta.get("og:site_name", ""), 200),
        )
        structured = _structured(self.scripts)
        published = timestamp(meta.get("article:published_time", ""))
        modified = timestamp(meta.get("article:modified_time", ""))
        return PageMetadata(
            final_url=self.url,
            title=self.title,
            description=bounded(meta.get("description", ""), 1000),
            canonical_url=canonical,
            open_graph=graph,
            article_published_at=published,
            article_modified_at=modified,
            structured_data=structured,
            published_at=published or structured.date_published,
            modified_at=modified or structured.date_modified or timestamp(meta.get("og:updated_time", "")),
            is_truncated=truncated,
        )


def page(body: bytes, url: str, media: str, charset: str, limit: int) -> Page:
    metadata = PageMetadata()
    if media == "text/plain":
        try:
            encoding = codecs.lookup(charset or "utf-8").name
        except LookupError:
            encoding = "utf-8"
        text = body.decode(encoding, "replace").lstrip("\ufeff").strip()
    else:
        root = html_tree(body, charset)
        text = readable(root)
        metadata = Head(root, url).metadata(False)
    graph = metadata.open_graph
    return Page(
        content_type=media or "text/html",
        title=metadata.title or graph.title,
        description=metadata.description or graph.description,
        site_name=graph.site_name,
        canonical_url=metadata.canonical_url,
        published_at=metadata.published_at,
        text=truncate(text, limit, multiline=True),
        is_text_truncated=len(text) > limit,
    )
