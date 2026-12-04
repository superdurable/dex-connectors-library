# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Build bounded Resend queries with the provider's path and cursor encoding."""

import re
from calendar import monthrange
from urllib.parse import quote, urlencode
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from . import models

# Go's strings.TrimSpace uses the Unicode White_Space property.
_GO_SPACE = (
    "\t\n\v\f\r \x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005"
    "\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
)


def _segment(value: str, *, allow_whitespace: bool = False) -> str:
    if not isinstance(value, str) or not value or (not allow_whitespace and not value.strip(_GO_SPACE)):
        raise ValueError("missing Resend resource identifier")
    return quote(value, safe="$&+:=@")


def _page(
    limit: int, after: str, *, cursor_needs_limit: bool = False, filters: tuple[tuple[str, str], ...] = ()
) -> str:
    if (
        type(limit) is not int
        or not 0 <= limit <= 100
        or not isinstance(after, str)
        or (cursor_needs_limit and after and limit == 0)
    ):
        raise ValueError("invalid Resend pagination")
    fields = []
    if after:
        fields.append(("after", after))
    if limit:
        fields.append(("limit", str(limit)))
    fields.extend((key, value) for key, value in filters if value)
    return "?" + urlencode(fields) if fields else ""


def get_email(value: models.GetEmailInput) -> str:
    """Build the getEmail route."""
    return f"/emails/{_segment(value.id, allow_whitespace=True)}"


def list_emails(value: models.ListEmailsInput) -> str:
    """Build the listEmails route."""
    return "/emails" + _page(value.limit, value.after)


def get_topic(value: models.GetTopicInput) -> str:
    """Build the getTopic route."""
    return f"/topics/{_segment(value.id)}"


def list_topics(value: models.ListTopicsInput) -> str:
    """Build the listTopics route."""
    return "/topics" + _page(value.limit, value.after)


def list_email_attachments(value: models.ListEmailAttachmentsInput) -> str:
    """Build the listEmailAttachments route."""
    return f"/emails/{_segment(value.email_id)}/attachments" + _page(value.limit, value.after)


def get_email_attachment(value: models.GetEmailAttachmentInput) -> str:
    """Build the getEmailAttachment route."""
    return f"/emails/{_segment(value.email_id)}/attachments/{_segment(value.attachment_id)}"


def list_received_emails(value: models.ListReceivedEmailsInput) -> str:
    """Build the listReceivedEmails route."""
    return "/emails/receiving" + _page(value.limit, value.after)


def get_received_email(value: models.GetReceivedEmailInput) -> str:
    """Build the getReceivedEmail route."""
    return f"/emails/receiving/{_segment(value.id)}"


def list_received_email_attachments(value: models.ListReceivedEmailAttachmentsInput) -> str:
    """Build the listReceivedEmailAttachments route."""
    return f"/emails/receiving/{_segment(value.email_id)}/attachments" + _page(value.limit, value.after)


def get_received_email_attachment(value: models.GetReceivedEmailAttachmentInput) -> str:
    """Build the getReceivedEmailAttachment route."""
    return f"/emails/receiving/{_segment(value.email_id)}/attachments/{_segment(value.attachment_id)}"


def get_segment(value: models.GetSegmentInput) -> str:
    """Build the getSegment route."""
    return f"/segments/{_segment(value.id)}"


def list_segments(value: models.ListSegmentsInput) -> str:
    """Build the listSegments route."""
    return "/segments" + _page(value.limit, value.after)


def list_segment_contacts(value: models.ListSegmentContactsInput) -> str:
    """Build the listSegmentContacts route."""
    return f"/segments/{_segment(value.segment_id)}/contacts" + _page(value.limit, value.after)


def list_contact_segments(value: models.ListContactSegmentsInput) -> str:
    """Build the listContactSegments route."""
    return f"/contacts/{_segment(value.contact_id)}/segments" + _page(value.limit, value.after)


def get_contact_topics(value: models.GetContactTopicsInput) -> str:
    """Build the getContactTopics route."""
    return f"/contacts/{_segment(value.contact_id)}/topics" + _page(value.limit, value.after)


def list_contact_imports(value: models.ListContactImportsInput) -> str:
    """Build the listContactImports route."""
    if not isinstance(value.status, str) or (
        value.status and value.status not in ("queued", "in_progress", "completed", "failed")
    ):
        raise ValueError("invalid Resend status")
    return "/contacts/imports" + _page(value.limit, value.after, filters=(("status", value.status),))


