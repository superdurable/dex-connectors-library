# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    MutationResult,
    MutationStep,
    MutationStepConfig,
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import AccountUsage, Automation, AutomationPage, AutomationReference, AutomationRun, AutomationRunPage, AutomationStatus, BatchAddSuppressionsInput, BatchRemoveSuppressionsInput, Broadcast, BroadcastClickedLinkPage, BroadcastPage, BroadcastRecipientPage, BroadcastReference, CancelBroadcastInput, CancelScheduledEmailInput, ChangeInboxThreadLabelsInput, Contact, ContactImport, ContactImportPage, ContactPage, ContactProperty, ContactPropertyPage, ContactPropertyReference, ContactReference, ContactSegmentInput, ContactSegmentReference, ContactTopicPage, CreateAutomationInput, CreateBroadcastInput, CreateContactInput, CreateContactPropertyInput, CreateDomainClaimInput, CreateDomainInput, CreateEventInput, CreateInboxDraftInput, CreateInboxInput, CreateInboxLabelInput, CreateSegmentInput, CreateSuppressionInput, CreateTemplateInput, CreateTopicInput, CreateWebhookInput, DeleteAutomationInput, DeleteBroadcastInput, DeleteContactInput, DeleteContactPropertyInput, DeleteDomainInput, DeleteEventInput, DeleteInboxDraftInput, DeleteInboxInput, DeleteInboxLabelInput, DeleteInboxThreadInput, DeleteSegmentInput, DeleteSuppressionInput, DeleteTemplateInput, DeleteTopicInput, DeleteWebhookInput, DeletedAutomation, DeletedBroadcast, DeletedContact, DeletedContactProperty, DeletedDomain, DeletedEvent, DeletedInbox, DeletedInboxDraft, DeletedInboxLabel, DeletedInboxThread, DeletedSegment, DeletedSuppression, DeletedTemplate, DeletedTopic, DeletedWebhook, Domain, DomainClaim, DomainPage, DomainReference, DuplicateAutomationInput, DuplicateBroadcastInput, DuplicateTemplateInput, Email, EmailAttachment, EmailAttachmentPage, EmailMetrics, EmailPage, EmailReference, Event, EventPage, EventReference, EventSendReference, ForwardInboxThreadEmailInput, GetAutomationInput, GetAutomationRunInput, GetBroadcastInput, GetContactImportInput, GetContactInput, GetContactPropertyInput, GetContactTopicsInput, GetDomainClaimInput, GetDomainInput, GetEmailAttachmentInput, GetEmailInput, GetEmailMetricsInput, GetEventInput, GetInboxAgentInput, GetInboxDraftInput, GetInboxInput, GetInboxThreadEmailInput, GetInboxThreadInput, GetLogInput, GetReceivedEmailAttachmentInput, GetReceivedEmailInput, GetSegmentInput, GetSuppressionInput, GetTemplateInput, GetTopicInput, GetUsageInput, GetWebhookEventInput, GetWebhookInput, Inbox, InboxAgentReference, InboxAgentSettings, InboxDraft, InboxDraftPage, InboxDraftReference, InboxLabelList, InboxLabelReference, InboxPage, InboxReference, InboxThreadEmail, InboxThreadEmailPage, InboxThreadLabelList, InboxThreadPage, InboxThreadReference, ListAutomationRunsInput, ListAutomationsInput, ListBroadcastClickedLinksInput, ListBroadcastRecipientsInput, ListBroadcastsInput, ListContactImportsInput, ListContactPropertiesInput, ListContactSegmentsInput, ListContactsInput, ListDomainsInput, ListEmailAttachmentsInput, ListEmailsInput, ListEventsInput, ListInboxDraftsInput, ListInboxLabelsInput, ListInboxThreadEmailsInput, ListInboxThreadsInput, ListInboxesInput, ListLogsInput, ListReceivedEmailAttachmentsInput, ListReceivedEmailsInput, ListSegmentContactsInput, ListSegmentsInput, ListSuppressionsInput, ListTemplatesInput, ListTopicsInput, ListWebhookEventAttemptsInput, ListWebhookEventsInput, ListWebhooksInput, PublishTemplateInput, ReceivedEmail, ReceivedEmailPage, RemoveInboxThreadLabelInput, RemovedContactSegment, RemovedSuppressionBatch, ReplayWebhookEventInput, ReplyInboxThreadEmailInput, RequestLog, RequestLogPage, SearchInboxThreadsInput, Segment, SegmentPage, SegmentReference, SendBatchEmailsInput, SendBroadcastInput, SendEmailInput, SendEventInput, SendInboxDraftInput, SentEmail, SentEmailPage, SentInboxDraft, SentInboxThreadEmail, StopAutomationInput, Suppression, SuppressionBatch, SuppressionPage, SuppressionReference, Template, TemplatePage, TemplateReference, Topic, TopicPage, TopicReference, UpdateAutomationInput, UpdateBroadcastInput, UpdateContactInput, UpdateContactPropertyInput, UpdateContactTopicsInput, UpdateDomainInput, UpdateEventInput, UpdateInboxAgentInput, UpdateInboxDraftInput, UpdateInboxInput, UpdateInboxLabelInput, UpdateInboxThreadInput, UpdateScheduledEmailInput, UpdateSegmentInput, UpdateTemplateInput, UpdateTopicInput, UpdateWebhookInput, UpdatedContactTopics, VerifyDomainClaimInput, VerifyDomainInput, Webhook, WebhookEvent, WebhookEventAttemptPage, WebhookEventPage, WebhookPage, WebhookReference

StepInput = TypeVar("StepInput")

def new_send_email_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendEmailInput],
    sent: dex.StepTarget[MutationResult[SentEmail]],
    provider_rejected: dex.StepTarget[MutationResult[SentEmail]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SentEmail]] | None = None,
    defect: dex.StepTarget[MutationResult[SentEmail]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentEmail]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendEmailInput, SentEmail]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_email"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_send_email_step, '__module__', 'dex_connectors.resend.steps')

def new_get_email_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetEmailInput],
    found: dex.StepTarget[QueryResult[Email]],
    not_found: dex.StepTarget[QueryResult[Email]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Email]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Email]] | None = None,
    defect: dex.StepTarget[QueryResult[Email]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Email]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetEmailInput, Email]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_email"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_email_step, '__module__', 'dex_connectors.resend.steps')

def new_list_emails_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListEmailsInput],
    listed: dex.StepTarget[QueryResult[EmailPage]],
    provider_rejected: dex.StepTarget[QueryResult[EmailPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EmailPage]] | None = None,
    defect: dex.StepTarget[QueryResult[EmailPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EmailPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListEmailsInput, EmailPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_emails"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_emails_step, '__module__', 'dex_connectors.resend.steps')

def new_get_topic_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTopicInput],
    found: dex.StepTarget[QueryResult[Topic]],
    not_found: dex.StepTarget[QueryResult[Topic]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Topic]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Topic]] | None = None,
    defect: dex.StepTarget[QueryResult[Topic]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Topic]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetTopicInput, Topic]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_topic"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_topic_step, '__module__', 'dex_connectors.resend.steps')

def new_list_topics_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTopicsInput],
    listed: dex.StepTarget[QueryResult[TopicPage]],
    provider_rejected: dex.StepTarget[QueryResult[TopicPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TopicPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TopicPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TopicPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTopicsInput, TopicPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_topics"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_topics_step, '__module__', 'dex_connectors.resend.steps')

def new_list_email_attachments_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListEmailAttachmentsInput],
    listed: dex.StepTarget[QueryResult[EmailAttachmentPage]],
    provider_rejected: dex.StepTarget[QueryResult[EmailAttachmentPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EmailAttachmentPage]] | None = None,
    defect: dex.StepTarget[QueryResult[EmailAttachmentPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EmailAttachmentPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListEmailAttachmentsInput, EmailAttachmentPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_email_attachments"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_email_attachments_step, '__module__', 'dex_connectors.resend.steps')

def new_get_email_attachment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetEmailAttachmentInput],
    found: dex.StepTarget[QueryResult[EmailAttachment]],
    not_found: dex.StepTarget[QueryResult[EmailAttachment]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[EmailAttachment]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EmailAttachment]] | None = None,
    defect: dex.StepTarget[QueryResult[EmailAttachment]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EmailAttachment]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetEmailAttachmentInput, EmailAttachment]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_email_attachment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_email_attachment_step, '__module__', 'dex_connectors.resend.steps')

