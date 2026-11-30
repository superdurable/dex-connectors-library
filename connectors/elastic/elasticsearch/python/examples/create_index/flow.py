# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Ensure a concrete Elasticsearch index exists."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.elastic_elasticsearch import (
    Connection,
    IndexNameInput,
    IndexResult,
    new_create_index_step,
)

CONNECTION_NAME = "elasticsearch"
_OUTCOME = dex.Attribute("elasticsearch-python-create-index-result", IndexResult)


@dataclass(frozen=True)
class Request:
    """Input to the createIndex example Flow."""
    index: str


def map_to_operation_input(input: Request) -> IndexNameInput:
    """Build the provider input from the Flow request."""
    return IndexNameInput(index=input.index)


# dex:group group-id:create-index group-label:"CreateIndex"
# dex:explanation text:"Start the Elasticsearch provider operation."
class _Start(dex.Step[Request]):
    def get_step_type(self) -> str:
        return "StartElasticsearchCreateIndex"

    def execute(self, context: dex.Context, input: Request) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("ElasticsearchCreateIndex"), input)


# dex:group group-id:create-index group-label:"CreateIndex"
# dex:explanation text:"Persist the confirmed Elasticsearch result and complete the Flow."
class _Complete(dex.Step[MutationResult[IndexResult]]):
    def get_step_type(self) -> str:
        return "CompleteElasticsearchCreateIndex"

    def execute(self, context: dex.Context, input: MutationResult[IndexResult]) -> dex.StepDecision:
        _OUTCOME.set(context, input.value)
        return dex.graceful_complete(input.value)


class CreateIndexFlow(dex.Flow[Request]):
    """Ensure a concrete Elasticsearch index exists."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("CreateIndexFlow requires the static elasticsearch connection")
        self._start = _Start()
        self._complete = _Complete()
        self._provider = new_create_index_step(
            step_type="ElasticsearchCreateIndex",
            step_input_type=Request,
            annotations={
                "groupId": "create-index",
                "groupLabel": "CreateIndex",
                "explanation": "Ensure a concrete Elasticsearch index exists.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            present=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Elasticsearch Flow identity."""
        return "ElasticsearchPythonCreateIndexFlow"

    def get_steps(self) -> dex.StepList[Request]:
        """Register start, provider, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._provider, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist only the provider result for this Flow."""
        return dex.PersistenceSchema.of(_OUTCOME)
