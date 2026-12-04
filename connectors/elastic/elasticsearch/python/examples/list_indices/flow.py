# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List accessible Elasticsearch indices and their metadata."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.elastic_elasticsearch import (
    Connection,
    IndexList,
    ListIndicesInput,
    new_list_indices_step,
)

CONNECTION_NAME = "elasticsearch"
_OUTCOME = dex.Attribute("elasticsearch-python-list-indices-result", IndexList)


@dataclass(frozen=True)
class Request:
    """Input to the listIndices example Flow."""


def map_to_operation_input(input: Request) -> ListIndicesInput:
    """Build the provider input from the Flow request."""
    return ListIndicesInput()


# dex:group group-id:list-indices group-label:"ListIndices"
# dex:explanation text:"Start the Elasticsearch provider operation."
class _Start(dex.Step[Request]):
    def get_step_type(self) -> str:
        return "StartElasticsearchListIndices"

    def execute(self, context: dex.Context, input: Request) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("ElasticsearchListIndices"), input)


# dex:group group-id:list-indices group-label:"ListIndices"
# dex:explanation text:"Persist the confirmed Elasticsearch result and complete the Flow."
class _Complete(dex.Step[QueryResult[IndexList]]):
    def get_step_type(self) -> str:
        return "CompleteElasticsearchListIndices"

    def execute(self, context: dex.Context, input: QueryResult[IndexList]) -> dex.StepDecision:
        _OUTCOME.set(context, input.value)
        return dex.graceful_complete(input.value)


class ListIndicesFlow(dex.Flow[Request]):
    """List accessible Elasticsearch indices and their metadata."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("ListIndicesFlow requires the static elasticsearch connection")
        self._start = _Start()
        self._complete = _Complete()
        self._provider = new_list_indices_step(
            step_type="ElasticsearchListIndices",
            step_input_type=Request,
            annotations={
                "groupId": "list-indices",
                "groupLabel": "ListIndices",
                "explanation": "List accessible Elasticsearch indices and their metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Elasticsearch Flow identity."""
        return "ElasticsearchPythonListIndicesFlow"

    def get_steps(self) -> dex.StepList[Request]:
        """Register start, provider, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._provider, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist only the provider result for this Flow."""
        return dex.PersistenceSchema.of(_OUTCOME)
