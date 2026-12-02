# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Firestore read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.google_firestore import (
    CollectionsPage,
    Connection,
    DocumentDetailsPage,
    FirestoreDocument,
    GetDocumentInput,
    ListDocumentsInput,
    ListRootCollectionsInput,
    QueriedDocuments,
    RunDocumentQueryInput,
    WriteDocumentInput,
    new_create_document_step,
    new_delete_document_step,
    new_get_document_step,
    new_list_document_details_step,
    new_list_root_collections_step,
    new_put_document_step,
    new_run_document_query_step,
)

CONNECTION_NAME = "google-firestore"


# dex:group group-id:google-firestore group-label:"Firestore"
# dex:explanation text:"Return the found result."
class _GetDocumentCompleted(dex.Step[QueryResult[FirestoreDocument]]):
    def get_step_type(self) -> str:
        return "FirestoreGetDocumentCompleted"

    def execute(self, context: dex.Context, input: QueryResult[FirestoreDocument]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetDocumentFlow(dex.Flow[GetDocumentInput]):
    """Read one document and its Firestore fields."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetDocumentCompleted()
        self._operation = new_get_document_step(
            step_type="FirestoreGetDocument",
            step_input_type=GetDocumentInput,
            annotations={
                "groupId": "google-firestore",
                "groupLabel": "Firestore",
                "explanation": "Read one document and its Firestore fields.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "FirestoreGetDocumentPython"

    def get_steps(self) -> dex.StepList[GetDocumentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-firestore group-label:"Firestore"
# dex:explanation text:"Return the listed result."
class _ListDocumentDetailsCompleted(dex.Step[QueryResult[DocumentDetailsPage]]):
    def get_step_type(self) -> str:
        return "FirestoreListDocumentDetailsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[DocumentDetailsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListDocumentDetailsFlow(dex.Flow[ListDocumentsInput]):
    """Read one page of full documents."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListDocumentDetailsCompleted()
        self._operation = new_list_document_details_step(
            step_type="FirestoreListDocumentDetails",
            step_input_type=ListDocumentsInput,
            annotations={
                "groupId": "google-firestore",
                "groupLabel": "Firestore",
                "explanation": "Read one page of full documents.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "FirestoreListDocumentDetailsPython"

    def get_steps(self) -> dex.StepList[ListDocumentsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-firestore group-label:"Firestore"
# dex:explanation text:"Return the created result."
class _CreateDocumentCompleted(dex.Step[MutationResult[FirestoreDocument]]):
    def get_step_type(self) -> str:
        return "FirestoreCreateDocumentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[FirestoreDocument]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateDocumentFlow(dex.Flow[WriteDocumentInput]):
    """Create a document at a new ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateDocumentCompleted()
        self._operation = new_create_document_step(
            step_type="FirestoreCreateDocument",
            step_input_type=WriteDocumentInput,
            annotations={
                "groupId": "google-firestore",
                "groupLabel": "Firestore",
                "explanation": "Create a document at a new ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "FirestoreCreateDocumentPython"

    def get_steps(self) -> dex.StepList[WriteDocumentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-firestore group-label:"Firestore"
# dex:explanation text:"Return the written result."
class _PutDocumentCompleted(dex.Step[MutationResult[FirestoreDocument]]):
    def get_step_type(self) -> str:
        return "FirestorePutDocumentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[FirestoreDocument]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class PutDocumentFlow(dex.Flow[WriteDocumentInput]):
    """Replace the fields at a document ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _PutDocumentCompleted()
        self._operation = new_put_document_step(
            step_type="FirestorePutDocument",
            step_input_type=WriteDocumentInput,
            annotations={
                "groupId": "google-firestore",
                "groupLabel": "Firestore",
                "explanation": "Replace the fields at a document ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            written=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "FirestorePutDocumentPython"

    def get_steps(self) -> dex.StepList[WriteDocumentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-firestore group-label:"Firestore"
# dex:explanation text:"Return the deleted result."
class _DeleteDocumentCompleted(dex.Step[MutationResult[FirestoreDocument]]):
    def get_step_type(self) -> str:
        return "FirestoreDeleteDocumentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[FirestoreDocument]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteDocumentFlow(dex.Flow[GetDocumentInput]):
    """Delete a document at a known ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteDocumentCompleted()
        self._operation = new_delete_document_step(
            step_type="FirestoreDeleteDocument",
            step_input_type=GetDocumentInput,
            annotations={
                "groupId": "google-firestore",
                "groupLabel": "Firestore",
                "explanation": "Delete a document at a known ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "FirestoreDeleteDocumentPython"

    def get_steps(self) -> dex.StepList[GetDocumentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-firestore group-label:"Firestore"
# dex:explanation text:"Return the queried result."
class _RunDocumentQueryCompleted(dex.Step[QueryResult[QueriedDocuments]]):
    def get_step_type(self) -> str:
        return "FirestoreRunDocumentQueryCompleted"

    def execute(self, context: dex.Context, input: QueryResult[QueriedDocuments]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RunDocumentQueryFlow(dex.Flow[RunDocumentQueryInput]):
    """Run a structured query with a bounded result limit."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RunDocumentQueryCompleted()
        self._operation = new_run_document_query_step(
            step_type="FirestoreRunDocumentQuery",
            step_input_type=RunDocumentQueryInput,
            annotations={
                "groupId": "google-firestore",
                "groupLabel": "Firestore",
                "explanation": "Run a structured query with a bounded result limit.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            queried=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "FirestoreRunDocumentQueryPython"

    def get_steps(self) -> dex.StepList[RunDocumentQueryInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-firestore group-label:"Firestore"
# dex:explanation text:"Return the listed result."
class _ListRootCollectionsCompleted(dex.Step[QueryResult[CollectionsPage]]):
    def get_step_type(self) -> str:
        return "FirestoreListRootCollectionsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CollectionsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListRootCollectionsFlow(dex.Flow[ListRootCollectionsInput]):
    """List a page of top-level collection IDs."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListRootCollectionsCompleted()
        self._operation = new_list_root_collections_step(
            step_type="FirestoreListRootCollections",
            step_input_type=ListRootCollectionsInput,
            annotations={
                "groupId": "google-firestore",
                "groupLabel": "Firestore",
                "explanation": "List a page of top-level collection IDs.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "FirestoreListRootCollectionsPython"

    def get_steps(self) -> dex.StepList[ListRootCollectionsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
