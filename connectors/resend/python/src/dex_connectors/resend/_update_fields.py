# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Construct validated fields for Resend PATCH operations."""

import calendar
import re

from . import models
from ._resource_fields import _untyped_json
from ._resource_paths import _GO_SPACE


def update_contact(value: models.UpdateContactInput) -> dict[str, object]:
    return {"first_name": value.first_name, "last_name": value.last_name, "unsubscribed": value.unsubscribed}


def update_segment(value: models.UpdateSegmentInput) -> dict[str, object]:
    if not value.name.strip(_GO_SPACE):
        raise ValueError("a segment name is required")
    return {"name": value.name}


def update_topic(value: models.UpdateTopicInput) -> dict[str, object]:
    fields: dict[str, object] = {}
    if value.name is not None:
        if not value.name.strip(_GO_SPACE) or len(value.name.encode()) > 50:
            raise ValueError("invalid topic name")
        fields["name"] = value.name
    if value.description is not None:
        if len(value.description.encode()) > 200:
            raise ValueError("invalid topic description")
        fields["description"] = value.description
    if value.visibility is not None:
        if value.visibility not in {"", "public", "private"}:
            raise ValueError("invalid topic visibility")
        fields["visibility"] = value.visibility
    if not fields:
        raise ValueError("no topic fields selected")
    return fields


def update_inbox_label(value: models.UpdateInboxLabelInput) -> dict[str, object]:
    fields: dict[str, object] = {}
    if value.name is not None:
        if not value.name.strip(_GO_SPACE):
            raise ValueError("invalid label name")
        fields["name"] = value.name
    if value.color is not None:
        if re.fullmatch(r"#[0-9a-fA-F]{6}", value.color) is None:
            raise ValueError("invalid label color")
        fields["color"] = value.color
    if not fields:
        raise ValueError("no label fields selected")
    return fields


def update_domain(value: models.UpdateDomainInput) -> dict[str, object]:
    fields: dict[str, object] = {}
    if value.open_tracking is not None:
        fields["open_tracking"] = value.open_tracking
    if value.click_tracking is not None:
        fields["click_tracking"] = value.click_tracking
    if value.tracking_subdomain is not None:
        if not value.tracking_subdomain.strip(_GO_SPACE):
            raise ValueError("invalid tracking subdomain")
        fields["tracking_subdomain"] = value.tracking_subdomain
    if value.tls is not None:
        if value.tls not in {"enforced", "opportunistic"}:
            raise ValueError("invalid TLS setting")
        fields["tls"] = value.tls
    capabilities = {
        k: v for k, v in (("sending", value.sending), ("receiving", value.receiving)) if v is not None
    }
    if any(setting not in {"enabled", "disabled"} for setting in capabilities.values()) or (
        value.sending == value.receiving == "disabled"
    ):
        raise ValueError("invalid domain capabilities")
    if capabilities:
        fields["capabilities"] = capabilities
    if not fields:
        raise ValueError("no domain settings selected")
    return fields


def update_inbox(value: models.UpdateInboxInput) -> dict[str, object]:
    fields: dict[str, object] = {}
    if value.name is not None:
        if not value.name.strip(_GO_SPACE):
            raise ValueError("invalid inbox name")
        fields["name"] = value.name
    if value.from_name is not None:
        fields["from_name"] = value.from_name
    if not fields:
        raise ValueError("no inbox fields selected")
    return fields


def update_inbox_thread(value: models.UpdateInboxThreadInput) -> dict[str, object]:
    fields: dict[str, object] = {}
    if value.read is not None:
        fields["read"] = value.read
    if value.folder is not None:
        if value.folder not in {"inbox", "archive", "spam", "trash"}:
            raise ValueError("invalid thread folder")
        fields["folder"] = value.folder
    if not fields:
        raise ValueError("no thread fields selected")
    return fields


