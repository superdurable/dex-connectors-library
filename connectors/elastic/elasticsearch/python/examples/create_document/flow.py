# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create one document with a provider-generated ID and bounded retries."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.elastic_elasticsearch import (
    Connection,
    CreateDocumentInput,
    IndexedDocument,
    new_create_document_step,
)

CONNECTION_NAME = "elasticsearch"
_OUTCOME = dex.Attribute("elasticsearch-python-create-document-result", IndexedDocument)


@dataclass(frozen=True)
class Request:
    """Input to the createDocument example Flow."""
    index: str
    title: str


def map_to_operation_input(input: Request) -> CreateDocumentInput:
    """Build the provider input from the Flow request."""
    return CreateDocumentInput(index=input.index, source={"title": input.title})


# dex:group group-id:create-document group-label:"CreateDocument"
# dex:explanation text:"Start the Elasticsearch provider operation."
class _Start(dex.Step[Request]):
    def get_step_type(self) -> str:
        return "StartElasticsearchCreateDocument"

    def execute(self, context: dex.Context, input: Request) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("ElasticsearchCreateDocument"), input)


# dex:group group-id:create-document group-label:"CreateDocument"
# dex:explanation text:"Persist the confirmed Elasticsearch result and complete the Flow."
class _Complete(dex.Step[MutationResult[IndexedDocument]]):
    def get_step_type(self) -> str:
        return "CompleteElasticsearchCreateDocument"

    def execute(self, context: dex.Context, input: MutationResult[IndexedDocument]) -> dex.StepDecision:
        _OUTCOME.set(context, input.value)
        return dex.graceful_complete(input.value)


class CreateDocumentFlow(dex.Flow[Request]):
    """Create one document with a provider-generated ID and bounded retries."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("CreateDocumentFlow requires the static elasticsearch connection")
        self._start = _Start()
        self._complete = _Complete()
        self._provider = new_create_document_step(
            step_type="ElasticsearchCreateDocument",
            step_input_type=Request,
            annotations={
                "groupId": "create-document",
                "groupLabel": "CreateDocument",
                "explanation": "Create one document with a provider-generated ID and bounded retries.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            created=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Elasticsearch Flow identity."""
        return "ElasticsearchPythonCreateDocumentFlow"

    def get_steps(self) -> dex.StepList[Request]:
        """Register start, provider, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._provider, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist only the provider result for this Flow."""
        return dex.PersistenceSchema.of(_OUTCOME)
