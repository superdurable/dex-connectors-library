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
from ..models import AcknowledgeMessagesInput, AcknowledgedMessages, CreateSubscriptionInput, CreateTopicInput, DeleteSubscriptionInput, DeleteTopicInput, DeletedSubscription, DeletedTopic, GetSubscriptionInput, GetTopicInput, ListSubscriptionsInput, ListTopicsInput, PublishMessageInput, PublishedMessage, PullMessagesInput, PulledMessages, Subscription, SubscriptionsPage, Topic, TopicsPage, UpdateSubscriptionLabelsInput, UpdateTopicLabelsInput

StepInput = TypeVar("StepInput")

def new_publish_message_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PublishMessageInput],
    published: dex.StepTarget[MutationResult[PublishedMessage]],
    provider_rejected: dex.StepTarget[MutationResult[PublishedMessage]] | None = None,
    uncertain: dex.StepTarget[MutationResult[PublishedMessage]] | None = None,
    defect: dex.StepTarget[MutationResult[PublishedMessage]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PublishedMessage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PublishMessageInput, PublishedMessage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Cloud Pub/Sub Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Cloud Pub/Sub Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Cloud Pub/Sub Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "published": published,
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
            operation=_bound_operation(connection, "publish_message"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_publish_message_step, '__module__', 'dex_connectors.google_pubsub.steps')

def new_pull_messages_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PullMessagesInput],
    pulled: dex.StepTarget[QueryResult[PulledMessages]],
    not_found: dex.StepTarget[QueryResult[PulledMessages]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PulledMessages]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PulledMessages]] | None = None,
    defect: dex.StepTarget[QueryResult[PulledMessages]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PulledMessages]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, PullMessagesInput, PulledMessages]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Cloud Pub/Sub Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Cloud Pub/Sub Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Cloud Pub/Sub Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "pulled": pulled,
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
            operation=_bound_operation(connection, "pull_messages"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_pull_messages_step, '__module__', 'dex_connectors.google_pubsub.steps')

def new_acknowledge_messages_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], AcknowledgeMessagesInput],
    acknowledged: dex.StepTarget[MutationResult[AcknowledgedMessages]],
    not_found: dex.StepTarget[MutationResult[AcknowledgedMessages]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[AcknowledgedMessages]] | None = None,
    defect: dex.StepTarget[MutationResult[AcknowledgedMessages]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AcknowledgedMessages]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, AcknowledgeMessagesInput, AcknowledgedMessages]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Cloud Pub/Sub Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Cloud Pub/Sub Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Cloud Pub/Sub Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "acknowledged": acknowledged,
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
            operation=_bound_operation(connection, "acknowledge_messages"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_acknowledge_messages_step, '__module__', 'dex_connectors.google_pubsub.steps')

def new_list_subscriptions_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSubscriptionsInput],
    listed: dex.StepTarget[QueryResult[SubscriptionsPage]],
    provider_rejected: dex.StepTarget[QueryResult[SubscriptionsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubscriptionsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SubscriptionsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubscriptionsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSubscriptionsInput, SubscriptionsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Cloud Pub/Sub Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Cloud Pub/Sub Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Cloud Pub/Sub Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_subscriptions"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_subscriptions_step, '__module__', 'dex_connectors.google_pubsub.steps')

def new_get_subscription_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSubscriptionInput],
    found: dex.StepTarget[QueryResult[Subscription]],
    not_found: dex.StepTarget[QueryResult[Subscription]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Subscription]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Subscription]] | None = None,
    defect: dex.StepTarget[QueryResult[Subscription]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Subscription]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSubscriptionInput, Subscription]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Cloud Pub/Sub Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Cloud Pub/Sub Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Cloud Pub/Sub Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_subscription"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_subscription_step, '__module__', 'dex_connectors.google_pubsub.steps')

def new_create_subscription_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateSubscriptionInput],
    created: dex.StepTarget[MutationResult[Subscription]],
    provider_rejected: dex.StepTarget[MutationResult[Subscription]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Subscription]] | None = None,
    defect: dex.StepTarget[MutationResult[Subscription]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Subscription]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateSubscriptionInput, Subscription]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Cloud Pub/Sub Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Cloud Pub/Sub Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Cloud Pub/Sub Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_subscription"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_subscription_step, '__module__', 'dex_connectors.google_pubsub.steps')

def new_update_subscription_labels_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateSubscriptionLabelsInput],
    updated: dex.StepTarget[MutationResult[Subscription]],
    not_found: dex.StepTarget[MutationResult[Subscription]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Subscription]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Subscription]] | None = None,
    defect: dex.StepTarget[MutationResult[Subscription]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Subscription]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateSubscriptionLabelsInput, Subscription]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Cloud Pub/Sub Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Cloud Pub/Sub Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Cloud Pub/Sub Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_subscription_labels"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_subscription_labels_step, '__module__', 'dex_connectors.google_pubsub.steps')

def new_delete_subscription_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteSubscriptionInput],
    deleted: dex.StepTarget[MutationResult[DeletedSubscription]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedSubscription]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedSubscription]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedSubscription]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteSubscriptionInput, DeletedSubscription]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Cloud Pub/Sub Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Cloud Pub/Sub Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Cloud Pub/Sub Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_subscription"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_subscription_step, '__module__', 'dex_connectors.google_pubsub.steps')

def new_get_topic_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTopicInput],
    found: dex.StepTarget[QueryResult[Topic]],
    not_found: dex.StepTarget[QueryResult[Topic]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Topic]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Topic]] | None = None,
    defect: dex.StepTarget[QueryResult[Topic]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Topic]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetTopicInput, Topic]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Cloud Pub/Sub Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Cloud Pub/Sub Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Cloud Pub/Sub Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_topic"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_topic_step, '__module__', 'dex_connectors.google_pubsub.steps')

def new_create_topic_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateTopicInput],
    created: dex.StepTarget[MutationResult[Topic]],
    provider_rejected: dex.StepTarget[MutationResult[Topic]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Topic]] | None = None,
    defect: dex.StepTarget[MutationResult[Topic]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Topic]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateTopicInput, Topic]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Cloud Pub/Sub Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Cloud Pub/Sub Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Cloud Pub/Sub Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_topic"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_topic_step, '__module__', 'dex_connectors.google_pubsub.steps')

def new_update_topic_labels_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateTopicLabelsInput],
    updated: dex.StepTarget[MutationResult[Topic]],
    not_found: dex.StepTarget[MutationResult[Topic]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Topic]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Topic]] | None = None,
    defect: dex.StepTarget[MutationResult[Topic]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Topic]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateTopicLabelsInput, Topic]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Cloud Pub/Sub Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Cloud Pub/Sub Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Cloud Pub/Sub Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_topic_labels"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_topic_labels_step, '__module__', 'dex_connectors.google_pubsub.steps')

def new_delete_topic_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteTopicInput],
    deleted: dex.StepTarget[MutationResult[DeletedTopic]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedTopic]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedTopic]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedTopic]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteTopicInput, DeletedTopic]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Cloud Pub/Sub Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Cloud Pub/Sub Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Cloud Pub/Sub Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_topic"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_topic_step, '__module__', 'dex_connectors.google_pubsub.steps')

def new_list_topics_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTopicsInput],
    listed: dex.StepTarget[QueryResult[TopicsPage]],
    provider_rejected: dex.StepTarget[QueryResult[TopicsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TopicsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TopicsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TopicsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTopicsInput, TopicsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Cloud Pub/Sub Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Cloud Pub/Sub Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Cloud Pub/Sub Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_topics"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_topics_step, '__module__', 'dex_connectors.google_pubsub.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
