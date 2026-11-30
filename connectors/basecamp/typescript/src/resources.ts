// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { Project, Person, TodoList, Todo, ScheduleEntry, Message } from './generated/models.js';

/** Validate a positive Basecamp resource ID of up to sixteen ASCII digits. */
export function resourceID(value: string): string {
  if (typeof value !== 'string' || !value.length || value.length > 16 || value[0] === '0' || /[^0-9]/.test(value))
    throw new TypeError('invalid resource identifier');
  return value;
}

type RecordFields = Record<string, unknown>;
function identifier(row: RecordFields, expected = ''): string {
  const id = row.id;
  if (typeof id !== 'bigint' || id <= 0n || (expected && id.toString() !== expected))
    throw new TypeError('invalid resource ID');
  return id.toString();
}
function text(row: RecordFields, key: string): string {
  return typeof row[key] === 'string' ? row[key] : '';
}
function required(row: RecordFields, key: string, trim = true): string {
  const value = text(row, key);
  if (!(trim ? /[^\p{White_Space}]/u.test(value) : value.length)) throw new TypeError('missing resource text');
  return value;
}
function items(row: RecordFields, key: string): RecordFields[] {
  return Array.isArray(row[key]) ? row[key] as RecordFields[] : [];
}

export function project(row: RecordFields, expected: string): Project {
  const value: Project = { id: identifier(row, expected), name: required(row, 'name', false) };
  for (const tool of items(row, 'dock')) {
    if (typeof tool.id !== 'bigint' || tool.id <= 0n) continue;
    if (tool.name === 'todoset') value.todoSetId = tool.id.toString();
    if (tool.name === 'message_board') value.messageBoardId = tool.id.toString();
    if (tool.name === 'schedule') value.scheduleId = tool.id.toString();
  }
  return value;
}
export function person(row: RecordFields, expected: string): Person {
  const emailAddress = text(row, 'email_address');
  return { id: identifier(row, expected), name: required(row, 'name'), ...(emailAddress && {emailAddress}) };
}
export function message(row: RecordFields, expected: string): Message {
  const content = text(row, 'content');
  return { id: identifier(row, expected), subject: required(row, 'title'), status: required(row, 'status', false), ...(content && {content}) };
}
export function todoList(row: RecordFields, expected: string): TodoList {
  const description = text(row, 'description');
  return { id: identifier(row, expected), name: required(row, 'title'), ...(description && {description}) };
}
export function todo(row: RecordFields, expected: string): Todo {
  const description = text(row, 'description'), dueOn = text(row, 'due_on'), startsOn = text(row, 'starts_on');
  const assigneeIds = items(row, 'assignees').map(item => identifier(item));
  const completionSubscriberIds = items(row, 'completion_subscribers').map(item => identifier(item));
  return { id: identifier(row, expected), content: required(row, 'content'), completed: row.completed === true,
    ...(description && {description}), ...(dueOn && {dueOn}), ...(startsOn && {startsOn}),
    ...(assigneeIds.length && {assigneeIds}), ...(completionSubscriberIds.length && {completionSubscriberIds}) };
}

/** Parse a Basecamp calendar date or timestamp for chronological comparisons. */
export function calendarInstant(value: string, allDay: boolean): bigint {
  const date = /^(\d{4})-(\d{2})-(\d{2})$/;
  const timestamp = /^(\d{4})-(\d{2})-(\d{2})T(\d{1,2}):(\d{2}):(\d{2})(?:[.,](\d+))?(Z|[+-]\d{2}:\d{2})$/;
  const match = (allDay ? date : timestamp).exec(value);
  if (!match || match[0] !== value) throw new TypeError('invalid calendar timestamp');
  const [year, month, day] = [Number(match[1]), Number(match[2]), Number(match[3])];
  const calendar = new Date(0);
  calendar.setUTCFullYear(year, month - 1, day);
  if (calendar.getUTCMonth() !== month - 1 || calendar.getUTCDate() !== day) throw new TypeError('invalid calendar date');
  const hour = Number(match[4] ?? 0), minute = Number(match[5] ?? 0), second = Number(match[6] ?? 0);
  if (hour > 23 || minute > 59 || second > 59) throw new TypeError('invalid calendar time');
  const zone = match[8] ?? 'Z';
  const hours = Number(zone.slice(1, 3)), minutes = Number(zone.slice(4));
  if (hours > 24 || minutes > 60) throw new TypeError('invalid calendar offset');
  const offset = (zone.startsWith('-') ? -1 : 1) * (hours * 60 + minutes);
  const seconds = calendar.getTime() / 1000 + hour * 3600 + (minute - offset) * 60 + second;
  return BigInt(seconds) * 1_000_000_000n + BigInt((match[7] ?? '').slice(0, 9).padEnd(9, '0'));
}
export function scheduleEntry(row: RecordFields, expected: string): ScheduleEntry {
  const summary = required(row, 'summary'), description = text(row, 'description'), status = text(row, 'status');
  const startsAt = text(row, 'starts_at'), endsAt = text(row, 'ends_at'), allDay = row.all_day === true;
  if (Buffer.byteLength(summary) > 512 || Buffer.byteLength(description) > 100000 || calendarInstant(startsAt, allDay) > calendarInstant(endsAt, allDay))
    throw new TypeError('invalid calendar entry');
  return { id: identifier(row, expected), summary, startsAt, endsAt, ...(allDay && {allDay}), ...(status && {status}), ...(description && {description}) };
}