def new_list_received_emails_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListReceivedEmailsInput],
    listed: dex.StepTarget[QueryResult[ReceivedEmailPage]],
    provider_rejected: dex.StepTarget[QueryResult[ReceivedEmailPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ReceivedEmailPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ReceivedEmailPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ReceivedEmailPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListReceivedEmailsInput, ReceivedEmailPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_received_emails"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_received_emails_step, '__module__', 'dex_connectors.resend.steps')

def new_get_received_email_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetReceivedEmailInput],
    found: dex.StepTarget[QueryResult[ReceivedEmail]],
    not_found: dex.StepTarget[QueryResult[ReceivedEmail]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ReceivedEmail]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ReceivedEmail]] | None = None,
    defect: dex.StepTarget[QueryResult[ReceivedEmail]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ReceivedEmail]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetReceivedEmailInput, ReceivedEmail]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_received_email"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_received_email_step, '__module__', 'dex_connectors.resend.steps')

def new_list_received_email_attachments_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListReceivedEmailAttachmentsInput],
    listed: dex.StepTarget[QueryResult[EmailAttachmentPage]],
    provider_rejected: dex.StepTarget[QueryResult[EmailAttachmentPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EmailAttachmentPage]] | None = None,
    defect: dex.StepTarget[QueryResult[EmailAttachmentPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EmailAttachmentPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListReceivedEmailAttachmentsInput, EmailAttachmentPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_received_email_attachments"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_received_email_attachments_step, '__module__', 'dex_connectors.resend.steps')

def new_get_received_email_attachment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetReceivedEmailAttachmentInput],
    found: dex.StepTarget[QueryResult[EmailAttachment]],
    not_found: dex.StepTarget[QueryResult[EmailAttachment]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[EmailAttachment]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EmailAttachment]] | None = None,
    defect: dex.StepTarget[QueryResult[EmailAttachment]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EmailAttachment]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetReceivedEmailAttachmentInput, EmailAttachment]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_received_email_attachment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_received_email_attachment_step, '__module__', 'dex_connectors.resend.steps')

def new_get_segment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSegmentInput],
    found: dex.StepTarget[QueryResult[Segment]],
    not_found: dex.StepTarget[QueryResult[Segment]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Segment]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Segment]] | None = None,
    defect: dex.StepTarget[QueryResult[Segment]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Segment]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSegmentInput, Segment]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_segment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_segment_step, '__module__', 'dex_connectors.resend.steps')

def new_list_segments_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSegmentsInput],
    listed: dex.StepTarget[QueryResult[SegmentPage]],
    provider_rejected: dex.StepTarget[QueryResult[SegmentPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SegmentPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SegmentPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SegmentPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSegmentsInput, SegmentPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_segments"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_segments_step, '__module__', 'dex_connectors.resend.steps')

def new_list_segment_contacts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSegmentContactsInput],
    listed: dex.StepTarget[QueryResult[ContactPage]],
    provider_rejected: dex.StepTarget[QueryResult[ContactPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSegmentContactsInput, ContactPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_segment_contacts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_segment_contacts_step, '__module__', 'dex_connectors.resend.steps')

def new_list_contact_segments_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListContactSegmentsInput],
    listed: dex.StepTarget[QueryResult[SegmentPage]],
    provider_rejected: dex.StepTarget[QueryResult[SegmentPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SegmentPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SegmentPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SegmentPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListContactSegmentsInput, SegmentPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_contact_segments"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_contact_segments_step, '__module__', 'dex_connectors.resend.steps')

def new_get_contact_topics_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetContactTopicsInput],
    found: dex.StepTarget[QueryResult[ContactTopicPage]],
    not_found: dex.StepTarget[QueryResult[ContactTopicPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ContactTopicPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactTopicPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactTopicPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactTopicPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetContactTopicsInput, ContactTopicPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_contact_topics"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_contact_topics_step, '__module__', 'dex_connectors.resend.steps')

def new_list_contact_imports_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListContactImportsInput],
    listed: dex.StepTarget[QueryResult[ContactImportPage]],
    provider_rejected: dex.StepTarget[QueryResult[ContactImportPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactImportPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactImportPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactImportPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListContactImportsInput, ContactImportPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_contact_imports"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_contact_imports_step, '__module__', 'dex_connectors.resend.steps')

def new_get_contact_import_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetContactImportInput],
    found: dex.StepTarget[QueryResult[ContactImport]],
    not_found: dex.StepTarget[QueryResult[ContactImport]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ContactImport]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactImport]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactImport]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactImport]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetContactImportInput, ContactImport]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_contact_import"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_contact_import_step, '__module__', 'dex_connectors.resend.steps')

def new_get_broadcast_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetBroadcastInput],
    found: dex.StepTarget[QueryResult[Broadcast]],
    not_found: dex.StepTarget[QueryResult[Broadcast]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Broadcast]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Broadcast]] | None = None,
    defect: dex.StepTarget[QueryResult[Broadcast]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Broadcast]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetBroadcastInput, Broadcast]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_broadcast"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_broadcast_step, '__module__', 'dex_connectors.resend.steps')

def new_list_broadcasts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListBroadcastsInput],
    listed: dex.StepTarget[QueryResult[BroadcastPage]],
    provider_rejected: dex.StepTarget[QueryResult[BroadcastPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BroadcastPage]] | None = None,
    defect: dex.StepTarget[QueryResult[BroadcastPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BroadcastPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListBroadcastsInput, BroadcastPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_broadcasts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_broadcasts_step, '__module__', 'dex_connectors.resend.steps')

def new_list_broadcast_clicked_links_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListBroadcastClickedLinksInput],
    listed: dex.StepTarget[QueryResult[BroadcastClickedLinkPage]],
    provider_rejected: dex.StepTarget[QueryResult[BroadcastClickedLinkPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BroadcastClickedLinkPage]] | None = None,
    defect: dex.StepTarget[QueryResult[BroadcastClickedLinkPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BroadcastClickedLinkPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListBroadcastClickedLinksInput, BroadcastClickedLinkPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_broadcast_clicked_links"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_broadcast_clicked_links_step, '__module__', 'dex_connectors.resend.steps')

def new_get_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetContactInput],
    found: dex.StepTarget[QueryResult[Contact]],
    not_found: dex.StepTarget[QueryResult[Contact]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Contact]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Contact]] | None = None,
    defect: dex.StepTarget[QueryResult[Contact]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Contact]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetContactInput, Contact]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_contact_step, '__module__', 'dex_connectors.resend.steps')

def new_list_contacts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListContactsInput],
    listed: dex.StepTarget[QueryResult[ContactPage]],
    provider_rejected: dex.StepTarget[QueryResult[ContactPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListContactsInput, ContactPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_contacts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_contacts_step, '__module__', 'dex_connectors.resend.steps')

def new_get_domain_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetDomainInput],
    found: dex.StepTarget[QueryResult[Domain]],
    not_found: dex.StepTarget[QueryResult[Domain]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Domain]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Domain]] | None = None,
    defect: dex.StepTarget[QueryResult[Domain]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Domain]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetDomainInput, Domain]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_domain"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_domain_step, '__module__', 'dex_connectors.resend.steps')

