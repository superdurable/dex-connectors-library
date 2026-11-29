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

CONNECTOR_ID = "resend"
PROVIDER = "resend"
SEND_EMAIL_OPERATION_ID = "sendEmail"
GET_EMAIL_OPERATION_ID = "getEmail"
LIST_EMAILS_OPERATION_ID = "listEmails"
GET_TOPIC_OPERATION_ID = "getTopic"
LIST_TOPICS_OPERATION_ID = "listTopics"
LIST_EMAIL_ATTACHMENTS_OPERATION_ID = "listEmailAttachments"
GET_EMAIL_ATTACHMENT_OPERATION_ID = "getEmailAttachment"
LIST_RECEIVED_EMAILS_OPERATION_ID = "listReceivedEmails"
GET_RECEIVED_EMAIL_OPERATION_ID = "getReceivedEmail"
LIST_RECEIVED_EMAIL_ATTACHMENTS_OPERATION_ID = "listReceivedEmailAttachments"
GET_RECEIVED_EMAIL_ATTACHMENT_OPERATION_ID = "getReceivedEmailAttachment"
GET_SEGMENT_OPERATION_ID = "getSegment"
LIST_SEGMENTS_OPERATION_ID = "listSegments"
LIST_SEGMENT_CONTACTS_OPERATION_ID = "listSegmentContacts"
LIST_CONTACT_SEGMENTS_OPERATION_ID = "listContactSegments"
GET_CONTACT_TOPICS_OPERATION_ID = "getContactTopics"
LIST_CONTACT_IMPORTS_OPERATION_ID = "listContactImports"
GET_CONTACT_IMPORT_OPERATION_ID = "getContactImport"
GET_BROADCAST_OPERATION_ID = "getBroadcast"
LIST_BROADCASTS_OPERATION_ID = "listBroadcasts"
LIST_BROADCAST_CLICKED_LINKS_OPERATION_ID = "listBroadcastClickedLinks"
GET_CONTACT_OPERATION_ID = "getContact"
LIST_CONTACTS_OPERATION_ID = "listContacts"
GET_DOMAIN_OPERATION_ID = "getDomain"
LIST_DOMAINS_OPERATION_ID = "listDomains"
LIST_LOGS_OPERATION_ID = "listLogs"
GET_LOG_OPERATION_ID = "getLog"
GET_TEMPLATE_OPERATION_ID = "getTemplate"
LIST_TEMPLATES_OPERATION_ID = "listTemplates"
LIST_SUPPRESSIONS_OPERATION_ID = "listSuppressions"
GET_SUPPRESSION_OPERATION_ID = "getSuppression"
GET_WEBHOOK_OPERATION_ID = "getWebhook"
LIST_WEBHOOKS_OPERATION_ID = "listWebhooks"
LIST_WEBHOOK_EVENTS_OPERATION_ID = "listWebhookEvents"
GET_WEBHOOK_EVENT_OPERATION_ID = "getWebhookEvent"
LIST_WEBHOOK_EVENT_ATTEMPTS_OPERATION_ID = "listWebhookEventAttempts"
GET_AUTOMATION_OPERATION_ID = "getAutomation"
LIST_AUTOMATIONS_OPERATION_ID = "listAutomations"
LIST_AUTOMATION_RUNS_OPERATION_ID = "listAutomationRuns"
GET_AUTOMATION_RUN_OPERATION_ID = "getAutomationRun"
GET_INBOX_OPERATION_ID = "getInbox"
LIST_INBOXES_OPERATION_ID = "listInboxes"
GET_INBOX_AGENT_OPERATION_ID = "getInboxAgent"
LIST_INBOX_LABELS_OPERATION_ID = "listInboxLabels"
GET_INBOX_THREAD_OPERATION_ID = "getInboxThread"
GET_DOMAIN_CLAIM_OPERATION_ID = "getDomainClaim"
LIST_INBOX_THREADS_OPERATION_ID = "listInboxThreads"
SEARCH_INBOX_THREADS_OPERATION_ID = "searchInboxThreads"
LIST_INBOX_THREAD_EMAILS_OPERATION_ID = "listInboxThreadEmails"
GET_INBOX_THREAD_EMAIL_OPERATION_ID = "getInboxThreadEmail"
LIST_INBOX_DRAFTS_OPERATION_ID = "listInboxDrafts"
GET_INBOX_DRAFT_OPERATION_ID = "getInboxDraft"
LIST_BROADCAST_RECIPIENTS_OPERATION_ID = "listBroadcastRecipients"
GET_CONTACT_PROPERTY_OPERATION_ID = "getContactProperty"
LIST_CONTACT_PROPERTIES_OPERATION_ID = "listContactProperties"
GET_EVENT_OPERATION_ID = "getEvent"
LIST_EVENTS_OPERATION_ID = "listEvents"
GET_USAGE_OPERATION_ID = "getUsage"
GET_EMAIL_METRICS_OPERATION_ID = "getEmailMetrics"
DELETE_CONTACT_OPERATION_ID = "deleteContact"
DELETE_DOMAIN_OPERATION_ID = "deleteDomain"
DELETE_TOPIC_OPERATION_ID = "deleteTopic"
DELETE_SEGMENT_OPERATION_ID = "deleteSegment"
DELETE_CONTACT_PROPERTY_OPERATION_ID = "deleteContactProperty"
DELETE_BROADCAST_OPERATION_ID = "deleteBroadcast"
DELETE_TEMPLATE_OPERATION_ID = "deleteTemplate"
DELETE_SUPPRESSION_OPERATION_ID = "deleteSuppression"
DELETE_WEBHOOK_OPERATION_ID = "deleteWebhook"
DELETE_EVENT_OPERATION_ID = "deleteEvent"
DELETE_AUTOMATION_OPERATION_ID = "deleteAutomation"
DELETE_INBOX_OPERATION_ID = "deleteInbox"
DELETE_INBOX_LABEL_OPERATION_ID = "deleteInboxLabel"
DELETE_INBOX_THREAD_OPERATION_ID = "deleteInboxThread"
DELETE_INBOX_DRAFT_OPERATION_ID = "deleteInboxDraft"
STOP_AUTOMATION_OPERATION_ID = "stopAutomation"
PUBLISH_TEMPLATE_OPERATION_ID = "publishTemplate"
CANCEL_BROADCAST_OPERATION_ID = "cancelBroadcast"
VERIFY_DOMAIN_OPERATION_ID = "verifyDomain"
CANCEL_SCHEDULED_EMAIL_OPERATION_ID = "cancelScheduledEmail"
VERIFY_DOMAIN_CLAIM_OPERATION_ID = "verifyDomainClaim"
ADD_CONTACT_TO_SEGMENT_OPERATION_ID = "addContactToSegment"
REMOVE_CONTACT_FROM_SEGMENT_OPERATION_ID = "removeContactFromSegment"
UPDATE_CONTACT_OPERATION_ID = "updateContact"
UPDATE_DOMAIN_OPERATION_ID = "updateDomain"
UPDATE_SEGMENT_OPERATION_ID = "updateSegment"
UPDATE_TOPIC_OPERATION_ID = "updateTopic"
UPDATE_INBOX_LABEL_OPERATION_ID = "updateInboxLabel"
UPDATE_INBOX_OPERATION_ID = "updateInbox"
UPDATE_INBOX_THREAD_OPERATION_ID = "updateInboxThread"
ADD_INBOX_THREAD_LABELS_OPERATION_ID = "addInboxThreadLabels"
SET_INBOX_THREAD_LABELS_OPERATION_ID = "setInboxThreadLabels"
REMOVE_INBOX_THREAD_LABEL_OPERATION_ID = "removeInboxThreadLabel"
UPDATE_INBOX_AGENT_OPERATION_ID = "updateInboxAgent"
UPDATE_BROADCAST_OPERATION_ID = "updateBroadcast"
UPDATE_WEBHOOK_OPERATION_ID = "updateWebhook"
UPDATE_INBOX_DRAFT_OPERATION_ID = "updateInboxDraft"
UPDATE_EVENT_OPERATION_ID = "updateEvent"
UPDATE_SCHEDULED_EMAIL_OPERATION_ID = "updateScheduledEmail"
UPDATE_CONTACT_PROPERTY_OPERATION_ID = "updateContactProperty"
UPDATE_CONTACT_TOPICS_OPERATION_ID = "updateContactTopics"
SEND_BATCH_EMAILS_OPERATION_ID = "sendBatchEmails"
UPDATE_TEMPLATE_OPERATION_ID = "updateTemplate"
UPDATE_AUTOMATION_OPERATION_ID = "updateAutomation"
BATCH_REMOVE_SUPPRESSIONS_OPERATION_ID = "batchRemoveSuppressions"
REPLY_INBOX_THREAD_EMAIL_OPERATION_ID = "replyInboxThreadEmail"
FORWARD_INBOX_THREAD_EMAIL_OPERATION_ID = "forwardInboxThreadEmail"
CREATE_INBOX_DRAFT_OPERATION_ID = "createInboxDraft"
SEND_INBOX_DRAFT_OPERATION_ID = "sendInboxDraft"
DUPLICATE_AUTOMATION_OPERATION_ID = "duplicateAutomation"
DUPLICATE_BROADCAST_OPERATION_ID = "duplicateBroadcast"
DUPLICATE_TEMPLATE_OPERATION_ID = "duplicateTemplate"
REPLAY_WEBHOOK_EVENT_OPERATION_ID = "replayWebhookEvent"
SEND_EVENT_OPERATION_ID = "sendEvent"
CREATE_CONTACT_OPERATION_ID = "createContact"
CREATE_INBOX_OPERATION_ID = "createInbox"
CREATE_SUPPRESSION_OPERATION_ID = "createSuppression"
BATCH_ADD_SUPPRESSIONS_OPERATION_ID = "batchAddSuppressions"
SEND_BROADCAST_OPERATION_ID = "sendBroadcast"
CREATE_DOMAIN_OPERATION_ID = "createDomain"
CREATE_DOMAIN_CLAIM_OPERATION_ID = "createDomainClaim"
CREATE_INBOX_LABEL_OPERATION_ID = "createInboxLabel"
CREATE_SEGMENT_OPERATION_ID = "createSegment"
CREATE_TOPIC_OPERATION_ID = "createTopic"
CREATE_CONTACT_PROPERTY_OPERATION_ID = "createContactProperty"
CREATE_WEBHOOK_OPERATION_ID = "createWebhook"
CREATE_EVENT_OPERATION_ID = "createEvent"
CREATE_BROADCAST_OPERATION_ID = "createBroadcast"
CREATE_TEMPLATE_OPERATION_ID = "createTemplate"
CREATE_AUTOMATION_OPERATION_ID = "createAutomation"
ADDED = "added"
CANCELLED = "cancelled"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
DUPLICATED = "duplicated"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
PUBLISHED = "published"
REMOVED = "removed"
REPLAYED = "replayed"
SENT = "sent"
STOPPED = "stopped"
UNCERTAIN = "uncertain"
UPDATED = "updated"
VERIFICATION_STARTED = "verificationStarted"

