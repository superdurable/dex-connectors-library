// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry, type Mutation, type MutationAttempt, type Call, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import type { PayPalClient, PayPalFailure } from './client.js';
import { CancelPayoutItemDefinition, CreatePayoutBatchDefinition, GetOrderDefinition, GetPayoutBatchDefinition, GetPayoutItemDefinition, ListTransactionsDefinition } from './generated/definitions.js';
import type { CancelPayoutItemInput, CreatePayoutBatchInput, GetOrderInput, GetPayoutBatchInput, GetPayoutItemInput, ListTransactionsInput, Order, PayoutBatch, PayoutItem, PayoutRecipient, TransactionPage } from './generated/models.js';

const zeroOrder: Order = { id: '', status: '' };
const zeroPage: TransactionPage = { transaction_details: [], page: 0, total_pages: 0 };

/** Read one PayPal checkout order. */
export class GetOrderOperation implements Query<GetOrderInput, Order> {
  /** Bind a PayPal client. */ constructor(private readonly client: PayPalClient) {}
  /** Return the manifest definition. */ definition() { return GetOrderDefinition; }
  /** Validate and read one order. */
  async invoke(call: Call, input: GetOrderInput): Promise<QueryAttempt<Order>> {
    if (!validPathSegment(input.orderId)) return outcome(this.client.failure('getOrder', 'defect', 'VALIDATION', 'orderId must be a path segment'), zeroOrder);
    const path = `/v2/checkout/orders/${goPathEscape(input.orderId)}`;
    const result = await this.client.read(call, 'getOrder', path);
    if ('outcome' in result) return outcome(result.outcome, zeroOrder);
    try {
      const value: unknown = JSON.parse(Buffer.from(result.response.body).toString('utf8'));
      if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error('invalid order');
      const order = value as Record<string, unknown>;
      if (typeof order.id !== 'string' || !order.id) throw new Error('missing order');
      return newQueryBranch('found', { id: order.id, status: goString(order.status) });
    } catch { return outcome(this.client.failure('getOrder', 'invalidResponse', 'PROTOCOL', 'provider returned invalid JSON'), zeroOrder); }
  }
}

/** List one PayPal transaction page. */
export class ListTransactionsOperation implements Query<ListTransactionsInput, TransactionPage> {
  /** Bind a PayPal client. */ constructor(private readonly client: PayPalClient) {}
  /** Return the manifest definition. */ definition() { return ListTransactionsDefinition; }
  /** Validate a date window and read one page. */
  async invoke(call: Call, input: ListTransactionsInput): Promise<QueryAttempt<TransactionPage>> {
    const start = parseRFC3339(input.startDate);
    const end = parseRFC3339(input.endDate);
    if (start === undefined || end === undefined || start > end || end - start > 31n * 86_400_000_000_000n || (input.page ?? 0) < 0) {
      return outcome(this.client.failure('listTransactions', 'defect', 'VALIDATION', 'startDate and endDate must be RFC 3339, ordered within 31 days, and page nonnegative'), zeroPage);
    }
    const query = new URLSearchParams({ start_date: input.startDate, end_date: input.endDate, fields: 'transaction_info' });
    if ((input.page ?? 0) > 0) query.set('page', String(input.page));
    query.sort();
    const result = await this.client.read(call, 'listTransactions', `/v1/reporting/transactions?${query}`);
    if ('outcome' in result) return outcome(result.outcome, zeroPage);
    try {
      const value: unknown = JSON.parse(Buffer.from(result.response.body).toString('utf8'));
      if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error('invalid page');
      const page = value as Record<string, unknown>;
      return newQueryBranch('listed', {
        transaction_details: goArray(page.transaction_details)?.map(decodeDetail) ?? null,
        page: goInteger(page.page),
        total_pages: goInteger(page.total_pages),
      });
    } catch { return outcome(this.client.failure('listTransactions', 'invalidResponse', 'PROTOCOL', 'provider returned invalid JSON'), zeroPage); }
  }
}