def get_contact_import(value: models.GetContactImportInput) -> str:
    """Build the getContactImport route."""
    return f"/contacts/imports/{_segment(value.id)}"


def get_broadcast(value: models.GetBroadcastInput) -> str:
    """Build the getBroadcast route."""
    return f"/broadcasts/{_segment(value.id)}"


def list_broadcasts(value: models.ListBroadcastsInput) -> str:
    """Build the listBroadcasts route."""
    return "/broadcasts" + _page(value.limit, value.after)


def list_broadcast_clicked_links(value: models.ListBroadcastClickedLinksInput) -> str:
    """Build the listBroadcastClickedLinks route."""
    return f"/broadcasts/{_segment(value.id)}/clicked-links" + _page(value.limit, value.after)


def get_contact(value: models.GetContactInput) -> str:
    """Build the getContact route."""
    return f"/contacts/{_segment(value.id_or_email)}"


def list_contacts(value: models.ListContactsInput) -> str:
    """Build the listContacts route."""
    return "/contacts" + _page(value.limit, value.after)


def get_domain(value: models.GetDomainInput) -> str:
    """Build the getDomain route."""
    return f"/domains/{_segment(value.id)}"


def list_domains(value: models.ListDomainsInput) -> str:
    """Build the listDomains route."""
    return "/domains" + _page(value.limit, value.after, cursor_needs_limit=True)


def list_logs(value: models.ListLogsInput) -> str:
    """Build the listLogs route."""
    return "/logs" + _page(value.limit, value.after)


def get_log(value: models.GetLogInput) -> str:
    """Build the getLog route."""
    return f"/logs/{_segment(value.id)}"


def get_template(value: models.GetTemplateInput) -> str:
    """Build the getTemplate route."""
    return f"/templates/{_segment(value.id)}"


def list_templates(value: models.ListTemplatesInput) -> str:
    """Build the listTemplates route."""
    return "/templates" + _page(value.limit, value.after)


def list_suppressions(value: models.ListSuppressionsInput) -> str:
    """Build the listSuppressions route."""
    if not isinstance(value.origin, str) or (
        value.origin and value.origin not in ("bounce", "complaint", "manual")
    ):
        raise ValueError("invalid Resend origin")
    return "/suppressions" + _page(value.limit, value.after, filters=(("origin", value.origin),))


def get_suppression(value: models.GetSuppressionInput) -> str:
    """Build the getSuppression route."""
    return f"/suppressions/{_segment(value.suppression)}"


def get_webhook(value: models.GetWebhookInput) -> str:
    """Build the getWebhook route."""
    return f"/webhooks/{_segment(value.id)}"


def list_webhooks(value: models.ListWebhooksInput) -> str:
    """Build the listWebhooks route."""
    return "/webhooks" + _page(value.limit, value.after)


def list_webhook_events(value: models.ListWebhookEventsInput) -> str:
    """Build the listWebhookEvents route."""
    return f"/webhooks/{_segment(value.webhook_id)}/events" + _page(value.limit, value.after)


def get_webhook_event(value: models.GetWebhookEventInput) -> str:
    """Build the getWebhookEvent route."""
    return f"/webhooks/{_segment(value.webhook_id)}/events/{_segment(value.event_id)}"


def list_webhook_event_attempts(value: models.ListWebhookEventAttemptsInput) -> str:
    """Build the listWebhookEventAttempts route."""
    return f"/webhooks/{_segment(value.webhook_id)}/events/{_segment(value.event_id)}/attempts" + _page(
        value.limit, value.after
    )


def get_automation(value: models.GetAutomationInput) -> str:
    """Build the getAutomation route."""
    return f"/automations/{_segment(value.id)}"


def list_automations(value: models.ListAutomationsInput) -> str:
    """Build the listAutomations route."""
    if not isinstance(value.status, str) or (value.status and value.status not in ("enabled", "disabled")):
        raise ValueError("invalid Resend status")
    return "/automations" + _page(value.limit, value.after, filters=(("status", value.status),))