def _thread_labels(
    value: models.ChangeInboxThreadLabelsInput, minimum: int, maximum: int
) -> dict[str, object]:
    labels = value.labels
    selected = labels or ()
    if not minimum <= len(selected) <= maximum or any(not label.strip(_GO_SPACE) for label in selected):
        raise ValueError("invalid thread label IDs")
    return {"labels": labels}


def add_inbox_thread_labels(value: models.ChangeInboxThreadLabelsInput) -> dict[str, object]:
    return _thread_labels(value, 1, 10)


def set_inbox_thread_labels(value: models.ChangeInboxThreadLabelsInput) -> dict[str, object]:
    return _thread_labels(value, 0, 100)


def update_inbox_agent(value: models.UpdateInboxAgentInput) -> dict[str, object]:
    fields: dict[str, object] = {}
    if (
        value.clear_instructions
        and value.instructions is not None
        or value.clear_tone
        and value.tone is not None
    ):
        raise ValueError("ambiguous inbox agent update")
    if value.clear_instructions:
        fields["instructions"] = None
    elif value.instructions is not None:
        if not value.instructions.strip(_GO_SPACE):
            raise ValueError("blank agent instructions")
        fields["instructions"] = value.instructions
    if value.clear_tone:
        fields["tone"] = None
    elif value.tone is not None:
        if value.tone not in (
            "concise_professional",
            "concise_casual",
            "expanded_professional",
            "expanded_casual",
        ):
            raise ValueError("invalid agent tone")
        fields["tone"] = value.tone
    if value.actions is not None:
        if any(
            action
            not in (
                "draft_reply",
                "forward_thread",
                "add_labels",
                "assign_thread",
                "mark_as_spam",
                "archive",
                "move_to_trash",
            )
            for action in value.actions
        ):
            raise ValueError("invalid agent action")
        fields["actions"] = value.actions
    if not fields:
        raise ValueError("no agent settings selected")
    return fields


def update_broadcast(value: models.UpdateBroadcastInput) -> dict[str, object]:
    fields: dict[str, object] = {}
    if value.name is not None:
        if not value.name.strip(_GO_SPACE):
            raise ValueError("invalid name setting")
        fields["name"] = value.name
    if value.segment_id is not None:
        if not value.segment_id.strip(_GO_SPACE):
            raise ValueError("invalid segment_id setting")
        fields["segment_id"] = value.segment_id
    if value.from_ is not None:
        if not value.from_.strip(_GO_SPACE):
            raise ValueError("invalid from setting")
        fields["from"] = value.from_
    if value.subject is not None:
        if not value.subject.strip(_GO_SPACE):
            raise ValueError("invalid subject setting")
        fields["subject"] = value.subject
    if value.reply_to is not None:
        fields["reply_to"] = value.reply_to
    if value.preview_text is not None:
        fields["preview_text"] = value.preview_text
    if value.html is not None:
        fields["html"] = value.html
    if value.text is not None:
        fields["text"] = value.text
    if value.topic_id is not None:
        fields["topic_id"] = value.topic_id
    if not fields:
        raise ValueError("no update fields selected")
    return fields


def update_webhook(value: models.UpdateWebhookInput) -> dict[str, object]:
    fields: dict[str, object] = {}
    if value.endpoint is not None:
        if not value.endpoint.startswith("https://"):
            raise ValueError("invalid endpoint setting")
        fields["endpoint"] = value.endpoint
    if value.events is not None:
        if not value.events:
            raise ValueError("invalid events setting")
        fields["events"] = value.events
    if value.status is not None:
        if value.status not in ("enabled", "disabled"):
            raise ValueError("invalid status setting")
        fields["status"] = value.status
    if not fields:
        raise ValueError("no update fields selected")
    return fields


