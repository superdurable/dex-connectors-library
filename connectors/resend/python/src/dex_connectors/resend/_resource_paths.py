# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Build bounded Resend queries with the provider's path and cursor encoding."""

from urllib.parse import quote, urlencode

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
