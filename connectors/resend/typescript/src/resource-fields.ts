// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type * as Models from './generated/models.js';

function fields(value: unknown): Record<string, unknown> {
  if (value == null) return {};
  if (typeof value !== 'object' || Array.isArray(value)) throw new TypeError('invalid Resend record');
  return Object.fromEntries(Object.entries(value).map(([name, field]) => [name.toLowerCase(), field]));
}
function text(value: unknown): string {
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('invalid Resend text');
  return value;
}
function flag(value: unknown): boolean {
  if (value == null) return false;
  if (typeof value !== 'boolean') throw new TypeError('invalid Resend flag');
  return value;
}
function items<T>(value: unknown, decode: (value: unknown) => T, required = false): T[] {
  if (value == null && !required) return [];
  if (!Array.isArray(value)) throw new TypeError('invalid Resend array');
  return value.map(decode);
}

/** Read the public Email fields from a Resend response. */
export function decodeEmail(value: unknown): Models.Email {
  const row = fields(value);
  return {
    id: text(row.id),
    from: text(row.from),
    to: items(row.to, text),
    subject: text(row.subject),
    created_at: text(row.created_at),
  };
}

/** Read the public EmailPage fields from a Resend response. */
export function decodeEmailPage(value: unknown): Models.EmailPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeEmail, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public Topic fields from a Resend response. */
export function decodeTopic(value: unknown): Models.Topic {
  const row = fields(value);
  return {
    id: text(row.id),
    name: text(row.name),
    description: text(row.description),
    default_subscription: text(row.default_subscription),
    visibility: text(row.visibility),
  };
}

/** Read the public TopicPage fields from a Resend response. */
export function decodeTopicPage(value: unknown): Models.TopicPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeTopic, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public Segment fields from a Resend response. */
export function decodeSegment(value: unknown): Models.Segment {
  const row = fields(value);
  return {
    id: text(row.id),
    name: text(row.name),
  };
}

/** Read the public SegmentPage fields from a Resend response. */
export function decodeSegmentPage(value: unknown): Models.SegmentPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeSegment, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public Contact fields from a Resend response. */
export function decodeContact(value: unknown): Models.Contact {
  const row = fields(value);
  return {
    id: text(row.id),
    email: text(row.email),
    first_name: text(row.first_name),
    last_name: text(row.last_name),
    unsubscribed: flag(row.unsubscribed),
  };
}

/** Read the public ContactPage fields from a Resend response. */
export function decodeContactPage(value: unknown): Models.ContactPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeContact, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public ContactTopic fields from a Resend response. */
export function decodeContactTopic(value: unknown): Models.ContactTopic {
  const row = fields(value);
  return {
    id: text(row.id),
    name: text(row.name),
    description: text(row.description),
    subscription: text(row.subscription),
  };
}

/** Read the public ContactTopicPage fields from a Resend response. */
export function decodeContactTopicPage(value: unknown): Models.ContactTopicPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeContactTopic, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public Broadcast fields from a Resend response. */
export function decodeBroadcast(value: unknown): Models.Broadcast {
  const row = fields(value);
  return {
    id: text(row.id),
    name: text(row.name),
    segment_id: text(row.segment_id),
    from: text(row.from),
    subject: text(row.subject),
    status: text(row.status),
    topic_id: text(row.topic_id),
    created_at: text(row.created_at),
    scheduled_at: text(row.scheduled_at),
    sent_at: text(row.sent_at),
  };
}

/** Read the public BroadcastPage fields from a Resend response. */
export function decodeBroadcastPage(value: unknown): Models.BroadcastPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeBroadcast, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public Domain fields from a Resend response. */
export function decodeDomain(value: unknown): Models.Domain {
  const row = fields(value);
  return {
    id: text(row.id),
    name: text(row.name),
    status: text(row.status),
  };
}

/** Read the public DomainPage fields from a Resend response. */
export function decodeDomainPage(value: unknown): Models.DomainPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeDomain, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public Template fields from a Resend response. */
export function decodeTemplate(value: unknown): Models.Template {
  const row = fields(value);
  return {
    id: text(row.id),
    name: text(row.name),
    alias: text(row.alias),
    from: text(row.from),
    subject: text(row.subject),
    status: text(row.status),
    current_version_id: text(row.current_version_id),
    created_at: text(row.created_at),
    updated_at: text(row.updated_at),
    published_at: text(row.published_at),
    has_unpublished_versions: flag(row.has_unpublished_versions),
  };
}

