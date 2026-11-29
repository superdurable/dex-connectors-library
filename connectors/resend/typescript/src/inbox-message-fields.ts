// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type * as Models from './generated/models.js';

function isBlank(value?: string): boolean {
  return !value || /^\p{White_Space}*$/u.test(value);
}
function messageFields(
  value:
    Models.ReplyInboxThreadEmailInput | Models.ForwardInboxThreadEmailInput | Models.CreateInboxDraftInput,
): Record<string, unknown> {
  const fields: Record<string, unknown> = {};
  for (const key of ['subject', 'text', 'html', 'cc', 'bcc'] as const) {
    if (value[key]?.length) fields[key] = value[key];
  }
  return fields;
}
export function replyInboxThreadEmail(value: Models.ReplyInboxThreadEmailInput): Record<string, unknown> {
  if (isBlank(value.text) && isBlank(value.html)) throw new TypeError('reply requires HTML or text');
  const fields = messageFields(value);
  if (value.replyAll) fields.reply_all = true;
  return fields;
}
export function forwardInboxThreadEmail(value: Models.ForwardInboxThreadEmailInput): Record<string, unknown> {
  if (!value.to?.length || value.to.some(isBlank)) throw new TypeError('forward requires recipients');
  return { ...messageFields(value), to: value.to };
}
export function createInboxDraft(value: Models.CreateInboxDraftInput): Record<string, unknown> {
  const recipients = [...(value.to ?? []), ...(value.cc ?? []), ...(value.bcc ?? [])];
  if (
    Boolean(value.threadId) !== Boolean(value.replyToEmailId) ||
    recipients.length > 50 ||
    recipients.some(isBlank) ||
    (!recipients.length && [value.subject, value.text, value.html].every(isBlank))
  )
    throw new TypeError('invalid draft content');
  const fields = messageFields(value);
  if (value.to?.length) fields.to = value.to;
  if (value.threadId) {
    fields.thread_id = value.threadId;
    fields.reply_to_email_id = value.replyToEmailId;
  }
  return fields;
}
