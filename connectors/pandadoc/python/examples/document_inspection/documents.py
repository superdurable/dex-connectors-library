# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable PandaDoc document management Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.pandadoc import (
    Connection,
    CreateDocumentInput,
    DeleteDocumentInput,
    DocumentAction,
    DocumentPage,
    DocumentStatus,
    ListDocumentsInput,
    SendDocumentInput,
    UpdateDocumentInput,
    new_create_document_step,
    new_delete_document_step,
    new_list_documents_step,
    new_send_document_step,
    new_update_document_step,
)

CONNECTION_NAME = "pandadoc"


# dex:group group-id:pandadoc-documents group-label:"PandaDoc documents"
# dex:explanation text:"Return the listed result."
class _ListDocumentsCompleted(dex.Step[QueryResult[DocumentPage]]):
    def execute(self, context: dex.Context, input: QueryResult[DocumentPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListDocumentsFlow(dex.Flow[ListDocumentsInput]):
    """Search a bounded page of documents."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListDocumentsCompleted()
        self._operation = new_list_documents_step(
            step_type="PandaDocListDocuments",
            step_input_type=ListDocumentsInput,
            annotations={
                "groupId": "pandadoc-documents",
                "groupLabel": "PandaDoc documents",
                "explanation": "Search a bounded page of documents.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PandaDocListDocumentsPython"

    def get_steps(self) -> dex.StepList[ListDocumentsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:pandadoc-documents group-label:"PandaDoc documents"
# dex:explanation text:"Return the created result."
class _CreateDocumentCompleted(dex.Step[MutationResult[DocumentStatus]]):
    def execute(self, context: dex.Context, input: MutationResult[DocumentStatus]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateDocumentFlow(dex.Flow[CreateDocumentInput]):
    """Create a document from a template and assigned recipients."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateDocumentCompleted()
        self._operation = new_create_document_step(
            step_type="PandaDocCreateDocument",
            step_input_type=CreateDocumentInput,
            annotations={
                "groupId": "pandadoc-documents",
                "groupLabel": "PandaDoc documents",
                "explanation": "Create a document from a template and assigned recipients.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PandaDocCreateDocumentPython"

    def get_steps(self) -> dex.StepList[CreateDocumentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:pandadoc-documents group-label:"PandaDoc documents"
# dex:explanation text:"Return the updated result."
class _UpdateDocumentCompleted(dex.Step[MutationResult[DocumentAction]]):
    def execute(self, context: dex.Context, input: MutationResult[DocumentAction]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateDocumentFlow(dex.Flow[UpdateDocumentInput]):
    """Set the name of an existing draft."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateDocumentCompleted()
        self._operation = new_update_document_step(
            step_type="PandaDocUpdateDocument",
            step_input_type=UpdateDocumentInput,
            annotations={
                "groupId": "pandadoc-documents",
                "groupLabel": "PandaDoc documents",
                "explanation": "Set the name of an existing draft.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PandaDocUpdateDocumentPython"

    def get_steps(self) -> dex.StepList[UpdateDocumentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:pandadoc-documents group-label:"PandaDoc documents"
# dex:explanation text:"Return the sent result."
class _SendDocumentCompleted(dex.Step[MutationResult[DocumentAction]]):
    def execute(self, context: dex.Context, input: MutationResult[DocumentAction]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendDocumentFlow(dex.Flow[SendDocumentInput]):
    """Send the selected draft to its assigned recipients."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendDocumentCompleted()
        self._operation = new_send_document_step(
            step_type="PandaDocSendDocument",
            step_input_type=SendDocumentInput,
            annotations={
                "groupId": "pandadoc-documents",
                "groupLabel": "PandaDoc documents",
                "explanation": "Send the selected draft to its assigned recipients.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PandaDocSendDocumentPython"

    def get_steps(self) -> dex.StepList[SendDocumentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:pandadoc-documents group-label:"PandaDoc documents"
# dex:explanation text:"Return the deleted result."
class _DeleteDocumentCompleted(dex.Step[MutationResult[DocumentAction]]):
    def execute(self, context: dex.Context, input: MutationResult[DocumentAction]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteDocumentFlow(dex.Flow[DeleteDocumentInput]):
    """Remove the selected document if present."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteDocumentCompleted()
        self._operation = new_delete_document_step(
            step_type="PandaDocDeleteDocument",
            step_input_type=DeleteDocumentInput,
            annotations={
                "groupId": "pandadoc-documents",
                "groupLabel": "PandaDoc documents",
                "explanation": "Remove the selected document if present.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "PandaDocDeleteDocumentPython"

    def get_steps(self) -> dex.StepList[DeleteDocumentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
