# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded text, document dates, XML, and link resolution shared by the readers."""

import re
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from urllib.parse import urljoin, urlsplit

from lxml import etree

from ._generated.timestamps import canonical_go_timestamp


def truncate(value: str, limit: int, *, multiline: bool = False) -> str:
    if len(value) <= limit:
        return value
    cut = value[: limit - 1]
    boundary = max(cut.rfind(" "), cut.rfind("\n") if multiline else -1)
    if boundary >= 0 and len(cut[:boundary].encode()) * 2 > len(cut.encode()):
        cut = cut[:boundary]
    return cut.rstrip() + "…"


def bounded(value: str, limit: int) -> str:
    return truncate(" ".join(value.split()), limit)


def link(base: str, value: str) -> str:
    if not value.strip() or re.search(r"%(?![a-fA-F0-9]{2})", value):
        return ""
    try:
        url = urljoin(base, value.strip())
        parts = urlsplit(url)
        if (
            parts.scheme in {"http", "https"}
            and parts.hostname
            and parts.username is None
            and len(url.encode()) <= 2048
        ):
            return url
    except ValueError:
        pass
    return ""


_ZONE_OFFSETS = {
    "UT": "+0000",
    "UTC": "+0000",
    "GMT": "+0000",
    "Z": "+0000",
    "EST": "-0500",
    "EDT": "-0400",
    "CST": "-0600",
    "CDT": "-0500",
    "MST": "-0700",
    "MDT": "-0600",
    "PST": "-0800",
    "PDT": "-0700",
    "CET": "+0100",
    "CEST": "+0200",
    "BST": "+0100",
    "IST": "+0530",
    "JST": "+0900",
    "AEST": "+1000",
}


def timestamp(value: str) -> str | None:
    value = " ".join(value.split())
    if not value or len(value) > 64:
        return None
    if re.fullmatch(r"\d{4}(-\d{2})?", value):
        value += "-01-01" if len(value) == 4 else "-01"
    value = re.sub(r"(?<=\d)t(?=\d)", "T", value)
    if value.endswith("z"):
        value = value[:-1] + "Z"
    value = re.sub(r"(?i)\bsept\b", "Sep", value)
    value = re.sub(r" ([+-]\d{2}):(\d{2})$", r" \1\2", value)
    value = re.sub(r"(?i)GMT(?=[+-]\d{4}$)", "", value)
    value = re.sub(r"([+-]\d{4}) [A-Z]{2,5}$", r"\1", value)
    zone = value.rsplit(" ", 1)[-1].upper()
    if zone in _ZONE_OFFSETS:
        value = value[: -len(zone)] + _ZONE_OFFSETS[zone]
    try:
        result = canonical_go_timestamp(value, "timestamp")
    except ValueError:
        try:
            parsed = datetime.fromisoformat(value)
        except ValueError:
            try:
                parsed = parsedate_to_datetime(value)
            except (TypeError, ValueError, OverflowError):
                for layout in ("%a, %d %b %Y", "%d %b %Y", "%a %b %d %H:%M:%S %z %Y"):
                    try:
                        parsed = datetime.strptime(value, layout)
                        break
                    except ValueError:
                        continue
                else:
                    return None
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=UTC)
        try:
            result = canonical_go_timestamp(parsed.astimezone(UTC).isoformat(), "timestamp")
        except (OverflowError, ValueError):
            return None
    if not result.endswith("Z"):
        try:
            instant = datetime.fromisoformat(result).astimezone(UTC)
        except (ValueError, OverflowError):
            return None
        fraction = re.search(r"[.](\d+)", result)
        result = instant.strftime("%Y-%m-%dT%H:%M:%S") + (fraction[0] if fraction else "") + "Z"
    return result if result >= "1970-01-02" else None


def date_order(value: str | None) -> tuple[str, str]:
    seconds, _, fraction = (value or "").removesuffix("Z").partition(".")
    return seconds, fraction.ljust(9, "0")


def parse_xml(body: bytes, charset: str) -> etree._Element:
    body = body.removeprefix(b"\xef\xbb\xbf").lstrip()
    if re.match(rb"^<\?xml[^?]*encoding\s*=", body[:256], re.IGNORECASE):
        charset = ""
    parser = etree.XMLParser(
        resolve_entities=False,
        load_dtd=False,
        no_network=True,
        encoding=charset or None,
        remove_comments=True,
        remove_pis=True,
    )
    try:
        root = etree.fromstring(body, parser)
    except (LookupError, etree.XMLSyntaxError, ValueError) as error:
        raise ValueError("the document is not XML") from error
    if root.getroottree().docinfo.doctype:
        raise ValueError("the XML document contains a document type declaration")
    depth = 0
    for event, _ in etree.iterwalk(root, events=("start", "end")):
        depth += 1 if event == "start" else -1
        if depth > 128:
            raise ValueError("the XML document is nested too deeply")
    return root


def node_text(node: etree._Element | None) -> str:
    return "".join(node.itertext()).strip() if node is not None else ""


def field(node: etree._Element, *names: str) -> str:
    return next((value for name in names if (value := node_text(node.find(name)))), "")
