# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Decode only public Resend fields with Go's scalar and collection defaults."""

import math
from collections.abc import Callable
from decimal import Decimal
from typing import TypeVar

from . import models

Record = TypeVar("Record")


def _object(value: object) -> dict[str, object]:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError("invalid Resend record")
    return {key.lower(): field for key, field in value.items()}


def _text(value: object) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("invalid Resend text")
    return value


def _integer(value: object) -> int:
    if value is None:
        return 0
    if type(value) is not int or not -(2**63) <= value < 2**63:
        raise ValueError("invalid Resend integer")
    return value


def _flag(value: object) -> bool:
    if value is None:
        return False
    if not isinstance(value, bool):
        raise ValueError("invalid Resend flag")
    return value


def _items(
    value: object, decode: Callable[[object], Record], *, required: bool = False
) -> tuple[Record, ...]:
    if value is None and not required:
        return ()
    if not isinstance(value, list):
        raise ValueError("invalid Resend array")
    return tuple(decode(item) for item in value)


def decode_email(value: object) -> models.Email:
    """Project the provider record onto the public Email fields."""
    fields = _object(value)
    return models.Email(
        id=_text(fields.get("id")),
        from_address=_text(fields.get("from")),
        to=_items(fields.get("to"), _text),
        subject=_text(fields.get("subject")),
        created_at=_text(fields.get("created_at")),
    )