def list_automation_runs(value: models.ListAutomationRunsInput) -> str:
    """Build the listAutomationRuns route."""
    if not isinstance(value.status, str) or (
        value.status
        and any(
            item not in ("running", "completed", "failed", "cancelled") for item in value.status.split(",")
        )
    ):
        raise ValueError("invalid Resend status")
    return f"/automations/{_segment(value.automation_id)}/runs" + _page(
        value.limit, value.after, filters=(("status", value.status),)
    )


def get_automation_run(value: models.GetAutomationRunInput) -> str:
    """Build the getAutomationRun route."""
    return f"/automations/{_segment(value.automation_id)}/runs/{_segment(value.run_id)}"


def get_inbox(value: models.GetInboxInput) -> str:
    """Build the getInbox route."""
    return f"/inboxes/{_segment(value.id)}"


def list_inboxes(value: models.ListInboxesInput) -> str:
    """Build the listInboxes route."""
    return "/inboxes" + _page(value.limit, value.after)


def get_inbox_agent(value: models.GetInboxAgentInput) -> str:
    """Build the getInboxAgent route."""
    return f"/inboxes/{_segment(value.inbox_id)}/agent"


def list_inbox_labels(value: models.ListInboxLabelsInput) -> str:
    """Build the listInboxLabels route."""
    return f"/inboxes/{_segment(value.inbox_id)}/labels"


def get_inbox_thread(value: models.GetInboxThreadInput) -> str:
    """Build the getInboxThread route."""
    return f"/inboxes/{_segment(value.inbox_id)}/threads/{_segment(value.thread_id)}"


def get_domain_claim(value: models.GetDomainClaimInput) -> str:
    """Build the getDomainClaim route."""
    return f"/domains/{_segment(value.domain_id)}/claim"


def _cursor_fields(limit: int, after: str, before: str) -> dict[str, str]:
    if type(limit) is not int or not 0 <= limit <= 100 or (after and before):
        raise ValueError("invalid Resend pagination")
    return {"limit": str(limit) if limit else "", "after": after, "before": before}


def _filtered_path(path: str, fields: dict[str, str]) -> str:
    if not all(isinstance(value, str) for value in fields.values()):
        raise ValueError("invalid Resend query parameter")
    query = urlencode(sorted((key, value) for key, value in fields.items() if value))
    return f"{path}?{query}" if query else path


def _optional_flag(value: bool | None) -> str:
    if value is None:
        return ""
    if type(value) is not bool:
        raise ValueError("invalid Resend filter flag")
    return "true" if value else "false"


def _joined_filter(values: tuple[str, ...], maximum: int) -> str:
    if (
        not isinstance(values, (tuple, list))
        or len(values) > maximum
        or any(not isinstance(value, str) or not value.strip(_GO_SPACE) for value in values)
    ):
        raise ValueError("invalid Resend filter list")
    return ",".join(values)


def _thread_fields(value: models.ListInboxThreadsInput | models.SearchInboxThreadsInput) -> dict[str, str]:
    if not isinstance(value.folders, (tuple, list)) or any(
        folder not in ("inbox", "archive", "spam", "sent", "trash") for folder in value.folders
    ):
        raise ValueError("invalid inbox folder")
    return {
        **_cursor_fields(value.limit, value.after, value.before),
        "folders": ",".join(value.folders),
        "labels": _joined_filter(value.labels, 50),
        "read": _optional_flag(value.read),
    }


def list_inbox_threads(value: models.ListInboxThreadsInput) -> str:
    """Build the filtered thread listing."""
    return _filtered_path(f"/inboxes/{_segment(value.inbox_id)}/threads", _thread_fields(value))


def search_inbox_threads(value: models.SearchInboxThreadsInput) -> str:
    """Build the thread search with participant, time and attachment filters."""
    if not isinstance(value.query, str) or len(value.query.encode()) > 256:
        raise ValueError("invalid inbox search query")
    _segment(value.inbox_id)
    # Go appends /search to URL.Path, then re-escapes the entire decoded path.
    inbox = quote(value.inbox_id, safe="/$&+:=@,;")
    fields = {
        **_thread_fields(value),
        "query": value.query,
        "from": _joined_filter(value.from_, 20),
        "to": _joined_filter(value.to, 20),
        "cc": _joined_filter(value.cc, 20),
        "bcc": _joined_filter(value.bcc, 20),
        "has_attachment": _optional_flag(value.has_attachment),
        "start_date": value.start_date,
        "end_date": value.end_date,
    }
    return _filtered_path(f"/inboxes/{inbox}/threads/search", fields)