def new_list_domains_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListDomainsInput],
    listed: dex.StepTarget[QueryResult[DomainPage]],
    provider_rejected: dex.StepTarget[QueryResult[DomainPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DomainPage]] | None = None,
    defect: dex.StepTarget[QueryResult[DomainPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DomainPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListDomainsInput, DomainPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_domains"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_domains_step, '__module__', 'dex_connectors.resend.steps')

def new_list_logs_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListLogsInput],
    listed: dex.StepTarget[QueryResult[RequestLogPage]],
    provider_rejected: dex.StepTarget[QueryResult[RequestLogPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[RequestLogPage]] | None = None,
    defect: dex.StepTarget[QueryResult[RequestLogPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[RequestLogPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListLogsInput, RequestLogPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_logs"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_logs_step, '__module__', 'dex_connectors.resend.steps')

def new_get_log_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetLogInput],
    found: dex.StepTarget[QueryResult[RequestLog]],
    not_found: dex.StepTarget[QueryResult[RequestLog]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[RequestLog]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[RequestLog]] | None = None,
    defect: dex.StepTarget[QueryResult[RequestLog]] | None = None,
    result_attribute: dex.Attribute[QueryResult[RequestLog]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetLogInput, RequestLog]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_log"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_log_step, '__module__', 'dex_connectors.resend.steps')

def new_get_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTemplateInput],
    found: dex.StepTarget[QueryResult[Template]],
    not_found: dex.StepTarget[QueryResult[Template]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Template]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Template]] | None = None,
    defect: dex.StepTarget[QueryResult[Template]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Template]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetTemplateInput, Template]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_template_step, '__module__', 'dex_connectors.resend.steps')

def new_list_templates_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTemplatesInput],
    listed: dex.StepTarget[QueryResult[TemplatePage]],
    provider_rejected: dex.StepTarget[QueryResult[TemplatePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TemplatePage]] | None = None,
    defect: dex.StepTarget[QueryResult[TemplatePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TemplatePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTemplatesInput, TemplatePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_templates"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_templates_step, '__module__', 'dex_connectors.resend.steps')

def new_list_suppressions_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSuppressionsInput],
    listed: dex.StepTarget[QueryResult[SuppressionPage]],
    provider_rejected: dex.StepTarget[QueryResult[SuppressionPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SuppressionPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SuppressionPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SuppressionPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSuppressionsInput, SuppressionPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_suppressions"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_suppressions_step, '__module__', 'dex_connectors.resend.steps')

def new_get_suppression_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSuppressionInput],
    found: dex.StepTarget[QueryResult[Suppression]],
    not_found: dex.StepTarget[QueryResult[Suppression]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Suppression]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Suppression]] | None = None,
    defect: dex.StepTarget[QueryResult[Suppression]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Suppression]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSuppressionInput, Suppression]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_suppression"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_suppression_step, '__module__', 'dex_connectors.resend.steps')

def new_get_webhook_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetWebhookInput],
    found: dex.StepTarget[QueryResult[Webhook]],
    not_found: dex.StepTarget[QueryResult[Webhook]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Webhook]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Webhook]] | None = None,
    defect: dex.StepTarget[QueryResult[Webhook]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Webhook]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetWebhookInput, Webhook]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_webhook"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_webhook_step, '__module__', 'dex_connectors.resend.steps')

def new_list_webhooks_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListWebhooksInput],
    listed: dex.StepTarget[QueryResult[WebhookPage]],
    provider_rejected: dex.StepTarget[QueryResult[WebhookPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[WebhookPage]] | None = None,
    defect: dex.StepTarget[QueryResult[WebhookPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[WebhookPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListWebhooksInput, WebhookPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_webhooks"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_webhooks_step, '__module__', 'dex_connectors.resend.steps')

def new_list_webhook_events_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListWebhookEventsInput],
    listed: dex.StepTarget[QueryResult[WebhookEventPage]],
    provider_rejected: dex.StepTarget[QueryResult[WebhookEventPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[WebhookEventPage]] | None = None,
    defect: dex.StepTarget[QueryResult[WebhookEventPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[WebhookEventPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListWebhookEventsInput, WebhookEventPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_webhook_events"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_webhook_events_step, '__module__', 'dex_connectors.resend.steps')

def new_get_webhook_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetWebhookEventInput],
    found: dex.StepTarget[QueryResult[WebhookEvent]],
    not_found: dex.StepTarget[QueryResult[WebhookEvent]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[WebhookEvent]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[WebhookEvent]] | None = None,
    defect: dex.StepTarget[QueryResult[WebhookEvent]] | None = None,
    result_attribute: dex.Attribute[QueryResult[WebhookEvent]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetWebhookEventInput, WebhookEvent]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_webhook_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_webhook_event_step, '__module__', 'dex_connectors.resend.steps')

def new_list_webhook_event_attempts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListWebhookEventAttemptsInput],
    listed: dex.StepTarget[QueryResult[WebhookEventAttemptPage]],
    provider_rejected: dex.StepTarget[QueryResult[WebhookEventAttemptPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[WebhookEventAttemptPage]] | None = None,
    defect: dex.StepTarget[QueryResult[WebhookEventAttemptPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[WebhookEventAttemptPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListWebhookEventAttemptsInput, WebhookEventAttemptPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_webhook_event_attempts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_webhook_event_attempts_step, '__module__', 'dex_connectors.resend.steps')

def new_get_automation_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetAutomationInput],
    found: dex.StepTarget[QueryResult[Automation]],
    not_found: dex.StepTarget[QueryResult[Automation]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Automation]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Automation]] | None = None,
    defect: dex.StepTarget[QueryResult[Automation]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Automation]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetAutomationInput, Automation]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_automation"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_automation_step, '__module__', 'dex_connectors.resend.steps')

def new_list_automations_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAutomationsInput],
    listed: dex.StepTarget[QueryResult[AutomationPage]],
    provider_rejected: dex.StepTarget[QueryResult[AutomationPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AutomationPage]] | None = None,
    defect: dex.StepTarget[QueryResult[AutomationPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AutomationPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAutomationsInput, AutomationPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_automations"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_automations_step, '__module__', 'dex_connectors.resend.steps')

def new_list_automation_runs_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAutomationRunsInput],
    listed: dex.StepTarget[QueryResult[AutomationRunPage]],
    provider_rejected: dex.StepTarget[QueryResult[AutomationRunPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AutomationRunPage]] | None = None,
    defect: dex.StepTarget[QueryResult[AutomationRunPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AutomationRunPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAutomationRunsInput, AutomationRunPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_automation_runs"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_automation_runs_step, '__module__', 'dex_connectors.resend.steps')

def new_get_automation_run_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetAutomationRunInput],
    found: dex.StepTarget[QueryResult[AutomationRun]],
    not_found: dex.StepTarget[QueryResult[AutomationRun]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[AutomationRun]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AutomationRun]] | None = None,
    defect: dex.StepTarget[QueryResult[AutomationRun]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AutomationRun]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetAutomationRunInput, AutomationRun]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_automation_run"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_automation_run_step, '__module__', 'dex_connectors.resend.steps')

def new_get_inbox_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetInboxInput],
    found: dex.StepTarget[QueryResult[Inbox]],
    not_found: dex.StepTarget[QueryResult[Inbox]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Inbox]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Inbox]] | None = None,
    defect: dex.StepTarget[QueryResult[Inbox]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Inbox]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetInboxInput, Inbox]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_inbox"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_inbox_step, '__module__', 'dex_connectors.resend.steps')

def new_list_inboxes_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListInboxesInput],
    listed: dex.StepTarget[QueryResult[InboxPage]],
    provider_rejected: dex.StepTarget[QueryResult[InboxPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InboxPage]] | None = None,
    defect: dex.StepTarget[QueryResult[InboxPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InboxPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListInboxesInput, InboxPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_inboxes"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_inboxes_step, '__module__', 'dex_connectors.resend.steps')

def new_get_inbox_agent_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetInboxAgentInput],
    found: dex.StepTarget[QueryResult[InboxAgentSettings]],
    not_found: dex.StepTarget[QueryResult[InboxAgentSettings]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[InboxAgentSettings]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InboxAgentSettings]] | None = None,
    defect: dex.StepTarget[QueryResult[InboxAgentSettings]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InboxAgentSettings]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetInboxAgentInput, InboxAgentSettings]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_inbox_agent"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_inbox_agent_step, '__module__', 'dex_connectors.resend.steps')

