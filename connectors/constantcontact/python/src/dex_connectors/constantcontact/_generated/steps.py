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
from ..models import ActivitiesPage, ActivityMetadata, ContactListMetadata, ContactListsPage, ContactMetadata, ContactsPage, CreateContactInput, CreateContactListInput, CreateSegmentInput, DeleteContactInput, DeleteContactListInput, DeleteContactListOutput, DeleteContactOutput, DeleteSegmentInput, DeleteSegmentOutput, GetActivityInput, GetContactInput, GetContactListInput, GetSegmentInput, ListActivitiesInput, ListContactListsInput, ListContactsInput, ListSegmentsInput, SegmentMetadata, SegmentsPage, UpdateContactInput, UpdateContactListInput, UpdateSegmentInput

StepInput = TypeVar("StepInput")

def new_get_segment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSegmentInput],
    found: dex.StepTarget[QueryResult[SegmentMetadata]],
    not_found: dex.StepTarget[QueryResult[SegmentMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SegmentMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SegmentMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[SegmentMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SegmentMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSegmentInput, SegmentMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Constant Contact Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Constant Contact Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Constant Contact Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_segment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_segment_step, '__module__', 'dex_connectors.constantcontact.steps')

def new_list_segments_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSegmentsInput],
    listed: dex.StepTarget[QueryResult[SegmentsPage]],
    provider_rejected: dex.StepTarget[QueryResult[SegmentsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SegmentsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SegmentsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SegmentsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSegmentsInput, SegmentsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Constant Contact Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Constant Contact Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Constant Contact Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_segments"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_segments_step, '__module__', 'dex_connectors.constantcontact.steps')

def new_create_segment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateSegmentInput],
    created: dex.StepTarget[MutationResult[SegmentMetadata]],
    uncertain: dex.StepTarget[MutationResult[SegmentMetadata]] | None = None,
    already_exists: dex.StepTarget[MutationResult[SegmentMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SegmentMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[SegmentMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SegmentMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateSegmentInput, SegmentMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Constant Contact Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Constant Contact Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Constant Contact Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if already_exists is not None:
        branches["alreadyExists"] = already_exists
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_segment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_segment_step, '__module__', 'dex_connectors.constantcontact.steps')

def new_update_segment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateSegmentInput],
    updated: dex.StepTarget[MutationResult[SegmentMetadata]],
    not_found: dex.StepTarget[MutationResult[SegmentMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SegmentMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SegmentMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[SegmentMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SegmentMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateSegmentInput, SegmentMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Constant Contact Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Constant Contact Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Constant Contact Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "update_segment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_segment_step, '__module__', 'dex_connectors.constantcontact.steps')

def new_delete_segment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteSegmentInput],
    deleted: dex.StepTarget[MutationResult[DeleteSegmentOutput]],
    not_found: dex.StepTarget[MutationResult[DeleteSegmentOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeleteSegmentOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteSegmentOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteSegmentOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteSegmentInput, DeleteSegmentOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Constant Contact Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Constant Contact Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Constant Contact Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_segment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_segment_step, '__module__', 'dex_connectors.constantcontact.steps')

def new_get_activity_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetActivityInput],
    found: dex.StepTarget[QueryResult[ActivityMetadata]],
    not_found: dex.StepTarget[QueryResult[ActivityMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ActivityMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ActivityMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[ActivityMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ActivityMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetActivityInput, ActivityMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Constant Contact Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Constant Contact Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Constant Contact Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_activity"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_activity_step, '__module__', 'dex_connectors.constantcontact.steps')

def new_list_activities_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListActivitiesInput],
    listed: dex.StepTarget[QueryResult[ActivitiesPage]],
    provider_rejected: dex.StepTarget[QueryResult[ActivitiesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ActivitiesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ActivitiesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ActivitiesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListActivitiesInput, ActivitiesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Constant Contact Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Constant Contact Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Constant Contact Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_activities"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_activities_step, '__module__', 'dex_connectors.constantcontact.steps')

def new_create_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateContactInput],
    created: dex.StepTarget[MutationResult[ContactMetadata]],
    uncertain: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    already_exists: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateContactInput, ContactMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Constant Contact Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Constant Contact Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Constant Contact Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if already_exists is not None:
        branches["alreadyExists"] = already_exists
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_contact_step, '__module__', 'dex_connectors.constantcontact.steps')

def new_list_contacts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListContactsInput],
    listed: dex.StepTarget[QueryResult[ContactsPage]],
    provider_rejected: dex.StepTarget[QueryResult[ContactsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListContactsInput, ContactsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Constant Contact Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Constant Contact Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Constant Contact Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_contacts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_contacts_step, '__module__', 'dex_connectors.constantcontact.steps')

def new_update_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateContactInput],
    updated: dex.StepTarget[MutationResult[ContactMetadata]],
    not_found: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateContactInput, ContactMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Constant Contact Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Constant Contact Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Constant Contact Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "update_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_contact_step, '__module__', 'dex_connectors.constantcontact.steps')

def new_delete_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteContactInput],
    deleted: dex.StepTarget[MutationResult[DeleteContactOutput]],
    not_found: dex.StepTarget[MutationResult[DeleteContactOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeleteContactOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteContactOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteContactOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteContactInput, DeleteContactOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Constant Contact Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Constant Contact Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Constant Contact Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_contact_step, '__module__', 'dex_connectors.constantcontact.steps')

def new_get_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetContactInput],
    found: dex.StepTarget[QueryResult[ContactMetadata]],
    not_found: dex.StepTarget[QueryResult[ContactMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ContactMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetContactInput, ContactMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Constant Contact Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Constant Contact Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Constant Contact Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_contact_step, '__module__', 'dex_connectors.constantcontact.steps')

def new_get_contact_list_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetContactListInput],
    found: dex.StepTarget[QueryResult[ContactListMetadata]],
    not_found: dex.StepTarget[QueryResult[ContactListMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ContactListMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactListMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactListMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactListMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetContactListInput, ContactListMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Constant Contact Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Constant Contact Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Constant Contact Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_contact_list"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_contact_list_step, '__module__', 'dex_connectors.constantcontact.steps')

def new_list_contact_lists_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListContactListsInput],
    listed: dex.StepTarget[QueryResult[ContactListsPage]],
    provider_rejected: dex.StepTarget[QueryResult[ContactListsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactListsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactListsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactListsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListContactListsInput, ContactListsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Constant Contact Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Constant Contact Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Constant Contact Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_contact_lists"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_contact_lists_step, '__module__', 'dex_connectors.constantcontact.steps')

def new_create_contact_list_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateContactListInput],
    created: dex.StepTarget[MutationResult[ContactListMetadata]],
    uncertain: dex.StepTarget[MutationResult[ContactListMetadata]] | None = None,
    already_exists: dex.StepTarget[MutationResult[ContactListMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContactListMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactListMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactListMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateContactListInput, ContactListMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Constant Contact Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Constant Contact Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Constant Contact Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if already_exists is not None:
        branches["alreadyExists"] = already_exists
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_contact_list"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_contact_list_step, '__module__', 'dex_connectors.constantcontact.steps')

def new_update_contact_list_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateContactListInput],
    updated: dex.StepTarget[MutationResult[ContactListMetadata]],
    not_found: dex.StepTarget[MutationResult[ContactListMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContactListMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactListMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactListMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateContactListInput, ContactListMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Constant Contact Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Constant Contact Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Constant Contact Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_contact_list"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_contact_list_step, '__module__', 'dex_connectors.constantcontact.steps')

def new_delete_contact_list_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteContactListInput],
    accepted: dex.StepTarget[MutationResult[DeleteContactListOutput]],
    not_found: dex.StepTarget[MutationResult[DeleteContactListOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeleteContactListOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteContactListOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteContactListOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteContactListInput, DeleteContactListOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Constant Contact Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Constant Contact Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Constant Contact Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "accepted": accepted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_contact_list"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_contact_list_step, '__module__', 'dex_connectors.constantcontact.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
