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
from ..models import CancelDeployInput, DeleteSiteInput, DeletedSite, Deploy, DeploysPage, GetDeployInput, GetSiteInput, ListDeploysInput, ListSitesInput, Site, SitesPage

StepInput = TypeVar("StepInput")

def new_list_sites_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSitesInput],
    listed: dex.StepTarget[QueryResult[SitesPage]],
    provider_rejected: dex.StepTarget[QueryResult[SitesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SitesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SitesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SitesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSitesInput, SitesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Netlify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Netlify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Netlify Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_sites"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_sites_step, '__module__', 'dex_connectors.netlify.steps')

def new_list_deploys_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListDeploysInput],
    listed: dex.StepTarget[QueryResult[DeploysPage]],
    not_found: dex.StepTarget[QueryResult[DeploysPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[DeploysPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DeploysPage]] | None = None,
    defect: dex.StepTarget[QueryResult[DeploysPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DeploysPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListDeploysInput, DeploysPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Netlify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Netlify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Netlify Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_deploys"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_deploys_step, '__module__', 'dex_connectors.netlify.steps')

def new_get_site_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSiteInput],
    found: dex.StepTarget[QueryResult[Site]],
    not_found: dex.StepTarget[QueryResult[Site]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Site]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Site]] | None = None,
    defect: dex.StepTarget[QueryResult[Site]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Site]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSiteInput, Site]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Netlify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Netlify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Netlify Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_site"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_site_step, '__module__', 'dex_connectors.netlify.steps')

def new_get_deploy_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetDeployInput],
    found: dex.StepTarget[QueryResult[Deploy]],
    not_found: dex.StepTarget[QueryResult[Deploy]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Deploy]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Deploy]] | None = None,
    defect: dex.StepTarget[QueryResult[Deploy]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Deploy]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetDeployInput, Deploy]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Netlify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Netlify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Netlify Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_deploy"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_deploy_step, '__module__', 'dex_connectors.netlify.steps')

def new_delete_site_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteSiteInput],
    deleted: dex.StepTarget[MutationResult[DeletedSite]],
    not_found: dex.StepTarget[MutationResult[DeletedSite]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedSite]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedSite]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedSite]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> MutationStep[StepInput, DeleteSiteInput, DeletedSite]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Netlify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Netlify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Netlify Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_site"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_site_step, '__module__', 'dex_connectors.netlify.steps')

def new_cancel_deploy_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CancelDeployInput],
    cancelled: dex.StepTarget[MutationResult[Deploy]],
    not_found: dex.StepTarget[MutationResult[Deploy]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Deploy]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Deploy]] | None = None,
    defect: dex.StepTarget[MutationResult[Deploy]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Deploy]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> MutationStep[StepInput, CancelDeployInput, Deploy]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Netlify Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Netlify Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Netlify Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "cancelled": cancelled,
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
            operation=_bound_operation(connection, "cancel_deploy"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_cancel_deploy_step, '__module__', 'dex_connectors.netlify.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
