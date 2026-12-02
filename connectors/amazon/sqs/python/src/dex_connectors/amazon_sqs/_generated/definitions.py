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

CONNECTOR_ID = "amazon-sqs"
PROVIDER = "amazon-sqs"
RECEIVE_MESSAGES_OPERATION_ID = "receiveMessages"
DELETE_MESSAGE_OPERATION_ID = "deleteMessage"
CHANGE_MESSAGE_VISIBILITY_OPERATION_ID = "changeMessageVisibility"
SEND_MESSAGE_OPERATION_ID = "sendMessage"
LIST_QUEUES_OPERATION_ID = "listQueues"
CREATE_QUEUE_OPERATION_ID = "createQueue"
GET_QUEUE_URL_OPERATION_ID = "getQueueURL"
GET_QUEUE_ATTRIBUTES_OPERATION_ID = "getQueueAttributes"
SET_QUEUE_ATTRIBUTE_OPERATION_ID = "setQueueAttribute"
DELETE_QUEUE_OPERATION_ID = "deleteQueue"
CHANGED = "changed"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
EMPTY = "empty"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
MISSING = "missing"
PAGE = "page"
PROVIDER_REJECTED = "providerRejected"
RECEIPT_HANDLE_INVALID = "receiptHandleInvalid"
RECEIVED = "received"
SENT = "sent"
UNCERTAIN = "uncertain"
UPDATED = "updated"

RECEIVE_MESSAGES_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, RECEIVE_MESSAGES_OPERATION_ID),
    (
        BranchDefinition(RECEIVED, "SQS returned at least one message.", False),
        BranchDefinition(EMPTY, "No message arrived within the wait time.", True),
        BranchDefinition(PROVIDER_REJECTED, "SQS conclusively rejected the receive, such as a missing queue, a wrong Region, invalid credentials, missing sqs:ReceiveMessage or kms:Decrypt permission, or too many in-flight messages.", True),
        BranchDefinition(INVALID_RESPONSE, "SQS returned an invalid or oversized batch, or a message whose body does not match its MD5 digest; the batch's messages reappear when their visibility timeout ends.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 5, timedelta(seconds=120)),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "SQS accepted the deletion. Amazon SQS also accepts an outdated receipt handle from an earlier delivery without deleting the message, which is then delivered again.", False),
        BranchDefinition(RECEIPT_HANDLE_INVALID, "SQS no longer accepts the receipt handle, such as an expired FIFO receipt handle or a malformed one, or, on a compatible server such as ElasticMQ, a handle whose message an earlier attempt already deleted; the message may be delivered again.", True),
        BranchDefinition(PROVIDER_REJECTED, "SQS conclusively rejected the deletion, such as a missing queue, a wrong Region, invalid credentials, or missing sqs:DeleteMessage permission.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CHANGE_MESSAGE_VISIBILITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CHANGE_MESSAGE_VISIBILITY_OPERATION_ID),
    (
        BranchDefinition(CHANGED, "SQS set the message's visibility timeout.", False),
        BranchDefinition(RECEIPT_HANDLE_INVALID, "SQS no longer accepts the receipt handle, because the message is no longer in flight, was deleted, or the handle is expired or malformed.", True),
        BranchDefinition(PROVIDER_REJECTED, "SQS conclusively rejected the change, such as a missing queue, a wrong Region, invalid credentials, missing sqs:ChangeMessageVisibility permission, or a timeout above the 12-hour limit.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 5, timedelta(seconds=120)),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEND_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(SENT, "SQS accepted the message and returned its message ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "SQS conclusively rejected the queue or message.", True),
        BranchDefinition(UNCERTAIN, "SQS may have accepted the message but did not return a usable response before the send cap.", True),
        BranchDefinition(DEFECT, "The queue URL, message, or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

LIST_QUEUES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_QUEUES_OPERATION_ID),
    (
        BranchDefinition(PAGE, "SQS returned a page of queue URLs.", False),
        BranchDefinition(PROVIDER_REJECTED, "SQS refused the list.", True),
        BranchDefinition(INVALID_RESPONSE, "SQS returned invalid queue data.", True),
        BranchDefinition(DEFECT, "Queue filter or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_QUEUE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_QUEUE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "SQS returned the queue URL.", False),
        BranchDefinition(PROVIDER_REJECTED, "SQS refused the creation or the name already has different attributes.", True),
        BranchDefinition(INVALID_RESPONSE, "SQS returned an invalid queue URL.", True),
        BranchDefinition(DEFECT, "Queue name, attributes, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_QUEUE_URL_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_QUEUE_URL_OPERATION_ID),
    (
        BranchDefinition(FOUND, "SQS returned the queue URL.", False),
        BranchDefinition(MISSING, "The queue does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "SQS refused the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "SQS returned an invalid queue URL.", True),
        BranchDefinition(DEFECT, "Queue name or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_QUEUE_ATTRIBUTES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_QUEUE_ATTRIBUTES_OPERATION_ID),
    (
        BranchDefinition(FOUND, "SQS returned queue attributes.", False),
        BranchDefinition(MISSING, "The queue does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "SQS refused the read.", True),
        BranchDefinition(INVALID_RESPONSE, "SQS returned invalid attributes.", True),
        BranchDefinition(DEFECT, "Queue URL or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SET_QUEUE_ATTRIBUTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SET_QUEUE_ATTRIBUTE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "SQS accepted the new setting.", False),
        BranchDefinition(PROVIDER_REJECTED, "SQS refused the setting.", True),
        BranchDefinition(DEFECT, "Queue URL, setting, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_QUEUE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_QUEUE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "SQS accepted queue deletion.", False),
        BranchDefinition(PROVIDER_REJECTED, "SQS refused queue deletion.", True),
        BranchDefinition(DEFECT, "Queue URL or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