function outcome<T>(result: PayPalFailure, zero: T): QueryAttempt<T> {
  return result.branch === 'retry' ? newQueryRetry(result.failure, result.retryAfterMs)
    : newQueryBranch(result.branch, zero, {}, result.failure);
}
function validPathSegment(value: string): boolean {
  return !!value && value !== '.' && value !== '..' && !value.includes('/') && !value.includes('?') && !value.includes('#') && !Array.from(value).some(character => character.codePointAt(0)! < 32);
}
function goPathEscape(value: string): string {
  return encodeURIComponent(value).replace(/[!'()*]/g, character => `%${character.charCodeAt(0).toString(16).toUpperCase()}`).replace(/%(?:2B|3D|3A|40|24|26)/g, escape => String.fromCharCode(parseInt(escape.slice(1), 16)));
}
function parseRFC3339(value: string): bigint | undefined {
  const parts = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:[.,](\d+))?(Z|([+-])(\d{2}):(\d{2}))$/.exec(value);
  if (!parts) return undefined;
  const [, yearText, monthText, dayText, hourText, minuteText, secondText, fractionText, , offsetSign, offsetHourText, offsetMinuteText] = parts;
  const year = Number(yearText);
  const month = Number(monthText);
  const day = Number(dayText);
  const hour = Number(hourText);
  const minute = Number(minuteText);
  const second = Number(secondText);
  const offsetHour = Number(offsetHourText ?? 0);
  const offsetMinute = Number(offsetMinuteText ?? 0);
  const daysInMonth = [31, year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0) ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1] ?? 0;
  if (month < 1 || month > 12 || day < 1 || day > daysInMonth || hour > 23 || minute > 59 || second > 59 || offsetHour > 24 || offsetMinute > 60) return undefined;
  const instant = new Date(0);
  instant.setUTCFullYear(year, month - 1, day);
  instant.setUTCHours(hour, minute, second, 0);
  const fractionNanoseconds = fractionText ? BigInt(fractionText.slice(0, 9).padEnd(9, '0')) : 0n;
  const offsetMilliseconds = (offsetHour * 60 + offsetMinute) * 60_000 * (offsetSign === '+' ? 1 : -1);
  return BigInt(instant.getTime() - offsetMilliseconds) * 1_000_000n + fractionNanoseconds;
}
function decodeDetail(value: unknown): NonNullable<TransactionPage['transaction_details']>[number] {
  const detail = object(value);
  const info = object(detail.transaction_info);
  const amount = object(info.transaction_amount);
  return { transaction_info: {
    transaction_id: goString(info.transaction_id), transaction_status: goString(info.transaction_status),
    transaction_amount: { currency_code: goString(amount.currency_code), value: goString(amount.value) },
  } };
}
function object(value: unknown): Record<string, unknown> {
  if (value === undefined || value === null) return {};
  if (typeof value !== 'object' || Array.isArray(value)) throw new TypeError('expected JSON object');
  return value as Record<string, unknown>;
}
function goArray(value: unknown): unknown[] | null {
  if (value === undefined || value === null) return null;
  if (!Array.isArray(value)) throw new TypeError('expected JSON array');
  return value;
}
function goString(value: unknown): string {
  if (value === undefined || value === null) return '';
  if (typeof value !== 'string') throw new TypeError('expected JSON string');
  return value;
}
function goInteger(value: unknown): number {
  if (value === undefined || value === null) return 0;
  if (typeof value !== 'number' || !Number.isSafeInteger(value)) throw new TypeError('expected JSON integer');
  return value;
}

const emptyBatch = (): PayoutBatch => ({ batch_header: { payout_batch_id: '', batch_status: '' } });
const emptyItem = (): PayoutItem => ({ payout_item_id: '', transaction_status: '' });
const writeSuccessStatuses = new Set([200, 201, 202]);
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** Read a payout batch and its optional item page. */
export class GetPayoutBatchOperation implements Query<GetPayoutBatchInput, PayoutBatch> {
  /** Bind the provider client. */
  constructor(private readonly client: PayPalClient) {}
  /** Return the generated batch query contract. */
  definition() { return GetPayoutBatchDefinition; }
  /** Validate the batch ID and page number before contacting PayPal. */
  async invoke(call: Call, input: GetPayoutBatchInput): Promise<QueryAttempt<PayoutBatch>> {
    const operation = 'getPayoutBatch';
    const page = input.page ?? 0;
    if (!validPathSegment(input.batchId) || !Number.isInteger(page) || page < 0 || page > 1000)
      return outcome(this.client.failure(operation, 'defect', 'VALIDATION', 'batchId or page is invalid'), emptyBatch());
    const path = '/v1/payments/payouts/' + goPathEscape(input.batchId) + (page ? '?page=' + page : '');
    const result = await this.client.read(call, operation, path);
    if ('outcome' in result) return outcome(result.outcome, emptyBatch());
    try { return newQueryBranch('found', decodePayoutBatch(parseJSON(result.response.body))); }
    catch { return outcome(this.client.failure(operation, 'invalidResponse', 'PROTOCOL', 'provider returned invalid JSON'), emptyBatch()); }
  }
}

