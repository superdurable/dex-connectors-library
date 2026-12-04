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
from ..models import ActivityPage, ActivityPagingToken, ActivityTypes, CompanyProfile, CompanyWriteResult, CreateCompanyInput, CreateLeadInput, CreateOpportunityInput, CreatedLead, DeleteCompanyInput, DeleteOpportunityInput, DeletedCompany, DeletedOpportunity, FindLeadsByEmailInput, GetActivityPagingTokenInput, GetCompanyByExternalIDInput, GetLeadInput, GetOpportunityByExternalIDInput, LeadProfile, LeadProfilesPage, ListActivitiesInput, ListActivityTypesInput, OpportunityProfile, OpportunityWriteResult, SyncedLead, UpdateLeadInput, UpdatedLead, UpsertCompanyInput, UpsertLeadByEmailInput, UpsertOpportunityInput

StepInput = TypeVar("StepInput")

def new_get_opportunity_by_external_id_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetOpportunityByExternalIDInput],
    found: dex.StepTarget[QueryResult[OpportunityProfile]],
    not_found: dex.StepTarget[QueryResult[OpportunityProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[OpportunityProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[OpportunityProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[OpportunityProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[OpportunityProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetOpportunityByExternalIDInput, OpportunityProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Marketo Engage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Marketo Engage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Marketo Engage Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_opportunity_by_external_id"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_opportunity_by_external_id_step, '__module__', 'dex_connectors.adobe_marketo.steps')

def new_create_opportunity_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateOpportunityInput],
    created: dex.StepTarget[MutationResult[OpportunityWriteResult]],
    already_exists: dex.StepTarget[MutationResult[OpportunityWriteResult]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[OpportunityWriteResult]] | None = None,
    uncertain: dex.StepTarget[MutationResult[OpportunityWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[OpportunityWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[OpportunityWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateOpportunityInput, OpportunityWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Marketo Engage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Marketo Engage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Marketo Engage Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_opportunity"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_opportunity_step, '__module__', 'dex_connectors.adobe_marketo.steps')

def new_upsert_opportunity_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpsertOpportunityInput],
    synced: dex.StepTarget[MutationResult[OpportunityWriteResult]],
    provider_rejected: dex.StepTarget[MutationResult[OpportunityWriteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[OpportunityWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[OpportunityWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[OpportunityWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpsertOpportunityInput, OpportunityWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Marketo Engage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Marketo Engage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Marketo Engage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "synced": synced,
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
            operation=_bound_operation(connection, "upsert_opportunity"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_upsert_opportunity_step, '__module__', 'dex_connectors.adobe_marketo.steps')

def new_delete_opportunity_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteOpportunityInput],
    deleted: dex.StepTarget[MutationResult[DeletedOpportunity]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedOpportunity]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedOpportunity]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedOpportunity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedOpportunity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteOpportunityInput, DeletedOpportunity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Marketo Engage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Marketo Engage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Marketo Engage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_opportunity"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_opportunity_step, '__module__', 'dex_connectors.adobe_marketo.steps')

def new_get_company_by_external_id_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCompanyByExternalIDInput],
    found: dex.StepTarget[QueryResult[CompanyProfile]],
    not_found: dex.StepTarget[QueryResult[CompanyProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CompanyProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CompanyProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[CompanyProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CompanyProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCompanyByExternalIDInput, CompanyProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Marketo Engage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Marketo Engage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Marketo Engage Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_company_by_external_id"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_company_by_external_id_step, '__module__', 'dex_connectors.adobe_marketo.steps')

def new_create_company_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateCompanyInput],
    created: dex.StepTarget[MutationResult[CompanyWriteResult]],
    already_exists: dex.StepTarget[MutationResult[CompanyWriteResult]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[CompanyWriteResult]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CompanyWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[CompanyWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CompanyWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateCompanyInput, CompanyWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Marketo Engage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Marketo Engage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Marketo Engage Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_company"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_company_step, '__module__', 'dex_connectors.adobe_marketo.steps')

def new_upsert_company_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpsertCompanyInput],
    synced: dex.StepTarget[MutationResult[CompanyWriteResult]],
    provider_rejected: dex.StepTarget[MutationResult[CompanyWriteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CompanyWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[CompanyWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CompanyWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpsertCompanyInput, CompanyWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Marketo Engage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Marketo Engage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Marketo Engage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "synced": synced,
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
            operation=_bound_operation(connection, "upsert_company"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_upsert_company_step, '__module__', 'dex_connectors.adobe_marketo.steps')

def new_delete_company_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteCompanyInput],
    deleted: dex.StepTarget[MutationResult[DeletedCompany]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedCompany]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedCompany]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedCompany]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedCompany]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteCompanyInput, DeletedCompany]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Marketo Engage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Marketo Engage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Marketo Engage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_company"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_company_step, '__module__', 'dex_connectors.adobe_marketo.steps')

def new_get_activity_paging_token_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetActivityPagingTokenInput],
    found: dex.StepTarget[QueryResult[ActivityPagingToken]],
    provider_rejected: dex.StepTarget[QueryResult[ActivityPagingToken]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ActivityPagingToken]] | None = None,
    defect: dex.StepTarget[QueryResult[ActivityPagingToken]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ActivityPagingToken]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetActivityPagingTokenInput, ActivityPagingToken]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Marketo Engage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Marketo Engage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Marketo Engage Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_activity_paging_token"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_activity_paging_token_step, '__module__', 'dex_connectors.adobe_marketo.steps')

def new_list_activity_types_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListActivityTypesInput],
    found: dex.StepTarget[QueryResult[ActivityTypes]],
    provider_rejected: dex.StepTarget[QueryResult[ActivityTypes]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ActivityTypes]] | None = None,
    defect: dex.StepTarget[QueryResult[ActivityTypes]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ActivityTypes]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListActivityTypesInput, ActivityTypes]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Marketo Engage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Marketo Engage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Marketo Engage Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_activity_types"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_activity_types_step, '__module__', 'dex_connectors.adobe_marketo.steps')

def new_list_activities_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListActivitiesInput],
    found: dex.StepTarget[QueryResult[ActivityPage]],
    provider_rejected: dex.StepTarget[QueryResult[ActivityPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ActivityPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ActivityPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ActivityPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListActivitiesInput, ActivityPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Marketo Engage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Marketo Engage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Marketo Engage Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_activities"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_activities_step, '__module__', 'dex_connectors.adobe_marketo.steps')

def new_create_lead_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateLeadInput],
    created: dex.StepTarget[MutationResult[CreatedLead]],
    already_exists: dex.StepTarget[MutationResult[CreatedLead]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[CreatedLead]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CreatedLead]] | None = None,
    defect: dex.StepTarget[MutationResult[CreatedLead]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CreatedLead]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateLeadInput, CreatedLead]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Marketo Engage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Marketo Engage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Marketo Engage Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_lead"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_lead_step, '__module__', 'dex_connectors.adobe_marketo.steps')

def new_upsert_lead_by_email_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpsertLeadByEmailInput],
    synced: dex.StepTarget[MutationResult[SyncedLead]],
    provider_rejected: dex.StepTarget[MutationResult[SyncedLead]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SyncedLead]] | None = None,
    defect: dex.StepTarget[MutationResult[SyncedLead]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SyncedLead]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpsertLeadByEmailInput, SyncedLead]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Marketo Engage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Marketo Engage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Marketo Engage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "synced": synced,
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
            operation=_bound_operation(connection, "upsert_lead_by_email"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_upsert_lead_by_email_step, '__module__', 'dex_connectors.adobe_marketo.steps')