def new_list_inbox_labels_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListInboxLabelsInput],
    listed: dex.StepTarget[QueryResult[InboxLabelList]],
    not_found: dex.StepTarget[QueryResult[InboxLabelList]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[InboxLabelList]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InboxLabelList]] | None = None,
    defect: dex.StepTarget[QueryResult[InboxLabelList]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InboxLabelList]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListInboxLabelsInput, InboxLabelList]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_inbox_labels"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_inbox_labels_step, '__module__', 'dex_connectors.resend.steps')

def new_get_inbox_thread_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetInboxThreadInput],
    found: dex.StepTarget[QueryResult[InboxThreadReference]],
    not_found: dex.StepTarget[QueryResult[InboxThreadReference]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[InboxThreadReference]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InboxThreadReference]] | None = None,
    defect: dex.StepTarget[QueryResult[InboxThreadReference]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InboxThreadReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetInboxThreadInput, InboxThreadReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_inbox_thread"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_inbox_thread_step, '__module__', 'dex_connectors.resend.steps')

def new_get_domain_claim_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetDomainClaimInput],
    found: dex.StepTarget[QueryResult[DomainClaim]],
    not_found: dex.StepTarget[QueryResult[DomainClaim]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[DomainClaim]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DomainClaim]] | None = None,
    defect: dex.StepTarget[QueryResult[DomainClaim]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DomainClaim]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetDomainClaimInput, DomainClaim]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_domain_claim"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_domain_claim_step, '__module__', 'dex_connectors.resend.steps')

def new_list_inbox_threads_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListInboxThreadsInput],
    listed: dex.StepTarget[QueryResult[InboxThreadPage]],
    not_found: dex.StepTarget[QueryResult[InboxThreadPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[InboxThreadPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InboxThreadPage]] | None = None,
    defect: dex.StepTarget[QueryResult[InboxThreadPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InboxThreadPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListInboxThreadsInput, InboxThreadPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_inbox_threads"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_inbox_threads_step, '__module__', 'dex_connectors.resend.steps')

def new_search_inbox_threads_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchInboxThreadsInput],
    listed: dex.StepTarget[QueryResult[InboxThreadPage]],
    not_found: dex.StepTarget[QueryResult[InboxThreadPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[InboxThreadPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InboxThreadPage]] | None = None,
    defect: dex.StepTarget[QueryResult[InboxThreadPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InboxThreadPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchInboxThreadsInput, InboxThreadPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "search_inbox_threads"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_inbox_threads_step, '__module__', 'dex_connectors.resend.steps')

def new_list_inbox_thread_emails_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListInboxThreadEmailsInput],
    listed: dex.StepTarget[QueryResult[InboxThreadEmailPage]],
    not_found: dex.StepTarget[QueryResult[InboxThreadEmailPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[InboxThreadEmailPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InboxThreadEmailPage]] | None = None,
    defect: dex.StepTarget[QueryResult[InboxThreadEmailPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InboxThreadEmailPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListInboxThreadEmailsInput, InboxThreadEmailPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_inbox_thread_emails"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_inbox_thread_emails_step, '__module__', 'dex_connectors.resend.steps')

def new_get_inbox_thread_email_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetInboxThreadEmailInput],
    found: dex.StepTarget[QueryResult[InboxThreadEmail]],
    not_found: dex.StepTarget[QueryResult[InboxThreadEmail]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[InboxThreadEmail]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InboxThreadEmail]] | None = None,
    defect: dex.StepTarget[QueryResult[InboxThreadEmail]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InboxThreadEmail]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetInboxThreadEmailInput, InboxThreadEmail]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_inbox_thread_email"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_inbox_thread_email_step, '__module__', 'dex_connectors.resend.steps')

def new_list_inbox_drafts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListInboxDraftsInput],
    listed: dex.StepTarget[QueryResult[InboxDraftPage]],
    not_found: dex.StepTarget[QueryResult[InboxDraftPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[InboxDraftPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InboxDraftPage]] | None = None,
    defect: dex.StepTarget[QueryResult[InboxDraftPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InboxDraftPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListInboxDraftsInput, InboxDraftPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_inbox_drafts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_inbox_drafts_step, '__module__', 'dex_connectors.resend.steps')

def new_get_inbox_draft_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetInboxDraftInput],
    found: dex.StepTarget[QueryResult[InboxDraft]],
    not_found: dex.StepTarget[QueryResult[InboxDraft]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[InboxDraft]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InboxDraft]] | None = None,
    defect: dex.StepTarget[QueryResult[InboxDraft]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InboxDraft]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetInboxDraftInput, InboxDraft]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_inbox_draft"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_inbox_draft_step, '__module__', 'dex_connectors.resend.steps')

def new_list_broadcast_recipients_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListBroadcastRecipientsInput],
    listed: dex.StepTarget[QueryResult[BroadcastRecipientPage]],
    provider_rejected: dex.StepTarget[QueryResult[BroadcastRecipientPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BroadcastRecipientPage]] | None = None,
    defect: dex.StepTarget[QueryResult[BroadcastRecipientPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BroadcastRecipientPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListBroadcastRecipientsInput, BroadcastRecipientPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_broadcast_recipients"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_broadcast_recipients_step, '__module__', 'dex_connectors.resend.steps')

def new_get_contact_property_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetContactPropertyInput],
    found: dex.StepTarget[QueryResult[ContactProperty]],
    not_found: dex.StepTarget[QueryResult[ContactProperty]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ContactProperty]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactProperty]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactProperty]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactProperty]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetContactPropertyInput, ContactProperty]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_contact_property"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_contact_property_step, '__module__', 'dex_connectors.resend.steps')

def new_list_contact_properties_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListContactPropertiesInput],
    listed: dex.StepTarget[QueryResult[ContactPropertyPage]],
    provider_rejected: dex.StepTarget[QueryResult[ContactPropertyPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactPropertyPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactPropertyPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactPropertyPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListContactPropertiesInput, ContactPropertyPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_contact_properties"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_contact_properties_step, '__module__', 'dex_connectors.resend.steps')

def new_get_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetEventInput],
    found: dex.StepTarget[QueryResult[Event]],
    not_found: dex.StepTarget[QueryResult[Event]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Event]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Event]] | None = None,
    defect: dex.StepTarget[QueryResult[Event]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Event]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetEventInput, Event]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_event_step, '__module__', 'dex_connectors.resend.steps')

def new_list_events_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListEventsInput],
    listed: dex.StepTarget[QueryResult[EventPage]],
    provider_rejected: dex.StepTarget[QueryResult[EventPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EventPage]] | None = None,
    defect: dex.StepTarget[QueryResult[EventPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EventPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListEventsInput, EventPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_events"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_events_step, '__module__', 'dex_connectors.resend.steps')

def new_get_usage_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetUsageInput],
    found: dex.StepTarget[QueryResult[AccountUsage]],
    provider_rejected: dex.StepTarget[QueryResult[AccountUsage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AccountUsage]] | None = None,
    defect: dex.StepTarget[QueryResult[AccountUsage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AccountUsage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetUsageInput, AccountUsage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_usage"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_usage_step, '__module__', 'dex_connectors.resend.steps')

def new_get_email_metrics_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetEmailMetricsInput],
    found: dex.StepTarget[QueryResult[EmailMetrics]],
    provider_rejected: dex.StepTarget[QueryResult[EmailMetrics]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EmailMetrics]] | None = None,
    defect: dex.StepTarget[QueryResult[EmailMetrics]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EmailMetrics]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetEmailMetricsInput, EmailMetrics]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_email_metrics"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_email_metrics_step, '__module__', 'dex_connectors.resend.steps')

def new_delete_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteContactInput],
    deleted: dex.StepTarget[MutationResult[DeletedContact]],
    not_found: dex.StepTarget[MutationResult[DeletedContact]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedContact]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedContact]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedContact]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedContact]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteContactInput, DeletedContact]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_contact_step, '__module__', 'dex_connectors.resend.steps')

def new_delete_domain_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteDomainInput],
    deleted: dex.StepTarget[MutationResult[DeletedDomain]],
    not_found: dex.StepTarget[MutationResult[DeletedDomain]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedDomain]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedDomain]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedDomain]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedDomain]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteDomainInput, DeletedDomain]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_domain"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_domain_step, '__module__', 'dex_connectors.resend.steps')

