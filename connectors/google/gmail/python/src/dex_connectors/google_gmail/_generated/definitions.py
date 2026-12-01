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

CONNECTOR_ID = "gmail"
PROVIDER = "google"
GET_LABEL_OPERATION_ID = "getLabel"
GET_MESSAGE_OPERATION_ID = "getMessage"
GET_THREAD_OPERATION_ID = "getThread"
LIST_LABELS_OPERATION_ID = "listLabels"
LIST_MESSAGES_OPERATION_ID = "listMessages"
LIST_THREADS_OPERATION_ID = "listThreads"
REPLY_TO_MESSAGE_OPERATION_ID = "replyToMessage"
SEND_MESSAGE_OPERATION_ID = "sendMessage"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
READ = "read"
SENT = "sent"
UNCERTAIN = "uncertain"

GET_LABEL_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_LABEL_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Gmail returned the label.", False),
        BranchDefinition(NOT_FOUND, "No label has that ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Gmail conclusively rejected the label read.", True),
        BranchDefinition(INVALID_RESPONSE, "Gmail returned malformed or oversized label JSON.", True),
        BranchDefinition(DEFECT, "Local label ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_MESSAGE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(READ, "The Gmail message was read.", False),
        BranchDefinition(NOT_FOUND, "The Gmail message does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Gmail conclusively rejected the message query.", True),
        BranchDefinition(INVALID_RESPONSE, "Gmail returned an invalid or oversized message response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_THREAD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_THREAD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Gmail returned the thread and its messages.", False),
        BranchDefinition(NOT_FOUND, "No thread has that ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Gmail conclusively rejected the thread read.", True),
        BranchDefinition(INVALID_RESPONSE, "Gmail returned malformed or oversized thread JSON.", True),
        BranchDefinition(DEFECT, "Local thread ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_LABELS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_LABELS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Gmail returned its labels.", False),
        BranchDefinition(PROVIDER_REJECTED, "Gmail conclusively rejected the label list.", True),
        BranchDefinition(INVALID_RESPONSE, "Gmail returned malformed or oversized label JSON.", True),
        BranchDefinition(DEFECT, "Connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_MESSAGES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_MESSAGES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Gmail returned the selected message page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Gmail conclusively rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Gmail returned malformed or oversized message list JSON.", True),
        BranchDefinition(DEFECT, "Local search input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_THREADS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_THREADS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Gmail returned the selected thread page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Gmail conclusively rejected the thread search.", True),
        BranchDefinition(INVALID_RESPONSE, "Gmail returned malformed or oversized thread list JSON.", True),
        BranchDefinition(DEFECT, "Local thread search input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

REPLY_TO_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REPLY_TO_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(SENT, "Gmail accepted the reply; its message ID can be empty when an unusable accepted response has no Sent Mail match, while the requested thread ID remains.", False),
        BranchDefinition(PROVIDER_REJECTED, "Gmail conclusively rejected the reply.", True),
        BranchDefinition(INVALID_RESPONSE, "Gmail returned an invalid or oversized source message response before sending the reply.", True),
        BranchDefinition(UNCERTAIN, "Gmail may have sent the reply, and the send cap was reached, or the connection credentials need reconnection, before Sent Mail read-back could confirm it.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 7, timedelta(seconds=300)),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(SENT, "Gmail accepted the message; its message and thread IDs can be empty when an unusable accepted response has no Sent Mail match.", False),
        BranchDefinition(PROVIDER_REJECTED, "Gmail conclusively rejected the message.", True),
        BranchDefinition(UNCERTAIN, "Gmail may have sent the message, and the send cap was reached, or the connection credentials need reconnection, before Sent Mail read-back could confirm it.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 7, timedelta(seconds=300)),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

MESSAGE_RECEIVED_TRIGGER_DEFINITION = TriggerDefinition(
    trigger=TriggerRef(connector_id=CONNECTOR_ID, trigger_name="messageReceived"),
    description="Receive a matching message that begins a Gmail thread.",
)

REPLY_RECEIVED_TRIGGER_DEFINITION = TriggerDefinition(
    trigger=TriggerRef(connector_id=CONNECTOR_ID, trigger_name="replyReceived"),
    description="Receive a matching reply in an existing Gmail thread.",
)
