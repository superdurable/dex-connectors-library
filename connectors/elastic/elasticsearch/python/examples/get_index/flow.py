# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read settings, mappings and aliases for one index."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.elastic_elasticsearch import (
    Connection,
    IndexNameInput,
    IndexDetails,
    new_get_index_step,
)

CONNECTION_NAME = "elasticsearch"
_OUTCOME = dex.Attribute("elasticsearch-python-get-index-result", IndexDetails)


@dataclass(frozen=True)
class Request:
    """Input to the getIndex example Flow."""
    index: str


def map_to_operation_input(input: Request) -> IndexNameInput:
    """Build the provider input from the Flow request."""
    return IndexNameInput(index=input.index)


# dex:group group-id:get-index group-label:"GetIndex"
# dex:explanation text:"Start the Elasticsearch provider operation."
class _Start(dex.Step[Request]):
    def get_step_type(self) -> str:
        return "StartElasticsearchGetIndex"

    def execute(self, context: dex.Context, input: Request) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("ElasticsearchGetIndex"), input)


# dex:group group-id:get-index group-label:"GetIndex"
# dex:explanation text:"Persist the confirmed Elasticsearch result and complete the Flow."
class _Complete(dex.Step[QueryResult[IndexDetails]]):
    def get_step_type(self) -> str:
        return "CompleteElasticsearchGetIndex"

    def execute(self, context: dex.Context, input: QueryResult[IndexDetails]) -> dex.StepDecision:
        _OUTCOME.set(context, input.value)
        return dex.graceful_complete(input.value)


class GetIndexFlow(dex.Flow[Request]):
    """Read settings, mappings and aliases for one index."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("GetIndexFlow requires the static elasticsearch connection")
        self._start = _Start()
        self._complete = _Complete()
        self._provider = new_get_index_step(
            step_type="ElasticsearchGetIndex",
            step_input_type=Request,
            annotations={
                "groupId": "get-index",
                "groupLabel": "GetIndex",
                "explanation": "Read settings, mappings and aliases for one index.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Elasticsearch Flow identity."""
        return "ElasticsearchPythonGetIndexFlow"

    def get_steps(self) -> dex.StepList[Request]:
        """Register start, provider, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._provider, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist only the provider result for this Flow."""
        return dex.PersistenceSchema.of(_OUTCOME)
