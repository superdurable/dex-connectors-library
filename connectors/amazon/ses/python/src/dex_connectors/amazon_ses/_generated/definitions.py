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

CONNECTOR_ID = "amazon-ses"
PROVIDER = "amazon-ses"
CREATE_EMAIL_IDENTITY_OPERATION_ID = "createEmailIdentity"
GET_EMAIL_IDENTITY_OPERATION_ID = "getEmailIdentity"
LIST_EMAIL_IDENTITIES_OPERATION_ID = "listEmailIdentities"
DELETE_EMAIL_IDENTITY_OPERATION_ID = "deleteEmailIdentity"
SEND_EMAIL_OPERATION_ID = "sendEmail"
CREATE_EMAIL_TEMPLATE_OPERATION_ID = "createEmailTemplate"
GET_EMAIL_TEMPLATE_OPERATION_ID = "getEmailTemplate"
LIST_EMAIL_TEMPLATES_OPERATION_ID = "listEmailTemplates"
UPDATE_EMAIL_TEMPLATE_OPERATION_ID = "updateEmailTemplate"
DELETE_EMAIL_TEMPLATE_OPERATION_ID = "deleteEmailTemplate"
SEND_TEMPLATED_EMAIL_OPERATION_ID = "sendTemplatedEmail"
CREATE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_OPERATION_ID = "createCustomVerificationEmailTemplate"
GET_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_OPERATION_ID = "getCustomVerificationEmailTemplate"
LIST_CUSTOM_VERIFICATION_EMAIL_TEMPLATES_OPERATION_ID = "listCustomVerificationEmailTemplates"
UPDATE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_OPERATION_ID = "updateCustomVerificationEmailTemplate"
DELETE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_OPERATION_ID = "deleteCustomVerificationEmailTemplate"
SEND_CUSTOM_VERIFICATION_EMAIL_OPERATION_ID = "sendCustomVerificationEmail"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
MISSING = "missing"
PAGE = "page"
PROVIDER_REJECTED = "providerRejected"
SENT = "sent"
UNCERTAIN = "uncertain"
UPDATED = "updated"

CREATE_EMAIL_IDENTITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_EMAIL_IDENTITY_OPERATION_ID),
    (
        BranchDefinition(CREATED, "SES accepted the identity for verification.", False),
        BranchDefinition(PROVIDER_REJECTED, "SES conclusively rejected the identity creation.", True),
        BranchDefinition(UNCERTAIN, "SES may have created the identity but the capped sends could not confirm it.", True),
        BranchDefinition(DEFECT, "The identity or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

GET_EMAIL_IDENTITY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_EMAIL_IDENTITY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "AWS returned the identity verification status.", False),
        BranchDefinition(MISSING, "The identity does not exist in the selected Region.", True),
        BranchDefinition(PROVIDER_REJECTED, "AWS conclusively rejected the request or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "AWS returned malformed or oversized identity metadata.", True),
        BranchDefinition(DEFECT, "The identity, endpoint, Region, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_EMAIL_IDENTITIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_EMAIL_IDENTITIES_OPERATION_ID),
    (
        BranchDefinition(PAGE, "AWS returned a page of identities.", False),
        BranchDefinition(PROVIDER_REJECTED, "AWS conclusively rejected the listing.", True),
        BranchDefinition(INVALID_RESPONSE, "AWS returned malformed or oversized identity data.", True),
        BranchDefinition(DEFECT, "The page size or token is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_EMAIL_IDENTITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_EMAIL_IDENTITY_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The identity is absent after the deletion.", False),
        BranchDefinition(PROVIDER_REJECTED, "AWS conclusively rejected the deletion.", True),
        BranchDefinition(DEFECT, "The identity or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEND_EMAIL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_EMAIL_OPERATION_ID),
    (
        BranchDefinition(SENT, "SES accepted the message and returned its message ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "SES definitively rejected the sender, recipient, or content.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached without confirmation; a duplicate email may have been sent.", True),
        BranchDefinition(DEFECT, "The input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_EMAIL_TEMPLATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_EMAIL_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "SES accepted the template creation.", False),
        BranchDefinition(PROVIDER_REJECTED, "SES conclusively refused creation or the name has different content.", True),
        BranchDefinition(UNCERTAIN, "The template might exist but the capped sends could not confirm it.", True),
        BranchDefinition(DEFECT, "The template content or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

GET_EMAIL_TEMPLATE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_EMAIL_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "SES returned the complete template.", False),
        BranchDefinition(MISSING, "The template does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "SES conclusively refused the read.", True),
        BranchDefinition(INVALID_RESPONSE, "SES returned invalid or oversized template content.", True),
        BranchDefinition(DEFECT, "The name or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_EMAIL_TEMPLATES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_EMAIL_TEMPLATES_OPERATION_ID),
    (
        BranchDefinition(PAGE, "SES returned one page of template names.", False),
        BranchDefinition(PROVIDER_REJECTED, "SES conclusively refused the listing.", True),
        BranchDefinition(INVALID_RESPONSE, "SES returned invalid or oversized metadata.", True),
        BranchDefinition(DEFECT, "The page size or token is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_EMAIL_TEMPLATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_EMAIL_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "SES accepted the replacement.", False),
        BranchDefinition(PROVIDER_REJECTED, "SES conclusively refused the replacement.", True),
        BranchDefinition(DEFECT, "The name, content, or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_EMAIL_TEMPLATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_EMAIL_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The template is absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "SES conclusively refused deletion.", True),
        BranchDefinition(DEFECT, "The name or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEND_TEMPLATED_EMAIL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_TEMPLATED_EMAIL_OPERATION_ID),
    (
        BranchDefinition(SENT, "SES accepted the templated message.", False),
        BranchDefinition(PROVIDER_REJECTED, "SES conclusively refused the sender, template, or recipient.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached without confirmation.", True),
        BranchDefinition(DEFECT, "The sender, recipient, data, or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "SES accepted the template creation.", False),
        BranchDefinition(PROVIDER_REJECTED, "SES conclusively rejected creation or the name has different content.", True),
        BranchDefinition(UNCERTAIN, "Creation may have happened but could not be confirmed.", True),
        BranchDefinition(DEFECT, "The template content or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

GET_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "SES returned the verification template.", False),
        BranchDefinition(MISSING, "The verification template is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "SES refused the read.", True),
        BranchDefinition(INVALID_RESPONSE, "SES returned invalid template content.", True),
        BranchDefinition(DEFECT, "The name or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CUSTOM_VERIFICATION_EMAIL_TEMPLATES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CUSTOM_VERIFICATION_EMAIL_TEMPLATES_OPERATION_ID),
    (
        BranchDefinition(PAGE, "SES returned a page of verification templates.", False),
        BranchDefinition(PROVIDER_REJECTED, "SES refused the listing.", True),
        BranchDefinition(INVALID_RESPONSE, "SES returned invalid template metadata.", True),
        BranchDefinition(DEFECT, "The page size or token is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "SES accepted the absolute replacement.", False),
        BranchDefinition(PROVIDER_REJECTED, "SES refused the replacement.", True),
        BranchDefinition(DEFECT, "The template content or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The template is absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "SES refused the deletion.", True),
        BranchDefinition(DEFECT, "The template name or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEND_CUSTOM_VERIFICATION_EMAIL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_CUSTOM_VERIFICATION_EMAIL_OPERATION_ID),
    (
        BranchDefinition(SENT, "SES accepted the verification email.", False),
        BranchDefinition(PROVIDER_REJECTED, "SES refused the template or recipient.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached without confirmation.", True),
        BranchDefinition(DEFECT, "The template, recipient, or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
