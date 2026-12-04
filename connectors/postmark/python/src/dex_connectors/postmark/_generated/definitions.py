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

CONNECTOR_ID = "postmark"
PROVIDER = "postmark"
LIST_OUTBOUND_MESSAGES_OPERATION_ID = "listOutboundMessages"
GET_MESSAGE_DETAILS_OPERATION_ID = "getMessageDetails"
SEND_EMAIL_OPERATION_ID = "sendEmail"
LIST_TEMPLATES_OPERATION_ID = "listTemplates"
GET_TEMPLATE_OPERATION_ID = "getTemplate"
CREATE_TEMPLATE_OPERATION_ID = "createTemplate"
UPDATE_TEMPLATE_OPERATION_ID = "updateTemplate"
DELETE_TEMPLATE_OPERATION_ID = "deleteTemplate"
LIST_BOUNCES_OPERATION_ID = "listBounces"
GET_BOUNCE_OPERATION_ID = "getBounce"
ACTIVATE_BOUNCE_OPERATION_ID = "activateBounce"
LIST_SUPPRESSIONS_OPERATION_ID = "listSuppressions"
CREATE_SUPPRESSION_OPERATION_ID = "createSuppression"
DELETE_SUPPRESSION_OPERATION_ID = "deleteSuppression"
SEND_EMAIL_WITH_TEMPLATE_OPERATION_ID = "sendEmailWithTemplate"
LIST_INBOUND_MESSAGES_OPERATION_ID = "listInboundMessages"
GET_INBOUND_MESSAGE_DETAILS_OPERATION_ID = "getInboundMessageDetails"
BYPASS_INBOUND_MESSAGE_OPERATION_ID = "bypassInboundMessage"
RETRY_INBOUND_MESSAGE_OPERATION_ID = "retryInboundMessage"
ACTIVATED = "activated"
BYPASSED = "bypassed"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
RETRIED = "retried"
SENT = "sent"
SUPPRESSED = "suppressed"
UNCERTAIN = "uncertain"
UPDATED = "updated"

LIST_OUTBOUND_MESSAGES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_OUTBOUND_MESSAGES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Postmark returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "The provider definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_MESSAGE_DETAILS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_MESSAGE_DETAILS_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Postmark returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The requested resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEND_EMAIL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_EMAIL_OPERATION_ID),
    (
        BranchDefinition(SENT, "Postmark accepted the email.", False),
        BranchDefinition(PROVIDER_REJECTED, "Postmark definitively refused the email.", True),
        BranchDefinition(UNCERTAIN, "The capped send could not be confirmed from Postmark activity.", True),
        BranchDefinition(DEFECT, "Local email input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

LIST_TEMPLATES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TEMPLATES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ListTemplates listed outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "ListTemplates providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "ListTemplates invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "ListTemplates defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TEMPLATE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "GetTemplate found outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "GetTemplate providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "GetTemplate invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "GetTemplate defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_TEMPLATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "CreateTemplate created outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "CreateTemplate providerRejected outcome.", True),
        BranchDefinition(UNCERTAIN, "CreateTemplate uncertain outcome.", True),
        BranchDefinition(DEFECT, "CreateTemplate defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_TEMPLATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "UpdateTemplate updated outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "UpdateTemplate providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "UpdateTemplate invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "UpdateTemplate defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_TEMPLATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "DeleteTemplate deleted outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "DeleteTemplate providerRejected outcome.", True),
        BranchDefinition(DEFECT, "DeleteTemplate defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_BOUNCES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_BOUNCES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Postmark returned the requested bounce outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Postmark providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "Postmark invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "Postmark defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_BOUNCE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_BOUNCE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Postmark returned the requested bounce outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Postmark providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "Postmark invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "Postmark defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

ACTIVATE_BOUNCE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ACTIVATE_BOUNCE_OPERATION_ID),
    (
        BranchDefinition(ACTIVATED, "Postmark returned the requested bounce outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Postmark providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "Postmark invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "Postmark defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_SUPPRESSIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SUPPRESSIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Postmark confirmed the suppression outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Postmark providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "Postmark invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "Postmark defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_SUPPRESSION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SUPPRESSION_OPERATION_ID),
    (
        BranchDefinition(SUPPRESSED, "Postmark confirmed the suppression outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Postmark providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "Postmark invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "Postmark defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_SUPPRESSION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_SUPPRESSION_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Postmark confirmed the suppression outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Postmark providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "Postmark invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "Postmark defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEND_EMAIL_WITH_TEMPLATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_EMAIL_WITH_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(SENT, "Postmark accepted the templated email.", False),
        BranchDefinition(PROVIDER_REJECTED, "Postmark definitively refused the templated email.", True),
        BranchDefinition(UNCERTAIN, "The capped send could not be confirmed from outbound activity.", True),
        BranchDefinition(DEFECT, "Local template input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

LIST_INBOUND_MESSAGES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INBOUND_MESSAGES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Postmark returned the requested inbound outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Postmark providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "Postmark invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "Postmark defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_INBOUND_MESSAGE_DETAILS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_INBOUND_MESSAGE_DETAILS_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Postmark returned the requested inbound outcome.", False),
        BranchDefinition(NOT_FOUND, "Postmark notFound outcome.", True),
        BranchDefinition(PROVIDER_REJECTED, "Postmark providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "Postmark invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "Postmark defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

BYPASS_INBOUND_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, BYPASS_INBOUND_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(BYPASSED, "Postmark returned the requested inbound outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Postmark providerRejected outcome.", True),
        BranchDefinition(UNCERTAIN, "Postmark uncertain outcome.", True),
        BranchDefinition(DEFECT, "Postmark defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

RETRY_INBOUND_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, RETRY_INBOUND_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(RETRIED, "Postmark returned the requested inbound outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Postmark providerRejected outcome.", True),
        BranchDefinition(UNCERTAIN, "Postmark uncertain outcome.", True),
        BranchDefinition(DEFECT, "Postmark defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