def new_delete_topic_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteTopicInput],
    deleted: dex.StepTarget[MutationResult[DeletedTopic]],
    not_found: dex.StepTarget[MutationResult[DeletedTopic]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedTopic]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedTopic]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedTopic]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedTopic]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteTopicInput, DeletedTopic]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_topic"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_topic_step, '__module__', 'dex_connectors.resend.steps')

def new_delete_segment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteSegmentInput],
    deleted: dex.StepTarget[MutationResult[DeletedSegment]],
    not_found: dex.StepTarget[MutationResult[DeletedSegment]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedSegment]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedSegment]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedSegment]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedSegment]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteSegmentInput, DeletedSegment]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_segment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_segment_step, '__module__', 'dex_connectors.resend.steps')

def new_delete_contact_property_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteContactPropertyInput],
    deleted: dex.StepTarget[MutationResult[DeletedContactProperty]],
    not_found: dex.StepTarget[MutationResult[DeletedContactProperty]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedContactProperty]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedContactProperty]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedContactProperty]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedContactProperty]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteContactPropertyInput, DeletedContactProperty]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_contact_property"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_contact_property_step, '__module__', 'dex_connectors.resend.steps')

def new_delete_broadcast_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteBroadcastInput],
    deleted: dex.StepTarget[MutationResult[DeletedBroadcast]],
    not_found: dex.StepTarget[MutationResult[DeletedBroadcast]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedBroadcast]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedBroadcast]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedBroadcast]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedBroadcast]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteBroadcastInput, DeletedBroadcast]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_broadcast"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_broadcast_step, '__module__', 'dex_connectors.resend.steps')

def new_delete_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteTemplateInput],
    deleted: dex.StepTarget[MutationResult[DeletedTemplate]],
    not_found: dex.StepTarget[MutationResult[DeletedTemplate]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedTemplate]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedTemplate]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedTemplate]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedTemplate]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteTemplateInput, DeletedTemplate]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_template_step, '__module__', 'dex_connectors.resend.steps')

def new_delete_suppression_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteSuppressionInput],
    deleted: dex.StepTarget[MutationResult[DeletedSuppression]],
    not_found: dex.StepTarget[MutationResult[DeletedSuppression]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedSuppression]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedSuppression]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedSuppression]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedSuppression]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteSuppressionInput, DeletedSuppression]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_suppression"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_suppression_step, '__module__', 'dex_connectors.resend.steps')

def new_delete_webhook_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteWebhookInput],
    deleted: dex.StepTarget[MutationResult[DeletedWebhook]],
    not_found: dex.StepTarget[MutationResult[DeletedWebhook]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedWebhook]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedWebhook]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedWebhook]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedWebhook]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteWebhookInput, DeletedWebhook]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_webhook"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_webhook_step, '__module__', 'dex_connectors.resend.steps')

def new_delete_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteEventInput],
    deleted: dex.StepTarget[MutationResult[DeletedEvent]],
    not_found: dex.StepTarget[MutationResult[DeletedEvent]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedEvent]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedEvent]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedEvent]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedEvent]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteEventInput, DeletedEvent]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_event_step, '__module__', 'dex_connectors.resend.steps')

def new_delete_automation_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteAutomationInput],
    deleted: dex.StepTarget[MutationResult[DeletedAutomation]],
    not_found: dex.StepTarget[MutationResult[DeletedAutomation]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedAutomation]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedAutomation]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedAutomation]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedAutomation]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteAutomationInput, DeletedAutomation]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_automation"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_automation_step, '__module__', 'dex_connectors.resend.steps')

def new_delete_inbox_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteInboxInput],
    deleted: dex.StepTarget[MutationResult[DeletedInbox]],
    not_found: dex.StepTarget[MutationResult[DeletedInbox]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedInbox]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedInbox]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedInbox]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedInbox]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteInboxInput, DeletedInbox]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_inbox"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_inbox_step, '__module__', 'dex_connectors.resend.steps')

def new_delete_inbox_label_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteInboxLabelInput],
    deleted: dex.StepTarget[MutationResult[DeletedInboxLabel]],
    not_found: dex.StepTarget[MutationResult[DeletedInboxLabel]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedInboxLabel]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedInboxLabel]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedInboxLabel]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedInboxLabel]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteInboxLabelInput, DeletedInboxLabel]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_inbox_label"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_inbox_label_step, '__module__', 'dex_connectors.resend.steps')

def new_delete_inbox_thread_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteInboxThreadInput],
    deleted: dex.StepTarget[MutationResult[DeletedInboxThread]],
    not_found: dex.StepTarget[MutationResult[DeletedInboxThread]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedInboxThread]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedInboxThread]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedInboxThread]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedInboxThread]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteInboxThreadInput, DeletedInboxThread]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_inbox_thread"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_inbox_thread_step, '__module__', 'dex_connectors.resend.steps')

def new_delete_inbox_draft_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteInboxDraftInput],
    deleted: dex.StepTarget[MutationResult[DeletedInboxDraft]],
    not_found: dex.StepTarget[MutationResult[DeletedInboxDraft]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedInboxDraft]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedInboxDraft]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedInboxDraft]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedInboxDraft]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteInboxDraftInput, DeletedInboxDraft]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_inbox_draft"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_inbox_draft_step, '__module__', 'dex_connectors.resend.steps')

def new_stop_automation_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], StopAutomationInput],
    stopped: dex.StepTarget[MutationResult[AutomationStatus]],
    not_found: dex.StepTarget[MutationResult[AutomationStatus]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[AutomationStatus]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AutomationStatus]] | None = None,
    defect: dex.StepTarget[MutationResult[AutomationStatus]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AutomationStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, StopAutomationInput, AutomationStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "stopped": stopped,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "stop_automation"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_stop_automation_step, '__module__', 'dex_connectors.resend.steps')

def new_publish_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PublishTemplateInput],
    published: dex.StepTarget[MutationResult[TemplateReference]],
    not_found: dex.StepTarget[MutationResult[TemplateReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TemplateReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[TemplateReference]] | None = None,
    defect: dex.StepTarget[MutationResult[TemplateReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TemplateReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PublishTemplateInput, TemplateReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "published": published,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "publish_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_publish_template_step, '__module__', 'dex_connectors.resend.steps')

def new_cancel_broadcast_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CancelBroadcastInput],
    cancelled: dex.StepTarget[MutationResult[BroadcastReference]],
    not_found: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    defect: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[BroadcastReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CancelBroadcastInput, BroadcastReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "cancelled": cancelled,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "cancel_broadcast"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_cancel_broadcast_step, '__module__', 'dex_connectors.resend.steps')

def new_verify_domain_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], VerifyDomainInput],
    verification_started: dex.StepTarget[MutationResult[DomainReference]],
    not_found: dex.StepTarget[MutationResult[DomainReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DomainReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DomainReference]] | None = None,
    defect: dex.StepTarget[MutationResult[DomainReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DomainReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, VerifyDomainInput, DomainReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "verificationStarted": verification_started,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "verify_domain"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_verify_domain_step, '__module__', 'dex_connectors.resend.steps')

def new_cancel_scheduled_email_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CancelScheduledEmailInput],
    cancelled: dex.StepTarget[MutationResult[EmailReference]],
    not_found: dex.StepTarget[MutationResult[EmailReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[EmailReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[EmailReference]] | None = None,
    defect: dex.StepTarget[MutationResult[EmailReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EmailReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CancelScheduledEmailInput, EmailReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "cancelled": cancelled,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "cancel_scheduled_email"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_cancel_scheduled_email_step, '__module__', 'dex_connectors.resend.steps')

def new_verify_domain_claim_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], VerifyDomainClaimInput],
    verification_started: dex.StepTarget[MutationResult[DomainClaim]],
    not_found: dex.StepTarget[MutationResult[DomainClaim]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DomainClaim]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DomainClaim]] | None = None,
    defect: dex.StepTarget[MutationResult[DomainClaim]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DomainClaim]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, VerifyDomainClaimInput, DomainClaim]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "verificationStarted": verification_started,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "verify_domain_claim"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_verify_domain_claim_step, '__module__', 'dex_connectors.resend.steps')

