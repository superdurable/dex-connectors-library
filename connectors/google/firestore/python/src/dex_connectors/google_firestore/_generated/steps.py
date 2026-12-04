# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    MutationResult,
    MutationStep,
    MutationStepConfig,
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import CollectionsPage, DocumentDetailsPage, DocumentsPage, FirestoreDocument, GetDocumentInput, ListDocumentsInput, ListRootCollectionsInput, QueriedDocuments, RunDocumentQueryInput, WriteDocumentInput

StepInput = TypeVar("StepInput")

def new_list_document_details_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListDocumentsInput],
    listed: dex.StepTarget[QueryResult[DocumentDetailsPage]],
    provider_rejected: dex.StepTarget[QueryResult[DocumentDetailsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DocumentDetailsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[DocumentDetailsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DocumentDetailsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListDocumentsInput, DocumentDetailsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Cloud Firestore Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Cloud Firestore Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Cloud Firestore Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_document_details"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_document_details_step, '__module__', 'dex_connectors.google_firestore.steps')

def new_get_document_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetDocumentInput],
    found: dex.StepTarget[QueryResult[FirestoreDocument]],
    not_found: dex.StepTarget[QueryResult[FirestoreDocument]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[FirestoreDocument]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[FirestoreDocument]] | None = None,
    defect: dex.StepTarget[QueryResult[FirestoreDocument]] | None = None,
    result_attribute: dex.Attribute[QueryResult[FirestoreDocument]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetDocumentInput, FirestoreDocument]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Cloud Firestore Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Cloud Firestore Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Cloud Firestore Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_document"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_document_step, '__module__', 'dex_connectors.google_firestore.steps')

def new_create_document_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], WriteDocumentInput],
    created: dex.StepTarget[MutationResult[FirestoreDocument]],
    already_exists: dex.StepTarget[MutationResult[FirestoreDocument]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[FirestoreDocument]] | None = None,
    uncertain: dex.StepTarget[MutationResult[FirestoreDocument]] | None = None,
    defect: dex.StepTarget[MutationResult[FirestoreDocument]] | None = None,
    result_attribute: dex.Attribute[MutationResult[FirestoreDocument]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, WriteDocumentInput, FirestoreDocument]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Cloud Firestore Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Cloud Firestore Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Cloud Firestore Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if already_exists is not None:
        branches["alreadyExists"] = already_exists
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_document"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_document_step, '__module__', 'dex_connectors.google_firestore.steps')

def new_put_document_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], WriteDocumentInput],
    written: dex.StepTarget[MutationResult[FirestoreDocument]],
    provider_rejected: dex.StepTarget[MutationResult[FirestoreDocument]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[FirestoreDocument]] | None = None,
    defect: dex.StepTarget[MutationResult[FirestoreDocument]] | None = None,
    result_attribute: dex.Attribute[MutationResult[FirestoreDocument]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, WriteDocumentInput, FirestoreDocument]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Cloud Firestore Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Cloud Firestore Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Cloud Firestore Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "written": written,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "put_document"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_put_document_step, '__module__', 'dex_connectors.google_firestore.steps')

def new_delete_document_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetDocumentInput],
    deleted: dex.StepTarget[MutationResult[FirestoreDocument]],
    provider_rejected: dex.StepTarget[MutationResult[FirestoreDocument]] | None = None,
    defect: dex.StepTarget[MutationResult[FirestoreDocument]] | None = None,
    result_attribute: dex.Attribute[MutationResult[FirestoreDocument]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetDocumentInput, FirestoreDocument]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Cloud Firestore Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Cloud Firestore Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Cloud Firestore Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_document"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_document_step, '__module__', 'dex_connectors.google_firestore.steps')

def new_run_document_query_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], RunDocumentQueryInput],
    queried: dex.StepTarget[QueryResult[QueriedDocuments]],
    provider_rejected: dex.StepTarget[QueryResult[QueriedDocuments]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[QueriedDocuments]] | None = None,
    defect: dex.StepTarget[QueryResult[QueriedDocuments]] | None = None,
    result_attribute: dex.Attribute[QueryResult[QueriedDocuments]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, RunDocumentQueryInput, QueriedDocuments]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Cloud Firestore Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Cloud Firestore Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Cloud Firestore Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "queried": queried,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "run_document_query"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_run_document_query_step, '__module__', 'dex_connectors.google_firestore.steps')

def new_list_root_collections_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListRootCollectionsInput],
    listed: dex.StepTarget[QueryResult[CollectionsPage]],
    provider_rejected: dex.StepTarget[QueryResult[CollectionsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CollectionsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CollectionsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CollectionsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListRootCollectionsInput, CollectionsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Cloud Firestore Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Cloud Firestore Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Cloud Firestore Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_root_collections"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_root_collections_step, '__module__', 'dex_connectors.google_firestore.steps')

def new_list_documents_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListDocumentsInput],
    listed: dex.StepTarget[QueryResult[DocumentsPage]],
    provider_rejected: dex.StepTarget[QueryResult[DocumentsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DocumentsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[DocumentsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DocumentsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListDocumentsInput, DocumentsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Cloud Firestore Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Cloud Firestore Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Cloud Firestore Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_documents"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_documents_step, '__module__', 'dex_connectors.google_firestore.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
