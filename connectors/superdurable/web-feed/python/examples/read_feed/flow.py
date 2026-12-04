# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read one Web Feeds response through a durable Dex Query Step."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.superdurable_web_feed import (
    Connection,
    Feed,
    ReadFeedInput,
    new_read_feed_step,
)

CONNECTION_NAME = "web-feed-public"
_RESULT = dex.Attribute("web-feed-query-result", Feed)


@dataclass(frozen=True)
class FeedRequest:
    """Select the public feed URL and maximum number of entries."""

    url: str
    limit: int = 50


def map_to_operation_input(input: FeedRequest) -> ReadFeedInput:
    """Pass the typed request into the provider Query."""
    return ReadFeedInput(url=input.url, limit=input.limit)


# dex:group group-id:query group-label:"Provider query"
# dex:explanation text:"Start the Web Feeds provider Query."
class _StartQuery(dex.Step[FeedRequest]):
    def get_step_type(self) -> str:
        return "StartReadFeedQuery"

    def execute(self, context: dex.Context, input: FeedRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("ReadFeedQuery"), input)


# dex:group group-id:query group-label:"Provider query"
# dex:explanation text:"Persist the validated Web Feeds Query result."
class _CompleteQuery(dex.Step[QueryResult[Feed]]):
    def get_step_type(self) -> str:
        return "CompleteReadFeedQuery"

    def execute(self, context: dex.Context, input: QueryResult[Feed]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class WebFeedReadFeedFlow(dex.Flow[FeedRequest]):
    """Run the Web Feeds Query with the static named connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("Web Feeds Query requires its static connection")
        self._start = _StartQuery()
        self._complete = _CompleteQuery()
        self._query = new_read_feed_step(
            step_type="ReadFeedQuery",
            step_input_type=FeedRequest,
            annotations={
                "groupId": "provider",
                "groupLabel": "Web Feeds",
                "explanation": "Read the public feed over HTTPS.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            read=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity for Worker registration."""
        return "WebFeedReadFeed"

    def get_steps(self) -> dex.StepList[FeedRequest]:
        """Register the start, Query, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._query, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the Query output for later reads."""
        return dex.PersistenceSchema.of(_RESULT)
