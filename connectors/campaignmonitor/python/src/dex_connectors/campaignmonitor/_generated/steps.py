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
from ..models import CampaignIdentity, CampaignSummary, CampaignsPage, ClientsList, CreateDraftCampaignInput, CreateListInput, CreateSegmentInput, DeleteCampaignInput, DeleteListInput, DeleteSegmentInput, DeleteSubscriberInput, GetCampaignSummaryInput, GetListInput, GetSegmentInput, GetSubscriberInput, ListCampaignsInput, ListClientsInput, ListIdentity, ListProfile, ListSegmentsInput, ListSubscriberListsInput, ListSubscribersInput, SegmentIdentity, SegmentProfile, SegmentsList, SendCampaignInput, SendCampaignPreviewInput, SubscriberIdentity, SubscriberLists, SubscriberProfile, SubscribersPage, UnscheduleCampaignInput, UnsubscribeSubscriberInput, UpdateListInput, UpdateSegmentInput, UpdateSubscriberInput, UpsertSubscriberInput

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
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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

setattr(new_list_campaigns_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_get_campaign_summary_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCampaignSummaryInput],
    found: dex.StepTarget[QueryResult[CampaignSummary]],
    not_found: dex.StepTarget[QueryResult[CampaignSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CampaignSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CampaignSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[CampaignSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CampaignSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCampaignSummaryInput, CampaignSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_campaign_summary"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_campaign_summary_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_create_draft_campaign_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateDraftCampaignInput],
    created: dex.StepTarget[MutationResult[CampaignIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[CampaignIdentity]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CampaignIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[CampaignIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CampaignIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateDraftCampaignInput, CampaignIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_draft_campaign"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_draft_campaign_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_send_campaign_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendCampaignInput],
    sent: dex.StepTarget[MutationResult[CampaignIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[CampaignIdentity]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CampaignIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[CampaignIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CampaignIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendCampaignInput, CampaignIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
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
            operation=_bound_operation(connection, "send_campaign"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_campaign_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_send_campaign_preview_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendCampaignPreviewInput],
    sent: dex.StepTarget[MutationResult[CampaignIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[CampaignIdentity]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CampaignIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[CampaignIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CampaignIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendCampaignPreviewInput, CampaignIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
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
            operation=_bound_operation(connection, "send_campaign_preview"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_campaign_preview_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_unschedule_campaign_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UnscheduleCampaignInput],
    unscheduled: dex.StepTarget[MutationResult[CampaignIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[CampaignIdentity]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CampaignIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[CampaignIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CampaignIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UnscheduleCampaignInput, CampaignIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "unscheduled": unscheduled,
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
            operation=_bound_operation(connection, "unschedule_campaign"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_unschedule_campaign_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_delete_campaign_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteCampaignInput],
    deleted: dex.StepTarget[MutationResult[CampaignIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[CampaignIdentity]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CampaignIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[CampaignIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CampaignIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteCampaignInput, CampaignIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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

setattr(new_delete_campaign_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_list_segments_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSegmentsInput],
    listed: dex.StepTarget[QueryResult[SegmentsList]],
    provider_rejected: dex.StepTarget[QueryResult[SegmentsList]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SegmentsList]] | None = None,
    defect: dex.StepTarget[QueryResult[SegmentsList]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SegmentsList]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSegmentsInput, SegmentsList]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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

setattr(new_list_segments_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_get_segment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSegmentInput],
    found: dex.StepTarget[QueryResult[SegmentProfile]],
    not_found: dex.StepTarget[QueryResult[SegmentProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SegmentProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SegmentProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[SegmentProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SegmentProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSegmentInput, SegmentProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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

setattr(new_get_segment_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_create_segment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateSegmentInput],
    created: dex.StepTarget[MutationResult[SegmentIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[SegmentIdentity]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SegmentIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[SegmentIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SegmentIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateSegmentInput, SegmentIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_segment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_segment_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_update_segment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateSegmentInput],
    updated: dex.StepTarget[MutationResult[SegmentIdentity]],
    not_found: dex.StepTarget[MutationResult[SegmentIdentity]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SegmentIdentity]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SegmentIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[SegmentIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SegmentIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateSegmentInput, SegmentIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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

setattr(new_update_segment_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_delete_segment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteSegmentInput],
    deleted: dex.StepTarget[MutationResult[SegmentIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[SegmentIdentity]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SegmentIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[SegmentIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SegmentIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteSegmentInput, SegmentIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_segment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_segment_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_get_list_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetListInput],
    found: dex.StepTarget[QueryResult[ListProfile]],
    not_found: dex.StepTarget[QueryResult[ListProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ListProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ListProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[ListProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ListProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetListInput, ListProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_list"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_list_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_create_list_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateListInput],
    created: dex.StepTarget[MutationResult[ListIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[ListIdentity]] | None = None,
    uncertain: dex.StepTarget[MutationResult[ListIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[ListIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ListIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateListInput, ListIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_list"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_list_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_update_list_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateListInput],
    updated: dex.StepTarget[MutationResult[ListIdentity]],
    not_found: dex.StepTarget[MutationResult[ListIdentity]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ListIdentity]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ListIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[ListIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ListIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateListInput, ListIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_list"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_list_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_delete_list_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteListInput],
    deleted: dex.StepTarget[MutationResult[ListIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[ListIdentity]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ListIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[ListIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ListIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteListInput, ListIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_list"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_list_step, '__module__', 'dex_connectors.campaignmonitor.steps')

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
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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

setattr(new_list_subscribers_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_list_subscriber_lists_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSubscriberListsInput],
    listed: dex.StepTarget[QueryResult[SubscriberLists]],
    provider_rejected: dex.StepTarget[QueryResult[SubscriberLists]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubscriberLists]] | None = None,
    defect: dex.StepTarget[QueryResult[SubscriberLists]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubscriberLists]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSubscriberListsInput, SubscriberLists]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_subscriber_lists"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_subscriber_lists_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_get_subscriber_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSubscriberInput],
    found: dex.StepTarget[QueryResult[SubscriberProfile]],
    not_found: dex.StepTarget[QueryResult[SubscriberProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SubscriberProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubscriberProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[SubscriberProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubscriberProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSubscriberInput, SubscriberProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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

setattr(new_get_subscriber_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_upsert_subscriber_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpsertSubscriberInput],
    saved: dex.StepTarget[MutationResult[SubscriberIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[SubscriberIdentity]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SubscriberIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[SubscriberIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SubscriberIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpsertSubscriberInput, SubscriberIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "saved": saved,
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

setattr(new_upsert_subscriber_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_update_subscriber_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateSubscriberInput],
    updated: dex.StepTarget[MutationResult[SubscriberIdentity]],
    not_found: dex.StepTarget[MutationResult[SubscriberIdentity]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SubscriberIdentity]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SubscriberIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[SubscriberIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SubscriberIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateSubscriberInput, SubscriberIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_subscriber"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_subscriber_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_delete_subscriber_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteSubscriberInput],
    deleted: dex.StepTarget[MutationResult[SubscriberIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[SubscriberIdentity]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SubscriberIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[SubscriberIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SubscriberIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteSubscriberInput, SubscriberIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_subscriber"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_subscriber_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_unsubscribe_subscriber_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UnsubscribeSubscriberInput],
    unsubscribed: dex.StepTarget[MutationResult[SubscriberIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[SubscriberIdentity]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SubscriberIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[SubscriberIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SubscriberIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UnsubscribeSubscriberInput, SubscriberIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "unsubscribed": unsubscribed,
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
            operation=_bound_operation(connection, "unsubscribe_subscriber"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_unsubscribe_subscriber_step, '__module__', 'dex_connectors.campaignmonitor.steps')

def new_list_clients_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListClientsInput],
    listed: dex.StepTarget[QueryResult[ClientsList]],
    provider_rejected: dex.StepTarget[QueryResult[ClientsList]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ClientsList]] | None = None,
    defect: dex.StepTarget[QueryResult[ClientsList]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ClientsList]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListClientsInput, ClientsList]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Campaign Monitor Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Campaign Monitor Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Campaign Monitor Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_clients"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_clients_step, '__module__', 'dex_connectors.campaignmonitor.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