SEND_EMAIL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_EMAIL_OPERATION_ID),
    (
        BranchDefinition(SENT, "Resend returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "The provider definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Kept for compatibility and no longer selected: a malformed or oversized answer now retries, because the Idempotency-Key makes Resend replay the first send.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_EMAIL_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_EMAIL_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend returned the requested result.", False),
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

LIST_EMAILS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_EMAILS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend returned sent email references.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TOPIC_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TOPIC_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend found the topic.", False),
        BranchDefinition(NOT_FOUND, "The topic does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TOPICS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TOPICS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend listed the topic.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_EMAIL_ATTACHMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_EMAIL_ATTACHMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend returned the requested email information.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_EMAIL_ATTACHMENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_EMAIL_ATTACHMENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend returned the requested email information.", False),
        BranchDefinition(NOT_FOUND, "The resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_RECEIVED_EMAILS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_RECEIVED_EMAILS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend returned the requested email information.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_RECEIVED_EMAIL_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_RECEIVED_EMAIL_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend returned the requested email information.", False),
        BranchDefinition(NOT_FOUND, "The resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_RECEIVED_EMAIL_ATTACHMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_RECEIVED_EMAIL_ATTACHMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend returned the requested email information.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_RECEIVED_EMAIL_ATTACHMENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_RECEIVED_EMAIL_ATTACHMENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend returned the requested email information.", False),
        BranchDefinition(NOT_FOUND, "The resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SEGMENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SEGMENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend found the requested resource.", False),
        BranchDefinition(NOT_FOUND, "The segment does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SEGMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SEGMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend listed the requested resource.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SEGMENT_CONTACTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SEGMENT_CONTACTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend listed the requested resource.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTACT_SEGMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACT_SEGMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend listed the contact relation.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CONTACT_TOPICS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTACT_TOPICS_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend found the contact relation.", False),
        BranchDefinition(NOT_FOUND, "The contact relation does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTACT_IMPORTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACT_IMPORTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend returned contact import status.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CONTACT_IMPORT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTACT_IMPORT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend returned contact import status.", False),
        BranchDefinition(NOT_FOUND, "The import does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_BROADCAST_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_BROADCAST_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend found the broadcast.", False),
        BranchDefinition(NOT_FOUND, "The broadcast does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_BROADCASTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_BROADCASTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend listed the broadcast.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_BROADCAST_CLICKED_LINKS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_BROADCAST_CLICKED_LINKS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend listed the broadcast.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CONTACT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTACT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend returned the contact.", False),
        BranchDefinition(NOT_FOUND, "No contact has this ID or email.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTACTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend returned a contact page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_DOMAIN_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_DOMAIN_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend returned the domain.", False),
        BranchDefinition(NOT_FOUND, "No domain has this ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_DOMAINS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_DOMAINS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend returned a domain page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_LOGS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_LOGS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend returned a log page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_LOG_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_LOG_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend returned the log.", False),
        BranchDefinition(NOT_FOUND, "The log does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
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
        BranchDefinition(FOUND, "Resend completed the template request.", False),
        BranchDefinition(NOT_FOUND, "The template does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TEMPLATES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TEMPLATES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend completed the template request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SUPPRESSIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SUPPRESSIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend completed the suppression request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SUPPRESSION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SUPPRESSION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend completed the suppression request.", False),
        BranchDefinition(NOT_FOUND, "The suppression does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_WEBHOOK_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_WEBHOOK_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend completed the webhook request.", False),
        BranchDefinition(NOT_FOUND, "The webhook resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_WEBHOOKS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_WEBHOOKS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend completed the webhook request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_WEBHOOK_EVENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_WEBHOOK_EVENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend completed the webhook request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_WEBHOOK_EVENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_WEBHOOK_EVENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend completed the webhook request.", False),
        BranchDefinition(NOT_FOUND, "The webhook resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_WEBHOOK_EVENT_ATTEMPTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_WEBHOOK_EVENT_ATTEMPTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend completed the webhook request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_AUTOMATION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_AUTOMATION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend completed the automation request.", False),
        BranchDefinition(NOT_FOUND, "The automation resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_AUTOMATIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_AUTOMATIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend completed the automation request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_AUTOMATION_RUNS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_AUTOMATION_RUNS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend completed the automation request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_AUTOMATION_RUN_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_AUTOMATION_RUN_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend completed the automation request.", False),
        BranchDefinition(NOT_FOUND, "The automation resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_INBOX_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_INBOX_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend completed the inbox request.", False),
        BranchDefinition(NOT_FOUND, "The inbox does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_INBOXES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INBOXES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend completed the inbox request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_INBOX_AGENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_INBOX_AGENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend returned the agent settings.", False),
        BranchDefinition(NOT_FOUND, "The inbox does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_INBOX_LABELS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INBOX_LABELS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend listed the inbox labels.", False),
        BranchDefinition(NOT_FOUND, "The inbox does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_INBOX_THREAD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_INBOX_THREAD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend completed the request.", False),
        BranchDefinition(NOT_FOUND, "The inbox resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_DOMAIN_CLAIM_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_DOMAIN_CLAIM_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend completed the claim request.", False),
        BranchDefinition(NOT_FOUND, "The claim does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_INBOX_THREADS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INBOX_THREADS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend completed the request.", False),
        BranchDefinition(NOT_FOUND, "The inbox resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_INBOX_THREADS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_INBOX_THREADS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend completed the request.", False),
        BranchDefinition(NOT_FOUND, "The inbox resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_INBOX_THREAD_EMAILS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INBOX_THREAD_EMAILS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend completed the request.", False),
        BranchDefinition(NOT_FOUND, "The inbox resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_INBOX_THREAD_EMAIL_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_INBOX_THREAD_EMAIL_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend completed the request.", False),
        BranchDefinition(NOT_FOUND, "The inbox resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_INBOX_DRAFTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INBOX_DRAFTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend completed the draft request.", False),
        BranchDefinition(NOT_FOUND, "The draft resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_INBOX_DRAFT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_INBOX_DRAFT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend completed the draft request.", False),
        BranchDefinition(NOT_FOUND, "The draft resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_BROADCAST_RECIPIENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_BROADCAST_RECIPIENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend listed the broadcast.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CONTACT_PROPERTY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTACT_PROPERTY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend found the contact property.", False),
        BranchDefinition(NOT_FOUND, "The property does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTACT_PROPERTIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACT_PROPERTIES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend listed the contact property.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_EVENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_EVENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend completed the event request.", False),
        BranchDefinition(NOT_FOUND, "The event does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_EVENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_EVENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Resend completed the event request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_USAGE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_USAGE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend returned current usage.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_EMAIL_METRICS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_EMAIL_METRICS_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Resend returned the requested email information.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Resend deleted the contact.", False),
        BranchDefinition(NOT_FOUND, "The contact does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_DOMAIN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_DOMAIN_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Resend deleted the domain.", False),
        BranchDefinition(NOT_FOUND, "The domain does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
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
        BranchDefinition(DELETED, "Resend deleted the topic.", False),
        BranchDefinition(NOT_FOUND, "The topic does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_SEGMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_SEGMENT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Resend deleted the requested resource.", False),
        BranchDefinition(NOT_FOUND, "The segment does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CONTACT_PROPERTY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CONTACT_PROPERTY_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Resend deleted the contact property.", False),
        BranchDefinition(NOT_FOUND, "The property does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_BROADCAST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_BROADCAST_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Resend deleted the broadcast.", False),
        BranchDefinition(NOT_FOUND, "The broadcast does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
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
        BranchDefinition(DELETED, "Resend completed the template request.", False),
        BranchDefinition(NOT_FOUND, "The template does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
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
        BranchDefinition(DELETED, "Resend completed the suppression request.", False),
        BranchDefinition(NOT_FOUND, "The suppression does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_WEBHOOK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_WEBHOOK_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Resend completed the webhook request.", False),
        BranchDefinition(NOT_FOUND, "The webhook resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_EVENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_EVENT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Resend completed the event request.", False),
        BranchDefinition(NOT_FOUND, "The event does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_AUTOMATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_AUTOMATION_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Resend completed the automation request.", False),
        BranchDefinition(NOT_FOUND, "The automation resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_INBOX_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_INBOX_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Resend completed the inbox request.", False),
        BranchDefinition(NOT_FOUND, "The inbox does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_INBOX_LABEL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_INBOX_LABEL_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Resend deleted the label.", False),
        BranchDefinition(NOT_FOUND, "The label does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_INBOX_THREAD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_INBOX_THREAD_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Resend completed the request.", False),
        BranchDefinition(NOT_FOUND, "The inbox resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_INBOX_DRAFT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_INBOX_DRAFT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Resend completed the draft request.", False),
        BranchDefinition(NOT_FOUND, "The draft resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

STOP_AUTOMATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, STOP_AUTOMATION_OPERATION_ID),
    (
        BranchDefinition(STOPPED, "Resend completed the automation request.", False),
        BranchDefinition(NOT_FOUND, "The automation resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

PUBLISH_TEMPLATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PUBLISH_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(PUBLISHED, "Resend completed the template request.", False),
        BranchDefinition(NOT_FOUND, "The template does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CANCEL_BROADCAST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CANCEL_BROADCAST_OPERATION_ID),
    (
        BranchDefinition(CANCELLED, "Resend cancelled the broadcast.", False),
        BranchDefinition(NOT_FOUND, "The broadcast does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

VERIFY_DOMAIN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, VERIFY_DOMAIN_OPERATION_ID),
    (
        BranchDefinition(VERIFICATION_STARTED, "Resend started or confirmed verification.", False),
        BranchDefinition(NOT_FOUND, "The domain does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected verification.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CANCEL_SCHEDULED_EMAIL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CANCEL_SCHEDULED_EMAIL_OPERATION_ID),
    (
        BranchDefinition(CANCELLED, "Resend cancelled the scheduled email.", False),
        BranchDefinition(NOT_FOUND, "The email does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected cancellation.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

VERIFY_DOMAIN_CLAIM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, VERIFY_DOMAIN_CLAIM_OPERATION_ID),
    (
        BranchDefinition(VERIFICATION_STARTED, "Resend completed the claim request.", False),
        BranchDefinition(NOT_FOUND, "The claim does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

ADD_CONTACT_TO_SEGMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ADD_CONTACT_TO_SEGMENT_OPERATION_ID),
    (
        BranchDefinition(ADDED, "Resend added the contact relation.", False),
        BranchDefinition(NOT_FOUND, "The contact relation does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REMOVE_CONTACT_FROM_SEGMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REMOVE_CONTACT_FROM_SEGMENT_OPERATION_ID),
    (
        BranchDefinition(REMOVED, "Resend removed the contact relation.", False),
        BranchDefinition(NOT_FOUND, "The contact relation does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend updated the contact.", False),
        BranchDefinition(NOT_FOUND, "The contact does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_DOMAIN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_DOMAIN_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend updated the domain.", False),
        BranchDefinition(NOT_FOUND, "The domain does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_SEGMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_SEGMENT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend updated the requested resource.", False),
        BranchDefinition(NOT_FOUND, "The segment does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_TOPIC_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_TOPIC_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend updated the topic.", False),
        BranchDefinition(NOT_FOUND, "The topic does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_INBOX_LABEL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_INBOX_LABEL_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend updated the label.", False),
        BranchDefinition(NOT_FOUND, "The label does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_INBOX_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_INBOX_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend completed the inbox request.", False),
        BranchDefinition(NOT_FOUND, "The inbox does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_INBOX_THREAD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_INBOX_THREAD_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend completed the request.", False),
        BranchDefinition(NOT_FOUND, "The inbox resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

ADD_INBOX_THREAD_LABELS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ADD_INBOX_THREAD_LABELS_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend completed the request.", False),
        BranchDefinition(NOT_FOUND, "The inbox resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SET_INBOX_THREAD_LABELS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SET_INBOX_THREAD_LABELS_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend completed the request.", False),
        BranchDefinition(NOT_FOUND, "The inbox resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REMOVE_INBOX_THREAD_LABEL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REMOVE_INBOX_THREAD_LABEL_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend completed the request.", False),
        BranchDefinition(NOT_FOUND, "The inbox resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_INBOX_AGENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_INBOX_AGENT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend updated agent settings.", False),
        BranchDefinition(NOT_FOUND, "The inbox does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_BROADCAST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_BROADCAST_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend updated the broadcast.", False),
        BranchDefinition(NOT_FOUND, "The broadcast does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_WEBHOOK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_WEBHOOK_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend completed the webhook request.", False),
        BranchDefinition(NOT_FOUND, "The webhook resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_INBOX_DRAFT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_INBOX_DRAFT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend completed the draft request.", False),
        BranchDefinition(NOT_FOUND, "The draft resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_EVENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_EVENT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend completed the event request.", False),
        BranchDefinition(NOT_FOUND, "The event does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_SCHEDULED_EMAIL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_SCHEDULED_EMAIL_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend updated the scheduled email.", False),
        BranchDefinition(NOT_FOUND, "The email does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_CONTACT_PROPERTY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CONTACT_PROPERTY_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend updated the contact property.", False),
        BranchDefinition(NOT_FOUND, "The property does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_CONTACT_TOPICS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CONTACT_TOPICS_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend updated the contact relation.", False),
        BranchDefinition(NOT_FOUND, "The contact relation does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEND_BATCH_EMAILS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_BATCH_EMAILS_OPERATION_ID),
    (
        BranchDefinition(SENT, "Resend accepted the batch.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the batch.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_TEMPLATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend completed the template request.", False),
        BranchDefinition(NOT_FOUND, "The template does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_AUTOMATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_AUTOMATION_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Resend completed the automation request.", False),
        BranchDefinition(NOT_FOUND, "The automation resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

BATCH_REMOVE_SUPPRESSIONS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, BATCH_REMOVE_SUPPRESSIONS_OPERATION_ID),
    (
        BranchDefinition(REMOVED, "Resend completed the suppression request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REPLY_INBOX_THREAD_EMAIL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REPLY_INBOX_THREAD_EMAIL_OPERATION_ID),
    (
        BranchDefinition(SENT, "Resend completed the request.", False),
        BranchDefinition(NOT_FOUND, "The inbox resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

FORWARD_INBOX_THREAD_EMAIL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, FORWARD_INBOX_THREAD_EMAIL_OPERATION_ID),
    (
        BranchDefinition(SENT, "Resend completed the request.", False),
        BranchDefinition(NOT_FOUND, "The inbox resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_INBOX_DRAFT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_INBOX_DRAFT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Resend completed the draft request.", False),
        BranchDefinition(NOT_FOUND, "The draft resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEND_INBOX_DRAFT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_INBOX_DRAFT_OPERATION_ID),
    (
        BranchDefinition(SENT, "Resend completed the draft request.", False),
        BranchDefinition(NOT_FOUND, "The draft resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Resend returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DUPLICATE_AUTOMATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DUPLICATE_AUTOMATION_OPERATION_ID),
    (
        BranchDefinition(DUPLICATED, "Resend completed the automation request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Bounded sends ended without confirming the request.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

DUPLICATE_BROADCAST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DUPLICATE_BROADCAST_OPERATION_ID),
    (
        BranchDefinition(DUPLICATED, "Resend duplicated the broadcast.", False),
        BranchDefinition(UNCERTAIN, "Resend may have duplicated the broadcast but read-back could not confirm it after the send cap.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

DUPLICATE_TEMPLATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DUPLICATE_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(DUPLICATED, "Resend completed the template request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Bounded sends ended without confirming the new draft.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

REPLAY_WEBHOOK_EVENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REPLAY_WEBHOOK_EVENT_OPERATION_ID),
    (
        BranchDefinition(REPLAYED, "Resend completed the webhook request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Bounded sends ended without confirming the request.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_EVENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_EVENT_OPERATION_ID),
    (
        BranchDefinition(SENT, "Resend completed the event request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Bounded sends ended without confirming the request.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Resend created or confirmed the contact.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected creation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached without confirming creation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_INBOX_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_INBOX_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Resend completed the inbox request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Bounded sends ended without confirming the request.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_SUPPRESSION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SUPPRESSION_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Resend completed the suppression request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Bounded sends ended without confirming suppression.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

BATCH_ADD_SUPPRESSIONS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, BATCH_ADD_SUPPRESSIONS_OPERATION_ID),
    (
        BranchDefinition(ADDED, "Resend completed the suppression request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Bounded sends ended without confirming suppression.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_BROADCAST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_BROADCAST_OPERATION_ID),
    (
        BranchDefinition(SENT, "Resend sent the broadcast.", False),
        BranchDefinition(NOT_FOUND, "The broadcast does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Retained for existing broadcast Flows.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
        BranchDefinition(UNCERTAIN, "The send may have reached Resend and cannot be attributed to this request.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_DOMAIN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_DOMAIN_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Resend created or confirmed the domain.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected creation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached without confirming creation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_DOMAIN_CLAIM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_DOMAIN_CLAIM_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Resend completed the claim request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Bounded sends ended without confirming the claim.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_INBOX_LABEL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_INBOX_LABEL_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Resend created the label.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Bounded sends ended without confirming creation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_SEGMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SEGMENT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Resend created the requested resource.", False),
        BranchDefinition(UNCERTAIN, "Resend may have created the segment but read-back could not confirm it after the send cap.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_TOPIC_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TOPIC_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Resend created the topic.", False),
        BranchDefinition(UNCERTAIN, "Resend may have created the topic but read-back could not confirm it after the send cap.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_CONTACT_PROPERTY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CONTACT_PROPERTY_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Resend created the contact property.", False),
        BranchDefinition(UNCERTAIN, "Resend may have created the property but read-back could not confirm it after the send cap.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_WEBHOOK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_WEBHOOK_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Resend completed the webhook request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Bounded sends ended without confirming the request.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_EVENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_EVENT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Resend completed the event request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Bounded sends ended without confirming the request.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_BROADCAST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_BROADCAST_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Resend created the broadcast.", False),
        BranchDefinition(UNCERTAIN, "Resend may have created the broadcast but read-back could not confirm it after the send cap.", True),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_TEMPLATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Resend completed the template request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Bounded sends ended without confirming the new draft.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_AUTOMATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_AUTOMATION_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Resend completed the automation request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Resend definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Bounded sends ended without confirming the request.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
