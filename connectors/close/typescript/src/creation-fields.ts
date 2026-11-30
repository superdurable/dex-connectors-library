// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { opportunityCents } from './records.js';
import { isIP } from 'node:net';
import { date, identifier, text, encodeWriteFields } from './replacements.js';
import type {
  CreateLeadInput,
  CreateOpportunityInput,
  LogCallInput,
  CreateContactInput,
  CreateTaskInput,
  CreateNoteInput,
  CreateEmailInput,
  CreateSMSInput,
} from './generated/models.js';

function requiredText(value: string, maximum: number): string {
  const result = text(value, maximum);
  if (result === undefined) throw new TypeError('missing required text');
  return result;
}
function parentLead(id: string): string {
  const lead = identifier(id, 'lead_');
  if (!lead) throw new TypeError('missing lead ID');
  return lead;
}
export function createLead(input: CreateLeadInput): Uint8Array {
  return encodeWriteFields({
    name: requiredText(input.name, 255),
    description: text(input.description, 10000, true) || undefined,
  });
}
export function createContact(input: CreateContactInput): Uint8Array {
  return encodeWriteFields({
    lead_id: parentLead(input.leadId),
    name: requiredText(input.name, 1000),
    title: text(input.title, 1000, true) || undefined,
  });
}
export function createTask(input: CreateTaskInput): Uint8Array {
  return encodeWriteFields({
    _type: 'lead',
    lead_id: parentLead(input.leadId),
    text: requiredText(input.text, 10000),
    assigned_to: identifier(input.assignedTo || undefined, 'user_'),
    date: date(input.date || undefined),
  });
}
export function createNote(input: CreateNoteInput): Uint8Array {
  if (input.pinned != null && typeof input.pinned !== 'boolean') throw new TypeError('invalid pin');
  return encodeWriteFields({
    lead_id: parentLead(input.leadId),
    note: requiredText(input.note, 100000),
    title: text(input.title, 1000, true) || undefined,
    pinned: input.pinned || undefined,
  });
}
function messageStatus(status: string): string {
  if (status !== 'draft' && status !== 'outbox') throw new TypeError('invalid message status');
  return status;
}
function phone(value: string): string {
  if (typeof value !== 'string' || !/^\+[1-9][0-9]{1,14}$/.test(value))
    throw new TypeError('invalid E.164 number');
  return value;
}
export function createSMS(input: CreateSMSInput): Uint8Array {
  return encodeWriteFields({
    lead_id: parentLead(input.leadId),
    status: messageStatus(input.status),
    local_phone: phone(input.localPhone),
    remote_phone: phone(input.remotePhone),
    text: requiredText(input.text, 10000),
  });
}
function isMailboxAtom(value: string): boolean {
  return (
    value.length > 0 &&
    !value.startsWith('.') &&
    !value.endsWith('.') &&
    !value.includes('..') &&
    !Array.from(value).some(
      (character) =>
        character.charCodeAt(0) <= 32 ||
        character.charCodeAt(0) === 127 ||
        '()<>[]:;@\\,"'.includes(character),
    )
  );
}
function validAddress(value: string): boolean {
  if (typeof value !== 'string' || Buffer.byteLength(value) > 320) return false;
  const at = value.indexOf('@');
  if (at < 1 || !isMailboxAtom(value.slice(0, at))) return false;
  const domain = value.slice(at + 1);
  if (domain.startsWith('[') && domain.endsWith(']') && !domain.includes('%'))
    return isIP(domain.slice(1, -1)) !== 0;
  return isMailboxAtom(domain);
}
export function createEmail(input: CreateEmailInput): Uint8Array {
  if (
    !Array.isArray(input.to) ||
    input.to.length < 1 ||
    input.to.length > 50 ||
    !input.to.every(validAddress)
  )
    throw new TypeError('invalid recipients');
  if ((input.status === 'outbox' || input.sender) && !validAddress(input.sender ?? ''))
    throw new TypeError('invalid sender');
  return encodeWriteFields({
    lead_id: parentLead(input.leadId),
    status: messageStatus(input.status),
    sender: input.sender || undefined,
    to: input.to,
    subject: requiredText(input.subject, 1000),
    body_text: requiredText(input.bodyText, 1048576),
  });
}

export function createOpportunity(input: CreateOpportunityInput): Uint8Array {
  if (input.valuePeriod && !['one_time', 'monthly', 'annual'].includes(input.valuePeriod))
    throw new TypeError('Invalid Close value period');
  return encodeWriteFields({
    lead_id: parentLead(input.leadId),
    value: input.valueCents == null ? undefined : opportunityCents(input.valueCents),
    status_id: identifier(input.statusId || undefined, 'stat_'),
    value_period: input.valuePeriod || undefined,
  });
}
export function logCall(input: LogCallInput): Uint8Array {
  if (
    !['inbound', 'outbound'].includes(input.direction) ||
    !Number.isSafeInteger(input.durationSeconds) ||
    input.durationSeconds < 0 ||
    input.durationSeconds > 604800
  )
    throw new TypeError('Invalid Close call direction or duration');
  return encodeWriteFields({
    lead_id: parentLead(input.leadId),
    direction: input.direction,
    duration: input.durationSeconds,
    phone: input.phone ? phone(input.phone) : undefined,
    note: text(input.note || undefined, 100000, true),
  });
}
