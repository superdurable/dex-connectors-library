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

CONNECTOR_ID = "twilio-messaging"
PROVIDER = "twilio"
SEND_MESSAGE_OPERATION_ID = "sendMessage"
GET_MESSAGE_OPERATION_ID = "getMessage"
LIST_MESSAGES_OPERATION_ID = "listMessages"
DELETE_MESSAGE_OPERATION_ID = "deleteMessage"
REDACT_MESSAGE_OPERATION_ID = "redactMessage"
ACCEPTED = "accepted"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
REDACTED = "redacted"
UNCERTAIN = "uncertain"

SEND_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(ACCEPTED, "Twilio created the message and returned its SID; delivery status arrives later through getMessage.", False),
        BranchDefinition(PROVIDER_REJECTED, "Twilio conclusively rejected the message, such as an invalid To number, an unverified trial recipient, an unsubscribed recipient, or an unusable sender; nothing was sent.", True),
        BranchDefinition(UNCERTAIN, "Twilio may have created the message, but the send cap was reached, a saved SID could not be confirmed, a resend was refused or found invalid credentials, or Twilio accepted it without a usable message; check Twilio before sending again.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid before any send.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 5, timedelta(seconds=120)),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

GET_MESSAGE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The message exists and its current status was read.", False),
        BranchDefinition(NOT_FOUND, "The account has no message with that SID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Twilio conclusively rejected the message query.", True),
        BranchDefinition(INVALID_RESPONSE, "Twilio returned an invalid or oversized message response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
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
        BranchDefinition(LISTED, "Twilio returned the requested message page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Twilio definitively rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Twilio returned an invalid or oversized message page.", True),
        BranchDefinition(DEFECT, "The list filters or connection are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Twilio deleted the record or it was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Twilio definitively rejected the deletion.", True),
        BranchDefinition(DEFECT, "The message SID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REDACT_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REDACT_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(REDACTED, "Twilio erased the stored message body.", False),
        BranchDefinition(NOT_FOUND, "The message does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Twilio definitively rejected the redaction.", True),
        BranchDefinition(DEFECT, "The message SID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

MESSAGE_RECEIVED_TRIGGER_DEFINITION = TriggerDefinition(
    trigger=TriggerRef(connector_id=CONNECTOR_ID, trigger_name="messageReceived"),
    description="Receive each inbound SMS, MMS, or WhatsApp message to the account, or to one Twilio number, read by polling the Twilio Messages list; the first run records a baseline and delivers no existing messages.",
)