def update_inbox_draft(value: models.UpdateInboxDraftInput) -> dict[str, object]:
    fields: dict[str, object] = {}
    if value.to is not None:
        if any(not address.strip(_GO_SPACE) for address in value.to):
            raise ValueError("invalid to setting")
        fields["to"] = value.to
    if value.cc is not None:
        if any(not address.strip(_GO_SPACE) for address in value.cc):
            raise ValueError("invalid cc setting")
        fields["cc"] = value.cc
    if value.bcc is not None:
        if any(not address.strip(_GO_SPACE) for address in value.bcc):
            raise ValueError("invalid bcc setting")
        fields["bcc"] = value.bcc
    if value.subject is not None:
        fields["subject"] = value.subject
    if value.text is not None:
        fields["text"] = value.text
    if value.html is not None:
        fields["html"] = value.html
    if not fields:
        raise ValueError("no update fields selected")
    return fields


def update_event(value: models.UpdateEventInput) -> dict[str, object]:
    if value.schema is None:
        if value.clear_schema:
            return {"schema": None}
        raise ValueError("select a schema to replace or clear")
    if value.clear_schema or any(
        not key.strip(_GO_SPACE) or kind not in ("string", "number", "boolean", "date")
        for key, kind in value.schema.items()
    ):
        raise ValueError("invalid event schema replacement")
    return {"schema": value.schema}


_SCHEDULE_TIMESTAMP = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))"
)


def update_scheduled_email(
    value: models.UpdateScheduledEmailInput | models.SendBroadcastInput,
) -> dict[str, object]:
    timestamp = _SCHEDULE_TIMESTAMP.fullmatch(value.scheduled_at)
    if timestamp is None:
        raise ValueError("invalid scheduled email timestamp")
    year, month, day, hour, minute, second, offset_hour, offset_minute = map(int, timestamp.groups("0"))
    if not (
        1 <= month <= 12
        and 1 <= day <= calendar.monthrange(year, month)[1]
        and hour < 24
        and minute < 60
        and second < 60
        and offset_hour <= 24
        and offset_minute <= 60
    ):
        raise ValueError("invalid scheduled email timestamp")
    return {"scheduled_at": value.scheduled_at}


def update_contact_property(value: models.UpdateContactPropertyInput) -> dict[str, object]:
    fallback = value.fallback_value
    if isinstance(fallback, bool) or not isinstance(fallback, (str, int, float)):
        raise ValueError("a string or number fallback is required")
    return {"fallback_value": _untyped_json(fallback)}


def update_contact_topics(value: models.UpdateContactTopicsInput) -> dict[str, object]:
    topics = []
    for topic in value.topics or ():
        if not topic.id.strip(_GO_SPACE) or topic.subscription not in ("opt_in", "opt_out"):
            raise ValueError("invalid contact topic subscription")
        topics.append({"id": topic.id, "subscription": topic.subscription})
    return {"topics": topics}


def update_template(value: models.UpdateTemplateInput) -> dict[str, object]:
    fields: dict[str, object] = {
        key: item
        for key, item in {
            "name": value.name,
            "alias": value.alias,
            "from": value.from_,
            "subject": value.subject,
            "reply_to": value.reply_to,
            "html": value.html,
            "text": value.text,
        }.items()
        if item is not None
    }
    if value.variables is not None:
        variables = []
        for variable in value.variables:
            row: dict[str, object] = {"key": variable.key, "type": variable.type}
            if variable.fallback_value is not models._ABSENT_JSON:
                row["fallback_value"] = variable.fallback_value
            variables.append(row)
        fields["variables"] = variables
    if not fields:
        raise ValueError("no template fields selected")
    return fields


