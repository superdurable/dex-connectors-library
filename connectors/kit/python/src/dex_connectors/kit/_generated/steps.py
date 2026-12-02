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
from ..models import AddSubscriberToFormInput, AddSubscriberToSequenceInput, CreateCustomFieldInput, CreateTagInput, CustomFieldDeletion, CustomFieldIDInput, CustomFieldMetadata, CustomFieldsPage, FormsPage, GetSubscriberInput, ListCustomFieldsInput, ListFormSubscribersInput, ListFormsInput, ListSequenceSubscribersInput, ListSequencesInput, ListSubscribersInput, ListTagSubscribersInput, ListTagsInput, SequencesPage, SubscriberMetadata, SubscribersPage, TagMetadata, TagRemoval, TagSubscriberInput, TagsPage, UpdateCustomFieldInput, UpsertSubscriberInput

StepInput = TypeVar("StepInput")

def new_list_subscribers_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSubscribersInput],
    listed: dex.StepTarget[QueryResult[SubscribersPage]],
    provider_rejected: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubscribersPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSubscribersInput, SubscribersPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_subscribers"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_subscribers_step, '__module__', 'dex_connectors.kit.steps')

def new_get_subscriber_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSubscriberInput],
    found: dex.StepTarget[QueryResult[SubscriberMetadata]],
    not_found: dex.StepTarget[QueryResult[SubscriberMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SubscriberMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubscriberMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[SubscriberMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubscriberMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSubscriberInput, SubscriberMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_subscriber"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_subscriber_step, '__module__', 'dex_connectors.kit.steps')

def new_upsert_subscriber_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpsertSubscriberInput],
    upserted: dex.StepTarget[MutationResult[SubscriberMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SubscriberMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpsertSubscriberInput, SubscriberMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "upserted": upserted,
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
            operation=_bound_operation(connection, "upsert_subscriber"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_upsert_subscriber_step, '__module__', 'dex_connectors.kit.steps')

def new_list_tags_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTagsInput],
    listed: dex.StepTarget[QueryResult[TagsPage]],
    provider_rejected: dex.StepTarget[QueryResult[TagsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TagsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTagsInput, TagsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_tags"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_tags_step, '__module__', 'dex_connectors.kit.steps')

def new_create_tag_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateTagInput],
    created: dex.StepTarget[MutationResult[TagMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[TagMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[TagMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[TagMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TagMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateTagInput, TagMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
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
            operation=_bound_operation(connection, "create_tag"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_tag_step, '__module__', 'dex_connectors.kit.steps')

def new_tag_subscriber_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], TagSubscriberInput],
    tagged: dex.StepTarget[MutationResult[SubscriberMetadata]],
    not_found: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SubscriberMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, TagSubscriberInput, SubscriberMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "tagged": tagged,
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
            operation=_bound_operation(connection, "tag_subscriber"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_tag_subscriber_step, '__module__', 'dex_connectors.kit.steps')

def new_remove_tag_from_subscriber_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], TagSubscriberInput],
    removed: dex.StepTarget[MutationResult[TagRemoval]],
    not_found: dex.StepTarget[MutationResult[TagRemoval]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TagRemoval]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[TagRemoval]] | None = None,
    defect: dex.StepTarget[MutationResult[TagRemoval]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TagRemoval]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, TagSubscriberInput, TagRemoval]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "removed": removed,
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
            operation=_bound_operation(connection, "remove_tag_from_subscriber"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_remove_tag_from_subscriber_step, '__module__', 'dex_connectors.kit.steps')

def new_list_custom_fields_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCustomFieldsInput],
    listed: dex.StepTarget[QueryResult[CustomFieldsPage]],
    provider_rejected: dex.StepTarget[QueryResult[CustomFieldsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CustomFieldsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CustomFieldsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CustomFieldsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCustomFieldsInput, CustomFieldsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_custom_fields"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_custom_fields_step, '__module__', 'dex_connectors.kit.steps')

def new_create_custom_field_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateCustomFieldInput],
    created: dex.StepTarget[MutationResult[CustomFieldMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[CustomFieldMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CustomFieldMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[CustomFieldMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CustomFieldMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateCustomFieldInput, CustomFieldMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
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
            operation=_bound_operation(connection, "create_custom_field"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_custom_field_step, '__module__', 'dex_connectors.kit.steps')

def new_update_custom_field_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateCustomFieldInput],
    updated: dex.StepTarget[MutationResult[CustomFieldMetadata]],
    not_found: dex.StepTarget[MutationResult[CustomFieldMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[CustomFieldMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CustomFieldMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[CustomFieldMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CustomFieldMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateCustomFieldInput, CustomFieldMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_custom_field"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_custom_field_step, '__module__', 'dex_connectors.kit.steps')

def new_delete_custom_field_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CustomFieldIDInput],
    deleted: dex.StepTarget[MutationResult[CustomFieldDeletion]],
    not_found: dex.StepTarget[MutationResult[CustomFieldDeletion]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[CustomFieldDeletion]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CustomFieldDeletion]] | None = None,
    defect: dex.StepTarget[MutationResult[CustomFieldDeletion]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CustomFieldDeletion]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CustomFieldIDInput, CustomFieldDeletion]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_custom_field"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_custom_field_step, '__module__', 'dex_connectors.kit.steps')

def new_list_forms_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListFormsInput],
    listed: dex.StepTarget[QueryResult[FormsPage]],
    provider_rejected: dex.StepTarget[QueryResult[FormsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[FormsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[FormsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[FormsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListFormsInput, FormsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_forms"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_forms_step, '__module__', 'dex_connectors.kit.steps')

def new_list_form_subscribers_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListFormSubscribersInput],
    listed: dex.StepTarget[QueryResult[SubscribersPage]],
    not_found: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubscribersPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListFormSubscribersInput, SubscribersPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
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
            operation=_bound_operation(connection, "list_form_subscribers"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_form_subscribers_step, '__module__', 'dex_connectors.kit.steps')

def new_add_subscriber_to_form_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], AddSubscriberToFormInput],
    added: dex.StepTarget[MutationResult[SubscriberMetadata]],
    not_found: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SubscriberMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, AddSubscriberToFormInput, SubscriberMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "added": added,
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
            operation=_bound_operation(connection, "add_subscriber_to_form"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_add_subscriber_to_form_step, '__module__', 'dex_connectors.kit.steps')

def new_list_sequences_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSequencesInput],
    listed: dex.StepTarget[QueryResult[SequencesPage]],
    provider_rejected: dex.StepTarget[QueryResult[SequencesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SequencesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SequencesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SequencesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSequencesInput, SequencesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_sequences"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_sequences_step, '__module__', 'dex_connectors.kit.steps')

def new_list_sequence_subscribers_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSequenceSubscribersInput],
    listed: dex.StepTarget[QueryResult[SubscribersPage]],
    not_found: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubscribersPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSequenceSubscribersInput, SubscribersPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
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
            operation=_bound_operation(connection, "list_sequence_subscribers"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_sequence_subscribers_step, '__module__', 'dex_connectors.kit.steps')

def new_add_subscriber_to_sequence_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], AddSubscriberToSequenceInput],
    added: dex.StepTarget[MutationResult[SubscriberMetadata]],
    not_found: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SubscriberMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, AddSubscriberToSequenceInput, SubscriberMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "added": added,
    }
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "add_subscriber_to_sequence"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_add_subscriber_to_sequence_step, '__module__', 'dex_connectors.kit.steps')

def new_list_tag_subscribers_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTagSubscribersInput],
    listed: dex.StepTarget[QueryResult[SubscribersPage]],
    not_found: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubscribersPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTagSubscribersInput, SubscribersPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Kit Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Kit Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Kit Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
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
            operation=_bound_operation(connection, "list_tag_subscribers"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_tag_subscribers_step, '__module__', 'dex_connectors.kit.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
