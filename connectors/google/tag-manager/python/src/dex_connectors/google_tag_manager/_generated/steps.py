# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import AccountsPage, ContainersPage, ListAccountsInput, ListChildResourcesInput, ListContainersInput, ListTagsInput, ResourcePathInput, TagManagerResource, TagManagerResourcesPage, TagsPage

StepInput = TypeVar("StepInput")

def new_get_tag_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ResourcePathInput],
    found: dex.StepTarget[QueryResult[TagManagerResource]],
    provider_rejected: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    defect: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagManagerResource]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ResourcePathInput, TagManagerResource]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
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
            operation=_bound_operation(connection, "get_tag"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_tag_step, '__module__', 'dex_connectors.google_tag_manager.steps')

def new_list_triggers_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListChildResourcesInput],
    listed: dex.StepTarget[QueryResult[TagManagerResourcesPage]],
    provider_rejected: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagManagerResourcesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListChildResourcesInput, TagManagerResourcesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_triggers"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_triggers_step, '__module__', 'dex_connectors.google_tag_manager.steps')

def new_get_trigger_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ResourcePathInput],
    found: dex.StepTarget[QueryResult[TagManagerResource]],
    provider_rejected: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    defect: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagManagerResource]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ResourcePathInput, TagManagerResource]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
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
            operation=_bound_operation(connection, "get_trigger"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_trigger_step, '__module__', 'dex_connectors.google_tag_manager.steps')

def new_list_variables_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListChildResourcesInput],
    listed: dex.StepTarget[QueryResult[TagManagerResourcesPage]],
    provider_rejected: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagManagerResourcesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListChildResourcesInput, TagManagerResourcesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_variables"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_variables_step, '__module__', 'dex_connectors.google_tag_manager.steps')

def new_get_variable_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ResourcePathInput],
    found: dex.StepTarget[QueryResult[TagManagerResource]],
    provider_rejected: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    defect: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagManagerResource]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ResourcePathInput, TagManagerResource]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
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
            operation=_bound_operation(connection, "get_variable"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_variable_step, '__module__', 'dex_connectors.google_tag_manager.steps')

def new_list_folders_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListChildResourcesInput],
    listed: dex.StepTarget[QueryResult[TagManagerResourcesPage]],
    provider_rejected: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagManagerResourcesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListChildResourcesInput, TagManagerResourcesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_folders"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_folders_step, '__module__', 'dex_connectors.google_tag_manager.steps')

def new_get_folder_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ResourcePathInput],
    found: dex.StepTarget[QueryResult[TagManagerResource]],
    provider_rejected: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    defect: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagManagerResource]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ResourcePathInput, TagManagerResource]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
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
            operation=_bound_operation(connection, "get_folder"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_folder_step, '__module__', 'dex_connectors.google_tag_manager.steps')

def new_list_templates_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListChildResourcesInput],
    listed: dex.StepTarget[QueryResult[TagManagerResourcesPage]],
    provider_rejected: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagManagerResourcesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListChildResourcesInput, TagManagerResourcesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_templates"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_templates_step, '__module__', 'dex_connectors.google_tag_manager.steps')

def new_get_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ResourcePathInput],
    found: dex.StepTarget[QueryResult[TagManagerResource]],
    provider_rejected: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    defect: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagManagerResource]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ResourcePathInput, TagManagerResource]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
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
            operation=_bound_operation(connection, "get_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_template_step, '__module__', 'dex_connectors.google_tag_manager.steps')

def new_list_environments_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListChildResourcesInput],
    listed: dex.StepTarget[QueryResult[TagManagerResourcesPage]],
    provider_rejected: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagManagerResourcesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListChildResourcesInput, TagManagerResourcesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_environments"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_environments_step, '__module__', 'dex_connectors.google_tag_manager.steps')

def new_get_environment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ResourcePathInput],
    found: dex.StepTarget[QueryResult[TagManagerResource]],
    provider_rejected: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    defect: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagManagerResource]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ResourcePathInput, TagManagerResource]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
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
            operation=_bound_operation(connection, "get_environment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_environment_step, '__module__', 'dex_connectors.google_tag_manager.steps')

def new_get_version_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ResourcePathInput],
    found: dex.StepTarget[QueryResult[TagManagerResource]],
    provider_rejected: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    defect: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagManagerResource]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ResourcePathInput, TagManagerResource]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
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
            operation=_bound_operation(connection, "get_version"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_version_step, '__module__', 'dex_connectors.google_tag_manager.steps')

def new_get_account_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ResourcePathInput],
    found: dex.StepTarget[QueryResult[TagManagerResource]],
    provider_rejected: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    defect: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagManagerResource]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ResourcePathInput, TagManagerResource]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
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
            operation=_bound_operation(connection, "get_account"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_account_step, '__module__', 'dex_connectors.google_tag_manager.steps')

def new_get_container_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ResourcePathInput],
    found: dex.StepTarget[QueryResult[TagManagerResource]],
    provider_rejected: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    defect: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagManagerResource]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ResourcePathInput, TagManagerResource]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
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
            operation=_bound_operation(connection, "get_container"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_container_step, '__module__', 'dex_connectors.google_tag_manager.steps')

def new_list_workspaces_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListChildResourcesInput],
    listed: dex.StepTarget[QueryResult[TagManagerResourcesPage]],
    provider_rejected: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TagManagerResourcesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagManagerResourcesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListChildResourcesInput, TagManagerResourcesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_workspaces"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_workspaces_step, '__module__', 'dex_connectors.google_tag_manager.steps')

def new_get_workspace_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ResourcePathInput],
    found: dex.StepTarget[QueryResult[TagManagerResource]],
    provider_rejected: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    defect: dex.StepTarget[QueryResult[TagManagerResource]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagManagerResource]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ResourcePathInput, TagManagerResource]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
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
            operation=_bound_operation(connection, "get_workspace"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_workspace_step, '__module__', 'dex_connectors.google_tag_manager.steps')

def new_list_accounts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAccountsInput],
    listed: dex.StepTarget[QueryResult[AccountsPage]],
    provider_rejected: dex.StepTarget[QueryResult[AccountsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AccountsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[AccountsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AccountsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAccountsInput, AccountsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_accounts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_accounts_step, '__module__', 'dex_connectors.google_tag_manager.steps')

def new_list_containers_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListContainersInput],
    listed: dex.StepTarget[QueryResult[ContainersPage]],
    provider_rejected: dex.StepTarget[QueryResult[ContainersPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContainersPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ContainersPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContainersPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListContainersInput, ContainersPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_containers"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_containers_step, '__module__', 'dex_connectors.google_tag_manager.steps')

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
        raise ValueError("Google Tag Manager Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Tag Manager Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Tag Manager Step annotations must be strings")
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

setattr(new_list_tags_step, '__module__', 'dex_connectors.google_tag_manager.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
