// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  newQueryBranch, newQueryRetry, newMutationBranch, newMutationRetry,
  type Call, type Failure, type Query, type QueryAttempt, type QueryDefinition,
  type Mutation, type MutationAttempt, type MutationDefinition,
} from '@superdurable/connectors-sdk';
import { ListPaymentLinksDefinition, GetPaymentLinkDefinition, CreatePaymentLinkDefinition, CancelPaymentLinkDefinition, ListRefundsDefinition, GetRefundDefinition, CreateNormalRefundDefinition, ListPaymentsDefinition, CapturePaymentDefinition, ListOrdersDefinition, GetOrderDefinition, CreateOrderDefinition } from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens, type SignedInteger, type CancelPaymentLinkInput, type CapturePaymentInput, type CreateNormalRefundInput, type CreateOrderInput, type CreatePaymentLinkInput, type GetOrderInput, type GetPaymentLinkInput, type GetRefundInput, type ListOrdersInput, type ListPaymentLinksInput, type ListPaymentsInput, type ListRefundsInput, type OrderPage, type OrderSummary, type PaymentLinkPage, type PaymentLinkSummary, type PaymentPage, type PaymentStatus, type RefundPage, type RefundStatus } from './generated/models.js';
import { decodePaymentDocument, isObject, type RazorpayClient, type Exchange } from './client.js';

class ResourceQuery<Input, Output> implements Query<Input, Output> {
  constructor(private readonly client: RazorpayClient, private readonly contract: QueryDefinition,
    private readonly empty: () => Output, private readonly path: (input: Input) => string,
    private readonly decode: (document: unknown, input: Input) => Output, private readonly single = false) {
    if (!client) throw new TypeError('Razorpay client is required');
  }

  /** Return the manifest Query contract. */
  definition(): QueryDefinition { return this.contract; }

  /** Read a resource or page and apply the manifest branch policy. */
  async invoke(call: Call, input: Input): Promise<QueryAttempt<Output>> {
    const operation = this.contract.operation.operationId;
    let path: string;
    try { path = this.path(input); }
    catch { return this.branch(operation, 'defect', 'VALIDATION'); }
    const response = await this.client.request(call, 'GET', path);
    if (response.error === 'credential') return this.branch(operation, 'defect', 'AUTHENTICATION');
    if (response.error === 'request') return newQueryRetry(failure(operation, 'TRANSPORT'));
    if (response.status === 429) return newQueryRetry(failure(operation, 'RATE_LIMIT'), response.retryAfterMs);
    if (response.status === 408 || response.status >= 500) return newQueryRetry(failure(operation, 'AVAILABILITY'), response.retryAfterMs);
    if (response.status === 404 && this.single) return this.branch(operation, 'notFound', 'NOT_FOUND');
    if (response.status !== 200) return this.branch(operation, 'providerRejected', 'PROVIDER_REJECTION');
    if (response.error === 'tooLarge') return this.branch(operation, 'invalidResponse', 'RESPONSE_TOO_LARGE');
    if (response.error) return newQueryRetry(failure(operation, 'TRANSPORT'));
    try { return newQueryBranch(this.single ? 'found' : 'listed', this.decode(parse(response.body), input), {}); }
    catch { return this.branch(operation, 'invalidResponse', 'PROTOCOL'); }
  }

  private branch(operation: string, branch: string, kind: Failure['kind']): QueryAttempt<Output> {
    return newQueryBranch(branch, this.empty(), {}, failure(operation, kind));
  }
}

interface Write<Output> {
  path: string;
  payload?: Record<string, unknown>;
  matches: (result: Output) => boolean;
  lookup?: string;
  refundKey?: string;
  expectedPaymentId?: string;
}

type Resource = 'link' | 'cancel' | 'order' | 'capture' | 'refund';

class ResourceMutation<Input, Output> implements Mutation<Input, Output> {
  constructor(private readonly client: RazorpayClient, private readonly contract: MutationDefinition,
    private readonly empty: () => Output, private readonly build: (input: Input, callKey: string) => Write<Output>,
    private readonly decode: (document: unknown) => Output, private readonly happy: string,
    private readonly resource: Resource) {
    if (!client) throw new TypeError('Razorpay client is required');
  }

  /** Return the manifest Mutation contract. */
  definition(): MutationDefinition { return this.contract; }

