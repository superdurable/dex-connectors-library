// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { z } from 'zod';
import type {
  ListContractsInput, ListContractAmendmentsInput, ListContractTasksInput, ListTerminationReasonsInput,
  ContractPage, ContractAmendmentPage, ContractTaskList, TerminationReasonPage,
} from './generated/models.js';

export function validContractID(value: unknown): value is string {
  return typeof value === 'string' && value.length > 0 && value.length <= 128 && !/[^A-Za-z0-9_-]/.test(value);
}

function validCursor(value: string): boolean {
  return Buffer.byteLength(value) <= 4096 && Buffer.from(value).toString() === value &&
    !value.includes('\0') && !value.includes('\r') && !value.includes('\n');
}

function pagePath(path: string, cursorKey: string, cursor = '', limit = 0): string | undefined {
  if (typeof cursor !== 'string' || !validCursor(cursor) || !Number.isInteger(limit) || limit < 0 || limit > 100) return;
  const parameters = new URLSearchParams();
  if (cursor) parameters.set(cursorKey, cursor);
  if (limit) parameters.set('limit', String(limit));
  return parameters.size ? path + '?' + parameters.toString() : path;
}

export function contractsPath(input: ListContractsInput): string | undefined {
  return pagePath('/contracts', 'after_cursor', input.afterCursor, input.limit);
}

export function tasksPath(input: ListContractTasksInput): string | undefined {
  if (validContractID(input.contractId)) return '/contracts/' + input.contractId + '/tasks';
}

export function amendmentsPath(input: ListContractAmendmentsInput): string | undefined {
  if (validContractID(input.contractId))
    return pagePath('/contracts/' + input.contractId + '/amendments', 'cursor', input.cursor, input.limit);
}

export function reasonsPath(input: ListTerminationReasonsInput): string | undefined {
  return pagePath('/contracts/termination-reasons', 'cursor', input.cursor, input.limit);
}

const text = z.string().refine(value => value.trim().length > 0);
const optionalText = z.string().nullish().transform(value => value ?? '');
const cursor = optionalText.refine(validCursor);
const hasMore = z.boolean().nullish();
const contracts = z.object({
  data: z.array(z.object({ id: z.string().refine(validContractID), type: text, status: text })).max(100),
  page: z.object({ cursor }).nullish(),
});
const tasks = z.object({ data: z.array(z.object({ id: text, status: text })).max(1000) });
const amendments = z.object({
  data: z.array(z.object({ id: text, status: text, sign_status: optionalText })).max(100),
  cursor, has_more: hasMore,
});
const reasons = z.object({
  data: z.array(z.object({ id: text, name: text, frequency: optionalText })).max(100),
  next_cursor: cursor, has_more: hasMore,
});

export function contractPage(wire: unknown): ContractPage | undefined {
  const parsed = contracts.safeParse(wire);
  if (parsed.success) return { contracts: parsed.data.data, nextCursor: parsed.data.page?.cursor ?? '' };
}

export function contractTasks(wire: unknown): ContractTaskList | undefined {
  const parsed = tasks.safeParse(wire);
  if (parsed.success) return { tasks: parsed.data.data };
}

export function amendmentPage(wire: unknown): ContractAmendmentPage | undefined {
  const parsed = amendments.safeParse(wire);
  if (!parsed.success || (parsed.data.has_more && !parsed.data.cursor)) return;
  return {
    amendments: parsed.data.data.map(({ id, status, sign_status }) => ({ id, status, signStatus: sign_status })),
    nextCursor: parsed.data.has_more ? parsed.data.cursor : '',
  };
}

export function terminationReasonPage(wire: unknown): TerminationReasonPage | undefined {
  const parsed = reasons.safeParse(wire);
  if (!parsed.success || (parsed.data.has_more && !parsed.data.next_cursor)) return;
  return { reasons: parsed.data.data, nextCursor: parsed.data.has_more ? parsed.data.next_cursor : '' };
}