def list_inbox_thread_emails(value: models.ListInboxThreadEmailsInput) -> str:
    """Build a thread email page."""
    path = f"/inboxes/{_segment(value.inbox_id)}/threads/{_segment(value.thread_id)}/emails"
    return _filtered_path(path, _cursor_fields(value.limit, value.after, value.before))


def get_inbox_thread_email(value: models.GetInboxThreadEmailInput) -> str:
    """Build a single thread email lookup."""
    thread = f"/inboxes/{_segment(value.inbox_id)}/threads/{_segment(value.thread_id)}"
    return f"{thread}/emails/{_segment(value.email_id)}"


def list_inbox_drafts(value: models.ListInboxDraftsInput) -> str:
    """Build a draft page."""
    return _filtered_path(
        f"/inboxes/{_segment(value.inbox_id)}/drafts", _cursor_fields(value.limit, value.after, value.before)
    )


def get_inbox_draft(value: models.GetInboxDraftInput) -> str:
    """Build a single draft lookup."""
    return f"/inboxes/{_segment(value.inbox_id)}/drafts/{_segment(value.draft_id)}"


def list_broadcast_recipients(value: models.ListBroadcastRecipientsInput) -> str:
    """Build a recipient page for a broadcast event type."""
    if value.type not in (
        "sent",
        "delivered",
        "opened",
        "clicked",
        "bounced",
        "complained",
        "unsubscribed",
        "suppressed",
    ):
        raise ValueError("invalid broadcast event type")
    if value.bounce_type and (
        value.type != "bounced" or value.bounce_type not in ("permanent", "transient", "undetermined")
    ):
        raise ValueError("invalid bounce filter")
    fields = {
        **_cursor_fields(value.limit, value.after, ""),
        "type": value.type,
        "email": value.email,
        "bounce_type": value.bounce_type,
    }
    return _filtered_path(f"/broadcasts/{_segment(value.id)}/recipients", fields)


def get_contact_property(value: models.GetContactPropertyInput) -> str:
    """Build the getContactProperty provider route."""
    return f"/contact-properties/{_segment(value.id)}"


def list_contact_properties(value: models.ListContactPropertiesInput) -> str:
    """Build the listContactProperties provider route."""
    return "/contact-properties" + _page(value.limit, value.after)


def get_event(value: models.GetEventInput) -> str:
    """Build the getEvent provider route."""
    return f"/events/{_segment(value.identifier)}"


def list_events(value: models.ListEventsInput) -> str:
    """Build the listEvents provider route."""
    return "/events" + _page(value.limit, value.after)


_METRIC_NAMES = frozenset(
    [
        "received",
        "delivered",
        "complained",
        "suppressed",
        "bounced",
        "bounced_transient",
        "bounced_permanent",
        "bounced_undetermined",
        "opened",
        "clicked",
        "unsubscribed",
        "delivery_delayed",
        "failed",
        "sent",
        "unique_opened",
        "unique_clicked",
        "delivery_rate",
        "open_rate",
        "click_rate",
        "bounce_rate",
        "complaint_rate",
        "unsubscribe_rate",
    ]
)
_REPORT_DATE = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})(?:T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2})))?"
)


def _valid_report_date(value: str) -> bool:
    if not value:
        return True
    match = _REPORT_DATE.fullmatch(value)
    if not match:
        return False
    year, month, day, hour, minute, second, offset_hour, offset_minute = map(int, match.groups("0"))
    return (
        1 <= month <= 12
        and 1 <= day <= monthrange(year, month)[1]
        and hour < 24
        and minute < 60
        and second < 60
        and offset_hour <= 24
        and offset_minute <= 60
    )


def get_usage(value: models.GetUsageInput) -> str:
    """Validate the account usage period."""
    if value.period not in ("", "all", "monthly", "daily"):
        raise ValueError("invalid usage period")
    return "/usage"


