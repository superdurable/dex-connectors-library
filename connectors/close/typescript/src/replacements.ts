// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { hasRecordID, opportunityCents } from './records.js';
import type {
  UpdateLeadInput,
  UpdateOpportunityInput,
  UpdateCallInput,
  UpdateContactInput,
  UpdateTaskInput,
  UpdateNoteInput,
  UpdateEmailDraftInput,
  UpdateSMSDraftInput,
  UpdateMeetingInput,
} from './generated/models.js';

export function text(value: string | undefined, maximum: number, allowBlank = false): string | undefined {
  if (value == null) return undefined;
  if (
    typeof value !== 'string' ||
    Buffer.byteLength(value) > maximum ||
    (!allowBlank && !/[^\p{White_Space}]/u.test(value))
  )
    throw new TypeError('invalid replacement text');
  return value;
}
export function flag(value: boolean | undefined): boolean | undefined {
  if (value == null) return undefined;
  if (typeof value !== 'boolean') throw new TypeError('invalid replacement flag');
  return value;
}
export function identifier(value: string | undefined, prefix: string): string | undefined {
  if (value == null) return undefined;
  if (!hasRecordID(value, prefix)) throw new TypeError('invalid replacement ID');
  return value;
}
export function date(value: string | undefined): string | undefined {
  if (value == null) return undefined;
  if (value === '') return value;
  if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value))
    throw new TypeError('invalid replacement date');
  const parsed = new Date(value + 'T00:00:00Z');
  if (!Number.isFinite(parsed.valueOf()) || parsed.toISOString().slice(0, 10) !== value)
    throw new TypeError('invalid replacement date');
  return value;
}

export function encodeWriteFields(fields: Record<string, unknown>): Uint8Array {
  if (!Object.values(fields).some((value) => value !== undefined))
    throw new TypeError('missing replacement fields');
  const json = JSON.stringify(fields).replace(
    /[&<>\u2028\u2029]/g,
    (char) => '\\u' + char.charCodeAt(0).toString(16).padStart(4, '0'),
  );
  return Buffer.from(json);
}

export function lead(input: UpdateLeadInput): Uint8Array {
  return encodeWriteFields({
    name: text(input.name, 255),
    description: text(input.description, 10000, true),
  });
}

export function contact(input: UpdateContactInput): Uint8Array {
  return encodeWriteFields({ name: text(input.name, 1000), title: text(input.title, 1000, true) });
}

export function task(input: UpdateTaskInput): Uint8Array {
  return encodeWriteFields({
    text: text(input.text, 10000),
    is_complete: flag(input.isComplete),
    date: date(input.date),
    assigned_to: identifier(input.assignedTo, 'user_'),
  });
}

export function note(input: UpdateNoteInput): Uint8Array {
  return encodeWriteFields({
    note: text(input.note, 100000),
    title: text(input.title, 1000, true),
    pinned: flag(input.pinned),
  });
}

export function emailDraft(input: UpdateEmailDraftInput): Uint8Array {
  return encodeWriteFields({ subject: text(input.subject, 1000), body_text: text(input.bodyText, 1048576) });
}

export function smsDraft(input: UpdateSMSDraftInput): Uint8Array {
  return encodeWriteFields({ text: text(input.text, 10000) });
}

export function meeting(input: UpdateMeetingInput): Uint8Array {
  return encodeWriteFields({
    user_note_html: text(input.userNoteHTML, 100000, true),
    outcome_id: identifier(input.outcomeId, 'outcome_'),
  });
}

export function opportunity(input: UpdateOpportunityInput): Uint8Array {
  return encodeWriteFields({
    value: input.valueCents == null ? undefined : opportunityCents(input.valueCents),
    status_id: identifier(input.statusId, 'stat_'),
  });
}
export function call(input: UpdateCallInput): Uint8Array {
  return encodeWriteFields({
    note: text(input.note, 100000, true),
    outcome_id: identifier(input.outcomeId, 'outcome_'),
  });
}
