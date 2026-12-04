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
from ..models import AdAccount, AdAccountsPage, Campaign, CampaignGroup, CampaignGroupsPage, CampaignsPage, Creative, CreativesPage, GetAdAccountInput, GetCampaignGroupInput, GetCampaignInput, GetCreativeInput, ListAdAccountsInput, ListCampaignGroupsInput, ListCampaignsInput, ListCreativesInput

StepInput = TypeVar("StepInput")

def new_list_ad_accounts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAdAccountsInput],
    listed: dex.StepTarget[QueryResult[AdAccountsPage]],
    provider_rejected: dex.StepTarget[QueryResult[AdAccountsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AdAccountsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[AdAccountsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AdAccountsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAdAccountsInput, AdAccountsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("LinkedIn Ads Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("LinkedIn Ads Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("LinkedIn Ads Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_ad_accounts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_ad_accounts_step, '__module__', 'dex_connectors.linkedin_ads.steps')

def new_list_campaign_groups_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCampaignGroupsInput],
    listed: dex.StepTarget[QueryResult[CampaignGroupsPage]],
    provider_rejected: dex.StepTarget[QueryResult[CampaignGroupsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CampaignGroupsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CampaignGroupsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CampaignGroupsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCampaignGroupsInput, CampaignGroupsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("LinkedIn Ads Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("LinkedIn Ads Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("LinkedIn Ads Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_campaign_groups"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_campaign_groups_step, '__module__', 'dex_connectors.linkedin_ads.steps')

def new_list_campaigns_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCampaignsInput],
    listed: dex.StepTarget[QueryResult[CampaignsPage]],
    provider_rejected: dex.StepTarget[QueryResult[CampaignsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CampaignsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CampaignsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CampaignsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCampaignsInput, CampaignsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("LinkedIn Ads Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("LinkedIn Ads Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("LinkedIn Ads Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_campaigns"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_campaigns_step, '__module__', 'dex_connectors.linkedin_ads.steps')

def new_list_creatives_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCreativesInput],
    listed: dex.StepTarget[QueryResult[CreativesPage]],
    provider_rejected: dex.StepTarget[QueryResult[CreativesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CreativesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CreativesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CreativesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCreativesInput, CreativesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("LinkedIn Ads Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("LinkedIn Ads Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("LinkedIn Ads Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_creatives"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_creatives_step, '__module__', 'dex_connectors.linkedin_ads.steps')

def new_get_ad_account_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetAdAccountInput],
    found: dex.StepTarget[QueryResult[AdAccount]],
    not_found: dex.StepTarget[QueryResult[AdAccount]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[AdAccount]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AdAccount]] | None = None,
    defect: dex.StepTarget[QueryResult[AdAccount]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AdAccount]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetAdAccountInput, AdAccount]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("LinkedIn Ads Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("LinkedIn Ads Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("LinkedIn Ads Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_ad_account"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_ad_account_step, '__module__', 'dex_connectors.linkedin_ads.steps')

def new_get_campaign_group_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCampaignGroupInput],
    found: dex.StepTarget[QueryResult[CampaignGroup]],
    not_found: dex.StepTarget[QueryResult[CampaignGroup]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CampaignGroup]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CampaignGroup]] | None = None,
    defect: dex.StepTarget[QueryResult[CampaignGroup]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CampaignGroup]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCampaignGroupInput, CampaignGroup]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("LinkedIn Ads Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("LinkedIn Ads Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("LinkedIn Ads Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_campaign_group"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_campaign_group_step, '__module__', 'dex_connectors.linkedin_ads.steps')

def new_get_campaign_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCampaignInput],
    found: dex.StepTarget[QueryResult[Campaign]],
    not_found: dex.StepTarget[QueryResult[Campaign]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Campaign]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Campaign]] | None = None,
    defect: dex.StepTarget[QueryResult[Campaign]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Campaign]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCampaignInput, Campaign]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("LinkedIn Ads Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("LinkedIn Ads Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("LinkedIn Ads Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_campaign"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_campaign_step, '__module__', 'dex_connectors.linkedin_ads.steps')

def new_get_creative_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCreativeInput],
    found: dex.StepTarget[QueryResult[Creative]],
    not_found: dex.StepTarget[QueryResult[Creative]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Creative]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Creative]] | None = None,
    defect: dex.StepTarget[QueryResult[Creative]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Creative]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCreativeInput, Creative]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("LinkedIn Ads Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("LinkedIn Ads Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("LinkedIn Ads Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_creative"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_creative_step, '__module__', 'dex_connectors.linkedin_ads.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