def get_email_metrics(value: models.GetEmailMetricsInput) -> str:
    """Validate and encode date, grouping and resource filters for the metrics report."""
    if not all(_valid_report_date(date) for date in (value.start_date, value.end_date)):
        raise ValueError("invalid metrics date")
    if value.timezone not in ("", "UTC", "Local"):
        try:
            ZoneInfo(value.timezone)
        except ZoneInfoNotFoundError as error:
            raise ValueError("invalid metrics timezone") from error
    if value.granularity not in ("", "hourly", "daily", "weekly", "monthly"):
        raise ValueError("invalid metrics granularity")
    if any(m not in _METRIC_NAMES for m in value.metrics) or any(
        d not in ("period", "domain", "email", "broadcast") for d in value.dimensions
    ):
        raise ValueError("invalid metrics selection")
    if ("email" in value.dimensions or value.email_ids) and (
        "broadcast" in value.dimensions or value.broadcast_ids
    ):
        raise ValueError("email and broadcast filters cannot be combined")
    fields = {
        "start_date": value.start_date,
        "end_date": value.end_date,
        "granularity": value.granularity,
        "timezone": value.timezone,
        "metrics": ",".join(value.metrics),
        "dimensions": ",".join(value.dimensions),
    }
    for key, ids in (
        ("domain_id", value.domain_ids),
        ("email_id", value.email_ids),
        ("broadcast_id", value.broadcast_ids),
    ):
        if any("," in identifier for identifier in ids):
            raise ValueError("invalid metrics resource ID")
        fields[key] = _joined_filter(ids, 100)
    return _filtered_path("/emails/metrics", fields)


def delete_contact(value: models.DeleteContactInput) -> str:
    return f"/contacts/{_segment(value.id_or_email)}"


def delete_domain(value: models.DeleteDomainInput) -> str:
    return f"/domains/{_segment(value.id)}"


def delete_topic(value: models.DeleteTopicInput) -> str:
    return f"/topics/{_segment(value.id)}"


def delete_segment(value: models.DeleteSegmentInput) -> str:
    return f"/segments/{_segment(value.id)}"


def delete_contact_property(value: models.DeleteContactPropertyInput) -> str:
    return f"/contact-properties/{_segment(value.id)}"


def delete_broadcast(value: models.DeleteBroadcastInput) -> str:
    return f"/broadcasts/{_segment(value.id)}"


def delete_template(value: models.DeleteTemplateInput) -> str:
    return f"/templates/{_segment(value.id)}"


def delete_suppression(value: models.DeleteSuppressionInput) -> str:
    return f"/suppressions/{_segment(value.suppression)}"


def delete_webhook(value: models.DeleteWebhookInput) -> str:
    return f"/webhooks/{_segment(value.id)}"


def delete_event(value: models.DeleteEventInput) -> str:
    return f"/events/{_segment(value.identifier)}"


def delete_automation(value: models.DeleteAutomationInput) -> str:
    return f"/automations/{_segment(value.id)}"


def delete_inbox(value: models.DeleteInboxInput) -> str:
    return f"/inboxes/{_segment(value.id)}"


def delete_inbox_label(value: models.DeleteInboxLabelInput) -> str:
    return f"/inboxes/{_segment(value.inbox_id)}/labels/{_segment(value.label_id)}"


def delete_inbox_thread(value: models.DeleteInboxThreadInput) -> str:
    return f"/inboxes/{_segment(value.inbox_id)}/threads/{_segment(value.thread_id)}"


def delete_inbox_draft(value: models.DeleteInboxDraftInput) -> str:
    return f"/inboxes/{_segment(value.inbox_id)}/drafts/{_segment(value.draft_id)}"


def stop_automation(value: models.StopAutomationInput) -> str:
    return f"/automations/{_segment(value.id)}/stop"


def publish_template(value: models.PublishTemplateInput) -> str:
    return f"/templates/{_segment(value.id)}/publish"


def cancel_broadcast(value: models.CancelBroadcastInput) -> str:
    return f"/broadcasts/{_segment(value.id)}/cancel"


def verify_domain(value: models.VerifyDomainInput) -> str:
    return f"/domains/{_segment(value.id)}/verify"


def cancel_scheduled_email(value: models.CancelScheduledEmailInput) -> str:
    return f"/emails/{_segment(value.id)}/cancel"


def verify_domain_claim(value: models.VerifyDomainClaimInput) -> str:
    return f"/domains/{_segment(value.domain_id)}/claim/verify"


def contact_segment(value: models.ContactSegmentInput) -> str:
    return f"/contacts/{_segment(value.contact_id)}/segments/{_segment(value.segment_id)}"


