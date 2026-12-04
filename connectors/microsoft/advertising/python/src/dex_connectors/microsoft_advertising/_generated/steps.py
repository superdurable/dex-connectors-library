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
from ..models import AdGroupMutationResult, AdGroupSummary, AdGroupsPage, AdMutationResult, AdSummary, AdsPage, CampaignMutationResult, CampaignSummary, CampaignsPage, CreateAdGroupInput, CreateCampaignInput, CreateKeywordInput, CreateResponsiveSearchAdInput, DeleteAdGroupInput, DeleteAdInput, DeleteCampaignInput, DeleteKeywordInput, GetAdGroupInput, GetAdInput, GetCampaignInput, GetKeywordInput, KeywordMutationResult, KeywordSummary, KeywordsPage, ListAdGroupsInput, ListAdsInput, ListCampaignsInput, ListKeywordsInput, UpdateAdGroupInput, UpdateAdInput, UpdateCampaignInput, UpdateKeywordInput

StepInput = TypeVar("StepInput")

def new_list_ads_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAdsInput],
    listed: dex.StepTarget[QueryResult[AdsPage]],
    provider_rejected: dex.StepTarget[QueryResult[AdsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AdsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[AdsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AdsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAdsInput, AdsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_ads"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_ads_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_get_ad_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetAdInput],
    found: dex.StepTarget[QueryResult[AdSummary]],
    not_found: dex.StepTarget[QueryResult[AdSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[AdSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AdSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[AdSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AdSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetAdInput, AdSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_ad"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_ad_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_create_responsive_search_ad_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateResponsiveSearchAdInput],
    created: dex.StepTarget[MutationResult[AdMutationResult]],
    provider_rejected: dex.StepTarget[MutationResult[AdMutationResult]] | None = None,
    uncertain: dex.StepTarget[MutationResult[AdMutationResult]] | None = None,
    defect: dex.StepTarget[MutationResult[AdMutationResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AdMutationResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateResponsiveSearchAdInput, AdMutationResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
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
            operation=_bound_operation(connection, "create_responsive_search_ad"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_responsive_search_ad_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_update_ad_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateAdInput],
    updated: dex.StepTarget[MutationResult[AdMutationResult]],
    provider_rejected: dex.StepTarget[MutationResult[AdMutationResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AdMutationResult]] | None = None,
    defect: dex.StepTarget[MutationResult[AdMutationResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AdMutationResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateAdInput, AdMutationResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "update_ad"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_ad_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_delete_ad_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteAdInput],
    deleted: dex.StepTarget[MutationResult[AdMutationResult]],
    provider_rejected: dex.StepTarget[MutationResult[AdMutationResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AdMutationResult]] | None = None,
    defect: dex.StepTarget[MutationResult[AdMutationResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AdMutationResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteAdInput, AdMutationResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_ad"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_ad_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_list_keywords_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListKeywordsInput],
    listed: dex.StepTarget[QueryResult[KeywordsPage]],
    provider_rejected: dex.StepTarget[QueryResult[KeywordsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[KeywordsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[KeywordsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[KeywordsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListKeywordsInput, KeywordsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_keywords"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_keywords_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_get_keyword_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetKeywordInput],
    found: dex.StepTarget[QueryResult[KeywordSummary]],
    not_found: dex.StepTarget[QueryResult[KeywordSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[KeywordSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[KeywordSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[KeywordSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[KeywordSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetKeywordInput, KeywordSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_keyword"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_keyword_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_create_keyword_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateKeywordInput],
    created: dex.StepTarget[MutationResult[KeywordMutationResult]],
    provider_rejected: dex.StepTarget[MutationResult[KeywordMutationResult]] | None = None,
    uncertain: dex.StepTarget[MutationResult[KeywordMutationResult]] | None = None,
    defect: dex.StepTarget[MutationResult[KeywordMutationResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[KeywordMutationResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateKeywordInput, KeywordMutationResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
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
            operation=_bound_operation(connection, "create_keyword"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_keyword_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_update_keyword_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateKeywordInput],
    updated: dex.StepTarget[MutationResult[KeywordMutationResult]],
    provider_rejected: dex.StepTarget[MutationResult[KeywordMutationResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[KeywordMutationResult]] | None = None,
    defect: dex.StepTarget[MutationResult[KeywordMutationResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[KeywordMutationResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateKeywordInput, KeywordMutationResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "update_keyword"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_keyword_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_delete_keyword_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteKeywordInput],
    deleted: dex.StepTarget[MutationResult[KeywordMutationResult]],
    provider_rejected: dex.StepTarget[MutationResult[KeywordMutationResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[KeywordMutationResult]] | None = None,
    defect: dex.StepTarget[MutationResult[KeywordMutationResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[KeywordMutationResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteKeywordInput, KeywordMutationResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_keyword"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_keyword_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_list_ad_groups_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAdGroupsInput],
    listed: dex.StepTarget[QueryResult[AdGroupsPage]],
    provider_rejected: dex.StepTarget[QueryResult[AdGroupsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AdGroupsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[AdGroupsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AdGroupsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAdGroupsInput, AdGroupsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_ad_groups"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_ad_groups_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_get_ad_group_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetAdGroupInput],
    found: dex.StepTarget[QueryResult[AdGroupSummary]],
    not_found: dex.StepTarget[QueryResult[AdGroupSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[AdGroupSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AdGroupSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[AdGroupSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AdGroupSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetAdGroupInput, AdGroupSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_ad_group"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_ad_group_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_create_ad_group_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateAdGroupInput],
    created: dex.StepTarget[MutationResult[AdGroupMutationResult]],
    provider_rejected: dex.StepTarget[MutationResult[AdGroupMutationResult]] | None = None,
    uncertain: dex.StepTarget[MutationResult[AdGroupMutationResult]] | None = None,
    defect: dex.StepTarget[MutationResult[AdGroupMutationResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AdGroupMutationResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateAdGroupInput, AdGroupMutationResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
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
            operation=_bound_operation(connection, "create_ad_group"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_ad_group_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_update_ad_group_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateAdGroupInput],
    updated: dex.StepTarget[MutationResult[AdGroupMutationResult]],
    provider_rejected: dex.StepTarget[MutationResult[AdGroupMutationResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AdGroupMutationResult]] | None = None,
    defect: dex.StepTarget[MutationResult[AdGroupMutationResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AdGroupMutationResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateAdGroupInput, AdGroupMutationResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "update_ad_group"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_ad_group_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_delete_ad_group_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteAdGroupInput],
    deleted: dex.StepTarget[MutationResult[AdGroupMutationResult]],
    provider_rejected: dex.StepTarget[MutationResult[AdGroupMutationResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AdGroupMutationResult]] | None = None,
    defect: dex.StepTarget[MutationResult[AdGroupMutationResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AdGroupMutationResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteAdGroupInput, AdGroupMutationResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_ad_group"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_ad_group_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_get_campaign_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCampaignInput],
    found: dex.StepTarget[QueryResult[CampaignSummary]],
    not_found: dex.StepTarget[QueryResult[CampaignSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CampaignSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CampaignSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[CampaignSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CampaignSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCampaignInput, CampaignSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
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

setattr(new_get_campaign_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_create_campaign_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateCampaignInput],
    created: dex.StepTarget[MutationResult[CampaignMutationResult]],
    provider_rejected: dex.StepTarget[MutationResult[CampaignMutationResult]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CampaignMutationResult]] | None = None,
    defect: dex.StepTarget[MutationResult[CampaignMutationResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CampaignMutationResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateCampaignInput, CampaignMutationResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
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
            operation=_bound_operation(connection, "create_campaign"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_campaign_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_update_campaign_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateCampaignInput],
    updated: dex.StepTarget[MutationResult[CampaignMutationResult]],
    provider_rejected: dex.StepTarget[MutationResult[CampaignMutationResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CampaignMutationResult]] | None = None,
    defect: dex.StepTarget[MutationResult[CampaignMutationResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CampaignMutationResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateCampaignInput, CampaignMutationResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "update_campaign"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_campaign_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

def new_delete_campaign_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteCampaignInput],
    deleted: dex.StepTarget[MutationResult[CampaignMutationResult]],
    provider_rejected: dex.StepTarget[MutationResult[CampaignMutationResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CampaignMutationResult]] | None = None,
    defect: dex.StepTarget[MutationResult[CampaignMutationResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CampaignMutationResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteCampaignInput, CampaignMutationResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_campaign"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_campaign_step, '__module__', 'dex_connectors.microsoft_advertising.steps')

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
        raise ValueError("Microsoft Advertising Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Advertising Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Advertising Step annotations must be strings")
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

setattr(new_list_campaigns_step, '__module__', 'dex_connectors.microsoft_advertising.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
