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
    TriggerDefinition,
    TriggerRef,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "amazon-sns"
PROVIDER = "amazon-sns"
CREATE_TOPIC_OPERATION_ID = "createTopic"
DELETE_TOPIC_OPERATION_ID = "deleteTopic"
SET_TOPIC_ATTRIBUTE_OPERATION_ID = "setTopicAttribute"
GET_TOPIC_ATTRIBUTES_OPERATION_ID = "getTopicAttributes"
PUBLISH_MESSAGE_OPERATION_ID = "publishMessage"
LIST_TOPICS_OPERATION_ID = "listTopics"
SUBSCRIBE_ENDPOINT_OPERATION_ID = "subscribeEndpoint"
LIST_SUBSCRIPTIONS_BY_TOPIC_OPERATION_ID = "listSubscriptionsByTopic"
LIST_SUBSCRIPTIONS_OPERATION_ID = "listSubscriptions"
GET_SUBSCRIPTION_ATTRIBUTES_OPERATION_ID = "getSubscriptionAttributes"
SET_SUBSCRIPTION_ATTRIBUTE_OPERATION_ID = "setSubscriptionAttribute"
UNSUBSCRIBE_ENDPOINT_OPERATION_ID = "unsubscribeEndpoint"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
MISSING = "missing"
PAGE = "page"
PROVIDER_REJECTED = "providerRejected"
PUBLISHED = "published"
SUBSCRIBED = "subscribed"
UNCERTAIN = "uncertain"
UNSUBSCRIBED = "unsubscribed"
UPDATED = "updated"

CREATE_TOPIC_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TOPIC_OPERATION_ID),
    (
        BranchDefinition(CREATED, "AWS created or found the named topic.", False),
        BranchDefinition(PROVIDER_REJECTED, "AWS conclusively rejected the topic name or permissions.", True),
        BranchDefinition(DEFECT, "The topic name or credentials are invalid.", True),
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
        BranchDefinition(DELETED, "AWS deleted the topic or it was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "AWS conclusively rejected the deletion.", True),
        BranchDefinition(DEFECT, "The topic ARN or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SET_TOPIC_ATTRIBUTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SET_TOPIC_ATTRIBUTE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "AWS replaced the attribute.", False),
        BranchDefinition(PROVIDER_REJECTED, "AWS conclusively rejected the attribute update.", True),
        BranchDefinition(DEFECT, "The topic ARN, attribute, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_TOPIC_ATTRIBUTES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TOPIC_ATTRIBUTES_OPERATION_ID),
    (
        BranchDefinition(FOUND, "SNS returned the topic's attributes.", False),
        BranchDefinition(MISSING, "The topic is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "SNS refused the read.", True),
        BranchDefinition(INVALID_RESPONSE, "SNS returned invalid attribute XML.", True),
        BranchDefinition(DEFECT, "The topic ARN or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

PUBLISH_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PUBLISH_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(PUBLISHED, "AWS accepted the message.", False),
        BranchDefinition(PROVIDER_REJECTED, "AWS conclusively rejected the message.", True),
        BranchDefinition(UNCERTAIN, "AWS may have accepted the message but did not return a usable ID.", True),
        BranchDefinition(DEFECT, "The topic ARN, message, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

LIST_TOPICS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TOPICS_OPERATION_ID),
    (
        BranchDefinition(PAGE, "AWS returned one topic page, which may be empty.", False),
        BranchDefinition(PROVIDER_REJECTED, "AWS conclusively rejected the request or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "AWS returned malformed or oversized topic XML.", True),
        BranchDefinition(DEFECT, "The pagination token, endpoint, Region, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SUBSCRIBE_ENDPOINT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SUBSCRIBE_ENDPOINT_OPERATION_ID),
    (
        BranchDefinition(SUBSCRIBED, "SNS accepted the subscription.", False),
        BranchDefinition(PROVIDER_REJECTED, "SNS conclusively rejected the endpoint or topic.", True),
        BranchDefinition(UNCERTAIN, "The subscription may exist but the capped sends could not confirm it.", True),
        BranchDefinition(DEFECT, "The topic, protocol, endpoint, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

LIST_SUBSCRIPTIONS_BY_TOPIC_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SUBSCRIPTIONS_BY_TOPIC_OPERATION_ID),
    (
        BranchDefinition(PAGE, "SNS returned one page of subscriptions.", False),
        BranchDefinition(PROVIDER_REJECTED, "SNS refused the listing.", True),
        BranchDefinition(INVALID_RESPONSE, "SNS returned malformed subscription XML.", True),
        BranchDefinition(DEFECT, "The topic ARN or token is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SUBSCRIPTIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SUBSCRIPTIONS_OPERATION_ID),
    (
        BranchDefinition(PAGE, "SNS returned one page of account subscriptions.", False),
        BranchDefinition(PROVIDER_REJECTED, "SNS refused the listing.", True),
        BranchDefinition(INVALID_RESPONSE, "SNS returned malformed subscription XML.", True),
        BranchDefinition(DEFECT, "The token or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SUBSCRIPTION_ATTRIBUTES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SUBSCRIPTION_ATTRIBUTES_OPERATION_ID),
    (
        BranchDefinition(FOUND, "SNS returned subscription attributes.", False),
        BranchDefinition(MISSING, "The subscription is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "SNS refused the read.", True),
        BranchDefinition(INVALID_RESPONSE, "SNS returned invalid attributes.", True),
        BranchDefinition(DEFECT, "The subscription ARN or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SET_SUBSCRIPTION_ATTRIBUTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SET_SUBSCRIPTION_ATTRIBUTE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "SNS accepted the absolute replacement.", False),
        BranchDefinition(PROVIDER_REJECTED, "SNS refused the update.", True),
        BranchDefinition(DEFECT, "The subscription ARN or attribute is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UNSUBSCRIBE_ENDPOINT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UNSUBSCRIBE_ENDPOINT_OPERATION_ID),
    (
        BranchDefinition(UNSUBSCRIBED, "The subscription is absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "SNS refused the deletion.", True),
        BranchDefinition(DEFECT, "The subscription ARN is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

NOTIFICATION_RECEIVED_TRIGGER_DEFINITION = TriggerDefinition(
    trigger=TriggerRef(connector_id=CONNECTOR_ID, trigger_name="notificationReceived"),
    description="Receive RSA signature-verified SNS notifications for one topic over HTTPS and deliver each provider message ID at least once.",
)
