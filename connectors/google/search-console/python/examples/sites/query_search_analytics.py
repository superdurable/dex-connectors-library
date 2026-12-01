# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Google Search Console query Flow using the querySearchAnalytics Query."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.google_search_console import (
    Connection,
    QuerySearchAnalyticsInput,
    SearchAnalyticsResult,
    new_query_search_analytics_step,
)

FLOW_TYPE = "GoogleSearchConsoleQuerySearchAnalyticsPython"
CONNECTION_NAME = "google-search-console"
_CALL_STEP_TYPE = "CallQuerySearchAnalytics"
_RESULT = dex.Attribute("google-search-console-python-query-search-analytics", SearchAnalyticsResult)


@dataclass(frozen=True, slots=True)
class QuerySearchAnalyticsRequest:
    """Read grouped search performance for an inclusive date range."""

    # SiteURL is the exact property identifier from Search Console.
    site_url: str = field(default="", metadata={"dex_json_name": "siteUrl"})
    # StartDate is the inclusive YYYY-MM-DD Pacific date.
    start_date: str = field(default="", metadata={"dex_json_name": "startDate"})
    # EndDate is the inclusive YYYY-MM-DD Pacific date.
    end_date: str = field(default="", metadata={"dex_json_name": "endDate"})
    # Dimensions group rows, for example date, query, page, country, or device.
    dimensions: tuple[str, ...] = field(default=(), metadata={"dex_json_omit_default": True})
    # SearchType selects web, image, video, news, discover, or googleNews; blank uses web.
    type: str = field(default="", metadata={"dex_json_omit_default": True})
    # RowLimit is 1 through 25000; zero uses Google's default.
    row_limit: int = field(default=0, metadata={"dex_json_name": "rowLimit", "dex_json_omit_default": True})
    # StartRow is the non-negative zero-based pagination offset.
    start_row: int = field(default=0, metadata={"dex_json_name": "startRow", "dex_json_omit_default": True})


def map_to_operation_input(request: QuerySearchAnalyticsRequest) -> QuerySearchAnalyticsInput:
    """Map the Flow input to the connector Query."""
    return QuerySearchAnalyticsInput(
        site_url=request.site_url,
        start_date=request.start_date,
        end_date=request.end_date,
        dimensions=request.dimensions,
        type=request.type,
        row_limit=request.row_limit,
        start_row=request.start_row,
    )


# dex:group group-id:google-search-console group-label:"Google Search Console"
# dex:explanation text:"Start the Google Search Console request."
class _StartRequest(dex.Step[QuerySearchAnalyticsRequest]):
    def get_step_type(self) -> str:
        return "StartQuerySearchAnalytics"

    def execute(self, context: dex.Context, input: QuerySearchAnalyticsRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallQuerySearchAnalytics"), input)


# dex:group group-id:google-search-console group-label:"Google Search Console"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[SearchAnalyticsResult]]):
    def get_step_type(self) -> str:
        return "CompleteQuerySearchAnalytics"

    def execute(self, context: dex.Context, input: QueryResult[SearchAnalyticsResult]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class QuerySearchAnalyticsFlow(dex.Flow[QuerySearchAnalyticsRequest]):
    """Run one querySearchAnalytics read through the static google-search-console connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the query Flow requires the static google-search-console connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_query_search_analytics_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=QuerySearchAnalyticsRequest,
            annotations={
                "groupId": "google-search-console",
                "groupLabel": "Google Search Console",
                "explanation": "Read grouped search performance for an inclusive date range.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            queried=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "GoogleSearchConsoleQuerySearchAnalyticsPython"

    def get_steps(self) -> dex.StepList[QuerySearchAnalyticsRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
