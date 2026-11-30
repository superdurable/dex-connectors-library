# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Retrieve the source of one document by its stable ID."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.elastic_elasticsearch import (
    Connection,
    GetDocumentInput,
    RetrievedDocument,
    new_get_document_step,
)

CONNECTION_NAME = "elasticsearch"
_OUTCOME = dex.Attribute("elasticsearch-python-get-document-result", RetrievedDocument)


@dataclass(frozen=True)
class Request:
    """Input to the getDocument example Flow."""
    index: str
    document_id: str = field(metadata={"dex_json_name": "documentId"})


def map_to_operation_input(input: Request) -> GetDocumentInput:
    """Build the provider input from the Flow request."""
    return GetDocumentInput(index=input.index, document_id=input.document_id)


# dex:group group-id:get-document group-label:"GetDocument"
# dex:explanation text:"Start the Elasticsearch provider operation."
class _Start(dex.Step[Request]):
    def get_step_type(self) -> str:
        return "StartElasticsearchGetDocument"

    def execute(self, context: dex.Context, input: Request) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("ElasticsearchGetDocument"), input)


# dex:group group-id:get-document group-label:"GetDocument"
# dex:explanation text:"Persist the confirmed Elasticsearch result and complete the Flow."
class _Complete(dex.Step[QueryResult[RetrievedDocument]]):
    def get_step_type(self) -> str:
        return "CompleteElasticsearchGetDocument"

    def execute(self, context: dex.Context, input: QueryResult[RetrievedDocument]) -> dex.StepDecision:
        _OUTCOME.set(context, input.value)
        return dex.graceful_complete(input.value)


class GetDocumentFlow(dex.Flow[Request]):
    """Retrieve the source of one document by its stable ID."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("GetDocumentFlow requires the static elasticsearch connection")
        self._start = _Start()
        self._complete = _Complete()
        self._provider = new_get_document_step(
            step_type="ElasticsearchGetDocument",
            step_input_type=Request,
            annotations={
                "groupId": "get-document",
                "groupLabel": "GetDocument",
                "explanation": "Retrieve the source of one document by its stable ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Elasticsearch Flow identity."""
        return "ElasticsearchPythonGetDocumentFlow"

    def get_steps(self) -> dex.StepList[Request]:
        """Register start, provider, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._provider, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist only the provider result for this Flow."""
        return dex.PersistenceSchema.of(_OUTCOME)
