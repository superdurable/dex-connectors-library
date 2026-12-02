# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Merge absolute field values into one Elasticsearch document."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.elastic_elasticsearch import (
    Connection,
    IndexedDocument,
    UpdateDocumentInput,
    new_update_document_step,
)

CONNECTION_NAME = "elasticsearch"
_OUTCOME = dex.Attribute("elasticsearch-python-update-document-result", IndexedDocument)


@dataclass(frozen=True)
class Request:
    """Input to the updateDocument example Flow."""
    index: str
    document_id: str = field(metadata={"dex_json_name": "documentId"})
    title: str


def map_to_operation_input(input: Request) -> UpdateDocumentInput:
    """Build the provider input from the Flow request."""
    return UpdateDocumentInput(
        index=input.index, document_id=input.document_id, fields={"title": input.title}
    )


# dex:group group-id:update-document group-label:"UpdateDocument"
# dex:explanation text:"Start the Elasticsearch provider operation."
class _Start(dex.Step[Request]):
    def get_step_type(self) -> str:
        return "StartElasticsearchUpdateDocument"

    def execute(self, context: dex.Context, input: Request) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("ElasticsearchUpdateDocument"), input)


# dex:group group-id:update-document group-label:"UpdateDocument"
# dex:explanation text:"Persist the confirmed Elasticsearch result and complete the Flow."
class _Complete(dex.Step[MutationResult[IndexedDocument]]):
    def get_step_type(self) -> str:
        return "CompleteElasticsearchUpdateDocument"

    def execute(self, context: dex.Context, input: MutationResult[IndexedDocument]) -> dex.StepDecision:
        _OUTCOME.set(context, input.value)
        return dex.graceful_complete(input.value)


class UpdateDocumentFlow(dex.Flow[Request]):
    """Merge absolute field values into one Elasticsearch document."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("UpdateDocumentFlow requires the static elasticsearch connection")
        self._start = _Start()
        self._complete = _Complete()
        self._provider = new_update_document_step(
            step_type="ElasticsearchUpdateDocument",
            step_input_type=Request,
            annotations={
                "groupId": "update-document",
                "groupLabel": "UpdateDocument",
                "explanation": "Merge absolute field values into one Elasticsearch document.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Elasticsearch Flow identity."""
        return "ElasticsearchPythonUpdateDocumentFlow"

    def get_steps(self) -> dex.StepList[Request]:
        """Register start, provider, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._provider, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist only the provider result for this Flow."""
        return dex.PersistenceSchema.of(_OUTCOME)