def new_add_contact_to_segment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ContactSegmentInput],
    added: dex.StepTarget[MutationResult[ContactSegmentReference]],
    not_found: dex.StepTarget[MutationResult[ContactSegmentReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContactSegmentReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ContactSegmentReference]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactSegmentReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactSegmentReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ContactSegmentInput, ContactSegmentReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "added": added,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "add_contact_to_segment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_add_contact_to_segment_step, '__module__', 'dex_connectors.resend.steps')

def new_remove_contact_from_segment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ContactSegmentInput],
    removed: dex.StepTarget[MutationResult[RemovedContactSegment]],
    not_found: dex.StepTarget[MutationResult[RemovedContactSegment]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[RemovedContactSegment]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[RemovedContactSegment]] | None = None,
    defect: dex.StepTarget[MutationResult[RemovedContactSegment]] | None = None,
    result_attribute: dex.Attribute[MutationResult[RemovedContactSegment]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ContactSegmentInput, RemovedContactSegment]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "removed": removed,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "remove_contact_from_segment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_remove_contact_from_segment_step, '__module__', 'dex_connectors.resend.steps')

def new_update_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateContactInput],
    updated: dex.StepTarget[MutationResult[ContactReference]],
    not_found: dex.StepTarget[MutationResult[ContactReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContactReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ContactReference]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateContactInput, ContactReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_contact_step, '__module__', 'dex_connectors.resend.steps')

