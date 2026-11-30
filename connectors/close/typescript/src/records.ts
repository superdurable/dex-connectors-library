// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, type Query, type QueryDefinition } from '@superdurable/connectors-sdk';
import type { CloseClient } from './client.js';
import { decodeSignedInteger, parseJSONNumberTokens, type SignedInteger } from './generated/models.js';
import type {
  CallActivity,
  Opportunity,
  Contact,
  EmailActivity,
  MeetingActivity,
  Note,
  SMSActivity,
  Task,
} from './generated/models.js';

type Fields = Record<string, unknown>;
type LeadWindow = { leadId: string; skip?: SignedInteger | undefined; limit?: SignedInteger | undefined };

/** Check a provider ID before interpolating it into an authenticated resource path. */
export function hasRecordID(value: unknown, prefix: string): value is string {
  return (
    typeof value === 'string' &&
    value.length <= 128 &&
    value.startsWith(prefix) &&
    !/[^A-Za-z0-9_-]/.test(value)
  );
}

/** Bind an offset page filtered to one lead, using Close's default page size when limit is zero. */
export function pageQuery<Input extends LeadWindow, Row, Page>(
  client: CloseClient,
  definition: QueryDefinition,
  collection: string,
  decode: (value: unknown) => Row,
  page: (rows: Row[], hasMore: boolean) => Page,
  maximumLimit = 100,
): Query<Input, Page> {
  const operation = definition.operation.operationId;
  return {
    definition: () => definition,
    async invoke(call, input) {
      let skip: string;
      let limit: number;
      try {
        const offset = decodeSignedInteger(input.skip ?? 0);
        skip = typeof offset === 'number' ? String(offset) : offset.rawJSON;
        const count = decodeSignedInteger(input.limit ?? 0);
        if (
          !hasRecordID(input.leadId, 'lead_') ||
          skip.startsWith('-') ||
          typeof count !== 'number' ||
          count < 0 ||
          count > maximumLimit
        )
          throw new TypeError('Invalid Close page window');
        limit = count || 100;
      } catch {
        return newQueryBranch(
          'defect',
          page([], false),
          {},
          {
            kind: 'VALIDATION',
            provider: 'close',
            operation,
            message: 'leadId, skip, or limit is invalid',
          },
        );
      }
      const taskFilter = collection === '/task/' ? '&_type=lead' : '';
      const path = `${collection}?_limit=${limit}&_skip=${skip}${taskFilter}&lead_id=${input.leadId}`;
      return client.get(
        call,
        operation,
        path,
        'listed',
        'providerRejected',
        (body) => {
          const envelope = fields(parseJSONNumberTokens(Buffer.from(body).toString('utf8')));
          if (!Array.isArray(envelope.data)) throw new TypeError('Close page has no data array');
          return page(envelope.data.map(decode), flag(envelope, 'has_more'));
        },
        page([], false),
      );
    },
  };
}

/** Bind a single Close record lookup. HTTP 404 selects the notFound branch. */
export function detailQuery<Input, Row>(
  client: CloseClient,
  definition: QueryDefinition,
  collection: string,
  prefix: string,
  identify: (input: Input) => string,
  invalidID: string,
  decode: (value: unknown) => Row,
  empty: () => Row,
): Query<Input, Row> {
  const operation = definition.operation.operationId;
  return {
    definition: () => definition,
    async invoke(call, input) {
      const id = identify(input);
      if (!hasRecordID(id, prefix))
        return newQueryBranch(
          'defect',
          empty(),
          {},
          {
            kind: 'VALIDATION',
            provider: 'close',
            operation,
            message: invalidID,
          },
        );
      return client.get(
        call,
        operation,
        collection + id + '/',
        'found',
        'notFound',
        (body) => decode(parseJSONNumberTokens(Buffer.from(body).toString('utf8'))),
        empty(),
      );
    },
  };
}

function fields(value: unknown): Fields {
  if (!value || typeof value !== 'object' || Array.isArray(value))
    throw new TypeError('Close record is invalid');
  return Object.fromEntries(
    Object.entries(value).map(([key, field]) => [key.toLowerCase().replaceAll('ſ', 's'), field]),
  );
}

