# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable MongoDB status count Flow with a static connection."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.mongodb import (
    AggregateDocumentsInput,
    Connection,
    DocumentSet,
    new_aggregate_documents_step,
)

CONNECTION_NAME = "mongodb"
STATUS_COUNTS = dex.Attribute("mongodb-python-status-count", DocumentSet)


@dataclass(frozen=True)
class StatusCountRequest:
    """Identify a collection and the status to count."""

    collection: str
    status: str


def map_to_operation_input(request: StatusCountRequest) -> AggregateDocumentsInput:
    """Count matching documents and return their status and canonical BSON count."""
    return AggregateDocumentsInput(
        request.collection,
        (
            {"$match": {"status": request.status}},
            {"$group": {"_id": "$status", "count": {"$sum": 1}}},
            {"$project": {"_id": 0, "status": "$_id", "count": 1}},
        ),
    )


# dex:group group-id:mongodb group-label:"MongoDB"
# dex:explanation text:"Select the collection and status to count."
class _Start(dex.Step[StatusCountRequest]):
    def get_step_type(self) -> str:
        return "StartAggregateDocuments"

    def execute(self, context: dex.Context, input: StatusCountRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallAggregateDocuments"), input)


# dex:group group-id:mongodb group-label:"MongoDB"
# dex:explanation text:"Store the read result and complete the Flow."
class _Complete(dex.Step[QueryResult[DocumentSet]]):
    def get_step_type(self) -> str:
        return "CompleteAggregateDocuments"

    def execute(self, context: dex.Context, input: QueryResult[DocumentSet]) -> dex.StepDecision:
        STATUS_COUNTS.set(context, input.value)
        return dex.graceful_complete(input.value)


class StatusCountFlow(dex.Flow[StatusCountRequest]):
    """Group matching documents by status and persist their counts."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("status count requires the mongodb connection")
        self._start = _Start()
        self._complete = _Complete()
        self._call = new_aggregate_documents_step(
            step_type="CallAggregateDocuments",
            step_input_type=StatusCountRequest,
            annotations={
                "groupId": "mongodb",
                "groupLabel": "MongoDB",
                "explanation": "Count matching documents by status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            aggregated=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Python Flow identity."""
        return "MongoDBPythonStatusCount"

    def get_steps(self) -> dex.StepList[StatusCountRequest]:
        """Register the start, Query, and result Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the bounded document set."""
        return dex.PersistenceSchema.of(STATUS_COUNTS)