def update_automation(value: models.UpdateAutomationInput) -> dict[str, object]:
    fields: dict[str, object] = {}
    if value.name is not None:
        if not value.name.strip(_GO_SPACE):
            raise ValueError("blank automation name")
        fields["name"] = value.name
    if value.status is not None:
        if value.status not in ("enabled", "disabled"):
            raise ValueError("invalid automation status")
        fields["status"] = value.status
    if (value.steps is None) != (value.connections is None):
        raise ValueError("steps and connections must be replaced together")
    if value.steps is not None and value.connections is not None:
        if not 1 <= len(value.steps) <= 150:
            raise ValueError("automation requires one to 150 steps")
        keys = set()
        nodes = []
        for node in value.steps:
            if (
                not node.key.strip(_GO_SPACE)
                or node.key in keys
                or node.type not in _NODE_TYPES
                or node.config is models._ABSENT_JSON
            ):
                raise ValueError("invalid automation step")
            keys.add(node.key)
            nodes.append({"key": node.key, "type": node.type, "config": node.config})
        if not any(node.type == "trigger" for node in value.steps):
            raise ValueError("automation requires a trigger")
        edges = []
        for edge in value.connections:
            if edge.from_ not in keys or edge.to not in keys or edge.type not in _EDGE_TYPES:
                raise ValueError("invalid automation connection")
            row = {"from": edge.from_, "to": edge.to}
            if edge.type:
                row["type"] = edge.type
            edges.append(row)
        fields.update(steps=nodes, connections=edges)
    if not fields:
        raise ValueError("no automation fields selected")
    return fields


_NODE_TYPES = {
    "trigger",
    "send_email",
    "delay",
    "wait_for_event",
    "condition",
    "contact_update",
    "contact_delete",
    "add_to_segment",
}
_EDGE_TYPES = {"", "default", "condition_met", "condition_not_met", "timeout", "event_received"}


def batch_remove_suppressions(value: models.BatchRemoveSuppressionsInput) -> dict[str, object]:
    if bool(value.emails) == bool(value.ids):
        raise ValueError("select exactly one of emails and ids")
    selected = value.emails or value.ids
    if not selected or len(selected) > 100 or any(not entry.strip(_GO_SPACE) for entry in selected):
        raise ValueError("expected one to 100 nonblank values")
    return {"emails" if value.emails else "ids": selected}


def create_contact(value: models.CreateContactInput) -> dict[str, object]:
    if "@" not in value.email:
        raise ValueError("valid contact email is required")
    return {
        "email": value.email,
        "first_name": value.first_name,
        "last_name": value.last_name,
        "unsubscribed": value.unsubscribed,
    }


def create_inbox(value: models.CreateInboxInput) -> dict[str, object]:
    if "@" not in value.email_address:
        raise ValueError("valid inbox email address is required")
    fields: dict[str, object] = {"email_address": value.email_address, "forwarding": value.forwarding}
    if value.name:
        fields["name"] = value.name
    if value.from_name:
        fields["from_name"] = value.from_name
    return fields


def create_suppression(value: models.CreateSuppressionInput) -> dict[str, object]:
    if not value.email.strip(_GO_SPACE):
        raise ValueError("email is required")
    return {"email": value.email}


def batch_add_suppressions(value: models.BatchAddSuppressionsInput) -> dict[str, object]:
    if not 1 <= len(value.emails) <= 100 or any(not email.strip(_GO_SPACE) for email in value.emails):
        raise ValueError("1 through 100 nonblank emails are required")
    return {"emails": value.emails}


def send_broadcast(value: models.SendBroadcastInput) -> dict[str, object] | None:
    return update_scheduled_email(value) if value.scheduled_at else None


def create_segment(value: models.CreateSegmentInput) -> dict[str, object]:
    if not value.name.strip(_GO_SPACE):
        raise ValueError("a segment name is required")
    return {"name": value.name}


def create_topic(value: models.CreateTopicInput) -> dict[str, object]:
    if value.default_subscription not in {"opt_in", "opt_out"}:
        raise ValueError("invalid topic subscription")
    fields = update_topic(
        models.UpdateTopicInput(
            name=value.name, description=value.description or None, visibility=value.visibility or None
        )
    )
    fields["default_subscription"] = value.default_subscription
    return fields


