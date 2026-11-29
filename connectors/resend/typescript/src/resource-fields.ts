// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { isDeepStrictEqual } from 'node:util';
import { decodeSignedInteger } from './generated/models.js';
import type * as Models from './generated/models.js';

function fields(value: unknown): Record<string, unknown> {
  if (value == null) return {};
  if (typeof value !== 'object' || Object.getPrototypeOf(value) !== Object.prototype)
    throw new TypeError('invalid Resend record');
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

/** Read the public EmailAttachment fields from a Resend response. */
export function decodeEmailAttachment(value: unknown): Models.EmailAttachment {
  const row = fields(value);
  return {
    id: text(row.id),
    filename: text(row.filename),
    content_type: text(row.content_type),
    content_id: text(row.content_id),
    content_disposition: text(row.content_disposition),
    size: decodeSignedInteger(row.size ?? 0),
  };
}

/** Read the public EmailAttachmentPage fields from a Resend response. */
export function decodeEmailAttachmentPage(value: unknown): Models.EmailAttachmentPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeEmailAttachment, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public ReceivedEmail fields from a Resend response. */
export function decodeReceivedEmail(value: unknown): Models.ReceivedEmail {
  const row = fields(value);
  return {
    id: text(row.id),
    from: text(row.from),
    to: items(row.to, text),
    subject: text(row.subject),
    message_id: text(row.message_id),
    created_at: text(row.created_at),
    attachments: items(row.attachments, decodeEmailAttachment),
  };
}

/** Read the public ReceivedEmailPage fields from a Resend response. */
export function decodeReceivedEmailPage(value: unknown): Models.ReceivedEmailPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeReceivedEmail, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public ContactImportCounts fields from a Resend response. */
export function decodeContactImportCounts(value: unknown): Models.ContactImportCounts {
  const row = fields(value);
  return {
    total: decodeSignedInteger(row.total ?? 0),
    created: decodeSignedInteger(row.created ?? 0),
    updated: decodeSignedInteger(row.updated ?? 0),
    skipped: decodeSignedInteger(row.skipped ?? 0),
    failed: decodeSignedInteger(row.failed ?? 0),
  };
}

/** Read the public ContactImport fields from a Resend response. */
export function decodeContactImport(value: unknown): Models.ContactImport {
  const row = fields(value);
  return {
    id: text(row.id),
    status: text(row.status),
    created_at: text(row.created_at),
    completed_at: text(row.completed_at),
    counts: decodeContactImportCounts(row.counts),
  };
}

/** Read the public ContactImportPage fields from a Resend response. */
export function decodeContactImportPage(value: unknown): Models.ContactImportPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeContactImport, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public BroadcastClickedLink fields from a Resend response. */
export function decodeBroadcastClickedLink(value: unknown): Models.BroadcastClickedLink {
  const row = fields(value);
  return {
    id: text(row.id),
    url: text(row.url),
    clicks: decodeSignedInteger(row.clicks ?? 0),
    unique_clicks: decodeSignedInteger(row.unique_clicks ?? 0),
  };
}

/** Read the public BroadcastClickedLinkPage fields from a Resend response. */
export function decodeBroadcastClickedLinkPage(value: unknown): Models.BroadcastClickedLinkPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeBroadcastClickedLink, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public RequestLog fields from a Resend response. */
export function decodeRequestLog(value: unknown): Models.RequestLog {
  const row = fields(value);
  return {
    id: text(row.id),
    created_at: text(row.created_at),
    endpoint: text(row.endpoint),
    method: text(row.method),
    response_status: decodeSignedInteger(row.response_status ?? 0),
    user_agent: row.user_agent == null ? null : text(row.user_agent),
  };
}

/** Read the public RequestLogPage fields from a Resend response. */
export function decodeRequestLogPage(value: unknown): Models.RequestLogPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeRequestLog, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public WebhookEventAttempt fields from a Resend response. */
export function decodeWebhookEventAttempt(value: unknown): Models.WebhookEventAttempt {
  const row = fields(value);
  return {
    id: text(row.id),
    http_status_code: decodeSignedInteger(row.http_status_code ?? 0),
    sent_at: text(row.sent_at),
  };
}

/** Read the public WebhookEventAttemptPage fields from a Resend response. */
export function decodeWebhookEventAttemptPage(value: unknown): Models.WebhookEventAttemptPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeWebhookEventAttempt, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public Inbox fields from a Resend response. */
export function decodeInbox(value: unknown): Models.Inbox {
  const row = fields(value);
  return {
    id: text(row.id),
    name: text(row.name),
    email_address: text(row.email_address),
    domain_id: text(row.domain_id),
    receiving_address: text(row.receiving_address),
    from_name: text(row.from_name),
    unread: decodeSignedInteger(row.unread ?? 0),
    drafts: decodeSignedInteger(row.drafts ?? 0),
    last_received: text(row.last_received),
    created_at: text(row.created_at),
    updated_at: text(row.updated_at),
  };
}

/** Read the public InboxPage fields from a Resend response. */
export function decodeInboxPage(value: unknown): Models.InboxPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeInbox, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public InboxThread fields from a Resend response. */
export function decodeInboxThread(value: unknown): Models.InboxThread {
  const row = fields(value);
  const matchedEmailId = text(row.matched_email_id);
  return {
    id: text(row.id),
    subject: text(row.subject),
    folder: text(row.folder),
    read: flag(row.read),
    email_count: decodeSignedInteger(row.email_count ?? 0),
    has_attachment: flag(row.has_attachment),
    has_draft: flag(row.has_draft),
    received_at: text(row.received_at),
    ...(matchedEmailId ? { matched_email_id: matchedEmailId } : {}),
  };
}

/** Read the public InboxThreadPage fields from a Resend response. */
export function decodeInboxThreadPage(value: unknown): Models.InboxThreadPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeInboxThread, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public InboxThreadEmail fields from a Resend response. */
export function decodeInboxThreadEmail(value: unknown): Models.InboxThreadEmail {
  const row = fields(value);
  return {
    id: text(row.id),
    direction: text(row.direction),
    from: text(row.from),
    to: items(row.to, text),
    subject: text(row.subject),
    read: flag(row.read),
    received_at: text(row.received_at),
  };
}

/** Read the public InboxThreadEmailPage fields from a Resend response. */
export function decodeInboxThreadEmailPage(value: unknown): Models.InboxThreadEmailPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeInboxThreadEmail, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public InboxDraft fields from a Resend response. */
export function decodeInboxDraft(value: unknown): Models.InboxDraft {
  const row = fields(value);
  return {
    id: text(row.id),
    type: text(row.type),
    thread_id: text(row.thread_id),
    reply_to_email_id: text(row.reply_to_email_id),
    subject: text(row.subject),
    to: items(row.to, text),
    created_at: text(row.created_at),
    updated_at: text(row.updated_at),
  };
}

/** Read the public InboxDraftPage fields from a Resend response. */
export function decodeInboxDraftPage(value: unknown): Models.InboxDraftPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeInboxDraft, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public BroadcastRecipient fields from a Resend response. */
export function decodeBroadcastRecipient(value: unknown): Models.BroadcastRecipient {
  const row = fields(value);
  return {
    id: text(row.id),
    contact_id: text(row.contact_id),
    email: text(row.email),
    count: decodeSignedInteger(row.count ?? 0),
    bounce_type: text(row.bounce_type),
  };
}

/** Read the public BroadcastRecipientPage fields from a Resend response. */
export function decodeBroadcastRecipientPage(value: unknown): Models.BroadcastRecipientPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeBroadcastRecipient, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public ContactProperty fields from a Resend response. */
export function decodeContactProperty(value: unknown): Models.ContactProperty {
  const row = fields(value);
  return {
    id: text(row.id),
    key: text(row.key),
    type: text(row.type),
    fallback_value: untypedJSON(row.fallback_value),
  };
}

/** Read the public ContactPropertyPage fields from a Resend response. */
export function decodeContactPropertyPage(value: unknown): Models.ContactPropertyPage {
  const row = fields(value);
  return {
    data: items(row.data, decodeContactProperty, true),
    has_more: flag(row.has_more),
  };
}

/** Read the public Event fields from a Resend response. */
export function decodeEvent(value: unknown, preserveNilSchema = false): Models.Event {
  const row = fields(value);
  return {
    id: text(row.id),
    name: text(row.name),
    schema: preserveNilSchema && row.schema == null ? null : eventSchema(row.schema),
    created_at: text(row.created_at),
    updated_at: text(row.updated_at),
  };
}

/** Read the public EventPage fields from a Resend response. */
export function decodeEventPage(value: unknown, preserveNilSchema = false): Models.EventPage {
  const row = fields(value);
  return {
    data: items(row.data, (item) => decodeEvent(item, preserveNilSchema), true),
    has_more: flag(row.has_more),
  };
}

function eventSchema(value: unknown): Record<string, string> {
  if (value == null) return {};
  if (typeof value !== 'object' || Object.getPrototypeOf(value) !== Object.prototype)
    throw new TypeError('invalid Resend event schema');
  return Object.fromEntries(Object.entries(value).map(([key, field]) => [key, text(field)]));
}

function untypedJSON(value: unknown): unknown {
  if (value == null) return null;
  // Parse the original numeric tokens as binary64, including numbers nested inside fallback records.
  return JSON.parse(JSON.stringify(value), (_key, field: unknown) => {
    if (typeof field === 'number' && !Number.isFinite(field))
      throw new TypeError('invalid Resend fallback number');
    return field;
  });
}

function usageCounters(value: unknown): Models.UsageCounters {
  const f = fields(value);
  const reset = text(f.resets_at);
  return {
    used: decodeSignedInteger(f.used ?? 0),
    sent: decodeSignedInteger(f.sent ?? 0),
    received: decodeSignedInteger(f.received ?? 0),
    limit: f.limit == null ? null : decodeSignedInteger(f.limit),
    ...(reset ? { resets_at: reset } : {}),
  };
}
export function emptyAccountUsage(): Models.AccountUsage {
  return { emails: { daily: usageCounters(null), monthly: usageCounters(null) } };
}
export function decodeAccountUsage(value: unknown): Models.AccountUsage {
  const f = fields(value);
  if (f.object !== 'usage') throw new TypeError('invalid usage envelope');
  const emails = fields(f.emails);
  return { emails: { daily: usageCounters(emails.daily), monthly: usageCounters(emails.monthly) } };
}
export function selectUsagePeriod(
  input: Models.GetUsageInput,
  usage: Models.AccountUsage,
): Models.AccountUsage {
  return {
    emails: {
      daily: input.period === 'monthly' ? usageCounters(null) : usage.emails.daily,
      monthly: input.period === 'daily' ? usageCounters(null) : usage.emails.monthly,
    },
  };
}
export function emptyEmailMetrics(): Models.EmailMetrics {
  return { start_date: '', end_date: '', metrics: [], dimensions: [], granularity: '', totals: {} };
}
function metricRow(value: unknown): Record<string, unknown> {
  const row = untypedJSON(value);
  if (row == null) return {};
  if (typeof row !== 'object' || Array.isArray(row)) throw new TypeError('invalid metrics row');
  return row as Record<string, unknown>;
}
export function decodeEmailMetrics(value: unknown): Models.EmailMetrics {
  const f = fields(value);
  const start = text(f.start_date),
    end = text(f.end_date);
  if (!start || !end || f.totals == null || Object.getPrototypeOf(f.totals) !== Object.prototype)
    throw new TypeError('incomplete metrics report');
  const totals = Object.fromEntries(
    Object.entries(f.totals).map(([name, raw]) => {
      const number = untypedJSON(raw) ?? 0;
      if (typeof number !== 'number') throw new TypeError('invalid metric total');
      return [name, number];
    }),
  );
  const rows = items(f.data, metricRow);
  return {
    start_date: start,
    end_date: end,
    metrics: items(f.metrics, text),
    dimensions: items(f.dimensions, text),
    granularity: text(f.granularity),
    totals,
    ...(rows.length ? { data: rows } : {}),
  };
}

export function hasRefusalName(value: unknown): boolean {
  const row = fields(value);
  return text(row.name) !== '' && text(row.id) === '';
}

function deletionFields(value: unknown, key: string, requireDeleted: boolean): [string, boolean] {
  const row = fields(value);
  const identifier = text(row[key]);
  const deleted = flag(row.deleted);
  if (!identifier || (requireDeleted && !deleted)) throw new TypeError('incomplete deletion acknowledgement');
  return [identifier, deleted];
}

export function decodeDeletedContact(value: unknown): Models.DeletedContact {
  const [identifier, deleted] = deletionFields(value, 'contact', true);
  return { contact: identifier, deleted };
}

export function decodeDeletedDomain(value: unknown): Models.DeletedDomain {
  const [identifier, deleted] = deletionFields(value, 'id', true);
  return { id: identifier, deleted };
}

export function decodeDeletedTopic(value: unknown): Models.DeletedTopic {
  const [identifier, deleted] = deletionFields(value, 'id', true);
  return { id: identifier, deleted };
}

export function decodeDeletedSegment(value: unknown): Models.DeletedSegment {
  const [identifier, deleted] = deletionFields(value, 'id', true);
  return { id: identifier, deleted };
}

export function decodeDeletedContactProperty(value: unknown): Models.DeletedContactProperty {
  const [identifier, deleted] = deletionFields(value, 'id', true);
  return { id: identifier, deleted };
}

export function decodeDeletedBroadcast(value: unknown): Models.DeletedBroadcast {
  const [identifier, deleted] = deletionFields(value, 'id', true);
  return { id: identifier, deleted };
}

export function decodeDeletedTemplate(value: unknown): Models.DeletedTemplate {
  const [identifier, deleted] = deletionFields(value, 'id', true);
  return { id: identifier, deleted };
}

export function decodeDeletedSuppression(value: unknown): Models.DeletedSuppression {
  const [identifier, deleted] = deletionFields(value, 'id', true);
  return { id: identifier, deleted };
}

export function decodeDeletedWebhook(value: unknown): Models.DeletedWebhook {
  const [identifier, deleted] = deletionFields(value, 'id', true);
  return { id: identifier, deleted };
}

export function decodeDeletedEvent(value: unknown): Models.DeletedEvent {
  const [identifier, deleted] = deletionFields(value, 'id', true);
  return { id: identifier, deleted };
}

export function decodeDeletedAutomation(value: unknown): Models.DeletedAutomation {
  const [identifier, deleted] = deletionFields(value, 'id', true);
  return { id: identifier, deleted };
}

export function decodeDeletedInbox(value: unknown): Models.DeletedInbox {
  const [identifier, deleted] = deletionFields(value, 'id', true);
  return { id: identifier, deleted };
}

export function decodeDeletedInboxLabel(value: unknown): Models.DeletedInboxLabel {
  const [identifier, deleted] = deletionFields(value, 'id', true);
  return { id: identifier, deleted };
}

export function decodeDeletedInboxThread(value: unknown): Models.DeletedInboxThread {
  const [identifier, deleted] = deletionFields(value, 'id', false);
  return { id: identifier, deleted };
}

export function decodeDeletedInboxDraft(value: unknown): Models.DeletedInboxDraft {
  const [identifier, deleted] = deletionFields(value, 'id', true);
  return { id: identifier, deleted };
}

function acknowledgedResourceId(value: unknown): string {
  const row = fields(value);
  const id = text(row.id);
  if (!id) throw new TypeError('missing Resend resource identifier');
  return id;
}

export function decodeAutomationStatus(value: unknown): Models.AutomationStatus {
  const id = acknowledgedResourceId(value);
  const status = text(fields(value).status);
  if (status !== 'disabled') throw new TypeError('automation stop was not acknowledged');
  return { id, status };
}

export function decodeTemplateReference(value: unknown): Models.TemplateReference {
  const id = acknowledgedResourceId(value);
  return { id };
}

export function decodeBroadcastReference(value: unknown): Models.BroadcastReference {
  const id = acknowledgedResourceId(value);
  return { id };
}

export function decodeDomainReference(value: unknown): Models.DomainReference {
  const id = acknowledgedResourceId(value);
  return { id };
}

export function decodeSentEmailPage(value: unknown): Models.SentEmail[] {
  const data = fields(value).data;
  if (!Array.isArray(data)) throw new TypeError('missing batch acknowledgements');
  return data.map(decodeEmailReference);
}

export function decodeEmailReference(value: unknown): Models.EmailReference {
  const id = acknowledgedResourceId(value);
  return { id };
}

export function decodeVerifiedDomainClaim(value: unknown): Models.DomainClaim {
  const claim = decodeDomainClaim(value);
  if (!claim.id || !claim.name) throw new TypeError('incomplete domain claim');
  return claim;
}

export function decodeContactSegmentReference(value: unknown): Models.ContactSegmentReference {
  const row = fields(value),
    contact_id = text(row.contact_id),
    segment_id = text(row.segment_id);
  if (!contact_id || !segment_id) throw new TypeError('incomplete segment membership');
  return { contact_id, segment_id };
}
export function decodeRemovedContactSegment(value: unknown): Models.RemovedContactSegment {
  const reference = decodeContactSegmentReference(value);
  if (!flag(fields(value).deleted)) throw new TypeError('segment membership removal was not acknowledged');
  return { ...reference, deleted: true };
}

export function decodeContactReference(value: unknown): Models.ContactReference {
  return { id: acknowledgedResourceId(value) };
}

export function decodeSegmentReference(value: unknown): Models.SegmentReference {
  return { id: acknowledgedResourceId(value) };
}

export function decodeTopicReference(value: unknown): Models.TopicReference {
  return { id: acknowledgedResourceId(value) };
}

export function decodeInboxLabelReference(value: unknown): Models.InboxLabelReference {
  return { id: acknowledgedResourceId(value) };
}

export function decodeInboxReference(value: unknown): Models.InboxReference {
  return { id: acknowledgedResourceId(value) };
}

export function decodeUpdatedThread(value: unknown): Models.InboxThreadReference {
  const thread = decodeInboxThreadReference(value);
  if (!thread.id) throw new TypeError('missing updated thread identifier');
  return thread;
}
export function decodeThreadLabels(value: unknown): Models.InboxThreadLabelList {
  return { data: decodeInboxLabelList(value).data };
}

export function decodeInboxAgentReference(value: unknown): Models.InboxAgentReference {
  return { id: acknowledgedResourceId(value) };
}

export function decodeWebhookReference(value: unknown): Models.WebhookReference {
  return { id: acknowledgedResourceId(value) };
}

export function decodeInboxDraftReference(value: unknown): Models.InboxDraftReference {
  return { id: acknowledgedResourceId(value) };
}

export function decodeEventReference(value: unknown): Models.EventReference {
  return { id: acknowledgedResourceId(value) };
}

export function decodeContactPropertyReference(value: unknown): Models.ContactPropertyReference {
  return { id: acknowledgedResourceId(value) };
}

export function decodeUpdatedContactTopics(value: unknown): Models.UpdatedContactTopics {
  const record = fields(value);
  const contact_id = text(record.contact_id);
  if (!contact_id) throw new TypeError('missing updated contact ID');
  return {
    contact_id,
    topics: items(
      record.topics,
      (entry) => {
        const topic = fields(entry);
        return { id: text(topic.id), subscription: text(topic.subscription) };
      },
      true,
    ),
  };
}

export function decodeAutomationReference(value: unknown): Models.AutomationReference {
  return { id: acknowledgedResourceId(value) };
}
export function decodeRemovedSuppressionBatch(value: unknown): Models.RemovedSuppressionBatch {
  const rows = fields(value).data;
  if (!Array.isArray(rows) || !rows.length) throw new TypeError('missing removal acknowledgements');
  return { data: rows.map(decodeDeletedSuppression) };
}

export function decodeSentInboxThreadEmail(value: unknown): Models.SentInboxThreadEmail {
  return { id: acknowledgedResourceId(value) };
}

export function decodeSentInboxDraft(value: unknown): Models.SentInboxDraft {
  return { id: acknowledgedResourceId(value) };
}

export function decodeEventSendReference(value: unknown): Models.EventSendReference {
  const event = text(fields(value).event);
  if (!event) throw new TypeError('missing event delivery acknowledgement');
  return { event };
}
export function decodeReplayedWebhookEvent(value: unknown): Models.WebhookEvent {
  acknowledgedResourceId(value);
  return decodeWebhookEvent(value);
}
export function eventDeliveryFields(input: Models.SendEventInput): Record<string, unknown> {
  if (
    !input.event ||
    /^\p{White_Space}*$/u.test(input.event) ||
    Boolean(input.contactId) === Boolean(input.email)
  )
    throw new TypeError('event and exactly one contact ID or email are required');
  const fields: Record<string, unknown> = { event: input.event };
  if (input.contactId) fields.contact_id = input.contactId;
  else fields.email = input.email;
  if (input.payload != null) fields.payload = input.payload;
  return fields;
}

export function decodeSuppressionReference(value: unknown): Models.SuppressionReference {
  return { id: acknowledgedResourceId(value) };
}
export function decodeSuppressionBatch(value: unknown): Models.SuppressionBatch {
  const rows = fields(value).data;
  if (!Array.isArray(rows) || !rows.length)
    throw new TypeError('missing suppression acknowledgements');
  return { data: rows.map(decodeSuppressionReference) };
}

export function validateBroadcastDetail(value: unknown): void {
  const row = fields(value);
  decodeBroadcast(row);
  for (const key of ['html', 'text', 'preview_text']) text(row[key]);
  items(row.reply_to, text);
}

function comparableJSON(value: unknown): unknown {
  return JSON.parse(JSON.stringify(value), (_key, entry: unknown) => {
    if (typeof entry === 'number') {
      if (!Number.isFinite(entry)) throw new RangeError('number exceeds binary64 range');
      if (entry === 0) return 0;
    }
    return entry;
  });
}

function sameJSON(left: unknown, right: unknown): boolean {
  if (left === undefined || right === undefined) return left === right;
  try {
    return isDeepStrictEqual(comparableJSON(left), comparableJSON(right));
  } catch {
    return false;
  }
}

export function templateDetailsMatch(value: unknown, input: Models.CreateTemplateInput): boolean {
  const row = fields(value);
  const contents = ['html', 'text', 'from', 'subject'].map((key) => text(row[key]));
  const reply = items(row.reply_to, text);
  const variables = items(row.variables, (item) => {
    const v = fields(item);
    return { key: text(v.key), type: text(v.type), fallback: v.fallback_value };
  });
  return (
    isDeepStrictEqual(contents, [
      input.html,
      input.text ?? '',
      input.from ?? '',
      input.subject ?? '',
    ]) &&
    isDeepStrictEqual(reply, input.replyTo ?? []) &&
    variables.length === (input.variables?.length ?? 0) &&
    variables.every((v, i) => {
      const expected = input.variables![i]!;
      return (
        v.key === expected.key &&
        v.type === expected.type &&
        sameJSON(v.fallback, expected.fallback_value)
      );
    })
  );
}

export function automationDetailsMatch(
  value: unknown,
  input: Models.CreateAutomationInput,
): boolean {
  const row = fields(value);
  const steps = items(row.steps, (item) => {
    const v = fields(item);
    return { key: text(v.key), type: text(v.type), config: v.config };
  });
  const edges = items(row.connections, (item) => {
    const v = fields(item);
    return [text(v.from), text(v.to), text(v.type)];
  });
  return (
    isDeepStrictEqual(
      edges,
      (input.connections ?? []).map((edge) => [edge.from, edge.to, edge.type ?? '']),
    ) &&
    steps.length === (input.steps?.length ?? 0) &&
    steps.every((step, i) => {
      const expected = input.steps![i]!;
      return (
        step.key === expected.key &&
        step.type === expected.type &&
        step.config !== undefined &&
        sameJSON(step.config, expected.config)
      );
    })
  );
}