function record(value: unknown, prefix: string): { row: Fields; id: string; leadId: string } {
  const row = fields(value);
  if (!hasRecordID(row.id, prefix) || !hasRecordID(row.lead_id, 'lead_'))
    throw new TypeError('Close record identity is invalid');
  return { row, id: row.id, leadId: row.lead_id };
}

function text(row: Fields, key: string): string {
  const field = row[key] ?? '';
  if (typeof field !== 'string') throw new TypeError('Close text field is invalid');
  return field;
}

function flag(row: Fields, key: string): boolean {
  const field = row[key] ?? false;
  if (typeof field !== 'boolean') throw new TypeError('Close boolean field is invalid');
  return field;
}

/** Project the contact name, falling back to its display name. */
export function decodeContact(value: unknown): Contact {
  const { row, id, leadId } = record(value, 'cont_');
  const name = text(row, 'name');
  const displayName = text(row, 'display_name');
  return { id, leadId, name: name || displayName };
}

/** Project a lead task and its completion state. */
export function decodeTask(value: unknown): Task {
  const { row, id, leadId } = record(value, 'task_');
  return { id, leadId, text: text(row, 'text'), isComplete: flag(row, 'is_complete') };
}

/** Project a note and its pinned state. */
export function decodeNote(value: unknown): Note {
  const { row, id, leadId } = record(value, 'acti_');
  return { id, leadId, note: text(row, 'note'), title: text(row, 'title'), pinned: flag(row, 'pinned') };
}

/** Project email content and its recipient addresses. */
export function decodeEmail(value: unknown): EmailActivity {
  const { row, id, leadId } = record(value, 'acti_');
  const recipients: unknown = row.to ?? [];
  if (!Array.isArray(recipients)) throw new TypeError('Close recipient list is invalid');
  const to = recipients.map((recipient: unknown) => {
    if (recipient === null) return '';
    if (typeof recipient !== 'string') throw new TypeError('Close recipient is invalid');
    return recipient;
  });
  return {
    id,
    leadId,
    status: text(row, 'status'),
    subject: text(row, 'subject'),
    bodyText: text(row, 'body_text'),
    sender: text(row, 'sender'),
    to,
  };
}

/** Project an SMS activity with its local and remote phone numbers. */
export function decodeSMS(value: unknown): SMSActivity {
  const { row, id, leadId } = record(value, 'acti_');
  return {
    id,
    leadId,
    status: text(row, 'status'),
    text: text(row, 'text'),
    localPhone: text(row, 'local_phone'),
    remotePhone: text(row, 'remote_phone'),
  };
}

/** Project meeting ownership, timing, and the user-supplied note. */
export function decodeMeeting(value: unknown): MeetingActivity {
  const { row, id, leadId } = record(value, 'acti_');
  return {
    id,
    leadId,
    title: text(row, 'title'),
    status: text(row, 'status'),
    startsAt: text(row, 'starts_at'),
    endsAt: text(row, 'ends_at'),
    userNoteHTML: text(row, 'user_note_html'),
  };
}

/** Decode a call while preserving its nullable signed duration in seconds. */
export function decodeCall(value: unknown): CallActivity {
  const { row, id, leadId } = record(value, 'acti_');
  return {
    id,
    leadId,
    direction: text(row, 'direction'),
    status: text(row, 'status'),
    durationSeconds: row.duration == null ? null : decodeSignedInteger(row.duration),
    note: text(row, 'note'),
  };
}

/** Validate the nonnegative signed 64-bit amount used by the Close API. */
export function opportunityCents(value: unknown): SignedInteger {
  const cents = decodeSignedInteger(value);
  if (typeof cents === 'number' ? cents < 0 : cents.rawJSON.startsWith('-'))
    throw new TypeError('Invalid Close opportunity value');
  return cents;
}

/** Decode an opportunity and retain its exact amount and pipeline status. */
export function decodeOpportunity(value: unknown): Opportunity {
  const { row, id, leadId } = record(value, 'oppo_');
  if (!hasRecordID(row.status_id, 'stat_')) throw new TypeError('Invalid Close opportunity status');
  return {
    id,
    leadId,
    statusId: row.status_id,
    valueCents: row.value == null ? null : opportunityCents(row.value),
  };
}
