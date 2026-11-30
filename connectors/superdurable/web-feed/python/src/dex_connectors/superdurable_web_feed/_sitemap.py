# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read a single sitemap without following child documents."""

from urllib.parse import unquote, urlsplit

from lxml import etree

from ._document import bounded, date_order, field, link, parse_xml, timestamp
from .models import ChildSitemap, ReadSitemapInput, Sitemap, SitemapEntry


def read_sitemap(body: bytes, charset: str, url: str, selection: ReadSitemapInput) -> Sitemap:
    root = parse_xml(body, charset)
    name = etree.QName(root).localname
    if name.lower() == "html":
        raise ValueError("the URL serves an HTML page, not a sitemap")
    if name not in {"urlset", "sitemapindex"}:
        raise ValueError("the XML root element is neither urlset nor sitemapindex")
    is_index = name == "sitemapindex"
    entries: list[SitemapEntry] = []
    children: list[ChildSitemap] = []
    total = 0
    for index, child in enumerate(root.iterfind("{*}sitemap" if is_index else "{*}url"), 1):
        if index > 100000:
            raise ValueError("the sitemap lists more than 100000 entries")
        location = link(url, field(child, "{*}loc"))
        if not location:
            continue
        total += 1
        modified = timestamp(field(child, "{*}lastmod"))
        if is_index:
            children.append(ChildSitemap(location, modified))
            continue
        published = timestamp(field(child, "{*}news/{*}publication_date"))
        if not unquote(urlsplit(location).path).startswith(selection.path_prefix):
            continue
        if selection.last_modified_after and date_order(modified or published) <= date_order(
            selection.last_modified_after
        ):
            continue
        entries.append(
            SitemapEntry(location, modified, bounded(field(child, "{*}news/{*}title"), 500), published)
        )
    children.sort(key=lambda child: date_order(child.last_modified_at), reverse=True)
    entries.sort(
        key=lambda entry: date_order(entry.last_modified_at or entry.news_published_at), reverse=True
    )
    limit = selection.limit or 200
    matched = len(children) + len(entries)
    return Sitemap(
        kind="sitemapIndex" if is_index else "urlset",
        entries=tuple(entries[:limit]),
        sitemaps=tuple(children[:limit]),
        total_entry_count=total,
        matched_entry_count=matched,
        has_more=matched > limit,
    )