def update_contact(value: models.UpdateContactInput) -> str:
    return f"/contacts/{_segment(value.id_or_email)}"


def update_domain(value: models.UpdateDomainInput) -> str:
    return f"/domains/{_segment(value.id)}"


def update_segment(value: models.UpdateSegmentInput) -> str:
    return f"/segments/{_segment(value.id)}"


def update_topic(value: models.UpdateTopicInput) -> str:
    return f"/topics/{_segment(value.id)}"


def update_inbox_label(value: models.UpdateInboxLabelInput) -> str:
    return f"/inboxes/{_segment(value.inbox_id)}/labels/{_segment(value.label_id)}"


def update_inbox(value: models.UpdateInboxInput) -> str:
    return f"/inboxes/{_segment(value.id)}"


def update_inbox_thread(value: models.UpdateInboxThreadInput) -> str:
    return f"/inboxes/{_segment(value.inbox_id)}/threads/{_segment(value.thread_id)}"


def change_inbox_thread_labels(value: models.ChangeInboxThreadLabelsInput) -> str:
    return f"/inboxes/{_segment(value.inbox_id)}/threads/{_segment(value.thread_id)}/labels"


def remove_inbox_thread_label(value: models.RemoveInboxThreadLabelInput) -> str:
    return (
        f"/inboxes/{_segment(value.inbox_id)}/threads/{_segment(value.thread_id)}"
        f"/labels/{_segment(value.label_id)}"
    )


def update_inbox_agent(value: models.UpdateInboxAgentInput) -> str:
    return f"/inboxes/{_segment(value.inbox_id)}/agent"


def update_broadcast(value: models.UpdateBroadcastInput) -> str:
    return f"/broadcasts/{_segment(value.id)}"


def update_webhook(value: models.UpdateWebhookInput) -> str:
    return f"/webhooks/{_segment(value.id)}"


def update_inbox_draft(value: models.UpdateInboxDraftInput) -> str:
    return f"/inboxes/{_segment(value.inbox_id)}/drafts/{_segment(value.draft_id)}"


def update_event(value: models.UpdateEventInput) -> str:
    return f"/events/{_segment(value.identifier)}"


def update_scheduled_email(value: models.UpdateScheduledEmailInput) -> str:
    return f"/emails/{_segment(value.id)}"


def update_contact_property(value: models.UpdateContactPropertyInput) -> str:
    return f"/contact-properties/{_segment(value.id)}"


def update_contact_topics(value: models.UpdateContactTopicsInput) -> str:
    return f"/contacts/{_segment(value.contact_id)}/topics"


def update_template(value: models.UpdateTemplateInput) -> str:
    return f"/templates/{_segment(value.id)}"


def update_automation(value: models.UpdateAutomationInput) -> str:
    return f"/automations/{_segment(value.id)}"


def reply_inbox_thread_email(value: models.ReplyInboxThreadEmailInput) -> str:
    thread = f"/inboxes/{_segment(value.inbox_id)}/threads/{_segment(value.thread_id)}"
    return f"{thread}/emails/{_segment(value.email_id)}/reply"


def forward_inbox_thread_email(value: models.ForwardInboxThreadEmailInput) -> str:
    thread = f"/inboxes/{_segment(value.inbox_id)}/threads/{_segment(value.thread_id)}"
    return f"{thread}/emails/{_segment(value.email_id)}/forward"


def create_inbox_draft(value: models.CreateInboxDraftInput) -> str:
    return f"/inboxes/{_segment(value.inbox_id)}/drafts"


def send_inbox_draft(value: models.SendInboxDraftInput) -> str:
    return f"/inboxes/{_segment(value.inbox_id)}/drafts/{_segment(value.draft_id)}/send"


def duplicate_automation(value: models.DuplicateAutomationInput) -> str:
    return f"/automations/{_segment(value.id)}/duplicate"


def duplicate_broadcast(value: models.DuplicateBroadcastInput) -> str:
    return f"/broadcasts/{_segment(value.id)}/duplicate"


def duplicate_template(value: models.DuplicateTemplateInput) -> str:
    return f"/templates/{_segment(value.id)}/duplicate"


def replay_webhook_event(value: models.ReplayWebhookEventInput) -> str:
    return f"/webhooks/{_segment(value.webhook_id)}/events/{_segment(value.event_id)}/replay"