def create_inbox_label(value: models.CreateInboxLabelInput) -> dict[str, object]:
    return update_inbox_label(models.UpdateInboxLabelInput(name=value.name, color=value.color or None))


def create_domain(value: models.CreateDomainInput | models.CreateDomainClaimInput) -> dict[str, object]:
    if not value.name.strip(_GO_SPACE) or any(character in value.name for character in " /\t\n"):
        raise ValueError("invalid domain name")
    return {"name": value.name}


def create_domain_claim(value: models.CreateDomainClaimInput) -> dict[str, object]:
    fields = create_domain(value)
    if value.region not in {"", "us-east-1", "eu-west-1", "sa-east-1", "ap-northeast-1"}:
        raise ValueError("invalid sending region")
    if value.region:
        fields["region"] = value.region
    if value.tracking_subdomain:
        fields["tracking_subdomain"] = value.tracking_subdomain
    if value.custom_return_path:
        fields["custom_return_path"] = value.custom_return_path
    if value.open_tracking is not None:
        fields["open_tracking"] = value.open_tracking
    if value.click_tracking is not None:
        fields["click_tracking"] = value.click_tracking
    return fields


def create_contact_property(value: models.CreateContactPropertyInput) -> dict[str, object]:
    if not re.fullmatch(r"[a-zA-Z0-9_]{1,50}", value.key) or value.type not in {"string", "number"}:
        raise ValueError("invalid property key or type")
    fields: dict[str, object] = {"key": value.key, "type": value.type}
    if value.fallback_value is not None:
        if isinstance(value.fallback_value, str) != (value.type == "string"):
            raise ValueError("fallback must match the property type")
        fields.update(
            update_contact_property(models.UpdateContactPropertyInput(fallback_value=value.fallback_value))
        )
    return fields


def create_webhook(value: models.CreateWebhookInput) -> dict[str, object]:
    if (
        not value.endpoint.startswith("https://")
        or not value.events
        or any(not event.strip(_GO_SPACE) for event in value.events)
    ):
        raise ValueError("an HTTPS endpoint and nonblank event types are required")
    return {"endpoint": value.endpoint, "events": list(value.events)}


def create_event(value: models.CreateEventInput) -> dict[str, object]:
    if not value.name.strip(_GO_SPACE) or value.name.startswith("resend:"):
        raise ValueError("invalid event name")
    fields: dict[str, object] = {"name": value.name}
    if value.schema is not None:
        fields.update(update_event(models.UpdateEventInput(schema=value.schema)))
    return fields


def create_broadcast(value: models.CreateBroadcastInput) -> dict[str, object]:
    if not value.html and not value.text:
        raise ValueError("a broadcast requires HTML or text")
    fields = update_broadcast(
        models.UpdateBroadcastInput(
            name=value.name,
            segment_id=value.segment_id,
            from_=value.from_,
            subject=value.subject,
            reply_to=value.reply_to or None,
            preview_text=value.preview_text or None,
            html=value.html or None,
            text=value.text or None,
            topic_id=value.topic_id or None,
        )
    )
    fields["send"] = False
    return fields


def create_template(value: models.CreateTemplateInput) -> dict[str, object]:
    if not value.name.strip(_GO_SPACE) or not value.html.strip(_GO_SPACE):
        raise ValueError("template name and HTML are required")
    return update_template(
        models.UpdateTemplateInput(
            name=value.name,
            html=value.html,
            alias=value.alias or None,
            from_=value.from_ or None,
            subject=value.subject or None,
            reply_to=value.reply_to or None,
            text=value.text or None,
            variables=value.variables or None,
        )
    )


def create_automation(value: models.CreateAutomationInput) -> dict[str, object]:
    if value.connections is None:
        raise ValueError("automation connections must be supplied")
    return update_automation(
        models.UpdateAutomationInput(
            name=value.name, status=value.status or None, steps=value.steps, connections=value.connections
        )
    )