def new_update_domain_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateDomainInput],
    updated: dex.StepTarget[MutationResult[DomainReference]],
    not_found: dex.StepTarget[MutationResult[DomainReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DomainReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DomainReference]] | None = None,
    defect: dex.StepTarget[MutationResult[DomainReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DomainReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateDomainInput, DomainReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_domain"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_domain_step, '__module__', 'dex_connectors.resend.steps')

def new_update_segment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateSegmentInput],
    updated: dex.StepTarget[MutationResult[SegmentReference]],
    not_found: dex.StepTarget[MutationResult[SegmentReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SegmentReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SegmentReference]] | None = None,
    defect: dex.StepTarget[MutationResult[SegmentReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SegmentReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateSegmentInput, SegmentReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_segment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_segment_step, '__module__', 'dex_connectors.resend.steps')

def new_update_topic_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateTopicInput],
    updated: dex.StepTarget[MutationResult[TopicReference]],
    not_found: dex.StepTarget[MutationResult[TopicReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TopicReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[TopicReference]] | None = None,
    defect: dex.StepTarget[MutationResult[TopicReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TopicReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateTopicInput, TopicReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_topic"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_topic_step, '__module__', 'dex_connectors.resend.steps')

def new_update_inbox_label_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateInboxLabelInput],
    updated: dex.StepTarget[MutationResult[InboxLabelReference]],
    not_found: dex.StepTarget[MutationResult[InboxLabelReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[InboxLabelReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[InboxLabelReference]] | None = None,
    defect: dex.StepTarget[MutationResult[InboxLabelReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[InboxLabelReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateInboxLabelInput, InboxLabelReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_inbox_label"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_inbox_label_step, '__module__', 'dex_connectors.resend.steps')

def new_update_inbox_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateInboxInput],
    updated: dex.StepTarget[MutationResult[InboxReference]],
    not_found: dex.StepTarget[MutationResult[InboxReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[InboxReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[InboxReference]] | None = None,
    defect: dex.StepTarget[MutationResult[InboxReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[InboxReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateInboxInput, InboxReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_inbox"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_inbox_step, '__module__', 'dex_connectors.resend.steps')

def new_update_inbox_thread_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateInboxThreadInput],
    updated: dex.StepTarget[MutationResult[InboxThreadReference]],
    not_found: dex.StepTarget[MutationResult[InboxThreadReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[InboxThreadReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[InboxThreadReference]] | None = None,
    defect: dex.StepTarget[MutationResult[InboxThreadReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[InboxThreadReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateInboxThreadInput, InboxThreadReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_inbox_thread"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_inbox_thread_step, '__module__', 'dex_connectors.resend.steps')

def new_add_inbox_thread_labels_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ChangeInboxThreadLabelsInput],
    updated: dex.StepTarget[MutationResult[InboxThreadLabelList]],
    not_found: dex.StepTarget[MutationResult[InboxThreadLabelList]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[InboxThreadLabelList]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[InboxThreadLabelList]] | None = None,
    defect: dex.StepTarget[MutationResult[InboxThreadLabelList]] | None = None,
    result_attribute: dex.Attribute[MutationResult[InboxThreadLabelList]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ChangeInboxThreadLabelsInput, InboxThreadLabelList]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "add_inbox_thread_labels"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_add_inbox_thread_labels_step, '__module__', 'dex_connectors.resend.steps')

def new_set_inbox_thread_labels_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ChangeInboxThreadLabelsInput],
    updated: dex.StepTarget[MutationResult[InboxThreadLabelList]],
    not_found: dex.StepTarget[MutationResult[InboxThreadLabelList]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[InboxThreadLabelList]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[InboxThreadLabelList]] | None = None,
    defect: dex.StepTarget[MutationResult[InboxThreadLabelList]] | None = None,
    result_attribute: dex.Attribute[MutationResult[InboxThreadLabelList]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ChangeInboxThreadLabelsInput, InboxThreadLabelList]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "set_inbox_thread_labels"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_set_inbox_thread_labels_step, '__module__', 'dex_connectors.resend.steps')

def new_remove_inbox_thread_label_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], RemoveInboxThreadLabelInput],
    updated: dex.StepTarget[MutationResult[InboxThreadLabelList]],
    not_found: dex.StepTarget[MutationResult[InboxThreadLabelList]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[InboxThreadLabelList]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[InboxThreadLabelList]] | None = None,
    defect: dex.StepTarget[MutationResult[InboxThreadLabelList]] | None = None,
    result_attribute: dex.Attribute[MutationResult[InboxThreadLabelList]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, RemoveInboxThreadLabelInput, InboxThreadLabelList]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "remove_inbox_thread_label"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_remove_inbox_thread_label_step, '__module__', 'dex_connectors.resend.steps')

def new_update_inbox_agent_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateInboxAgentInput],
    updated: dex.StepTarget[MutationResult[InboxAgentReference]],
    not_found: dex.StepTarget[MutationResult[InboxAgentReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[InboxAgentReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[InboxAgentReference]] | None = None,
    defect: dex.StepTarget[MutationResult[InboxAgentReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[InboxAgentReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateInboxAgentInput, InboxAgentReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_inbox_agent"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_inbox_agent_step, '__module__', 'dex_connectors.resend.steps')

def new_update_broadcast_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateBroadcastInput],
    updated: dex.StepTarget[MutationResult[BroadcastReference]],
    not_found: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    defect: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[BroadcastReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateBroadcastInput, BroadcastReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_broadcast"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_broadcast_step, '__module__', 'dex_connectors.resend.steps')

def new_update_webhook_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateWebhookInput],
    updated: dex.StepTarget[MutationResult[WebhookReference]],
    not_found: dex.StepTarget[MutationResult[WebhookReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[WebhookReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[WebhookReference]] | None = None,
    defect: dex.StepTarget[MutationResult[WebhookReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[WebhookReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateWebhookInput, WebhookReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_webhook"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_webhook_step, '__module__', 'dex_connectors.resend.steps')

def new_update_inbox_draft_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateInboxDraftInput],
    updated: dex.StepTarget[MutationResult[InboxDraftReference]],
    not_found: dex.StepTarget[MutationResult[InboxDraftReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[InboxDraftReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[InboxDraftReference]] | None = None,
    defect: dex.StepTarget[MutationResult[InboxDraftReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[InboxDraftReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateInboxDraftInput, InboxDraftReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_inbox_draft"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_inbox_draft_step, '__module__', 'dex_connectors.resend.steps')

def new_update_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateEventInput],
    updated: dex.StepTarget[MutationResult[EventReference]],
    not_found: dex.StepTarget[MutationResult[EventReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[EventReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[EventReference]] | None = None,
    defect: dex.StepTarget[MutationResult[EventReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EventReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateEventInput, EventReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_event_step, '__module__', 'dex_connectors.resend.steps')

def new_update_scheduled_email_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateScheduledEmailInput],
    updated: dex.StepTarget[MutationResult[EmailReference]],
    not_found: dex.StepTarget[MutationResult[EmailReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[EmailReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[EmailReference]] | None = None,
    defect: dex.StepTarget[MutationResult[EmailReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EmailReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateScheduledEmailInput, EmailReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_scheduled_email"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_scheduled_email_step, '__module__', 'dex_connectors.resend.steps')

def new_update_contact_property_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateContactPropertyInput],
    updated: dex.StepTarget[MutationResult[ContactPropertyReference]],
    not_found: dex.StepTarget[MutationResult[ContactPropertyReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContactPropertyReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ContactPropertyReference]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactPropertyReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactPropertyReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateContactPropertyInput, ContactPropertyReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_contact_property"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_contact_property_step, '__module__', 'dex_connectors.resend.steps')

def new_update_contact_topics_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateContactTopicsInput],
    updated: dex.StepTarget[MutationResult[UpdatedContactTopics]],
    not_found: dex.StepTarget[MutationResult[UpdatedContactTopics]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[UpdatedContactTopics]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UpdatedContactTopics]] | None = None,
    defect: dex.StepTarget[MutationResult[UpdatedContactTopics]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UpdatedContactTopics]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateContactTopicsInput, UpdatedContactTopics]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_contact_topics"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_contact_topics_step, '__module__', 'dex_connectors.resend.steps')

def new_send_batch_emails_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendBatchEmailsInput],
    sent: dex.StepTarget[MutationResult[SentEmailPage]],
    provider_rejected: dex.StepTarget[MutationResult[SentEmailPage]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SentEmailPage]] | None = None,
    defect: dex.StepTarget[MutationResult[SentEmailPage]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentEmailPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendBatchEmailsInput, SentEmailPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_batch_emails"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_send_batch_emails_step, '__module__', 'dex_connectors.resend.steps')

def new_update_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateTemplateInput],
    updated: dex.StepTarget[MutationResult[TemplateReference]],
    not_found: dex.StepTarget[MutationResult[TemplateReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TemplateReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[TemplateReference]] | None = None,
    defect: dex.StepTarget[MutationResult[TemplateReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TemplateReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateTemplateInput, TemplateReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_template_step, '__module__', 'dex_connectors.resend.steps')

def new_update_automation_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateAutomationInput],
    updated: dex.StepTarget[MutationResult[AutomationReference]],
    not_found: dex.StepTarget[MutationResult[AutomationReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[AutomationReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AutomationReference]] | None = None,
    defect: dex.StepTarget[MutationResult[AutomationReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AutomationReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateAutomationInput, AutomationReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_automation"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_automation_step, '__module__', 'dex_connectors.resend.steps')

def new_batch_remove_suppressions_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], BatchRemoveSuppressionsInput],
    removed: dex.StepTarget[MutationResult[RemovedSuppressionBatch]],
    provider_rejected: dex.StepTarget[MutationResult[RemovedSuppressionBatch]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[RemovedSuppressionBatch]] | None = None,
    defect: dex.StepTarget[MutationResult[RemovedSuppressionBatch]] | None = None,
    result_attribute: dex.Attribute[MutationResult[RemovedSuppressionBatch]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, BatchRemoveSuppressionsInput, RemovedSuppressionBatch]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "removed": removed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "batch_remove_suppressions"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_batch_remove_suppressions_step, '__module__', 'dex_connectors.resend.steps')

def new_reply_inbox_thread_email_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ReplyInboxThreadEmailInput],
    sent: dex.StepTarget[MutationResult[SentInboxThreadEmail]],
    not_found: dex.StepTarget[MutationResult[SentInboxThreadEmail]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SentInboxThreadEmail]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SentInboxThreadEmail]] | None = None,
    defect: dex.StepTarget[MutationResult[SentInboxThreadEmail]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentInboxThreadEmail]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ReplyInboxThreadEmailInput, SentInboxThreadEmail]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "reply_inbox_thread_email"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_reply_inbox_thread_email_step, '__module__', 'dex_connectors.resend.steps')

def new_forward_inbox_thread_email_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ForwardInboxThreadEmailInput],
    sent: dex.StepTarget[MutationResult[SentInboxThreadEmail]],
    not_found: dex.StepTarget[MutationResult[SentInboxThreadEmail]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SentInboxThreadEmail]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SentInboxThreadEmail]] | None = None,
    defect: dex.StepTarget[MutationResult[SentInboxThreadEmail]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentInboxThreadEmail]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ForwardInboxThreadEmailInput, SentInboxThreadEmail]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "forward_inbox_thread_email"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_forward_inbox_thread_email_step, '__module__', 'dex_connectors.resend.steps')

def new_create_inbox_draft_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateInboxDraftInput],
    created: dex.StepTarget[MutationResult[InboxDraftReference]],
    not_found: dex.StepTarget[MutationResult[InboxDraftReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[InboxDraftReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[InboxDraftReference]] | None = None,
    defect: dex.StepTarget[MutationResult[InboxDraftReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[InboxDraftReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateInboxDraftInput, InboxDraftReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_inbox_draft"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_inbox_draft_step, '__module__', 'dex_connectors.resend.steps')

def new_send_inbox_draft_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendInboxDraftInput],
    sent: dex.StepTarget[MutationResult[SentInboxDraft]],
    not_found: dex.StepTarget[MutationResult[SentInboxDraft]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SentInboxDraft]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SentInboxDraft]] | None = None,
    defect: dex.StepTarget[MutationResult[SentInboxDraft]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentInboxDraft]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendInboxDraftInput, SentInboxDraft]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_inbox_draft"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_send_inbox_draft_step, '__module__', 'dex_connectors.resend.steps')

def new_duplicate_automation_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DuplicateAutomationInput],
    duplicated: dex.StepTarget[MutationResult[AutomationReference]],
    provider_rejected: dex.StepTarget[MutationResult[AutomationReference]] | None = None,
    defect: dex.StepTarget[MutationResult[AutomationReference]] | None = None,
    uncertain: dex.StepTarget[MutationResult[AutomationReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AutomationReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DuplicateAutomationInput, AutomationReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "duplicated": duplicated,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "duplicate_automation"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_duplicate_automation_step, '__module__', 'dex_connectors.resend.steps')

def new_duplicate_broadcast_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DuplicateBroadcastInput],
    duplicated: dex.StepTarget[MutationResult[BroadcastReference]],
    uncertain: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    defect: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[BroadcastReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DuplicateBroadcastInput, BroadcastReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "duplicated": duplicated,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "duplicate_broadcast"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_duplicate_broadcast_step, '__module__', 'dex_connectors.resend.steps')

def new_duplicate_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DuplicateTemplateInput],
    duplicated: dex.StepTarget[MutationResult[TemplateReference]],
    provider_rejected: dex.StepTarget[MutationResult[TemplateReference]] | None = None,
    defect: dex.StepTarget[MutationResult[TemplateReference]] | None = None,
    uncertain: dex.StepTarget[MutationResult[TemplateReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TemplateReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DuplicateTemplateInput, TemplateReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "duplicated": duplicated,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "duplicate_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_duplicate_template_step, '__module__', 'dex_connectors.resend.steps')

def new_replay_webhook_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ReplayWebhookEventInput],
    replayed: dex.StepTarget[MutationResult[WebhookEvent]],
    provider_rejected: dex.StepTarget[MutationResult[WebhookEvent]] | None = None,
    defect: dex.StepTarget[MutationResult[WebhookEvent]] | None = None,
    uncertain: dex.StepTarget[MutationResult[WebhookEvent]] | None = None,
    result_attribute: dex.Attribute[MutationResult[WebhookEvent]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ReplayWebhookEventInput, WebhookEvent]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "replayed": replayed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "replay_webhook_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_replay_webhook_event_step, '__module__', 'dex_connectors.resend.steps')

def new_send_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendEventInput],
    sent: dex.StepTarget[MutationResult[EventSendReference]],
    provider_rejected: dex.StepTarget[MutationResult[EventSendReference]] | None = None,
    defect: dex.StepTarget[MutationResult[EventSendReference]] | None = None,
    uncertain: dex.StepTarget[MutationResult[EventSendReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EventSendReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendEventInput, EventSendReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_event_step, '__module__', 'dex_connectors.resend.steps')

def new_create_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateContactInput],
    created: dex.StepTarget[MutationResult[ContactReference]],
    provider_rejected: dex.StepTarget[MutationResult[ContactReference]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactReference]] | None = None,
    uncertain: dex.StepTarget[MutationResult[ContactReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateContactInput, ContactReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_contact_step, '__module__', 'dex_connectors.resend.steps')

def new_create_inbox_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateInboxInput],
    created: dex.StepTarget[MutationResult[InboxReference]],
    provider_rejected: dex.StepTarget[MutationResult[InboxReference]] | None = None,
    defect: dex.StepTarget[MutationResult[InboxReference]] | None = None,
    uncertain: dex.StepTarget[MutationResult[InboxReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[InboxReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateInboxInput, InboxReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_inbox"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_inbox_step, '__module__', 'dex_connectors.resend.steps')

def new_create_suppression_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateSuppressionInput],
    created: dex.StepTarget[MutationResult[SuppressionReference]],
    provider_rejected: dex.StepTarget[MutationResult[SuppressionReference]] | None = None,
    defect: dex.StepTarget[MutationResult[SuppressionReference]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SuppressionReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SuppressionReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateSuppressionInput, SuppressionReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_suppression"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_suppression_step, '__module__', 'dex_connectors.resend.steps')

def new_batch_add_suppressions_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], BatchAddSuppressionsInput],
    added: dex.StepTarget[MutationResult[SuppressionBatch]],
    provider_rejected: dex.StepTarget[MutationResult[SuppressionBatch]] | None = None,
    defect: dex.StepTarget[MutationResult[SuppressionBatch]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SuppressionBatch]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SuppressionBatch]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, BatchAddSuppressionsInput, SuppressionBatch]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "added": added,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "batch_add_suppressions"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_batch_add_suppressions_step, '__module__', 'dex_connectors.resend.steps')

def new_send_broadcast_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendBroadcastInput],
    sent: dex.StepTarget[MutationResult[BroadcastReference]],
    not_found: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    defect: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    uncertain: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[BroadcastReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendBroadcastInput, BroadcastReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_broadcast"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_broadcast_step, '__module__', 'dex_connectors.resend.steps')

def new_create_domain_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateDomainInput],
    created: dex.StepTarget[MutationResult[DomainReference]],
    provider_rejected: dex.StepTarget[MutationResult[DomainReference]] | None = None,
    defect: dex.StepTarget[MutationResult[DomainReference]] | None = None,
    uncertain: dex.StepTarget[MutationResult[DomainReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DomainReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateDomainInput, DomainReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_domain"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_domain_step, '__module__', 'dex_connectors.resend.steps')

def new_create_domain_claim_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateDomainClaimInput],
    created: dex.StepTarget[MutationResult[DomainClaim]],
    provider_rejected: dex.StepTarget[MutationResult[DomainClaim]] | None = None,
    defect: dex.StepTarget[MutationResult[DomainClaim]] | None = None,
    uncertain: dex.StepTarget[MutationResult[DomainClaim]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DomainClaim]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateDomainClaimInput, DomainClaim]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_domain_claim"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_domain_claim_step, '__module__', 'dex_connectors.resend.steps')

def new_create_inbox_label_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateInboxLabelInput],
    created: dex.StepTarget[MutationResult[InboxLabelReference]],
    provider_rejected: dex.StepTarget[MutationResult[InboxLabelReference]] | None = None,
    defect: dex.StepTarget[MutationResult[InboxLabelReference]] | None = None,
    uncertain: dex.StepTarget[MutationResult[InboxLabelReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[InboxLabelReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateInboxLabelInput, InboxLabelReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_inbox_label"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_inbox_label_step, '__module__', 'dex_connectors.resend.steps')

def new_create_segment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateSegmentInput],
    created: dex.StepTarget[MutationResult[SegmentReference]],
    uncertain: dex.StepTarget[MutationResult[SegmentReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SegmentReference]] | None = None,
    defect: dex.StepTarget[MutationResult[SegmentReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SegmentReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateSegmentInput, SegmentReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_segment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_segment_step, '__module__', 'dex_connectors.resend.steps')

def new_create_topic_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateTopicInput],
    created: dex.StepTarget[MutationResult[TopicReference]],
    uncertain: dex.StepTarget[MutationResult[TopicReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TopicReference]] | None = None,
    defect: dex.StepTarget[MutationResult[TopicReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TopicReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateTopicInput, TopicReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_topic"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_topic_step, '__module__', 'dex_connectors.resend.steps')

def new_create_contact_property_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateContactPropertyInput],
    created: dex.StepTarget[MutationResult[ContactPropertyReference]],
    uncertain: dex.StepTarget[MutationResult[ContactPropertyReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContactPropertyReference]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactPropertyReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactPropertyReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateContactPropertyInput, ContactPropertyReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_contact_property"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_contact_property_step, '__module__', 'dex_connectors.resend.steps')

def new_create_webhook_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateWebhookInput],
    created: dex.StepTarget[MutationResult[WebhookReference]],
    provider_rejected: dex.StepTarget[MutationResult[WebhookReference]] | None = None,
    defect: dex.StepTarget[MutationResult[WebhookReference]] | None = None,
    uncertain: dex.StepTarget[MutationResult[WebhookReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[WebhookReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateWebhookInput, WebhookReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_webhook"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_webhook_step, '__module__', 'dex_connectors.resend.steps')

def new_create_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateEventInput],
    created: dex.StepTarget[MutationResult[EventReference]],
    provider_rejected: dex.StepTarget[MutationResult[EventReference]] | None = None,
    defect: dex.StepTarget[MutationResult[EventReference]] | None = None,
    uncertain: dex.StepTarget[MutationResult[EventReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EventReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateEventInput, EventReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_event_step, '__module__', 'dex_connectors.resend.steps')

def new_create_broadcast_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateBroadcastInput],
    created: dex.StepTarget[MutationResult[BroadcastReference]],
    uncertain: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    defect: dex.StepTarget[MutationResult[BroadcastReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[BroadcastReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateBroadcastInput, BroadcastReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_broadcast"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_broadcast_step, '__module__', 'dex_connectors.resend.steps')

def new_create_template_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateTemplateInput],
    created: dex.StepTarget[MutationResult[TemplateReference]],
    provider_rejected: dex.StepTarget[MutationResult[TemplateReference]] | None = None,
    defect: dex.StepTarget[MutationResult[TemplateReference]] | None = None,
    uncertain: dex.StepTarget[MutationResult[TemplateReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TemplateReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateTemplateInput, TemplateReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_template"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_template_step, '__module__', 'dex_connectors.resend.steps')

def new_create_automation_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateAutomationInput],
    created: dex.StepTarget[MutationResult[AutomationReference]],
    provider_rejected: dex.StepTarget[MutationResult[AutomationReference]] | None = None,
    defect: dex.StepTarget[MutationResult[AutomationReference]] | None = None,
    uncertain: dex.StepTarget[MutationResult[AutomationReference]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AutomationReference]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateAutomationInput, AutomationReference]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Resend Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Resend Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Resend Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_automation"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_automation_step, '__module__', 'dex_connectors.resend.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
