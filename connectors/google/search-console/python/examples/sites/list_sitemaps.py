# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Google Search Console query Flow using the listSitemaps Query."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.google_search_console import (
    Connection,
    ListSitemapsInput,
    SitemapsPage,
    new_list_sitemaps_step,
)

FLOW_TYPE = "GoogleSearchConsoleListSitemapsPython"
CONNECTION_NAME = "google-search-console"
_CALL_STEP_TYPE = "CallListSitemaps"
_RESULT = dex.Attribute("google-search-console-python-list-sitemaps", SitemapsPage)


@dataclass(frozen=True, slots=True)
class ListSitemapsRequest:
    """List submitted sitemaps for a property."""

    # SiteURL is the exact Search Console property identifier.
    site_url: str = field(default="", metadata={"dex_json_name": "siteUrl"})
    # SitemapIndex optionally filters to children of this sitemap index URL.
    sitemap_index: str = field(
        default="", metadata={"dex_json_name": "sitemapIndex", "dex_json_omit_default": True}
    )


def map_to_operation_input(request: ListSitemapsRequest) -> ListSitemapsInput:
    """Map the Flow input to the connector Query."""
    return ListSitemapsInput(site_url=request.site_url, sitemap_index=request.sitemap_index)


# dex:group group-id:google-search-console group-label:"Google Search Console"
# dex:explanation text:"Start the Google Search Console request."
class _StartRequest(dex.Step[ListSitemapsRequest]):
    def get_step_type(self) -> str:
        return "StartListSitemaps"

    def execute(self, context: dex.Context, input: ListSitemapsRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallListSitemaps"), input)


# dex:group group-id:google-search-console group-label:"Google Search Console"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[SitemapsPage]]):
    def get_step_type(self) -> str:
        return "CompleteListSitemaps"

    def execute(self, context: dex.Context, input: QueryResult[SitemapsPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class ListSitemapsFlow(dex.Flow[ListSitemapsRequest]):
    """Run one listSitemaps read through the static google-search-console connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the query Flow requires the static google-search-console connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_list_sitemaps_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=ListSitemapsRequest,
            annotations={
                "groupId": "google-search-console",
                "groupLabel": "Google Search Console",
                "explanation": "List submitted sitemaps for a property.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "GoogleSearchConsoleListSitemapsPython"

    def get_steps(self) -> dex.StepList[ListSitemapsRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
