# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RepeatOnUnknown,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "google-pubsub"
PROVIDER = "google-pubsub"
PUBLISH_MESSAGE_OPERATION_ID = "publishMessage"
PULL_MESSAGES_OPERATION_ID = "pullMessages"
ACKNOWLEDGE_MESSAGES_OPERATION_ID = "acknowledgeMessages"
LIST_SUBSCRIPTIONS_OPERATION_ID = "listSubscriptions"
GET_SUBSCRIPTION_OPERATION_ID = "getSubscription"
CREATE_SUBSCRIPTION_OPERATION_ID = "createSubscription"
UPDATE_SUBSCRIPTION_LABELS_OPERATION_ID = "updateSubscriptionLabels"
DELETE_SUBSCRIPTION_OPERATION_ID = "deleteSubscription"
GET_TOPIC_OPERATION_ID = "getTopic"
CREATE_TOPIC_OPERATION_ID = "createTopic"
UPDATE_TOPIC_LABELS_OPERATION_ID = "updateTopicLabels"
DELETE_TOPIC_OPERATION_ID = "deleteTopic"
LIST_TOPICS_OPERATION_ID = "listTopics"
ACKNOWLEDGED = "acknowledged"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
PUBLISHED = "published"
PULLED = "pulled"
UNCERTAIN = "uncertain"
UPDATED = "updated"

PUBLISH_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PUBLISH_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(PUBLISHED, "Pub/Sub accepted the message.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pub/Sub conclusively rejected the message.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached without confirmation.", True),
        BranchDefinition(DEFECT, "Local message input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

PULL_MESSAGES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, PULL_MESSAGES_OPERATION_ID),
    (
        BranchDefinition(PULLED, "Pub/Sub returned the available messages.", False),
        BranchDefinition(NOT_FOUND, "The subscription does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Pub/Sub conclusively rejected the pull.", True),
        BranchDefinition(INVALID_RESPONSE, "Pub/Sub returned malformed pull JSON.", True),
        BranchDefinition(DEFECT, "Local pull input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

ACKNOWLEDGE_MESSAGES_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ACKNOWLEDGE_MESSAGES_OPERATION_ID),
    (
        BranchDefinition(ACKNOWLEDGED, "Pub/Sub acknowledged the message IDs.", False),
        BranchDefinition(NOT_FOUND, "The subscription does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Pub/Sub conclusively rejected the acknowledgement.", True),
        BranchDefinition(DEFECT, "Local acknowledgement input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_SUBSCRIPTIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SUBSCRIPTIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Pub/Sub returned the subscription page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pub/Sub conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Pub/Sub returned malformed subscription JSON.", True),
        BranchDefinition(DEFECT, "Local project input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SUBSCRIPTION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SUBSCRIPTION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Pub/Sub returned the subscription.", False),
        BranchDefinition(NOT_FOUND, "The subscription does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Pub/Sub conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Pub/Sub returned malformed subscription JSON.", True),
        BranchDefinition(DEFECT, "Local subscription name or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_SUBSCRIPTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SUBSCRIPTION_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Pub/Sub created or confirmed the subscription.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pub/Sub conclusively rejected the create.", True),
        BranchDefinition(INVALID_RESPONSE, "Pub/Sub returned malformed subscription JSON.", True),
        BranchDefinition(DEFECT, "Local subscription input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_SUBSCRIPTION_LABELS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_SUBSCRIPTION_LABELS_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Pub/Sub replaced the subscription labels.", False),
        BranchDefinition(NOT_FOUND, "The subscription does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Pub/Sub conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Pub/Sub returned malformed subscription JSON.", True),
        BranchDefinition(DEFECT, "Local subscription input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_SUBSCRIPTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_SUBSCRIPTION_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Pub/Sub deleted the subscription or it was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pub/Sub conclusively rejected the delete.", True),
        BranchDefinition(DEFECT, "Local subscription name or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_TOPIC_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TOPIC_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Pub/Sub returned the topic.", False),
        BranchDefinition(NOT_FOUND, "No topic has that name.", True),
        BranchDefinition(PROVIDER_REJECTED, "Pub/Sub conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Pub/Sub returned malformed or oversized topic JSON.", True),
        BranchDefinition(DEFECT, "Local topic name or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_TOPIC_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TOPIC_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Pub/Sub created the topic or a retry confirmed it exists.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pub/Sub conclusively rejected the create.", True),
        BranchDefinition(INVALID_RESPONSE, "Pub/Sub returned malformed topic JSON.", True),
        BranchDefinition(DEFECT, "Local topic name, labels, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_TOPIC_LABELS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_TOPIC_LABELS_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Pub/Sub replaced the topic labels.", False),
        BranchDefinition(NOT_FOUND, "The topic does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Pub/Sub conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Pub/Sub returned malformed topic JSON.", True),
        BranchDefinition(DEFECT, "Local topic name, labels, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_TOPIC_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_TOPIC_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Pub/Sub deleted the topic or it was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pub/Sub conclusively rejected the delete.", True),
        BranchDefinition(DEFECT, "Local topic name or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_TOPICS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TOPICS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Pub/Sub returned the selected topic page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pub/Sub conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Pub/Sub returned malformed or oversized topic JSON.", True),
        BranchDefinition(DEFECT, "Local project or page input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
