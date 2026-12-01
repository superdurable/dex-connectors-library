# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Google Search Console query Flow using the getSitemap Query."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.google_search_console import (
    Connection,
    GetSitemapInput,
    Sitemap,
    new_get_sitemap_step,
)

FLOW_TYPE = "GoogleSearchConsoleGetSitemapPython"
CONNECTION_NAME = "google-search-console"
_CALL_STEP_TYPE = "CallGetSitemap"
_RESULT = dex.Attribute("google-search-console-python-get-sitemap", Sitemap)


@dataclass(frozen=True, slots=True)
class GetSitemapRequest:
    """Read the processing status of one submitted sitemap."""

    # SiteURL is the exact Search Console property identifier.
    site_url: str = field(default="", metadata={"dex_json_name": "siteUrl"})
    # FeedPath is the full submitted sitemap URL.
    feed_path: str = field(default="", metadata={"dex_json_name": "feedPath"})


def map_to_operation_input(request: GetSitemapRequest) -> GetSitemapInput:
    """Map the Flow input to the connector Query."""
    return GetSitemapInput(site_url=request.site_url, feed_path=request.feed_path)


# dex:group group-id:google-search-console group-label:"Google Search Console"
# dex:explanation text:"Start the Google Search Console request."
class _StartRequest(dex.Step[GetSitemapRequest]):
    def get_step_type(self) -> str:
        return "StartGetSitemap"

    def execute(self, context: dex.Context, input: GetSitemapRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallGetSitemap"), input)


# dex:group group-id:google-search-console group-label:"Google Search Console"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[Sitemap]]):
    def get_step_type(self) -> str:
        return "CompleteGetSitemap"

    def execute(self, context: dex.Context, input: QueryResult[Sitemap]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class GetSitemapFlow(dex.Flow[GetSitemapRequest]):
    """Run one getSitemap read through the static google-search-console connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the query Flow requires the static google-search-console connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_get_sitemap_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=GetSitemapRequest,
            annotations={
                "groupId": "google-search-console",
                "groupLabel": "Google Search Console",
                "explanation": "Read the processing status of one submitted sitemap.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "GoogleSearchConsoleGetSitemapPython"

    def get_steps(self) -> dex.StepList[GetSitemapRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
