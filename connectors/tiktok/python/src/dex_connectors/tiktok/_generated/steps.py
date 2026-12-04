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
from ..models import AdWriteResult, AdgroupWriteResult, AdgroupsPage, AdsPage, AdvertisingStatusResult, CampaignWriteResult, CampaignsPage, CreateAdInput, CreateAdgroupInput, CreateCampaignInput, ListAdgroupsInput, ListAdsInput, ListCampaignsInput, UpdateAdInput, UpdateAdStatusInput, UpdateAdgroupInput, UpdateAdgroupStatusInput, UpdateCampaignInput, UpdateCampaignStatusInput

StepInput = TypeVar("StepInput")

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
        raise ValueError("TikTok for Business Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("TikTok for Business Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("TikTok for Business Step annotations must be strings")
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

setattr(new_list_campaigns_step, '__module__', 'dex_connectors.tiktok.steps')

def new_create_ad_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateAdInput],
    created: dex.StepTarget[MutationResult[AdWriteResult]],
    provider_rejected: dex.StepTarget[MutationResult[AdWriteResult]] | None = None,
    uncertain: dex.StepTarget[MutationResult[AdWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[AdWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AdWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateAdInput, AdWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("TikTok for Business Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("TikTok for Business Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("TikTok for Business Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_ad"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_ad_step, '__module__', 'dex_connectors.tiktok.steps')

def new_update_ad_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateAdInput],
    updated: dex.StepTarget[MutationResult[AdWriteResult]],
    provider_rejected: dex.StepTarget[MutationResult[AdWriteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AdWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[AdWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AdWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateAdInput, AdWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("TikTok for Business Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("TikTok for Business Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("TikTok for Business Step annotations must be strings")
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

setattr(new_update_ad_step, '__module__', 'dex_connectors.tiktok.steps')

def new_create_adgroup_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateAdgroupInput],
    created: dex.StepTarget[MutationResult[AdgroupWriteResult]],
    provider_rejected: dex.StepTarget[MutationResult[AdgroupWriteResult]] | None = None,
    uncertain: dex.StepTarget[MutationResult[AdgroupWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[AdgroupWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AdgroupWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateAdgroupInput, AdgroupWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("TikTok for Business Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("TikTok for Business Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("TikTok for Business Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_adgroup"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_adgroup_step, '__module__', 'dex_connectors.tiktok.steps')

def new_update_adgroup_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateAdgroupInput],
    updated: dex.StepTarget[MutationResult[AdgroupWriteResult]],
    provider_rejected: dex.StepTarget[MutationResult[AdgroupWriteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AdgroupWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[AdgroupWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AdgroupWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateAdgroupInput, AdgroupWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("TikTok for Business Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("TikTok for Business Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("TikTok for Business Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_adgroup"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_adgroup_step, '__module__', 'dex_connectors.tiktok.steps')

def new_create_campaign_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateCampaignInput],
    created: dex.StepTarget[MutationResult[CampaignWriteResult]],
    provider_rejected: dex.StepTarget[MutationResult[CampaignWriteResult]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CampaignWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[CampaignWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CampaignWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateCampaignInput, CampaignWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("TikTok for Business Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("TikTok for Business Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("TikTok for Business Step annotations must be strings")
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

setattr(new_create_campaign_step, '__module__', 'dex_connectors.tiktok.steps')

def new_update_campaign_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateCampaignInput],
    updated: dex.StepTarget[MutationResult[CampaignWriteResult]],
    provider_rejected: dex.StepTarget[MutationResult[CampaignWriteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CampaignWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[CampaignWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CampaignWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateCampaignInput, CampaignWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("TikTok for Business Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("TikTok for Business Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("TikTok for Business Step annotations must be strings")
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

setattr(new_update_campaign_step, '__module__', 'dex_connectors.tiktok.steps')

def new_update_campaign_status_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateCampaignStatusInput],
    updated: dex.StepTarget[MutationResult[AdvertisingStatusResult]],
    provider_rejected: dex.StepTarget[MutationResult[AdvertisingStatusResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AdvertisingStatusResult]] | None = None,
    defect: dex.StepTarget[MutationResult[AdvertisingStatusResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AdvertisingStatusResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateCampaignStatusInput, AdvertisingStatusResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("TikTok for Business Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("TikTok for Business Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("TikTok for Business Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_campaign_status"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_campaign_status_step, '__module__', 'dex_connectors.tiktok.steps')

def new_update_adgroup_status_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateAdgroupStatusInput],
    updated: dex.StepTarget[MutationResult[AdvertisingStatusResult]],
    provider_rejected: dex.StepTarget[MutationResult[AdvertisingStatusResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AdvertisingStatusResult]] | None = None,
    defect: dex.StepTarget[MutationResult[AdvertisingStatusResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AdvertisingStatusResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateAdgroupStatusInput, AdvertisingStatusResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("TikTok for Business Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("TikTok for Business Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("TikTok for Business Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_adgroup_status"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_adgroup_status_step, '__module__', 'dex_connectors.tiktok.steps')

def new_update_ad_status_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateAdStatusInput],
    updated: dex.StepTarget[MutationResult[AdvertisingStatusResult]],
    provider_rejected: dex.StepTarget[MutationResult[AdvertisingStatusResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AdvertisingStatusResult]] | None = None,
    defect: dex.StepTarget[MutationResult[AdvertisingStatusResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AdvertisingStatusResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateAdStatusInput, AdvertisingStatusResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("TikTok for Business Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("TikTok for Business Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("TikTok for Business Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_ad_status"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_ad_status_step, '__module__', 'dex_connectors.tiktok.steps')

def new_list_adgroups_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAdgroupsInput],
    listed: dex.StepTarget[QueryResult[AdgroupsPage]],
    provider_rejected: dex.StepTarget[QueryResult[AdgroupsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AdgroupsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[AdgroupsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AdgroupsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAdgroupsInput, AdgroupsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("TikTok for Business Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("TikTok for Business Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("TikTok for Business Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_adgroups"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_adgroups_step, '__module__', 'dex_connectors.tiktok.steps')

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
        raise ValueError("TikTok for Business Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("TikTok for Business Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("TikTok for Business Step annotations must be strings")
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

setattr(new_list_ads_step, '__module__', 'dex_connectors.tiktok.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
