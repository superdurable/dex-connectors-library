# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Validate and encode message content for keyed Resend inbox writes."""

from . import models
from ._resource_paths import _GO_SPACE


def _message_fields(
    value: models.ReplyInboxThreadEmailInput
    | models.ForwardInboxThreadEmailInput
    | models.CreateInboxDraftInput,
) -> dict[str, object]:
    fields: dict[str, object] = {}
    for key, text in (("subject", value.subject), ("text", value.text), ("html", value.html)):
        if text:
            fields[key] = text
    if value.cc:
        fields["cc"] = value.cc
    if value.bcc:
        fields["bcc"] = value.bcc
    return fields


def reply_inbox_thread_email(value: models.ReplyInboxThreadEmailInput) -> dict[str, object]:
    if not (value.html.strip(_GO_SPACE) or value.text.strip(_GO_SPACE)):
        raise ValueError("reply requires HTML or text")
    fields = _message_fields(value)
    if value.reply_all:
        fields["reply_all"] = True
    return fields


def forward_inbox_thread_email(value: models.ForwardInboxThreadEmailInput) -> dict[str, object]:
    if not value.to or any(not address.strip(_GO_SPACE) for address in value.to):
        raise ValueError("forward requires recipients")
    return {**_message_fields(value), "to": value.to}


def create_inbox_draft(value: models.CreateInboxDraftInput) -> dict[str, object]:
    recipients = (*value.to, *value.cc, *value.bcc)
    if (
        bool(value.thread_id) != bool(value.reply_to_email_id)
        or len(recipients) > 50
        or any(not address.strip(_GO_SPACE) for address in recipients)
        or not recipients
        and not any(text.strip(_GO_SPACE) for text in (value.subject, value.text, value.html))
    ):
        raise ValueError("invalid draft content")
    fields = _message_fields(value)
    if value.to:
        fields["to"] = value.to
    if value.thread_id:
        fields["thread_id"] = value.thread_id
        fields["reply_to_email_id"] = value.reply_to_email_id
    return fields
