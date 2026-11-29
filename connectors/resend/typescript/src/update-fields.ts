// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type * as Models from './generated/models.js';

function isBlank(value: string): boolean {
  return typeof value !== 'string' || /^\p{White_Space}*$/u.test(value);
}
function selected(fields: Record<string, unknown>): Record<string, unknown> {
  if (!Object.keys(fields).length) throw new TypeError('no update fields selected');
  return fields;
}
export function updateContact(value: Models.UpdateContactInput): Record<string, unknown> {
  return { first_name: value.firstName, last_name: value.lastName, unsubscribed: value.unsubscribed };
}
export function updateSegment(value: Models.UpdateSegmentInput): Record<string, unknown> {
  if (isBlank(value.name)) throw new TypeError('invalid segment name');
  return { name: value.name };
}
export function updateTopic(value: Models.UpdateTopicInput): Record<string, unknown> {
  const fields: Record<string, unknown> = {};
  if (value.name != null) {
    if (isBlank(value.name) || Buffer.byteLength(value.name) > 50) throw new TypeError('invalid topic name');
    fields.name = value.name;
  }
  if (value.description != null) {
    if (Buffer.byteLength(value.description) > 200) throw new TypeError('invalid topic description');
    fields.description = value.description;
  }
  if (value.visibility != null) {
    if (!['public', 'private', ''].includes(value.visibility))
      throw new TypeError('invalid topic visibility');
    fields.visibility = value.visibility;
  }
  return selected(fields);
}
export function updateInboxLabel(value: Models.UpdateInboxLabelInput): Record<string, unknown> {
  const fields: Record<string, unknown> = {};
  if (value.name != null) {
    if (isBlank(value.name)) throw new TypeError('invalid label name');
    fields.name = value.name;
  }
  if (value.color != null) {
    if (value.color.length !== 7 || !/^#[0-9A-Fa-f]{6}$/.test(value.color))
      throw new TypeError('invalid label color');
    fields.color = value.color;
  }
  return selected(fields);
}
export function updateDomain(value: Models.UpdateDomainInput): Record<string, unknown> {
  const fields: Record<string, unknown> = {};
  if (value.openTracking != null) fields.open_tracking = value.openTracking;
  if (value.clickTracking != null) fields.click_tracking = value.clickTracking;
  if (value.trackingSubdomain != null) {
    if (isBlank(value.trackingSubdomain)) throw new TypeError('invalid tracking subdomain');
    fields.tracking_subdomain = value.trackingSubdomain;
  }
  if (value.tls != null) {
    if (!['enforced', 'opportunistic'].includes(value.tls)) throw new TypeError('invalid TLS setting');
    fields.tls = value.tls;
  }
  const capabilities: Record<string, string> = {};
  for (const key of ['sending', 'receiving'] as const) {
    const setting = value[key];
    if (setting == null) continue;
    if (!['enabled', 'disabled'].includes(setting)) throw new TypeError('invalid domain capability');
    capabilities[key] = setting;
  }
  if (value.sending === 'disabled' && value.receiving === 'disabled')
    throw new TypeError('both domain capabilities are disabled');
  if (Object.keys(capabilities).length) fields.capabilities = capabilities;
  return selected(fields);
}

export function updateInbox(value: Models.UpdateInboxInput): Record<string, unknown> {
  const fields: Record<string, unknown> = {};
  if (value.name != null) {
    if (isBlank(value.name)) throw new TypeError('invalid inbox name');
    fields.name = value.name;
  }
  if (value.fromName != null) fields.from_name = value.fromName;
  return selected(fields);
}

export function updateInboxThread(value: Models.UpdateInboxThreadInput): Record<string, unknown> {
  const fields: Record<string, unknown> = {};
  if (value.read != null) fields.read = value.read;
  if (value.folder != null) {
    if (!['inbox', 'archive', 'spam', 'trash'].includes(value.folder))
      throw new TypeError('invalid thread folder');
    fields.folder = value.folder;
  }
  return selected(fields);
}
function threadLabels(
  value: Models.ChangeInboxThreadLabelsInput,
  minimum: number,
  maximum: number,
): Record<string, unknown> {
  const labels = value.labels ?? null;
  const count = labels?.length ?? 0;
  if (count < minimum || count > maximum || labels?.some(isBlank))
    throw new TypeError('invalid thread label IDs');
  return { labels };
}
export function addInboxThreadLabels(value: Models.ChangeInboxThreadLabelsInput): Record<string, unknown> {
  return threadLabels(value, 1, 10);
}
export function setInboxThreadLabels(value: Models.ChangeInboxThreadLabelsInput): Record<string, unknown> {
  return threadLabels(value, 0, 100);
}

export function updateInboxAgent(value: Models.UpdateInboxAgentInput): Record<string, unknown> {
  const fields: Record<string, unknown> = {};
  if ((value.clearInstructions && value.instructions != null) || (value.clearTone && value.tone != null))
    throw new TypeError('ambiguous inbox agent update');
  if (value.clearInstructions) fields.instructions = null;
  else if (value.instructions != null) {
    if (isBlank(value.instructions)) throw new TypeError('blank agent instructions');
    fields.instructions = value.instructions;
  }
  if (value.clearTone) fields.tone = null;
  else if (value.tone != null) {
    if (
      !['concise_professional', 'concise_casual', 'expanded_professional', 'expanded_casual'].includes(
        value.tone,
      )
    )
      throw new TypeError('invalid agent tone');
    fields.tone = value.tone;
  }
  if (value.actions != null) {
    if (
      value.actions.some(
        (action) =>
          ![
            'draft_reply',
            'forward_thread',
            'add_labels',
            'assign_thread',
            'mark_as_spam',
            'archive',
            'move_to_trash',
          ].includes(action),
      )
    )
      throw new TypeError('invalid agent action');
    fields.actions = value.actions;
  }
  return selected(fields);
}

export function updateBroadcast(value: Models.UpdateBroadcastInput): Record<string, unknown> {
  const fields: Record<string, unknown> = {};
  if (value.name != null) {
    if (isBlank(value.name)) throw new TypeError('invalid name setting');
    fields.name = value.name;
  }
  if (value.segmentId != null) {
    if (isBlank(value.segmentId)) throw new TypeError('invalid segment_id setting');
    fields.segment_id = value.segmentId;
  }
  if (value.from != null) {
    if (isBlank(value.from)) throw new TypeError('invalid from setting');
    fields.from = value.from;
  }
  if (value.subject != null) {
    if (isBlank(value.subject)) throw new TypeError('invalid subject setting');
    fields.subject = value.subject;
  }
  if (value.replyTo != null) {
    fields.reply_to = value.replyTo;
  }
  if (value.previewText != null) {
    fields.preview_text = value.previewText;
  }
  if (value.html != null) {
    fields.html = value.html;
  }
  if (value.text != null) {
    fields.text = value.text;
  }
  if (value.topicId != null) {
    fields.topic_id = value.topicId;
  }
  return selected(fields);
}

export function updateWebhook(value: Models.UpdateWebhookInput): Record<string, unknown> {
  const fields: Record<string, unknown> = {};
  if (value.endpoint != null) {
    if (!value.endpoint.startsWith('https://')) throw new TypeError('invalid endpoint setting');
    fields.endpoint = value.endpoint;
  }
  if (value.events != null) {
    if (value.events.length === 0) throw new TypeError('invalid events setting');
    fields.events = value.events;
  }
  if (value.status != null) {
    if (!['enabled', 'disabled'].includes(value.status)) throw new TypeError('invalid status setting');
    fields.status = value.status;
  }
  return selected(fields);
}

export function updateInboxDraft(value: Models.UpdateInboxDraftInput): Record<string, unknown> {
  const fields: Record<string, unknown> = {};
  if (value.to != null) {
    if (value.to.some(isBlank)) throw new TypeError('invalid to setting');
    fields.to = value.to;
  }
  if (value.cc != null) {
    if (value.cc.some(isBlank)) throw new TypeError('invalid cc setting');
    fields.cc = value.cc;
  }
  if (value.bcc != null) {
    if (value.bcc.some(isBlank)) throw new TypeError('invalid bcc setting');
    fields.bcc = value.bcc;
  }
  if (value.subject != null) {
    fields.subject = value.subject;
  }
  if (value.text != null) {
    fields.text = value.text;
  }
  if (value.html != null) {
    fields.html = value.html;
  }
  return selected(fields);
}

export function updateEvent(value: Models.UpdateEventInput): Record<string, unknown> {
  if (value.schema == null) {
    if (value.clearSchema) return { schema: null };
    throw new TypeError('select a schema to replace or clear');
  }
  if (
    value.clearSchema ||
    Object.entries(value.schema).some(
      ([key, kind]) => isBlank(key) || !['string', 'number', 'boolean', 'date'].includes(kind),
    )
  )
    throw new TypeError('invalid event schema replacement');
  return { schema: value.schema };
}

const scheduleTimestamp =
  /^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))$/;

