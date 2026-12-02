# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Pub/Sub topic, subscription, and message Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.google_pubsub import (
    AcknowledgedMessages,
    AcknowledgeMessagesInput,
    Connection,
    CreateSubscriptionInput,
    CreateTopicInput,
    DeletedSubscription,
    DeletedTopic,
    DeleteSubscriptionInput,
    DeleteTopicInput,
    GetSubscriptionInput,
    GetTopicInput,
    ListSubscriptionsInput,
    PublishedMessage,
    PublishMessageInput,
    PulledMessages,
    PullMessagesInput,
    Subscription,
    SubscriptionsPage,
    Topic,
    UpdateSubscriptionLabelsInput,
    UpdateTopicLabelsInput,
    new_acknowledge_messages_step,
    new_create_subscription_step,
    new_create_topic_step,
    new_delete_subscription_step,
    new_delete_topic_step,
    new_get_subscription_step,
    new_get_topic_step,
    new_list_subscriptions_step,
    new_publish_message_step,
    new_pull_messages_step,
    new_update_subscription_labels_step,
    new_update_topic_labels_step,
)

CONNECTION_NAME = "google-pubsub"


# dex:group group-id:google-pubsub group-label:"Pub/Sub"
# dex:explanation text:"Return the published result."
class _PublishMessageCompleted(dex.Step[MutationResult[PublishedMessage]]):
    def get_step_type(self) -> str:
        return "GooglePubSubPublishMessageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PublishedMessage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class PublishMessageFlow(dex.Flow[PublishMessageInput]):
    """Publish one text message to a topic."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _PublishMessageCompleted()
        self._operation = new_publish_message_step(
            step_type="GooglePubSubPublishMessage",
            step_input_type=PublishMessageInput,
            annotations={
                "groupId": "google-pubsub",
                "groupLabel": "Pub/Sub",
                "explanation": "Publish one text message to a topic.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            published=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GooglePubSubPublishMessagePython"

    def get_steps(self) -> dex.StepList[PublishMessageInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-pubsub group-label:"Pub/Sub"
# dex:explanation text:"Return the pulled result."
class _PullMessagesCompleted(dex.Step[QueryResult[PulledMessages]]):
    def get_step_type(self) -> str:
        return "GooglePubSubPullMessagesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PulledMessages]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class PullMessagesFlow(dex.Flow[PullMessagesInput]):
    """Pull a bounded batch of messages from a subscription."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _PullMessagesCompleted()
        self._operation = new_pull_messages_step(
            step_type="GooglePubSubPullMessages",
            step_input_type=PullMessagesInput,
            annotations={
                "groupId": "google-pubsub",
                "groupLabel": "Pub/Sub",
                "explanation": "Pull a bounded batch of messages from a subscription.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            pulled=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GooglePubSubPullMessagesPython"

    def get_steps(self) -> dex.StepList[PullMessagesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-pubsub group-label:"Pub/Sub"
# dex:explanation text:"Return the acknowledged result."
class _AcknowledgeMessagesCompleted(dex.Step[MutationResult[AcknowledgedMessages]]):
    def get_step_type(self) -> str:
        return "GooglePubSubAcknowledgeMessagesCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AcknowledgedMessages]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AcknowledgeMessagesFlow(dex.Flow[AcknowledgeMessagesInput]):
    """Acknowledge a bounded set of pulled messages."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _AcknowledgeMessagesCompleted()
        self._operation = new_acknowledge_messages_step(
            step_type="GooglePubSubAcknowledgeMessages",
            step_input_type=AcknowledgeMessagesInput,
            annotations={
                "groupId": "google-pubsub",
                "groupLabel": "Pub/Sub",
                "explanation": "Acknowledge a bounded set of pulled messages.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            acknowledged=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GooglePubSubAcknowledgeMessagesPython"

    def get_steps(self) -> dex.StepList[AcknowledgeMessagesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-pubsub group-label:"Pub/Sub"
# dex:explanation text:"Return the listed result."
class _ListSubscriptionsCompleted(dex.Step[QueryResult[SubscriptionsPage]]):
    def get_step_type(self) -> str:
        return "GooglePubSubListSubscriptionsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubscriptionsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSubscriptionsFlow(dex.Flow[ListSubscriptionsInput]):
    """List one page of subscriptions in a Google Cloud project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSubscriptionsCompleted()
        self._operation = new_list_subscriptions_step(
            step_type="GooglePubSubListSubscriptions",
            step_input_type=ListSubscriptionsInput,
            annotations={
                "groupId": "google-pubsub",
                "groupLabel": "Pub/Sub",
                "explanation": "List one page of subscriptions in a Google Cloud project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GooglePubSubListSubscriptionsPython"

    def get_steps(self) -> dex.StepList[ListSubscriptionsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-pubsub group-label:"Pub/Sub"
# dex:explanation text:"Return the found result."
class _GetSubscriptionCompleted(dex.Step[QueryResult[Subscription]]):
    def get_step_type(self) -> str:
        return "GooglePubSubGetSubscriptionCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Subscription]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetSubscriptionFlow(dex.Flow[GetSubscriptionInput]):
    """Read one subscription configuration."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetSubscriptionCompleted()
        self._operation = new_get_subscription_step(
            step_type="GooglePubSubGetSubscription",
            step_input_type=GetSubscriptionInput,
            annotations={
                "groupId": "google-pubsub",
                "groupLabel": "Pub/Sub",
                "explanation": "Read one subscription configuration.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GooglePubSubGetSubscriptionPython"

    def get_steps(self) -> dex.StepList[GetSubscriptionInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-pubsub group-label:"Pub/Sub"
# dex:explanation text:"Return the created result."
class _CreateSubscriptionCompleted(dex.Step[MutationResult[Subscription]]):
    def get_step_type(self) -> str:
        return "GooglePubSubCreateSubscriptionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Subscription]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateSubscriptionFlow(dex.Flow[CreateSubscriptionInput]):
    """Create a pull subscription at a stable resource name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateSubscriptionCompleted()
        self._operation = new_create_subscription_step(
            step_type="GooglePubSubCreateSubscription",
            step_input_type=CreateSubscriptionInput,
            annotations={
                "groupId": "google-pubsub",
                "groupLabel": "Pub/Sub",
                "explanation": "Create a pull subscription at a stable resource name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GooglePubSubCreateSubscriptionPython"

    def get_steps(self) -> dex.StepList[CreateSubscriptionInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-pubsub group-label:"Pub/Sub"
# dex:explanation text:"Return the provider result."
class _UpdateSubscriptionLabelsCompleted(dex.Step[MutationResult[Subscription]]):
    def get_step_type(self) -> str:
        return "GooglePubSubUpdateSubscriptionLabelsCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Subscription]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateSubscriptionLabelsFlow(dex.Flow[UpdateSubscriptionLabelsInput]):
    """Replace all labels on a subscription."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateSubscriptionLabelsCompleted()
        self._operation = new_update_subscription_labels_step(
            step_type="GooglePubSubUpdateSubscriptionLabels",
            step_input_type=UpdateSubscriptionLabelsInput,
            annotations={
                "groupId": "google-pubsub",
                "groupLabel": "Pub/Sub",
                "explanation": "Replace all labels on a subscription.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GooglePubSubUpdateSubscriptionLabelsPython"

    def get_steps(self) -> dex.StepList[UpdateSubscriptionLabelsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-pubsub group-label:"Pub/Sub"
# dex:explanation text:"Return the deleted result."
class _DeleteSubscriptionCompleted(dex.Step[MutationResult[DeletedSubscription]]):
    def get_step_type(self) -> str:
        return "GooglePubSubDeleteSubscriptionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedSubscription]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteSubscriptionFlow(dex.Flow[DeleteSubscriptionInput]):
    """Delete a subscription by its full resource name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteSubscriptionCompleted()
        self._operation = new_delete_subscription_step(
            step_type="GooglePubSubDeleteSubscription",
            step_input_type=DeleteSubscriptionInput,
            annotations={
                "groupId": "google-pubsub",
                "groupLabel": "Pub/Sub",
                "explanation": "Delete a subscription by its full resource name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GooglePubSubDeleteSubscriptionPython"

    def get_steps(self) -> dex.StepList[DeleteSubscriptionInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-pubsub group-label:"Pub/Sub"
# dex:explanation text:"Return the found result."
class _GetTopicCompleted(dex.Step[QueryResult[Topic]]):
    def get_step_type(self) -> str:
        return "GooglePubSubGetTopicCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Topic]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetTopicFlow(dex.Flow[GetTopicInput]):
    """Read a Pub/Sub topic by its full resource name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetTopicCompleted()
        self._operation = new_get_topic_step(
            step_type="GooglePubSubGetTopic",
            step_input_type=GetTopicInput,
            annotations={
                "groupId": "google-pubsub",
                "groupLabel": "Pub/Sub",
                "explanation": "Read a Pub/Sub topic by its full resource name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GooglePubSubGetTopicPython"

    def get_steps(self) -> dex.StepList[GetTopicInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-pubsub group-label:"Pub/Sub"
# dex:explanation text:"Return the created result."
class _CreateTopicCompleted(dex.Step[MutationResult[Topic]]):
    def get_step_type(self) -> str:
        return "GooglePubSubCreateTopicCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Topic]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateTopicFlow(dex.Flow[CreateTopicInput]):
    """Create a topic at a caller-chosen stable resource name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateTopicCompleted()
        self._operation = new_create_topic_step(
            step_type="GooglePubSubCreateTopic",
            step_input_type=CreateTopicInput,
            annotations={
                "groupId": "google-pubsub",
                "groupLabel": "Pub/Sub",
                "explanation": "Create a topic at a caller-chosen stable resource name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GooglePubSubCreateTopicPython"

    def get_steps(self) -> dex.StepList[CreateTopicInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-pubsub group-label:"Pub/Sub"
# dex:explanation text:"Return the provider result."
class _UpdateTopicLabelsCompleted(dex.Step[MutationResult[Topic]]):
    def get_step_type(self) -> str:
        return "GooglePubSubUpdateTopicLabelsCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Topic]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateTopicLabelsFlow(dex.Flow[UpdateTopicLabelsInput]):
    """Replace a topic's labels absolutely with a Pub/Sub update mask."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateTopicLabelsCompleted()
        self._operation = new_update_topic_labels_step(
            step_type="GooglePubSubUpdateTopicLabels",
            step_input_type=UpdateTopicLabelsInput,
            annotations={
                "groupId": "google-pubsub",
                "groupLabel": "Pub/Sub",
                "explanation": "Replace a topic's labels absolutely with a Pub/Sub update mask.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GooglePubSubUpdateTopicLabelsPython"

    def get_steps(self) -> dex.StepList[UpdateTopicLabelsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-pubsub group-label:"Pub/Sub"
# dex:explanation text:"Return the deleted result."
class _DeleteTopicCompleted(dex.Step[MutationResult[DeletedTopic]]):
    def get_step_type(self) -> str:
        return "GooglePubSubDeleteTopicCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedTopic]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteTopicFlow(dex.Flow[DeleteTopicInput]):
    """Delete a topic by its full resource name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteTopicCompleted()
        self._operation = new_delete_topic_step(
            step_type="GooglePubSubDeleteTopic",
            step_input_type=DeleteTopicInput,
            annotations={
                "groupId": "google-pubsub",
                "groupLabel": "Pub/Sub",
                "explanation": "Delete a topic by its full resource name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GooglePubSubDeleteTopicPython"

    def get_steps(self) -> dex.StepList[DeleteTopicInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
