# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Document parser parity for site date formats and irregular HTML."""

import pytest

from dex_connectors.superdurable_web_feed._document import timestamp
from dex_connectors.superdurable_web_feed._html import html_tree, readable


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("2026-11-10T09:30:00Z", "2026-11-10T09:30:00Z"),
        ("2026-11-10t09:30:00z", "2026-11-10T09:30:00Z"),
        ("2026-11-10T09:30:00.123456+01:00", "2026-11-10T08:30:00.123456Z"),
        ("2026-11-10T09:30:00+0100", "2026-11-10T08:30:00Z"),
        ("2026-11-10T09:30+01:00", "2026-11-10T08:30:00Z"),
        ("2026-11-10T09:30:00", "2026-11-10T09:30:00Z"),
        ("2026-11-10 09:30:00", "2026-11-10T09:30:00Z"),
        ("2026-11-10 09:30:00 +0000 UTC", "2026-11-10T09:30:00Z"),
        ("2026-11-10 09:30:00 -0800 PST", "2026-11-10T17:30:00Z"),
        ("2026-11-10 09:30:00 UTC", "2026-11-10T09:30:00Z"),
        ("2026-11-10", "2026-11-10T00:00:00Z"),
        ("2026-11", "2026-11-01T00:00:00Z"),
        ("2026", "2026-01-01T00:00:00Z"),
        ("Tue, 10 Nov 2026 09:30:00 GMT", "2026-11-10T09:30:00Z"),
        ("Tue, 10 Nov 2026 09:30:00 +0000", "2026-11-10T09:30:00Z"),
        ("Tue, 10 Nov 2026 09:30:00 +01:00", "2026-11-10T08:30:00Z"),
        ("Tue, 10 Nov 2026 09:30:00 UT", "2026-11-10T09:30:00Z"),
        ("Tue, 10 Nov 2026 04:30:00 EST", "2026-11-10T09:30:00Z"),
        ("Tue, 10 Nov 2026 02:30:00 PDT", "2026-11-10T09:30:00Z"),
        ("Tue,10 Nov 2026 09:30:00 GMT", "2026-11-10T09:30:00Z"),
        ("Tuesday, 10 November 2026 09:30:00 Z", "2026-11-10T09:30:00Z"),
        ("10 Sept 2026 09:30 GMT", "2026-09-10T09:30:00Z"),
        ("10 nov 2026 09:30:00 gmt", "2026-11-10T09:30:00Z"),
        ("10 Nov 26 09:30:00 GMT", "2026-11-10T09:30:00Z"),
        ("Tue, 10 Nov 2026 09:30:00", "2026-11-10T09:30:00Z"),
        ("Tue, 10 Nov 2026", "2026-11-10T00:00:00Z"),
        ("Tuesday, 10-Nov-26 09:30:00 GMT", "2026-11-10T09:30:00Z"),
        ("Nov 10, 2026 09:30:00 GMT", "2026-11-10T09:30:00Z"),
        ("Tue Nov 10 09:30:00 2026", "2026-11-10T09:30:00Z"),
        ("Tue Nov 10 09:30:00 +0000 2026", "2026-11-10T09:30:00Z"),
        ("Tue, 10 Nov 2026 09:30:00 GMT+0100", "2026-11-10T08:30:00Z"),
        ("  Tue,   10 Nov 2026\n09:30:00 GMT  ", "2026-11-10T09:30:00Z"),
    ],
)
def test_feed_timestamps(raw: str, expected: str) -> None:
    assert timestamp(raw) == expected


@pytest.mark.parametrize(
    ("markup", "expected"),
    [
        pytest.param(
            "<article><nav>Only nav</nav></article><p>Body text.</p>",
            "Body text.",
            id="empty article falls back to the body",
        ),
        pytest.param(
            "<article><p>Outer.</p><article><p>Inner.</p></article></article><article><p>x</p></article>",
            "Outer.\n\nInner.",
            id="nested articles count as one region",
        ),
        pytest.param(
            "<article><p>One.</p></article><article><p>Two.</p></article>",
            "One.",
            id="a tie keeps the first article",
        ),
        pytest.param(
            "<p>Above<hr/>Below<br/>next</p>", "Above\n\nBelow\nnext", id="self-closing tags break paragraphs"
        ),
        pytest.param(
            "<p>Caf&eacute; &lt;tag&gt; &#x2014; done</p>", "Café <tag> — done", id="entities decode"
        ),
        pytest.param("<p>Visible<!-- hidden --> text</p>", "Visible text", id="comments are dropped"),
        pytest.param(
            "<aside><nav><a>Menu</a><nav><a>More</a></aside><main><p>Kept.</p></main>",
            "Kept.",
            id="an unclosed nav ends with its parent",
        ),
        pytest.param(
            "<main><p>One</nav></p><p>Two</p></main>", "One\n\nTwo", id="an unmatched end tag is ignored"
        ),
        pytest.param("<p>One<p>Two<div>Three</div>", "One\n\nTwo\n\nThree", id="paragraphs close implicitly"),
        pytest.param(
            "<svg><path/><title>Icon</title></svg><article><div/>Kept.</article>",
            "Kept.",
            id="self-closing tags close only in svg",
        ),
    ],
)
def test_readable_html(markup: str, expected: str) -> None:
    assert readable(html_tree(markup.encode(), "utf-8")) == expected
