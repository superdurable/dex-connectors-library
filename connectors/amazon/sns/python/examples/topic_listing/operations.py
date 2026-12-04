# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Amazon SNS topic, publishing, and subscription Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.amazon_sns import (
    Connection,
    CreateTopicInput,
    ListSubscriptionsByTopicInput,
    ListSubscriptionsInput,
    PublishedMessage,
    PublishMessageInput,
    SetSubscriptionAttributeInput,
    SetTopicAttributeInput,
    SubscribeEndpointInput,
    SubscriptionARNInput,
    SubscriptionAttributes,
    SubscriptionIdentity,
    SubscriptionPage,
    TopicARNInput,
    TopicAttributes,
    TopicIdentity,
    new_create_topic_step,
    new_delete_topic_step,
    new_get_subscription_attributes_step,
    new_get_topic_attributes_step,
    new_list_subscriptions_by_topic_step,
    new_list_subscriptions_step,
    new_publish_message_step,
    new_set_subscription_attribute_step,
    new_set_topic_attribute_step,
    new_subscribe_endpoint_step,
    new_unsubscribe_endpoint_step,
)

CONNECTION_NAME = "amazon-sns"


# dex:group group-id:amazon-sns group-label:"Amazon SNS"
# dex:explanation text:"Return the created result."
class _CreateTopicCompleted(dex.Step[MutationResult[TopicIdentity]]):
    def get_step_type(self) -> str:
        return "AmazonSNSCreateTopicCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TopicIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateTopicFlow(dex.Flow[CreateTopicInput]):
    """Create or return a standard SNS topic with the supplied name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateTopicCompleted()
        self._operation = new_create_topic_step(
            step_type="AmazonSNSCreateTopic",
            step_input_type=CreateTopicInput,
            annotations={
                "groupId": "amazon-sns",
                "groupLabel": "Amazon SNS",
                "explanation": "Create or return a standard SNS topic with the supplied name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSNSCreateTopicPython"

    def get_steps(self) -> dex.StepList[CreateTopicInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-sns group-label:"Amazon SNS"
# dex:explanation text:"Return the deleted result."
class _DeleteTopicCompleted(dex.Step[MutationResult[TopicIdentity]]):
    def get_step_type(self) -> str:
        return "AmazonSNSDeleteTopicCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TopicIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteTopicFlow(dex.Flow[TopicARNInput]):
    """Delete a topic and its subscriptions by ARN. Repeated deletion succeeds."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteTopicCompleted()
        self._operation = new_delete_topic_step(
            step_type="AmazonSNSDeleteTopic",
            step_input_type=TopicARNInput,
            annotations={
                "groupId": "amazon-sns",
                "groupLabel": "Amazon SNS",
                "explanation": "Delete a topic and its subscriptions by ARN. Repeated deletion succeeds.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSNSDeleteTopicPython"

    def get_steps(self) -> dex.StepList[TopicARNInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-sns group-label:"Amazon SNS"
# dex:explanation text:"Return the updated result."
class _SetTopicAttributeCompleted(dex.Step[MutationResult[TopicIdentity]]):
    def get_step_type(self) -> str:
        return "AmazonSNSSetTopicAttributeCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TopicIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SetTopicAttributeFlow(dex.Flow[SetTopicAttributeInput]):
    """Replace one SNS topic attribute with an absolute value."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SetTopicAttributeCompleted()
        self._operation = new_set_topic_attribute_step(
            step_type="AmazonSNSSetTopicAttribute",
            step_input_type=SetTopicAttributeInput,
            annotations={
                "groupId": "amazon-sns",
                "groupLabel": "Amazon SNS",
                "explanation": "Replace one SNS topic attribute with an absolute value.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSNSSetTopicAttributePython"

    def get_steps(self) -> dex.StepList[SetTopicAttributeInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-sns group-label:"Amazon SNS"
# dex:explanation text:"Return the found result."
class _GetTopicAttributesCompleted(dex.Step[QueryResult[TopicAttributes]]):
    def get_step_type(self) -> str:
        return "AmazonSNSGetTopicAttributesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TopicAttributes]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetTopicAttributesFlow(dex.Flow[TopicARNInput]):
    """Read one topic's non-secret SNS settings."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetTopicAttributesCompleted()
        self._operation = new_get_topic_attributes_step(
            step_type="AmazonSNSGetTopicAttributes",
            step_input_type=TopicARNInput,
            annotations={
                "groupId": "amazon-sns",
                "groupLabel": "Amazon SNS",
                "explanation": "Read one topic's non-secret SNS settings.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSNSGetTopicAttributesPython"

    def get_steps(self) -> dex.StepList[TopicARNInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-sns group-label:"Amazon SNS"
# dex:explanation text:"Return the published result."
class _PublishMessageCompleted(dex.Step[MutationResult[PublishedMessage]]):
    def get_step_type(self) -> str:
        return "AmazonSNSPublishMessageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PublishedMessage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class PublishMessageFlow(dex.Flow[PublishMessageInput]):
    """Publish a UTF-8 message. Retries after an unknown outcome may duplicate delivery."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _PublishMessageCompleted()
        self._operation = new_publish_message_step(
            step_type="AmazonSNSPublishMessage",
            step_input_type=PublishMessageInput,
            annotations={
                "groupId": "amazon-sns",
                "groupLabel": "Amazon SNS",
                "explanation": "Publish a UTF-8 message. Retries may duplicate delivery.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            published=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSNSPublishMessagePython"

    def get_steps(self) -> dex.StepList[PublishMessageInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-sns group-label:"Amazon SNS"
# dex:explanation text:"Return the subscribed result."
class _SubscribeEndpointCompleted(dex.Step[MutationResult[SubscriptionIdentity]]):
    def get_step_type(self) -> str:
        return "AmazonSNSSubscribeEndpointCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SubscriptionIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SubscribeEndpointFlow(dex.Flow[SubscribeEndpointInput]):
    """Subscribe an HTTPS, email, SQS, or Lambda endpoint with bounded retries."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SubscribeEndpointCompleted()
        self._operation = new_subscribe_endpoint_step(
            step_type="AmazonSNSSubscribeEndpoint",
            step_input_type=SubscribeEndpointInput,
            annotations={
                "groupId": "amazon-sns",
                "groupLabel": "Amazon SNS",
                "explanation": "Subscribe an HTTPS, email, SQS, or Lambda endpoint with bounded retries.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            subscribed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSNSSubscribeEndpointPython"

    def get_steps(self) -> dex.StepList[SubscribeEndpointInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-sns group-label:"Amazon SNS"
# dex:explanation text:"Return the page result."
class _ListSubscriptionsByTopicCompleted(dex.Step[QueryResult[SubscriptionPage]]):
    def get_step_type(self) -> str:
        return "AmazonSNSListSubscriptionsByTopicCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubscriptionPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSubscriptionsByTopicFlow(dex.Flow[ListSubscriptionsByTopicInput]):
    """List one page of subscriptions for a topic."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSubscriptionsByTopicCompleted()
        self._operation = new_list_subscriptions_by_topic_step(
            step_type="AmazonSNSListSubscriptionsByTopic",
            step_input_type=ListSubscriptionsByTopicInput,
            annotations={
                "groupId": "amazon-sns",
                "groupLabel": "Amazon SNS",
                "explanation": "List one page of subscriptions for a topic.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            page=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSNSListSubscriptionsByTopicPython"

    def get_steps(self) -> dex.StepList[ListSubscriptionsByTopicInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-sns group-label:"Amazon SNS"
# dex:explanation text:"Return the page result."
class _ListSubscriptionsCompleted(dex.Step[QueryResult[SubscriptionPage]]):
    def get_step_type(self) -> str:
        return "AmazonSNSListSubscriptionsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubscriptionPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSubscriptionsFlow(dex.Flow[ListSubscriptionsInput]):
    """List one page of account subscriptions."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSubscriptionsCompleted()
        self._operation = new_list_subscriptions_step(
            step_type="AmazonSNSListSubscriptions",
            step_input_type=ListSubscriptionsInput,
            annotations={
                "groupId": "amazon-sns",
                "groupLabel": "Amazon SNS",
                "explanation": "List one page of account subscriptions.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            page=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSNSListSubscriptionsPython"

    def get_steps(self) -> dex.StepList[ListSubscriptionsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-sns group-label:"Amazon SNS"
# dex:explanation text:"Return the found result."
class _GetSubscriptionAttributesCompleted(dex.Step[QueryResult[SubscriptionAttributes]]):
    def get_step_type(self) -> str:
        return "AmazonSNSGetSubscriptionAttributesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubscriptionAttributes]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetSubscriptionAttributesFlow(dex.Flow[SubscriptionARNInput]):
    """Read non-secret SNS subscription attributes."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetSubscriptionAttributesCompleted()
        self._operation = new_get_subscription_attributes_step(
            step_type="AmazonSNSGetSubscriptionAttributes",
            step_input_type=SubscriptionARNInput,
            annotations={
                "groupId": "amazon-sns",
                "groupLabel": "Amazon SNS",
                "explanation": "Read non-secret SNS subscription attributes.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSNSGetSubscriptionAttributesPython"

    def get_steps(self) -> dex.StepList[SubscriptionARNInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-sns group-label:"Amazon SNS"
# dex:explanation text:"Return the updated result."
class _SetSubscriptionAttributeCompleted(dex.Step[MutationResult[SubscriptionIdentity]]):
    def get_step_type(self) -> str:
        return "AmazonSNSSetSubscriptionAttributeCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SubscriptionIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SetSubscriptionAttributeFlow(dex.Flow[SetSubscriptionAttributeInput]):
    """Replace one subscription delivery or filter attribute."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SetSubscriptionAttributeCompleted()
        self._operation = new_set_subscription_attribute_step(
            step_type="AmazonSNSSetSubscriptionAttribute",
            step_input_type=SetSubscriptionAttributeInput,
            annotations={
                "groupId": "amazon-sns",
                "groupLabel": "Amazon SNS",
                "explanation": "Replace one subscription delivery or filter attribute.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSNSSetSubscriptionAttributePython"

    def get_steps(self) -> dex.StepList[SetSubscriptionAttributeInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:amazon-sns group-label:"Amazon SNS"
# dex:explanation text:"Return the unsubscribed result."
class _UnsubscribeEndpointCompleted(dex.Step[MutationResult[SubscriptionIdentity]]):
    def get_step_type(self) -> str:
        return "AmazonSNSUnsubscribeEndpointCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SubscriptionIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UnsubscribeEndpointFlow(dex.Flow[SubscriptionARNInput]):
    """Delete a subscription. An absent subscription counts as success."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UnsubscribeEndpointCompleted()
        self._operation = new_unsubscribe_endpoint_step(
            step_type="AmazonSNSUnsubscribeEndpoint",
            step_input_type=SubscriptionARNInput,
            annotations={
                "groupId": "amazon-sns",
                "groupLabel": "Amazon SNS",
                "explanation": "Delete a subscription. An absent subscription counts as success.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            unsubscribed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonSNSUnsubscribeEndpointPython"

    def get_steps(self) -> dex.StepList[SubscriptionARNInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
