# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Google Search Console query Flow using the getSite Query."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.google_search_console import (
    Connection,
    GetSiteInput,
    Site,
    new_get_site_step,
)

FLOW_TYPE = "GoogleSearchConsoleGetSitePython"
CONNECTION_NAME = "google-search-console"
_CALL_STEP_TYPE = "CallGetSite"
_RESULT = dex.Attribute("google-search-console-python-get-site", Site)


@dataclass(frozen=True, slots=True)
class GetSiteRequest:
    """Get the permission level for one property."""

    # SiteURL is the exact URL-prefix or sc-domain property identifier.
    site_url: str = field(default="", metadata={"dex_json_name": "siteUrl"})


def map_to_operation_input(request: GetSiteRequest) -> GetSiteInput:
    """Map the Flow input to the connector Query."""
    return GetSiteInput(site_url=request.site_url)


# dex:group group-id:google-search-console group-label:"Google Search Console"
# dex:explanation text:"Start the Google Search Console request."
class _StartRequest(dex.Step[GetSiteRequest]):
    def get_step_type(self) -> str:
        return "StartGetSite"

    def execute(self, context: dex.Context, input: GetSiteRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallGetSite"), input)


# dex:group group-id:google-search-console group-label:"Google Search Console"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[Site]]):
    def get_step_type(self) -> str:
        return "CompleteGetSite"

    def execute(self, context: dex.Context, input: QueryResult[Site]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class GetSiteFlow(dex.Flow[GetSiteRequest]):
    """Run one getSite read through the static google-search-console connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the query Flow requires the static google-search-console connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_get_site_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=GetSiteRequest,
            annotations={
                "groupId": "google-search-console",
                "groupLabel": "Google Search Console",
                "explanation": "Get the permission level for one property.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "GoogleSearchConsoleGetSitePython"

    def get_steps(self) -> dex.StepList[GetSiteRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