  /** Derive stable receipt, reference, or refund request identity from the call. */
  idempotencyKey(callId: string): string { return callId; }

  /** Submit the write and verify the resulting resource. */
  async invoke(call: Call, input: Input): Promise<MutationAttempt<Output>> {
    const operation = this.contract.operation.operationId;
    let write: Write<Output>;
    try { write = this.build(input, call.idempotencyKey ?? ''); }
    catch (error) { return this.branch(operation, 'defect', error instanceof InvalidCallKey ? 'LOCAL_DEFECT' : 'VALIDATION'); }
    const body = write.payload === undefined ? undefined : Buffer.from(JSON.stringify(write.payload));
    const response = await this.client.request(call, 'POST', write.path, body, write.refundKey);
    if (response.error === 'credential') return this.branch(operation, 'defect', 'AUTHENTICATION');
    if (response.error === 'request') return retry(operation, 'TRANSPORT');
    if (response.status === 429) return retry(operation, 'RATE_LIMIT', response.retryAfterMs);
    if (response.status === 408 || response.status >= 500 || (response.status === 409 && this.resource === 'refund')) {
      return retry(operation, 'AVAILABILITY', response.retryAfterMs);
    }
    const refused = definiteRefusal(response);
    if (response.status === 400 && write.lookup && this.shouldRecover(response, refused)) {
      return this.recover(call, operation, write, write.lookup);
    }
    const success = response.status === 200 || (response.status === 201 && this.happy === 'created');
    if (!success) {
      if (refused) return this.branch(operation, 'providerRejected', 'PROVIDER_REJECTION');
      return retry(operation, 'TRANSPORT');
    }
    if (response.error === 'tooLarge' && this.resource === 'order') return retry(operation, 'RESPONSE_TOO_LARGE');
    if (response.error) return retry(operation, 'TRANSPORT');
    try {
      const result = this.decode(parse(response.body));
      if (!write.matches(result)) throw new Error('write response differs from request');
      return newMutationBranch(this.happy, result, {});
    } catch { return retry(operation, 'PROTOCOL'); }
  }

  private shouldRecover(response: Exchange, refused: boolean): boolean {
    if (this.resource === 'capture' || this.resource === 'cancel') return refused;
    if (response.error) return false;
    let description: string;
    try { description = text(object(object(parse(response.body)).error), 'description').toLowerCase(); }
    catch { return false; }
    if (this.resource === 'order') return description.includes('duplicate');
    return description.includes('reference') && (description.includes('duplicate') || description.includes('already'));
  }

  private async recover(call: Call, operation: string, write: Write<Output>, lookup: string): Promise<MutationAttempt<Output>> {
    const response = await this.client.request(call, 'GET', lookup);
    if (response.error || response.status === 408 || response.status === 429 || response.status >= 500)
      return retry(operation, 'AVAILABILITY', response.retryAfterMs);
    if (response.status !== 200) {
      if (this.resource === 'cancel') return this.branch(operation, 'providerRejected', 'PROVIDER_REJECTION');
      return retry(operation, 'AVAILABILITY');
    }
    try {
      const document = parse(response.body);
      if (this.resource === 'order') {
        for (const item of collection(document).items) {
          let result: Output;
          try { result = this.decode(item); } catch { continue; }
          if (write.matches(result)) return newMutationBranch(this.happy, result, {});
        }
        return retry(operation, 'AVAILABILITY');
      }
      if (this.resource === 'link') {
        const links = linkItems(document).map(this.decode);
        const result = links.find(write.matches);
        return result === undefined ? retry(operation, 'AVAILABILITY') : newMutationBranch(this.happy, result, {});
      }
      if (write.expectedPaymentId && object(document).id !== write.expectedPaymentId)
        return retry(operation, 'PROTOCOL');
      const result = this.decode(document);
      if (write.matches(result)) return newMutationBranch(this.happy, result, {});
      return this.branch(operation, 'providerRejected', 'PROVIDER_REJECTION');
    } catch { return retry(operation, 'PROTOCOL'); }
  }