def decode_email_page(value: object) -> models.EmailPage:
    """Project the provider record onto the public EmailPage fields."""
    fields = _object(value)
    return models.EmailPage(
        data=_items(fields.get("data"), decode_email, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_topic(value: object) -> models.Topic:
    """Project the provider record onto the public Topic fields."""
    fields = _object(value)
    return models.Topic(
        id=_text(fields.get("id")),
        name=_text(fields.get("name")),
        description=_text(fields.get("description")),
        default_subscription=_text(fields.get("default_subscription")),
        visibility=_text(fields.get("visibility")),
    )


def decode_topic_page(value: object) -> models.TopicPage:
    """Project the provider record onto the public TopicPage fields."""
    fields = _object(value)
    return models.TopicPage(
        data=_items(fields.get("data"), decode_topic, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_email_attachment(value: object) -> models.EmailAttachment:
    """Project the provider record onto the public EmailAttachment fields."""
    fields = _object(value)
    return models.EmailAttachment(
        id=_text(fields.get("id")),
        filename=_text(fields.get("filename")),
        content_type=_text(fields.get("content_type")),
        content_id=_text(fields.get("content_id")),
        content_disposition=_text(fields.get("content_disposition")),
        size=_integer(fields.get("size")),
    )


def decode_email_attachment_page(value: object) -> models.EmailAttachmentPage:
    """Project the provider record onto the public EmailAttachmentPage fields."""
    fields = _object(value)
    return models.EmailAttachmentPage(
        data=_items(fields.get("data"), decode_email_attachment, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_received_email(value: object) -> models.ReceivedEmail:
    """Project the provider record onto the public ReceivedEmail fields."""
    fields = _object(value)
    return models.ReceivedEmail(
        id=_text(fields.get("id")),
        from_=_text(fields.get("from")),
        to=_items(fields.get("to"), _text),
        subject=_text(fields.get("subject")),
        message_id=_text(fields.get("message_id")),
        created_at=_text(fields.get("created_at")),
        attachments=_items(fields.get("attachments"), decode_email_attachment),
    )


def decode_received_email_page(value: object) -> models.ReceivedEmailPage:
    """Project the provider record onto the public ReceivedEmailPage fields."""
    fields = _object(value)
    return models.ReceivedEmailPage(
        data=_items(fields.get("data"), decode_received_email, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_segment(value: object) -> models.Segment:
    """Project the provider record onto the public Segment fields."""
    fields = _object(value)
    return models.Segment(
        id=_text(fields.get("id")),
        name=_text(fields.get("name")),
    )


def decode_segment_page(value: object) -> models.SegmentPage:
    """Project the provider record onto the public SegmentPage fields."""
    fields = _object(value)
    return models.SegmentPage(
        data=_items(fields.get("data"), decode_segment, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_contact(value: object) -> models.Contact:
    """Project the provider record onto the public Contact fields."""
    fields = _object(value)
    return models.Contact(
        id=_text(fields.get("id")),
        email=_text(fields.get("email")),
        first_name=_text(fields.get("first_name")),
        last_name=_text(fields.get("last_name")),
        unsubscribed=_flag(fields.get("unsubscribed")),
    )


def decode_contact_page(value: object) -> models.ContactPage:
    """Project the provider record onto the public ContactPage fields."""
    fields = _object(value)
    return models.ContactPage(
        data=_items(fields.get("data"), decode_contact, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_contact_topic(value: object) -> models.ContactTopic:
    """Project the provider record onto the public ContactTopic fields."""
    fields = _object(value)
    return models.ContactTopic(
        id=_text(fields.get("id")),
        name=_text(fields.get("name")),
        description=_text(fields.get("description")),
        subscription=_text(fields.get("subscription")),
    )


def decode_contact_topic_page(value: object) -> models.ContactTopicPage:
    """Project the provider record onto the public ContactTopicPage fields."""
    fields = _object(value)
    return models.ContactTopicPage(
        data=_items(fields.get("data"), decode_contact_topic, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_contact_import_counts(value: object) -> models.ContactImportCounts:
    """Project the provider record onto the public ContactImportCounts fields."""
    fields = _object(value)
    return models.ContactImportCounts(
        total=_integer(fields.get("total")),
        created=_integer(fields.get("created")),
        updated=_integer(fields.get("updated")),
        skipped=_integer(fields.get("skipped")),
        failed=_integer(fields.get("failed")),
    )


def decode_contact_import(value: object) -> models.ContactImport:
    """Project the provider record onto the public ContactImport fields."""
    fields = _object(value)
    return models.ContactImport(
        id=_text(fields.get("id")),
        status=_text(fields.get("status")),
        created_at=_text(fields.get("created_at")),
        completed_at=_text(fields.get("completed_at")),
        counts=decode_contact_import_counts(fields.get("counts")),
    )


def decode_contact_import_page(value: object) -> models.ContactImportPage:
    """Project the provider record onto the public ContactImportPage fields."""
    fields = _object(value)
    return models.ContactImportPage(
        data=_items(fields.get("data"), decode_contact_import, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_broadcast(value: object) -> models.Broadcast:
    """Project the provider record onto the public Broadcast fields."""
    fields = _object(value)
    return models.Broadcast(
        id=_text(fields.get("id")),
        name=_text(fields.get("name")),
        segment_id=_text(fields.get("segment_id")),
        from_=_text(fields.get("from")),
        subject=_text(fields.get("subject")),
        status=_text(fields.get("status")),
        topic_id=_text(fields.get("topic_id")),
        created_at=_text(fields.get("created_at")),
        scheduled_at=_text(fields.get("scheduled_at")),
        sent_at=_text(fields.get("sent_at")),
    )


def decode_broadcast_page(value: object) -> models.BroadcastPage:
    """Project the provider record onto the public BroadcastPage fields."""
    fields = _object(value)
    return models.BroadcastPage(
        data=_items(fields.get("data"), decode_broadcast, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_broadcast_clicked_link(value: object) -> models.BroadcastClickedLink:
    """Project the provider record onto the public BroadcastClickedLink fields."""
    fields = _object(value)
    return models.BroadcastClickedLink(
        id=_text(fields.get("id")),
        url=_text(fields.get("url")),
        clicks=_integer(fields.get("clicks")),
        unique_clicks=_integer(fields.get("unique_clicks")),
    )


def decode_broadcast_clicked_link_page(value: object) -> models.BroadcastClickedLinkPage:
    """Project the provider record onto the public BroadcastClickedLinkPage fields."""
    fields = _object(value)
    return models.BroadcastClickedLinkPage(
        data=_items(fields.get("data"), decode_broadcast_clicked_link, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_domain(value: object) -> models.Domain:
    """Project the provider record onto the public Domain fields."""
    fields = _object(value)
    return models.Domain(
        id=_text(fields.get("id")),
        name=_text(fields.get("name")),
        status=_text(fields.get("status")),
    )


def decode_domain_page(value: object) -> models.DomainPage:
    """Project the provider record onto the public DomainPage fields."""
    fields = _object(value)
    return models.DomainPage(
        data=_items(fields.get("data"), decode_domain, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_request_log(value: object) -> models.RequestLog:
    """Project the provider record onto the public RequestLog fields."""
    fields = _object(value)
    return models.RequestLog(
        id=_text(fields.get("id")),
        created_at=_text(fields.get("created_at")),
        endpoint=_text(fields.get("endpoint")),
        method=_text(fields.get("method")),
        response_status=_integer(fields.get("response_status")),
        user_agent=None if fields.get("user_agent") is None else _text(fields.get("user_agent")),
    )


def decode_request_log_page(value: object) -> models.RequestLogPage:
    """Project the provider record onto the public RequestLogPage fields."""
    fields = _object(value)
    return models.RequestLogPage(
        data=_items(fields.get("data"), decode_request_log, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_template(value: object) -> models.Template:
    """Project the provider record onto the public Template fields."""
    fields = _object(value)
    return models.Template(
        id=_text(fields.get("id")),
        name=_text(fields.get("name")),
        alias=_text(fields.get("alias")),
        from_=_text(fields.get("from")),
        subject=_text(fields.get("subject")),
        status=_text(fields.get("status")),
        current_version_id=_text(fields.get("current_version_id")),
        created_at=_text(fields.get("created_at")),
        updated_at=_text(fields.get("updated_at")),
        published_at=_text(fields.get("published_at")),
        has_unpublished_versions=_flag(fields.get("has_unpublished_versions")),
    )


def decode_template_page(value: object) -> models.TemplatePage:
    """Project the provider record onto the public TemplatePage fields."""
    fields = _object(value)
    return models.TemplatePage(
        data=_items(fields.get("data"), decode_template, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_suppression(value: object) -> models.Suppression:
    """Project the provider record onto the public Suppression fields."""
    fields = _object(value)
    return models.Suppression(
        id=_text(fields.get("id")),
        email=_text(fields.get("email")),
        origin=_text(fields.get("origin")),
        source_id=_text(fields.get("source_id")),
        created_at=_text(fields.get("created_at")),
    )


def decode_suppression_page(value: object) -> models.SuppressionPage:
    """Project the provider record onto the public SuppressionPage fields."""
    fields = _object(value)
    return models.SuppressionPage(
        data=_items(fields.get("data"), decode_suppression, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_webhook(value: object) -> models.Webhook:
    """Project the provider record onto the public Webhook fields."""
    fields = _object(value)
    return models.Webhook(
        id=_text(fields.get("id")),
        endpoint=_text(fields.get("endpoint")),
        events=_items(fields.get("events"), _text),
        status=_text(fields.get("status")),
        created_at=_text(fields.get("created_at")),
    )


def decode_webhook_page(value: object) -> models.WebhookPage:
    """Project the provider record onto the public WebhookPage fields."""
    fields = _object(value)
    return models.WebhookPage(
        data=_items(fields.get("data"), decode_webhook, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_webhook_event(value: object) -> models.WebhookEvent:
    """Project the provider record onto the public WebhookEvent fields."""
    fields = _object(value)
    return models.WebhookEvent(
        id=_text(fields.get("id")),
        type=_text(fields.get("type")),
        created_at=_text(fields.get("created_at")),
        status=_text(fields.get("status")),
        next_attempt_at=_text(fields.get("next_attempt_at")),
    )


def decode_webhook_event_page(value: object) -> models.WebhookEventPage:
    """Project the provider record onto the public WebhookEventPage fields."""
    fields = _object(value)
    return models.WebhookEventPage(
        data=_items(fields.get("data"), decode_webhook_event, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_webhook_event_attempt(value: object) -> models.WebhookEventAttempt:
    """Project the provider record onto the public WebhookEventAttempt fields."""
    fields = _object(value)
    return models.WebhookEventAttempt(
        id=_text(fields.get("id")),
        http_status_code=_integer(fields.get("http_status_code")),
        sent_at=_text(fields.get("sent_at")),
    )


def decode_webhook_event_attempt_page(value: object) -> models.WebhookEventAttemptPage:
    """Project the provider record onto the public WebhookEventAttemptPage fields."""
    fields = _object(value)
    return models.WebhookEventAttemptPage(
        data=_items(fields.get("data"), decode_webhook_event_attempt, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_automation(value: object) -> models.Automation:
    """Project the provider record onto the public Automation fields."""
    fields = _object(value)
    return models.Automation(
        id=_text(fields.get("id")),
        name=_text(fields.get("name")),
        status=_text(fields.get("status")),
        created_at=_text(fields.get("created_at")),
        updated_at=_text(fields.get("updated_at")),
    )


def decode_automation_page(value: object) -> models.AutomationPage:
    """Project the provider record onto the public AutomationPage fields."""
    fields = _object(value)
    return models.AutomationPage(
        data=_items(fields.get("data"), decode_automation, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_automation_run(value: object) -> models.AutomationRun:
    """Project the provider record onto the public AutomationRun fields."""
    fields = _object(value)
    return models.AutomationRun(
        id=_text(fields.get("id")),
        status=_text(fields.get("status")),
        started_at=_text(fields.get("started_at")),
        completed_at=_text(fields.get("completed_at")),
        created_at=_text(fields.get("created_at")),
    )


def decode_automation_run_page(value: object) -> models.AutomationRunPage:
    """Project the provider record onto the public AutomationRunPage fields."""
    fields = _object(value)
    return models.AutomationRunPage(
        data=_items(fields.get("data"), decode_automation_run, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_inbox(value: object) -> models.Inbox:
    """Project the provider record onto the public Inbox fields."""
    fields = _object(value)
    return models.Inbox(
        id=_text(fields.get("id")),
        name=_text(fields.get("name")),
        email_address=_text(fields.get("email_address")),
        domain_id=_text(fields.get("domain_id")),
        receiving_address=_text(fields.get("receiving_address")),
        from_name=_text(fields.get("from_name")),
        unread=_integer(fields.get("unread")),
        drafts=_integer(fields.get("drafts")),
        last_received=_text(fields.get("last_received")),
        created_at=_text(fields.get("created_at")),
        updated_at=_text(fields.get("updated_at")),
    )


def decode_inbox_page(value: object) -> models.InboxPage:
    """Project the provider record onto the public InboxPage fields."""
    fields = _object(value)
    return models.InboxPage(
        data=_items(fields.get("data"), decode_inbox, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_inbox_agent_settings(value: object) -> models.InboxAgentSettings:
    """Project the provider record onto the public InboxAgentSettings fields."""
    fields = _object(value)
    return models.InboxAgentSettings(
        tone=_text(fields.get("tone")),
        actions=_items(fields.get("actions"), _text, required=True),
    )


def decode_inbox_label(value: object) -> models.InboxLabel:
    """Project the provider record onto the public InboxLabel fields."""
    fields = _object(value)
    return models.InboxLabel(
        id=_text(fields.get("id")),
        name=_text(fields.get("name")),
        color=_text(fields.get("color")),
        created_at=_text(fields.get("created_at")),
    )


def decode_inbox_label_list(value: object) -> models.InboxLabelList:
    """Project the provider record onto the public InboxLabelList fields."""
    fields = _object(value)
    return models.InboxLabelList(
        data=_items(fields.get("data"), decode_inbox_label, required=True),
    )


def decode_inbox_thread_reference(value: object) -> models.InboxThreadReference:
    """Project the provider record onto the public InboxThreadReference fields."""
    fields = _object(value)
    return models.InboxThreadReference(
        id=_text(fields.get("id")),
        folder=_text(fields.get("folder")),
        read=_flag(fields.get("read")),
    )


def decode_domain_claim_record(value: object) -> models.DomainClaimRecord:
    """Project the provider record onto the public DomainClaimRecord fields."""
    fields = _object(value)
    return models.DomainClaimRecord(
        type=_text(fields.get("type")),
        name=_text(fields.get("name")),
        value=_text(fields.get("value")),
        ttl=_text(fields.get("ttl")),
    )


def decode_domain_claim(value: object) -> models.DomainClaim:
    """Project the provider record onto the public DomainClaim fields."""
    fields = _object(value)
    return models.DomainClaim(
        id=_text(fields.get("id")),
        name=_text(fields.get("name")),
        status=_text(fields.get("status")),
        domain_id=_text(fields.get("domain_id")),
        region=_text(fields.get("region")),
        record=decode_domain_claim_record(fields.get("record")),
    )


def decode_inbox_thread(value: object) -> models.InboxThread:
    """Project the provider record onto the public InboxThread fields."""
    fields = _object(value)
    return models.InboxThread(
        id=_text(fields.get("id")),
        subject=_text(fields.get("subject")),
        folder=_text(fields.get("folder")),
        read=_flag(fields.get("read")),
        email_count=_integer(fields.get("email_count")),
        has_attachment=_flag(fields.get("has_attachment")),
        has_draft=_flag(fields.get("has_draft")),
        received_at=_text(fields.get("received_at")),
        matched_email_id=_text(fields.get("matched_email_id")),
    )


def decode_inbox_thread_page(value: object) -> models.InboxThreadPage:
    """Project the provider record onto the public InboxThreadPage fields."""
    fields = _object(value)
    return models.InboxThreadPage(
        data=_items(fields.get("data"), decode_inbox_thread, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_inbox_thread_email(value: object) -> models.InboxThreadEmail:
    """Project the provider record onto the public InboxThreadEmail fields."""
    fields = _object(value)
    return models.InboxThreadEmail(
        id=_text(fields.get("id")),
        direction=_text(fields.get("direction")),
        from_=_text(fields.get("from")),
        to=_items(fields.get("to"), _text),
        subject=_text(fields.get("subject")),
        read=_flag(fields.get("read")),
        received_at=_text(fields.get("received_at")),
    )


def decode_inbox_thread_email_page(value: object) -> models.InboxThreadEmailPage:
    """Project the provider record onto the public InboxThreadEmailPage fields."""
    fields = _object(value)
    return models.InboxThreadEmailPage(
        data=_items(fields.get("data"), decode_inbox_thread_email, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_inbox_draft(value: object) -> models.InboxDraft:
    """Project the provider record onto the public InboxDraft fields."""
    fields = _object(value)
    return models.InboxDraft(
        id=_text(fields.get("id")),
        type=_text(fields.get("type")),
        thread_id=_text(fields.get("thread_id")),
        reply_to_email_id=_text(fields.get("reply_to_email_id")),
        subject=_text(fields.get("subject")),
        to=_items(fields.get("to"), _text),
        created_at=_text(fields.get("created_at")),
        updated_at=_text(fields.get("updated_at")),
    )


def decode_inbox_draft_page(value: object) -> models.InboxDraftPage:
    """Project the provider record onto the public InboxDraftPage fields."""
    fields = _object(value)
    return models.InboxDraftPage(
        data=_items(fields.get("data"), decode_inbox_draft, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_broadcast_recipient(value: object) -> models.BroadcastRecipient:
    """Project the provider record onto the public BroadcastRecipient fields."""
    fields = _object(value)
    return models.BroadcastRecipient(
        id=_text(fields.get("id")),
        contact_id=_text(fields.get("contact_id")),
        email=_text(fields.get("email")),
        count=_integer(fields.get("count")),
        bounce_type=_text(fields.get("bounce_type")),
    )


def decode_broadcast_recipient_page(value: object) -> models.BroadcastRecipientPage:
    """Project the provider record onto the public BroadcastRecipientPage fields."""
    fields = _object(value)
    return models.BroadcastRecipientPage(
        data=_items(fields.get("data"), decode_broadcast_recipient, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_contact_property(value: object) -> models.ContactProperty:
    """Project the provider record onto the public ContactProperty fields."""
    fields = _object(value)
    return models.ContactProperty(
        id=_text(fields.get("id")),
        key=_text(fields.get("key")),
        type=_text(fields.get("type")),
        fallback_value=_untyped_json(fields.get("fallback_value")),
    )


def decode_contact_property_page(value: object) -> models.ContactPropertyPage:
    """Project the provider record onto the public ContactPropertyPage fields."""
    fields = _object(value)
    return models.ContactPropertyPage(
        data=_items(fields.get("data"), decode_contact_property, required=True),
        has_more=_flag(fields.get("has_more")),
    )


def decode_event(value: object, *, preserve_nil_schema: bool = False) -> models.Event:
    """Project the provider record onto the public Event fields."""
    fields = _object(value)
    return models.Event(
        id=_text(fields.get("id")),
        name=_text(fields.get("name")),
        schema=None
        if preserve_nil_schema and fields.get("schema") is None
        else _event_schema(fields.get("schema")),
        created_at=_text(fields.get("created_at")),
        updated_at=_text(fields.get("updated_at")),
    )


def decode_event_page(value: object, *, preserve_nil_schema: bool = False) -> models.EventPage:
    """Project the provider record onto the public EventPage fields."""
    fields = _object(value)
    return models.EventPage(
        data=_items(
            fields.get("data"),
            lambda row: decode_event(row, preserve_nil_schema=preserve_nil_schema),
            required=True,
        ),
        has_more=_flag(fields.get("has_more")),
    )


def _event_schema(value: object) -> dict[str, str]:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError("invalid Resend event schema")
    return {key: _text(field) for key, field in value.items()}


def _untyped_json(value: object) -> object:
    if isinstance(value, dict):
        return {key: _untyped_json(field) for key, field in value.items()}
    if isinstance(value, list):
        return [_untyped_json(item) for item in value]
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        try:
            number = float(value)
        except OverflowError as error:
            raise ValueError("invalid Resend fallback number") from error
        if not math.isfinite(number):
            raise ValueError("invalid Resend fallback number")
        # Go decodes untyped numbers as binary64 and writes integral values below 1e21 in decimal.
        if number.is_integer() and abs(number) < 1e21:
            return int(Decimal(str(number)))
        return number
    return value


def _usage_counters(value: object) -> models.UsageCounters:
    fields = _object(value)
    return models.UsageCounters(
        used=_integer(fields.get("used")),
        sent=_integer(fields.get("sent")),
        received=_integer(fields.get("received")),
        limit=None if fields.get("limit") is None else _integer(fields["limit"]),
        resets_at=_text(fields.get("resets_at")),
    )


def decode_account_usage(value: object) -> models.AccountUsage:
    """Decode both periods before selecting the requested counters."""
    fields = _object(value)
    if fields.get("object") != "usage":
        raise ValueError("invalid usage envelope")
    emails = _object(fields.get("emails"))
    return models.AccountUsage(
        models.AccountUsageEmails(
            _usage_counters(emails.get("daily")), _usage_counters(emails.get("monthly"))
        )
    )


def select_usage_period(value: models.GetUsageInput, usage: models.AccountUsage) -> models.AccountUsage:
    return models.AccountUsage(
        models.AccountUsageEmails(
            models.UsageCounters() if value.period == "monthly" else usage.emails.daily,
            models.UsageCounters() if value.period == "daily" else usage.emails.monthly,
        )
    )


def _metric_row(value: object) -> dict[str, object]:
    row = _untyped_json(value)
    if row is None:
        return {}
    if not isinstance(row, dict):
        raise ValueError("invalid dimensional row")
    return row


def _metric_total(value: object) -> float:
    if value is None:
        return 0
    number = _untyped_json(value)
    if isinstance(number, bool) or not isinstance(number, (int, float)):
        raise ValueError("invalid metric total")
    return number


def decode_email_metrics(value: object) -> models.EmailMetrics:
    """Decode the report while preserving provider-defined metric and dimension keys."""
    fields = _object(value)
    totals = fields.get("totals")
    start, end = _text(fields.get("start_date")), _text(fields.get("end_date"))
    if not start or not end or not isinstance(totals, dict):
        raise ValueError("incomplete metrics report")
    return models.EmailMetrics(
        start_date=start,
        end_date=end,
        metrics=_items(fields.get("metrics"), _text),
        dimensions=_items(fields.get("dimensions"), _text),
        granularity=_text(fields.get("granularity")),
        totals={key: _metric_total(number) for key, number in totals.items()},
        data=_items(fields.get("data"), _metric_row),
    )


def has_refusal_name(value: object) -> bool:
    fields = _object(value)
    return bool(_text(fields.get("name"))) and not _text(fields.get("id"))


def _deletion_fields(value: object, key: str, *, require_deleted: bool) -> tuple[str, bool]:
    fields = _object(value)
    identifier = _text(fields.get(key))
    deleted = _flag(fields.get("deleted"))
    if not identifier or (require_deleted and not deleted):
        raise ValueError("incomplete Resend deletion acknowledgement")
    return identifier, deleted


def decode_deleted_contact(value: object) -> models.DeletedContact:
    return models.DeletedContact(*_deletion_fields(value, "contact", require_deleted=True))


def decode_deleted_domain(value: object) -> models.DeletedDomain:
    return models.DeletedDomain(*_deletion_fields(value, "id", require_deleted=True))


def decode_deleted_topic(value: object) -> models.DeletedTopic:
    return models.DeletedTopic(*_deletion_fields(value, "id", require_deleted=True))


def decode_deleted_segment(value: object) -> models.DeletedSegment:
    return models.DeletedSegment(*_deletion_fields(value, "id", require_deleted=True))


def decode_deleted_contact_property(value: object) -> models.DeletedContactProperty:
    return models.DeletedContactProperty(*_deletion_fields(value, "id", require_deleted=True))


def decode_deleted_broadcast(value: object) -> models.DeletedBroadcast:
    return models.DeletedBroadcast(*_deletion_fields(value, "id", require_deleted=True))


def decode_deleted_template(value: object) -> models.DeletedTemplate:
    return models.DeletedTemplate(*_deletion_fields(value, "id", require_deleted=True))


def decode_deleted_suppression(value: object) -> models.DeletedSuppression:
    return models.DeletedSuppression(*_deletion_fields(value, "id", require_deleted=True))


def decode_deleted_webhook(value: object) -> models.DeletedWebhook:
    return models.DeletedWebhook(*_deletion_fields(value, "id", require_deleted=True))


def decode_deleted_event(value: object) -> models.DeletedEvent:
    return models.DeletedEvent(*_deletion_fields(value, "id", require_deleted=True))


def decode_deleted_automation(value: object) -> models.DeletedAutomation:
    return models.DeletedAutomation(*_deletion_fields(value, "id", require_deleted=True))


def decode_deleted_inbox(value: object) -> models.DeletedInbox:
    return models.DeletedInbox(*_deletion_fields(value, "id", require_deleted=True))


def decode_deleted_inbox_label(value: object) -> models.DeletedInboxLabel:
    return models.DeletedInboxLabel(*_deletion_fields(value, "id", require_deleted=True))


def decode_deleted_inbox_thread(value: object) -> models.DeletedInboxThread:
    return models.DeletedInboxThread(*_deletion_fields(value, "id", require_deleted=False))


def decode_deleted_inbox_draft(value: object) -> models.DeletedInboxDraft:
    return models.DeletedInboxDraft(*_deletion_fields(value, "id", require_deleted=True))


def _acknowledged_resource_id(value: object) -> str:
    fields = _object(value)
    identifier = _text(fields.get("id"))
    if not identifier:
        raise ValueError("missing Resend resource identifier")
    return identifier


def decode_automation_status(value: object) -> models.AutomationStatus:
    identifier = _acknowledged_resource_id(value)
    status = _text(_object(value).get("status"))
    if status != "disabled":
        raise ValueError("automation stop was not acknowledged")
    return models.AutomationStatus(id=identifier, status=status)


def decode_template_reference(value: object) -> models.TemplateReference:
    identifier = _acknowledged_resource_id(value)
    return models.TemplateReference(id=identifier)


def decode_broadcast_reference(value: object) -> models.BroadcastReference:
    identifier = _acknowledged_resource_id(value)
    return models.BroadcastReference(id=identifier)


def decode_domain_reference(value: object) -> models.DomainReference:
    identifier = _acknowledged_resource_id(value)
    return models.DomainReference(id=identifier)


def decode_sent_email(value: object) -> models.SentEmail:
    return models.SentEmail(_acknowledged_resource_id(value))


def decode_sent_email_page(value: object) -> models.SentEmailPage:
    rows = _object(value).get("data")
    if not isinstance(rows, list):
        raise ValueError("missing batch acknowledgements")
    return models.SentEmailPage(tuple(decode_sent_email(row) for row in rows))


def decode_email_reference(value: object) -> models.EmailReference:
    identifier = _acknowledged_resource_id(value)
    return models.EmailReference(id=identifier)


def decode_verified_domain_claim(value: object) -> models.DomainClaim:
    claim = decode_domain_claim(value)
    if not claim.id or not claim.name:
        raise ValueError("incomplete domain claim")
    return claim


def decode_contact_segment_reference(value: object) -> models.ContactSegmentReference:
    fields = _object(value)
    contact_id, segment_id = _text(fields.get("contact_id")), _text(fields.get("segment_id"))
    if not contact_id or not segment_id:
        raise ValueError("incomplete segment membership")
    return models.ContactSegmentReference(contact_id, segment_id)


def decode_removed_contact_segment(value: object) -> models.RemovedContactSegment:
    reference = decode_contact_segment_reference(value)
    if not _flag(_object(value).get("deleted")):
        raise ValueError("segment membership removal was not acknowledged")
    return models.RemovedContactSegment(
        contact_id=reference.contact_id, segment_id=reference.segment_id, deleted=True
    )


def decode_contact_reference(value: object) -> models.ContactReference:
    return models.ContactReference(id=_acknowledged_resource_id(value))


def decode_segment_reference(value: object) -> models.SegmentReference:
    return models.SegmentReference(id=_acknowledged_resource_id(value))


def decode_topic_reference(value: object) -> models.TopicReference:
    return models.TopicReference(id=_acknowledged_resource_id(value))


def decode_inbox_label_reference(value: object) -> models.InboxLabelReference:
    return models.InboxLabelReference(id=_acknowledged_resource_id(value))


def decode_inbox_reference(value: object) -> models.InboxReference:
    return models.InboxReference(id=_acknowledged_resource_id(value))


def decode_updated_thread(value: object) -> models.InboxThreadReference:
    thread = decode_inbox_thread_reference(value)
    if not thread.id:
        raise ValueError("missing updated thread identifier")
    return thread


def decode_thread_labels(value: object) -> models.InboxThreadLabelList:
    return models.InboxThreadLabelList(data=decode_inbox_label_list(value).data)


def decode_inbox_agent_reference(value: object) -> models.InboxAgentReference:
    return models.InboxAgentReference(id=_acknowledged_resource_id(value))


def decode_webhook_reference(value: object) -> models.WebhookReference:
    return models.WebhookReference(id=_acknowledged_resource_id(value))


def decode_inbox_draft_reference(value: object) -> models.InboxDraftReference:
    return models.InboxDraftReference(id=_acknowledged_resource_id(value))


def decode_event_reference(value: object) -> models.EventReference:
    return models.EventReference(id=_acknowledged_resource_id(value))


def decode_contact_property_reference(value: object) -> models.ContactPropertyReference:
    return models.ContactPropertyReference(id=_acknowledged_resource_id(value))


def decode_updated_contact_topics(value: object) -> models.UpdatedContactTopics:
    row = _object(value)
    contact_id = _text(row.get("contact_id"))
    if not contact_id:
        raise ValueError("missing updated contact ID")
    return models.UpdatedContactTopics(
        contact_id=contact_id, topics=_items(row.get("topics"), _decode_topic_subscription, required=True)
    )


def _decode_topic_subscription(value: object) -> models.ContactTopicSubscription:
    row = _object(value)
    return models.ContactTopicSubscription(
        id=_text(row.get("id")), subscription=_text(row.get("subscription"))
    )


def decode_automation_reference(value: object) -> models.AutomationReference:
    return models.AutomationReference(id=_acknowledged_resource_id(value))


def decode_removed_suppression_batch(value: object) -> models.RemovedSuppressionBatch:
    rows = _items(_object(value).get("data"), decode_deleted_suppression, required=True)
    if not rows:
        raise ValueError("missing removal acknowledgements")
    return models.RemovedSuppressionBatch(data=rows)


def decode_sent_inbox_thread_email(value: object) -> models.SentInboxThreadEmail:
    return models.SentInboxThreadEmail(id=_acknowledged_resource_id(value))


def decode_sent_inbox_draft(value: object) -> models.SentInboxDraft:
    return models.SentInboxDraft(id=_acknowledged_resource_id(value))


def decode_event_send_reference(value: object) -> models.EventSendReference:
    event = _text(_object(value).get("event"))
    if not event:
        raise ValueError("missing event delivery acknowledgement")
    return models.EventSendReference(event=event)


def decode_replayed_webhook_event(value: object) -> models.WebhookEvent:
    _acknowledged_resource_id(value)
    return decode_webhook_event(value)


def decode_suppression_reference(value: object) -> models.SuppressionReference:
    return models.SuppressionReference(id=_acknowledged_resource_id(value))


def decode_suppression_batch(value: object) -> models.SuppressionBatch:
    items = _object(value).get("data")
    if not isinstance(items, list) or not items:
        raise ValueError("missing suppression acknowledgements")
    return models.SuppressionBatch(data=tuple(decode_suppression_reference(row) for row in items))


def validate_broadcast_detail(value: object) -> None:
    fields = _object(value)
    decode_broadcast(fields)
    for key in ("html", "text", "preview_text"):
        _text(fields.get(key))
    _items(fields.get("reply_to"), _text)


def _same_json(actual: object, expected: object) -> bool:
    if actual is models._ABSENT_JSON or expected is models._ABSENT_JSON:
        return actual is expected
    try:
        # Resend's Go implementation compares JSON numbers after decoding them as binary64.
        return _json_values_equal(_untyped_json(actual), _untyped_json(expected))
    except (ValueError, OverflowError):
        return False


def _json_values_equal(actual: object, expected: object) -> bool:
    if type(actual) is not type(expected):
        return False
    if isinstance(actual, list) and isinstance(expected, list):
        return len(actual) == len(expected) and all(
            _json_values_equal(a, b) for a, b in zip(actual, expected, strict=True)
        )
    if isinstance(actual, dict) and isinstance(expected, dict):
        return actual.keys() == expected.keys() and all(
            _json_values_equal(v, expected[k]) for k, v in actual.items()
        )
    return actual == expected


def _template_variable(value: object) -> models.TemplateVariable:
    row = _object(value)
    return models.TemplateVariable(
        key=_text(row.get("key")),
        type=_text(row.get("type")),
        fallback_value=row.get("fallback_value", models._ABSENT_JSON),
    )


def template_details_match(value: object, expected: models.CreateTemplateInput) -> bool:
    row = _object(value)
    actual = tuple(_text(row.get(key)) for key in ("html", "text", "from", "subject"))
    reply_to = _items(row.get("reply_to"), _text)
    variables = _items(row.get("variables"), _template_variable)
    return (
        actual == (expected.html, expected.text, expected.from_, expected.subject)
        and reply_to == expected.reply_to
        and len(variables) == len(expected.variables)
        and all(
            a.key == b.key and a.type == b.type and _same_json(a.fallback_value, b.fallback_value)
            for a, b in zip(variables, expected.variables, strict=True)
        )
    )


def _automation_step(value: object) -> models.AutomationStep:
    row = _object(value)
    return models.AutomationStep(
        key=_text(row.get("key")), type=_text(row.get("type")), config=row.get("config", models._ABSENT_JSON)
    )


def _automation_connection(value: object) -> models.AutomationConnection:
    row = _object(value)
    return models.AutomationConnection(
        from_=_text(row.get("from")), to=_text(row.get("to")), type=_text(row.get("type"))
    )


def automation_details_match(value: object, expected: models.CreateAutomationInput) -> bool:
    row = _object(value)
    steps = _items(row.get("steps"), _automation_step)
    connections = _items(row.get("connections"), _automation_connection)
    return (
        connections == expected.connections
        and len(steps) == len(expected.steps)
        and all(
            a.key == b.key
            and a.type == b.type
            and a.config is not models._ABSENT_JSON
            and _same_json(a.config, b.config)
            for a, b in zip(steps, expected.steps, strict=True)
        )
    )
