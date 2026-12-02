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
from ..models import CreateTopicInput, ListSubscriptionsByTopicInput, ListSubscriptionsInput, ListTopicsInput, PublishMessageInput, PublishedMessage, SetSubscriptionAttributeInput, SetTopicAttributeInput, SubscribeEndpointInput, SubscriptionARNInput, SubscriptionAttributes, SubscriptionIdentity, SubscriptionPage, TopicARNInput, TopicAttributes, TopicIdentity, TopicPage

StepInput = TypeVar("StepInput")

def new_create_topic_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateTopicInput],
    created: dex.StepTarget[MutationResult[TopicIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[TopicIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[TopicIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TopicIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateTopicInput, TopicIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SNS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SNS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SNS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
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
            operation=_bound_operation(connection, "create_topic"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_topic_step, '__module__', 'dex_connectors.amazon_sns.steps')

def new_delete_topic_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], TopicARNInput],
    deleted: dex.StepTarget[MutationResult[TopicIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[TopicIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[TopicIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TopicIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, TopicARNInput, TopicIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SNS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SNS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SNS Step annotations must be strings")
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

setattr(new_delete_topic_step, '__module__', 'dex_connectors.amazon_sns.steps')

def new_set_topic_attribute_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SetTopicAttributeInput],
    updated: dex.StepTarget[MutationResult[TopicIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[TopicIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[TopicIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TopicIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SetTopicAttributeInput, TopicIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SNS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SNS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SNS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "set_topic_attribute"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_set_topic_attribute_step, '__module__', 'dex_connectors.amazon_sns.steps')

def new_get_topic_attributes_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], TopicARNInput],
    found: dex.StepTarget[QueryResult[TopicAttributes]],
    missing: dex.StepTarget[QueryResult[TopicAttributes]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TopicAttributes]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TopicAttributes]] | None = None,
    defect: dex.StepTarget[QueryResult[TopicAttributes]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TopicAttributes]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, TopicARNInput, TopicAttributes]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SNS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SNS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SNS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if missing is not None:
        branches["missing"] = missing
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
            operation=_bound_operation(connection, "get_topic_attributes"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_topic_attributes_step, '__module__', 'dex_connectors.amazon_sns.steps')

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
        raise ValueError("Amazon SNS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SNS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SNS Step annotations must be strings")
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

setattr(new_publish_message_step, '__module__', 'dex_connectors.amazon_sns.steps')

def new_list_topics_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTopicsInput],
    page: dex.StepTarget[QueryResult[TopicPage]],
    provider_rejected: dex.StepTarget[QueryResult[TopicPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TopicPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TopicPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TopicPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTopicsInput, TopicPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SNS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SNS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SNS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "page": page,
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

setattr(new_list_topics_step, '__module__', 'dex_connectors.amazon_sns.steps')

def new_subscribe_endpoint_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SubscribeEndpointInput],
    subscribed: dex.StepTarget[MutationResult[SubscriptionIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[SubscriptionIdentity]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SubscriptionIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[SubscriptionIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SubscriptionIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SubscribeEndpointInput, SubscriptionIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SNS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SNS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SNS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "subscribed": subscribed,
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
            operation=_bound_operation(connection, "subscribe_endpoint"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_subscribe_endpoint_step, '__module__', 'dex_connectors.amazon_sns.steps')

def new_list_subscriptions_by_topic_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSubscriptionsByTopicInput],
    page: dex.StepTarget[QueryResult[SubscriptionPage]],
    provider_rejected: dex.StepTarget[QueryResult[SubscriptionPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubscriptionPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SubscriptionPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubscriptionPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSubscriptionsByTopicInput, SubscriptionPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SNS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SNS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SNS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "page": page,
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
            operation=_bound_operation(connection, "list_subscriptions_by_topic"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_subscriptions_by_topic_step, '__module__', 'dex_connectors.amazon_sns.steps')

def new_list_subscriptions_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSubscriptionsInput],
    page: dex.StepTarget[QueryResult[SubscriptionPage]],
    provider_rejected: dex.StepTarget[QueryResult[SubscriptionPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubscriptionPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SubscriptionPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubscriptionPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSubscriptionsInput, SubscriptionPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SNS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SNS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SNS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "page": page,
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

setattr(new_list_subscriptions_step, '__module__', 'dex_connectors.amazon_sns.steps')

def new_get_subscription_attributes_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SubscriptionARNInput],
    found: dex.StepTarget[QueryResult[SubscriptionAttributes]],
    missing: dex.StepTarget[QueryResult[SubscriptionAttributes]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SubscriptionAttributes]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubscriptionAttributes]] | None = None,
    defect: dex.StepTarget[QueryResult[SubscriptionAttributes]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubscriptionAttributes]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SubscriptionARNInput, SubscriptionAttributes]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SNS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SNS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SNS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if missing is not None:
        branches["missing"] = missing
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
            operation=_bound_operation(connection, "get_subscription_attributes"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_subscription_attributes_step, '__module__', 'dex_connectors.amazon_sns.steps')

def new_set_subscription_attribute_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SetSubscriptionAttributeInput],
    updated: dex.StepTarget[MutationResult[SubscriptionIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[SubscriptionIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[SubscriptionIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SubscriptionIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SetSubscriptionAttributeInput, SubscriptionIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SNS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SNS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SNS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "set_subscription_attribute"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_set_subscription_attribute_step, '__module__', 'dex_connectors.amazon_sns.steps')

def new_unsubscribe_endpoint_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SubscriptionARNInput],
    unsubscribed: dex.StepTarget[MutationResult[SubscriptionIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[SubscriptionIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[SubscriptionIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SubscriptionIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SubscriptionARNInput, SubscriptionIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon SNS Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon SNS Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon SNS Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "unsubscribed": unsubscribed,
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
            operation=_bound_operation(connection, "unsubscribe_endpoint"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_unsubscribe_endpoint_step, '__module__', 'dex_connectors.amazon_sns.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