/** Read one payout item by its provider ID. */
export class GetPayoutItemOperation implements Query<GetPayoutItemInput, PayoutItem> {
  /** Bind the provider client. */
  constructor(private readonly client: PayPalClient) {}
  /** Return the generated item query contract. */
  definition() { return GetPayoutItemDefinition; }
  /** Read the minimal stable item metadata. */
  async invoke(call: Call, input: GetPayoutItemInput): Promise<QueryAttempt<PayoutItem>> {
    const operation = 'getPayoutItem';
    if (!validPathSegment(input.itemId))
      return outcome(this.client.failure(operation, 'defect', 'VALIDATION', 'itemId is invalid'), emptyItem());
    const result = await this.client.read(call, operation, itemPath(input.itemId));
    if ('outcome' in result) return outcome(result.outcome, emptyItem());
    try { return newQueryBranch('found', decodePayoutItem(parseJSON(result.response.body))); }
    catch { return outcome(this.client.failure(operation, 'invalidResponse', 'PROTOCOL', 'provider returned invalid JSON'), emptyItem()); }
  }
}

/** Create a payout using a stable PayPal sender batch ID. */
export class CreatePayoutBatchOperation implements Mutation<CreatePayoutBatchInput, PayoutBatch> {
  /** Bind the provider client. */
  constructor(private readonly client: PayPalClient) {}
  /** Return the generated batch creation contract. */
  definition() { return CreatePayoutBatchDefinition; }
  /** Reuse the Dex call ID for provider deduplication. */
  idempotencyKey(callId: string): string { return callId; }
  /** Create a validated batch with a stable sender ID across retries. */
  async invoke(call: Call, input: CreatePayoutBatchInput): Promise<MutationAttempt<PayoutBatch>> {
    const operation = 'createPayoutBatch';
    if (!call.idempotencyKey || Buffer.byteLength(call.idempotencyKey) > 256 || !input.emailSubject ||
        !input.items?.length || input.items.length > 15_000)
      return mutationOutcome(this.client.failure(operation, 'defect', 'VALIDATION', 'payout header or items are invalid'), emptyBatch());
    if (!input.items.every(validPayoutRecipient))
      return mutationOutcome(this.client.failure(operation, 'defect', 'VALIDATION', 'payout item is invalid'), emptyBatch());
    const body = Buffer.from(JSON.stringify({
      sender_batch_header: { sender_batch_id: call.idempotencyKey, email_subject: input.emailSubject },
      items: input.items.map(encodePayoutRecipient),
    }));
    return payoutWriteResult(this.client, call, operation, '/v1/payments/payouts', body, 'created', emptyBatch(), decodePayoutBatch);
  }
}

/** Cancel one unclaimed payout item. */
export class CancelPayoutItemOperation implements Mutation<CancelPayoutItemInput, PayoutItem> {
  /** Bind the provider client. */
  constructor(private readonly client: PayPalClient) {}
  /** Return the generated cancellation contract. */
  definition() { return CancelPayoutItemDefinition; }
  /** Correlate the repeat-safe cancellation with its Dex call. */
  idempotencyKey(callId: string): string { return callId; }
  /** Cancel a validated item ID and select its definitive outcome. */
  async invoke(call: Call, input: CancelPayoutItemInput): Promise<MutationAttempt<PayoutItem>> {
    const operation = 'cancelPayoutItem';
    if (!validPathSegment(input.itemId))
      return mutationOutcome(this.client.failure(operation, 'defect', 'VALIDATION', 'itemId is invalid'), emptyItem());
    return payoutWriteResult(this.client, call, operation, itemPath(input.itemId) + '/cancel', undefined,
      'canceled', emptyItem(), decodePayoutItem);
  }
}