def new_get_lead_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetLeadInput],
    found: dex.StepTarget[QueryResult[LeadProfile]],
    not_found: dex.StepTarget[QueryResult[LeadProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[LeadProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[LeadProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[LeadProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[LeadProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetLeadInput, LeadProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Marketo Engage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Marketo Engage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Marketo Engage Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_lead"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_lead_step, '__module__', 'dex_connectors.adobe_marketo.steps')

def new_find_leads_by_email_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], FindLeadsByEmailInput],
    found: dex.StepTarget[QueryResult[LeadProfilesPage]],
    provider_rejected: dex.StepTarget[QueryResult[LeadProfilesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[LeadProfilesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[LeadProfilesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[LeadProfilesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, FindLeadsByEmailInput, LeadProfilesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Marketo Engage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Marketo Engage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Marketo Engage Step annotations must be strings")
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
            operation=_bound_operation(connection, "find_leads_by_email"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_find_leads_by_email_step, '__module__', 'dex_connectors.adobe_marketo.steps')

def new_update_lead_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateLeadInput],
    updated: dex.StepTarget[MutationResult[UpdatedLead]],
    not_found: dex.StepTarget[MutationResult[UpdatedLead]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[UpdatedLead]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UpdatedLead]] | None = None,
    defect: dex.StepTarget[MutationResult[UpdatedLead]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UpdatedLead]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateLeadInput, UpdatedLead]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Marketo Engage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Marketo Engage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Marketo Engage Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_lead"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_lead_step, '__module__', 'dex_connectors.adobe_marketo.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