/** Read the public TemplatePage fields from a Resend response. */
export function decodeTemplatePage(value: unknown): Models.TemplatePage {
  const row = fields(value);
  return {
    data: items(row.data, decodeTemplate, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public Suppression fields from a Resend response. */
export function decodeSuppression(value: unknown): Models.Suppression {
  const row = fields(value);
  return {
    id: text(row.id),
    email: text(row.email),
    origin: text(row.origin),
    source_id: text(row.source_id),
    created_at: text(row.created_at),
  };
}

/** Read the public SuppressionPage fields from a Resend response. */
export function decodeSuppressionPage(value: unknown): Models.SuppressionPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeSuppression, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public Webhook fields from a Resend response. */
export function decodeWebhook(value: unknown): Models.Webhook {
  const row = fields(value);
  return {
    id: text(row.id),
    endpoint: text(row.endpoint),
    events: items(row.events, text),
    status: text(row.status),
    created_at: text(row.created_at),
  };
}

/** Read the public WebhookPage fields from a Resend response. */
export function decodeWebhookPage(value: unknown): Models.WebhookPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeWebhook, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public WebhookEvent fields from a Resend response. */
export function decodeWebhookEvent(value: unknown): Models.WebhookEvent {
  const row = fields(value);
  return {
    id: text(row.id),
    type: text(row.type),
    created_at: text(row.created_at),
    status: text(row.status),
    next_attempt_at: text(row.next_attempt_at),
  };
}

/** Read the public WebhookEventPage fields from a Resend response. */
export function decodeWebhookEventPage(value: unknown): Models.WebhookEventPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeWebhookEvent, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public Automation fields from a Resend response. */
export function decodeAutomation(value: unknown): Models.Automation {
  const row = fields(value);
  return {
    id: text(row.id),
    name: text(row.name),
    status: text(row.status),
    created_at: text(row.created_at),
    updated_at: text(row.updated_at),
  };
}

/** Read the public AutomationPage fields from a Resend response. */
export function decodeAutomationPage(value: unknown): Models.AutomationPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeAutomation, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public AutomationRun fields from a Resend response. */
export function decodeAutomationRun(value: unknown): Models.AutomationRun {
  const row = fields(value);
  return {
    id: text(row.id),
    status: text(row.status),
    started_at: text(row.started_at),
    completed_at: text(row.completed_at),
    created_at: text(row.created_at),
  };
}

/** Read the public AutomationRunPage fields from a Resend response. */
export function decodeAutomationRunPage(value: unknown): Models.AutomationRunPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeAutomationRun, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public InboxAgentSettings fields from a Resend response. */
export function decodeInboxAgentSettings(value: unknown): Models.InboxAgentSettings {
  const row = fields(value);
  return {
    tone: text(row.tone),
    actions: items(row.actions, text, true),
  };
}

/** Read the public InboxLabel fields from a Resend response. */
export function decodeInboxLabel(value: unknown): Models.InboxLabel {
  const row = fields(value);
  return {
    id: text(row.id),
    name: text(row.name),
    color: text(row.color),
    created_at: text(row.created_at),
  };
}

/** Read the public InboxLabelList fields from a Resend response. */
export function decodeInboxLabelList(value: unknown): Models.InboxLabelList {
  const row = fields(value);
  return {
    data: items(row.data, decodeInboxLabel, true),
  };
}

/** Read the public InboxThreadReference fields from a Resend response. */
export function decodeInboxThreadReference(value: unknown): Models.InboxThreadReference {
  const row = fields(value);
  return {
    id: text(row.id),
    folder: text(row.folder),
    read: flag(row.read),
  };
}

/** Read the public DomainClaimRecord fields from a Resend response. */
export function decodeDomainClaimRecord(value: unknown): Models.DomainClaimRecord {
  const row = fields(value);
  return {
    type: text(row.type),
    name: text(row.name),
    value: text(row.value),
    ttl: text(row.ttl),
  };
}

/** Read the public DomainClaim fields from a Resend response. */
export function decodeDomainClaim(value: unknown): Models.DomainClaim {
  const row = fields(value);
  return {
    id: text(row.id),
    name: text(row.name),
    status: text(row.status),
    domain_id: text(row.domain_id),
    region: text(row.region),
    record: decodeDomainClaimRecord(row.record),
  };
}