  private branch(operation: string, branch: string, kind: Failure['kind']): MutationAttempt<Output> {
    return newMutationBranch(branch, this.empty(), {}, failure(operation, kind));
  }
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function definiteRefusal(response: Exchange): boolean {
  if (response.error || !refusalStatuses.has(response.status)) return false;
  try {
    const error = object(object(parse(response.body)).error);
    const code = text(error, 'code'), description = text(error, 'description');
    return !!(code.trim() || description.trim());
  } catch { return false; }
}

function failure(operation: string, kind: Failure['kind']): Failure {
  return { provider: 'razorpay', operation, kind, message: 'Razorpay ' + kind.toLowerCase().replaceAll('_', ' ') };
}

function retry<Output>(operation: string, kind: Failure['kind'], delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind), delay);
}

function parse(body: Uint8Array): unknown { return parseJSONNumberTokens(Buffer.from(body).toString('utf8')); }

function object(document: unknown): Record<string, unknown> {
  if (!isObject(document)) throw new Error('expected an object');
  return document;
}

function text(document: Record<string, unknown>, field: string): string {
  const value = document[field];
  if (value === undefined || value === null) return '';
  if (typeof value !== 'string') throw new Error('expected text');
  return value;
}

function integerValue(value: SignedInteger): bigint {
  return BigInt(typeof value === 'number' ? value : value.rawJSON);
}

function amount(value: unknown): SignedInteger {
  const parsed = decodeSignedInteger(value);
  if (integerValue(parsed) <= 0n) throw new Error('expected a positive amount');
  return parsed;
}

function status(document: Record<string, unknown>): string {
  const state = text(document, 'status');
  if (!state) throw new Error('missing status');
  return state;
}

function currency(value: string): string {
  if (!/^[A-Z]{3}$/.test(value)) throw new Error('invalid currency');
  return value;
}

function id(value: string, prefix: string): string {
  if (!new RegExp('^' + prefix + '_[A-Za-z0-9]{6,64}$').test(value)) throw new Error('invalid resource ID');
  return value;
}

function order(value: unknown): OrderSummary {
  const document = object(value);
  if (document.entity !== 'order') throw new Error('expected an order');
  return { id: id(text(document, 'id'), 'order'), status: status(document), amount: amount(document.amount),
    currencyCode: currency(text(document, 'currency')), receipt: text(document, 'receipt') };
}

function refund(value: unknown): RefundStatus {
  const document = object(value);
  if (document.entity !== 'refund') throw new Error('expected a refund');
  return { id: id(text(document, 'id'), 'rfnd'), paymentId: id(text(document, 'payment_id'), 'pay'),
    status: status(document), amount: amount(document.amount), currencyCode: currency(text(document, 'currency')) };
}

function payment(value: unknown): PaymentStatus {
  const document = object(value);
  const result = decodePaymentDocument(document, id(text(document, 'id'), 'pay'));
  if (!result) throw new Error('invalid payment');
  return result;
}