function itemPath(itemId: string): string { return '/v1/payments/payouts-item/' + goPathEscape(itemId); }

function validPayoutRecipient(item: PayoutRecipient): boolean {
  return !!item?.receiver && !!item.amount?.currency && !!item.amount?.value &&
    ['EMAIL', 'PHONE', 'PAYPAL_ID'].includes(item.recipient_type);
}

function encodePayoutRecipient(item: PayoutRecipient): PayoutRecipient {
  return {
    recipient_type: item.recipient_type, receiver: item.receiver,
    amount: { currency: item.amount.currency, value: item.amount.value },
    ...(item.sender_item_id ? { sender_item_id: item.sender_item_id } : {}),
  };
}

function parseJSON(body: Uint8Array): unknown { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; }

function decodePayoutBatch(document: unknown): PayoutBatch {
  const batch = object(document);
  const header = object(batch.batch_header);
  const id = goString(header.payout_batch_id);
  if (!id) throw new TypeError('missing payout batch ID');
  const items = goArray(batch.items);
  const pages = goInteger(batch.total_pages);
  return {
    batch_header: { payout_batch_id: id, batch_status: goString(header.batch_status) },
    ...(items?.length ? { items: items.map(decodeItemSummary) } : {}),
    ...(pages ? { total_pages: pages } : {}),
  };
}

function decodePayoutItem(document: unknown): PayoutItem {
  const item = decodeItemSummary(document);
  if (!item.payout_item_id) throw new TypeError('missing payout item ID');
  return item;
}

function decodeItemSummary(document: unknown): PayoutItem {
  const item = object(document);
  const batchID = goString(item.payout_batch_id);
  return {
    payout_item_id: goString(item.payout_item_id),
    transaction_status: goString(item.transaction_status),
    ...(batchID ? { payout_batch_id: batchID } : {}),
  };
}

async function payoutWriteResult<Output>(
  client: PayPalClient, call: Call, operation: string, path: string, body: Uint8Array | undefined,
  success: string, empty: Output, decode: (value: unknown) => Output,
): Promise<MutationAttempt<Output>> {
  const result = await client.writePayout(call, operation, path, body);
  if ('outcome' in result) return mutationOutcome(result.outcome, empty);
  const { status } = result.response;
  let document: Record<string, unknown> | undefined;
  try { document = object(parseJSON(result.response.body)); }
  catch { /* An invalid response is classified using its HTTP status below. */ }
  if (!writeSuccessStatuses.has(status)) {
    if (!document || !isDefinitePayoutRefusal(status, document))
      return mutationOutcome(client.failure(operation, 'retry', 'TRANSPORT', 'payout outcome is unknown'), empty);
    if (operation === 'cancelPayoutItem' && status === 404)
      return mutationOutcome(client.failure(operation, 'notFound', 'NOT_FOUND', 'payout item was not found'), empty);
    return mutationOutcome(client.failure(operation, 'providerRejected', 'PROVIDER_REJECTION', `provider rejected the payout action with HTTP ${status}`), empty);
  }
  if (document) {
    if (document.error != null ||
        (typeof document.name === 'string' && document.name && typeof document.message === 'string' && document.message))
      return mutationOutcome(client.failure(operation, 'retry', 'PROTOCOL', 'provider payout response was contradictory'), empty);
    try {
      return newMutationBranch(success, decode(document), { idempotencyKey: call.idempotencyKey });
    } catch { /* A missing or malformed payout is never treated as confirmed. */ }
  }
  return mutationOutcome(client.failure(operation, 'retry', 'PROTOCOL', 'provider payout response was invalid'), empty);
}

function isDefinitePayoutRefusal(status: number, document: Record<string, unknown>): boolean {
  return refusalStatuses.has(status) && !Object.hasOwn(document, 'batch_header') &&
    (document.payout_item_id == null || document.payout_item_id === '') &&
    typeof document.name === 'string' && !!document.name.trim() &&
    typeof document.message === 'string' && !!document.message.trim();
}

function mutationOutcome<Output>(result: PayPalFailure, empty: Output): MutationAttempt<Output> {
  return result.branch === 'retry' ? newMutationRetry(result.failure, result.retryAfterMs) :
    newMutationBranch(result.branch, empty, {}, result.failure);
}
