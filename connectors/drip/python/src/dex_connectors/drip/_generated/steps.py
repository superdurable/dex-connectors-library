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
from ..models import AccountsList, CampaignIdentityInput, CampaignMetadata, CampaignState, CampaignSubscriptionsPage, CampaignsPage, DeleteSubscriberInput, DeletedSubscriber, GetSubscriberInput, ListAccountsInput, ListCampaignSubscribersInput, ListCampaignsInput, ListSubscribersInput, SubscribeToCampaignInput, SubscriberCampaignIdentityInput, SubscriberIdentityInput, SubscriberMetadata, SubscribersPage, UpsertSubscriberInput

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
        raise ValueError("Drip Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Drip Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Drip Step annotations must be strings")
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

setattr(new_list_campaigns_step, '__module__', 'dex_connectors.drip.steps')

def new_get_campaign_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CampaignIdentityInput],
    found: dex.StepTarget[QueryResult[CampaignMetadata]],
    not_found: dex.StepTarget[QueryResult[CampaignMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CampaignMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CampaignMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[CampaignMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CampaignMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, CampaignIdentityInput, CampaignMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Drip Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Drip Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Drip Step annotations must be strings")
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

setattr(new_get_campaign_step, '__module__', 'dex_connectors.drip.steps')

def new_activate_campaign_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CampaignIdentityInput],
    active: dex.StepTarget[MutationResult[CampaignState]],
    provider_rejected: dex.StepTarget[MutationResult[CampaignState]] | None = None,
    defect: dex.StepTarget[MutationResult[CampaignState]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CampaignState]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CampaignIdentityInput, CampaignState]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Drip Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Drip Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Drip Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "active": active,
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
            operation=_bound_operation(connection, "activate_campaign"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_activate_campaign_step, '__module__', 'dex_connectors.drip.steps')

def new_pause_campaign_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CampaignIdentityInput],
    paused: dex.StepTarget[MutationResult[CampaignState]],
    provider_rejected: dex.StepTarget[MutationResult[CampaignState]] | None = None,
    defect: dex.StepTarget[MutationResult[CampaignState]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CampaignState]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CampaignIdentityInput, CampaignState]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Drip Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Drip Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Drip Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "paused": paused,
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
            operation=_bound_operation(connection, "pause_campaign"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_pause_campaign_step, '__module__', 'dex_connectors.drip.steps')

def new_list_campaign_subscribers_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCampaignSubscribersInput],
    listed: dex.StepTarget[QueryResult[SubscribersPage]],
    provider_rejected: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SubscribersPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubscribersPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCampaignSubscribersInput, SubscribersPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Drip Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Drip Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Drip Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_campaign_subscribers"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_campaign_subscribers_step, '__module__', 'dex_connectors.drip.steps')

def new_list_subscriber_campaign_subscriptions_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SubscriberIdentityInput],
    listed: dex.StepTarget[QueryResult[CampaignSubscriptionsPage]],
    provider_rejected: dex.StepTarget[QueryResult[CampaignSubscriptionsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CampaignSubscriptionsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CampaignSubscriptionsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CampaignSubscriptionsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SubscriberIdentityInput, CampaignSubscriptionsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Drip Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Drip Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Drip Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_subscriber_campaign_subscriptions"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_subscriber_campaign_subscriptions_step, '__module__', 'dex_connectors.drip.steps')

def new_subscribe_to_campaign_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SubscribeToCampaignInput],
    subscribed: dex.StepTarget[MutationResult[SubscriberMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SubscriberMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SubscribeToCampaignInput, SubscriberMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Drip Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Drip Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Drip Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "subscribed": subscribed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "subscribe_to_campaign"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_subscribe_to_campaign_step, '__module__', 'dex_connectors.drip.steps')

def new_remove_subscriber_from_campaign_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SubscriberCampaignIdentityInput],
    removed: dex.StepTarget[MutationResult[SubscriberMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SubscriberMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SubscriberCampaignIdentityInput, SubscriberMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Drip Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Drip Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Drip Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "removed": removed,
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
            operation=_bound_operation(connection, "remove_subscriber_from_campaign"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_remove_subscriber_from_campaign_step, '__module__', 'dex_connectors.drip.steps')

def new_unsubscribe_subscriber_from_all_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SubscriberIdentityInput],
    unsubscribed: dex.StepTarget[MutationResult[SubscriberMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[SubscriberMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SubscriberMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SubscriberIdentityInput, SubscriberMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Drip Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Drip Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Drip Step annotations must be strings")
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
            operation=_bound_operation(connection, "unsubscribe_subscriber_from_all"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_unsubscribe_subscriber_from_all_step, '__module__', 'dex_connectors.drip.steps')

def new_list_accounts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAccountsInput],
    listed: dex.StepTarget[QueryResult[AccountsList]],
    provider_rejected: dex.StepTarget[QueryResult[AccountsList]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AccountsList]] | None = None,
    defect: dex.StepTarget[QueryResult[AccountsList]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AccountsList]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAccountsInput, AccountsList]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Drip Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Drip Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Drip Step annotations must be strings")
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

setattr(new_list_accounts_step, '__module__', 'dex_connectors.drip.steps')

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
        raise ValueError("Drip Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Drip Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Drip Step annotations must be strings")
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

setattr(new_get_subscriber_step, '__module__', 'dex_connectors.drip.steps')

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
        raise ValueError("Drip Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Drip Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Drip Step annotations must be strings")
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

setattr(new_list_subscribers_step, '__module__', 'dex_connectors.drip.steps')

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
        raise ValueError("Drip Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Drip Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Drip Step annotations must be strings")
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

setattr(new_upsert_subscriber_step, '__module__', 'dex_connectors.drip.steps')

def new_delete_subscriber_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteSubscriberInput],
    deleted: dex.StepTarget[MutationResult[DeletedSubscriber]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedSubscriber]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedSubscriber]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedSubscriber]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedSubscriber]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteSubscriberInput, DeletedSubscriber]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Drip Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Drip Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Drip Step annotations must be strings")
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

setattr(new_delete_subscriber_step, '__module__', 'dex_connectors.drip.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
