# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Construct validated fields for Resend PATCH operations."""

import re

from . import models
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