export function updateScheduledEmail(value: Models.UpdateScheduledEmailInput): Record<string, unknown> {
  const match = scheduleTimestamp.exec(value.scheduledAt);
  if (!match || match[0] !== value.scheduledAt) throw new TypeError('invalid scheduled email timestamp');
  const year = Number(match[1]);
  const month = Number(match[2]);
  const day = Number(match[3]);
  const hour = Number(match[4]);
  const minute = Number(match[5]);
  const second = Number(match[6]);
  const offsetHour = Number(match[7] ?? 0);
  const offsetMinute = Number(match[8] ?? 0);
  const leap = (year % 4 === 0 && year % 100 !== 0) || year % 400 === 0;
  const days = [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1];
  if (
    !days ||
    day < 1 ||
    day > days ||
    hour >= 24 ||
    minute >= 60 ||
    second >= 60 ||
    offsetHour > 24 ||
    offsetMinute > 60
  )
    throw new TypeError('invalid scheduled email timestamp');
  return { scheduled_at: value.scheduledAt };
}

const nativeJSON = JSON as typeof JSON & {
  isRawJSON(value: unknown): value is Readonly<{ rawJSON: string }>;
};

export function updateContactProperty(value: Models.UpdateContactPropertyInput): Record<string, unknown> {
  const scalar = value.fallbackValue;
  const fallback = nativeJSON.isRawJSON(scalar) ? Number(scalar.rawJSON) : scalar;
  if (typeof fallback !== 'string' && !(typeof fallback === 'number' && Number.isFinite(fallback)))
    throw new TypeError('a string or number fallback is required');
  return { fallback_value: fallback };
}

export function updateContactTopics(value: Models.UpdateContactTopicsInput): Record<string, unknown> {
  const topics = (value.topics ?? []).map((topic) => {
    if (isBlank(topic.id) || !['opt_in', 'opt_out'].includes(topic.subscription))
      throw new TypeError('invalid contact topic subscription');
    return { id: topic.id, subscription: topic.subscription };
  });
  return { topics };
}