function link(value: unknown): PaymentLinkSummary {
  const document = object(value);
  const upi = document.upi_link;
  if (upi !== undefined && upi !== null && upi !== false) throw new Error('expected a standard payment link');
  const shortUrl = text(document, 'short_url');
  if (!/^https:\/\/[^/?#]+/.test(shortUrl) || !new URL(shortUrl).host) throw new Error('invalid payment link URL');
  return { id: id(text(document, 'id'), 'plink'), status: status(document), amount: amount(document.amount),
    currencyCode: currency(text(document, 'currency')), referenceId: text(document, 'reference_id'), shortUrl };
}

function matched<Output extends { id: string }>(result: Output, expected: string): Output {
  if (result.id !== expected) throw new Error('provider returned a different ID');
  return result;
}

function collection(value: unknown): { document: Record<string, unknown>; items: unknown[] } {
  const document = object(value);
  if (document.entity !== 'collection') throw new Error('expected a provider collection');
  const items: unknown = document.items ?? [];
  if (!Array.isArray(items)) throw new Error('expected collection items');
  return { document, items };
}

function page<Item>(value: unknown, limit: SignedInteger, decode: (item: unknown) => Item): { items: Item[]; count: SignedInteger } {
  const collectionPage = collection(value);
  const count = decodeSignedInteger(collectionPage.document.count ?? 0);
  if (integerValue(count) < 0n || BigInt(collectionPage.items.length) > integerValue(limit)) throw new Error('invalid provider page');
  return { items: collectionPage.items.map(decode), count };
}

function pagePath(resource: string, count: SignedInteger, skip: SignedInteger): string {
  const size = integerValue(decodeSignedInteger(count));
  const offset = integerValue(decodeSignedInteger(skip));
  if (size < 1n || size > 100n || offset < 0n) throw new Error('invalid pagination');
  return resource + '?count=' + size.toString() + '&skip=' + offset.toString();
}

function linksPath(reference: string): string {
  if (Buffer.byteLength(reference) > 40 || /[\r\n]/.test(reference)) throw new Error('invalid link reference');
  return reference ? '/payment_links?' + new URLSearchParams({ reference_id: reference }).toString() : '/payment_links';
}

function linkItems(value: unknown): unknown[] {
  const links = object(value).payment_links;
  if (!Array.isArray(links)) throw new Error('invalid payment links');
  return links;
}

class InvalidCallKey extends Error {}

function reference(callKey: string): string {
  const result = 'dex_' + callKey.replaceAll('-', '');
  if (Buffer.byteLength(result) !== 36) throw new InvalidCallKey('invalid Dex call key');
  return result;
}

function createOrder(input: CreateOrderInput, key: string): Write<OrderSummary> {
  const value = amount(input.amount), code = currency(input.currencyCode), receipt = reference(key);
  return { path: '/orders', payload: { amount: value, currency: code, receipt },
    lookup: '/orders?receipt=' + encodeURIComponent(receipt) + '&count=100',
    matches: result => result.receipt === receipt && integerValue(result.amount) === integerValue(value) && result.currencyCode === code };
}

function createLink(input: CreatePaymentLinkInput, key: string): Write<PaymentLinkSummary> {
  const value = amount(input.amount), code = currency(input.currencyCode), referenceId = reference(key);
  return { path: '/payment_links', payload: { amount: value, currency: code, reference_id: referenceId, notify: { sms: false, email: false } },
    lookup: linksPath(referenceId),
    matches: result => result.referenceId === referenceId && integerValue(result.amount) === integerValue(value) && result.currencyCode === code };
}

function cancelLink(input: CancelPaymentLinkInput): Write<PaymentLinkSummary> {
  const identity = id(input.paymentLinkId, 'plink');
  const lookup = '/payment_links/' + identity;
  return { path: lookup + '/cancel', lookup, matches: result => result.id === identity && result.status === 'cancelled' };
}

function capture(input: CapturePaymentInput): Write<PaymentStatus> {
  const identity = id(input.paymentId, 'pay'), value = amount(input.amount), code = currency(input.currencyCode);
  const lookup = '/payments/' + identity;
  return { path: lookup + '/capture', lookup, expectedPaymentId: identity, payload: { amount: value, currency: code },
    matches: result => result.id === identity && result.status === 'captured' && integerValue(result.amount) === integerValue(value) && result.currencyCode === code };
}

function createRefund(input: CreateNormalRefundInput, key: string): Write<RefundStatus> {
  const identity = id(input.paymentId, 'pay'), value = amount(input.amount);
  return { path: '/payments/' + identity + '/refund', payload: { amount: value }, refundKey: key,
    matches: result => result.paymentId === identity && integerValue(result.amount) === integerValue(value) };
}

/** List standard payment links. */
export class ListPaymentLinksOperation extends ResourceQuery<ListPaymentLinksInput, PaymentLinkPage> {
  /** Bind an authenticated Razorpay client. */
  constructor(client: RazorpayClient) {
    super(client, ListPaymentLinksDefinition, () => ({ links: [] }),
      input => linksPath(input.referenceId), value => ({ links: linkItems(value).map(link) }));
  }
}

/** Read one standard payment link. */
export class GetPaymentLinkOperation extends ResourceQuery<GetPaymentLinkInput, PaymentLinkSummary> {
  /** Bind an authenticated Razorpay client. */
  constructor(client: RazorpayClient) {
    super(client, GetPaymentLinkDefinition, () => ({ id: '', status: '', amount: 0, currencyCode: '', referenceId: '', shortUrl: '' }),
      input => '/payment_links/' + id(input.paymentLinkId, 'plink'), (value, input) => matched(link(value), input.paymentLinkId), true);
  }
}

/** Create a standard payment link without notifications. */
export class CreatePaymentLinkOperation extends ResourceMutation<CreatePaymentLinkInput, PaymentLinkSummary> {
  /** Bind an authenticated Razorpay client. */
  constructor(client: RazorpayClient) {
    super(client, CreatePaymentLinkDefinition, () => ({ id: '', status: '', amount: 0, currencyCode: '', referenceId: '', shortUrl: '' }),
      createLink, link, 'created', 'link');
  }
}

/** Cancel one standard payment link. */
export class CancelPaymentLinkOperation extends ResourceMutation<CancelPaymentLinkInput, PaymentLinkSummary> {
  /** Bind an authenticated Razorpay client. */
  constructor(client: RazorpayClient) {
    super(client, CancelPaymentLinkDefinition, () => ({ id: '', status: '', amount: 0, currencyCode: '', referenceId: '', shortUrl: '' }),
      cancelLink, link, 'cancelled', 'cancel');
  }
}

/** List a page of refunds. */
export class ListRefundsOperation extends ResourceQuery<ListRefundsInput, RefundPage> {
  /** Bind an authenticated Razorpay client. */
  constructor(client: RazorpayClient) {
    super(client, ListRefundsDefinition, () => ({ refunds: [], count: 0 }),
      input => pagePath('/refunds', input.count, input.skip), (value, input) => { const { items, count } = page(value, input.count, refund); return { refunds: items, count }; });
  }
}

/** Read one refund. */
export class GetRefundOperation extends ResourceQuery<GetRefundInput, RefundStatus> {
  /** Bind an authenticated Razorpay client. */
  constructor(client: RazorpayClient) {
    super(client, GetRefundDefinition, () => ({ id: '', paymentId: '', status: '', amount: 0, currencyCode: '' }),
      input => '/refunds/' + id(input.refundId, 'rfnd'), (value, input) => matched(refund(value), input.refundId), true);
  }
}

/** Create an idempotent normal refund. */
export class CreateNormalRefundOperation extends ResourceMutation<CreateNormalRefundInput, RefundStatus> {
  /** Bind an authenticated Razorpay client. */
  constructor(client: RazorpayClient) {
    super(client, CreateNormalRefundDefinition, () => ({ id: '', paymentId: '', status: '', amount: 0, currencyCode: '' }),
      createRefund, refund, 'created', 'refund');
  }
}

/** List a page of payments. */
export class ListPaymentsOperation extends ResourceQuery<ListPaymentsInput, PaymentPage> {
  /** Bind an authenticated Razorpay client. */
  constructor(client: RazorpayClient) {
    super(client, ListPaymentsDefinition, () => ({ payments: [], count: 0 }),
      input => pagePath('/payments', input.count, input.skip), (value, input) => { const { items, count } = page(value, input.count, payment); return { payments: items, count }; });
  }
}

/** Capture a payment for its authorized amount. */
export class CapturePaymentOperation extends ResourceMutation<CapturePaymentInput, PaymentStatus> {
  /** Bind an authenticated Razorpay client. */
  constructor(client: RazorpayClient) {
    super(client, CapturePaymentDefinition, () => ({ id: '', status: '', amount: 0, currencyCode: '' }),
      capture, payment, 'captured', 'capture');
  }
}

/** List a page of orders. */
export class ListOrdersOperation extends ResourceQuery<ListOrdersInput, OrderPage> {
  /** Bind an authenticated Razorpay client. */
  constructor(client: RazorpayClient) {
    super(client, ListOrdersDefinition, () => ({ orders: [], count: 0 }),
      input => pagePath('/orders', input.count, input.skip), (value, input) => { const { items, count } = page(value, input.count, order); return { orders: items, count }; });
  }
}

/** Read one order. */
export class GetOrderOperation extends ResourceQuery<GetOrderInput, OrderSummary> {
  /** Bind an authenticated Razorpay client. */
  constructor(client: RazorpayClient) {
    super(client, GetOrderDefinition, () => ({ id: '', status: '', amount: 0, currencyCode: '', receipt: '' }),
      input => '/orders/' + id(input.orderId, 'order'), (value, input) => matched(order(value), input.orderId), true);
  }
}

/** Create or recover an order by receipt. */
export class CreateOrderOperation extends ResourceMutation<CreateOrderInput, OrderSummary> {
  /** Bind an authenticated Razorpay client. */
  constructor(client: RazorpayClient) {
    super(client, CreateOrderDefinition, () => ({ id: '', status: '', amount: 0, currencyCode: '', receipt: '' }),
      createOrder, order, 'created', 'order');
  }
}
