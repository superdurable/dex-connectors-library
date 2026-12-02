// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, type Call, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import type { PaddleClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';

abstract class ResourceQuery<Input, Output> implements Query<Input, Output> {
  constructor(private readonly client: PaddleClient, private readonly contract: QueryDefinition,
    private readonly empty: () => Output, private readonly branch: 'found' | 'listed') {}

  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition { return this.contract; }

  abstract invoke(call: Call, input: Input): Promise<QueryAttempt<Output>>;

  protected async read(call: Call, path: string, decode: (value: unknown) => Output): Promise<QueryAttempt<Output>> {
    if (!path) return this.terminal('defect', 'VALIDATION', 'Paddle query input is invalid');
    const exchange = await this.client.getPath(call, path);
    if (exchange.error === 'credential') return this.terminal('defect', 'AUTHENTICATION', 'Paddle credentials are unavailable');
    if (exchange.error === 'request' || exchange.status === 408 || exchange.status === 429 || exchange.status >= 500)
      return this.retry('AVAILABILITY', 'Paddle is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status === 404 && this.branch === 'found') return this.terminal('notFound', 'NOT_FOUND', 'Paddle did not expose the resource');
    if (exchange.status !== 200) return this.terminal('providerRejected', 'PROVIDER_REJECTION', 'Paddle rejected the request');
    if (exchange.error) return this.terminal('invalidResponse', 'PROTOCOL', 'Paddle returned invalid metadata');
    try {
      return newQueryBranch(this.branch, decode(JSON.parse(Buffer.from(exchange.body).toString('utf8')) as unknown));
    } catch {
      return this.terminal('invalidResponse', 'PROTOCOL', 'Paddle returned invalid metadata');
    }
  }

  private terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<Output> {
    return newQueryBranch(branch, this.empty(), {}, this.failure(kind, message));
  }

  private retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<Output> {
    return newQueryRetry(this.failure(kind, message), delay);
  }

  private failure(kind: Failure['kind'], message: string): Failure {
    return { provider: 'paddle', operation: this.contract.operation.operationId, kind, message };
  }
}


const catalogStates = ['active', 'archived'];
const transactionStates = ['draft', 'ready', 'billed', 'paid', 'completed', 'canceled', 'past_due'];
const subscriptionStates = ['active', 'canceled', 'past_due', 'paused', 'trialing'];
export const taxCategories = ['digital-goods', 'ebooks', 'implementation-services', 'professional-services', 'saas',
  'software-programming-services', 'standard', 'training-services', 'website-hosting'];

/** Check the Paddle provider contract for isValidID. */
export function isValidID(value: unknown, prefix: string): value is string {
  return typeof value === 'string' && value.length === prefix.length + 26 && value.startsWith(prefix) && /^[a-z0-9]{26}$/.test(value.slice(prefix.length));
}

/** Check the Paddle provider contract for isValidEmail. */
export function isValidEmail(value: string): boolean {
  const size = Buffer.byteLength(value);
  return size > 2 && size <= 320 && value.split('@').length === 2 && !/[ \r\n\t]/.test(value);
}

export function isValidCode(value: string): boolean { return /^[A-Za-z0-9]{1,32}$/.test(value); }

/** Check the Paddle provider contract for isValidTimestamp. */
export function isValidTimestamp(value: string): boolean {
  const match = /^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))$/.exec(value);
  if (!match || match[0] !== value) return false;
  const year = Number(match[1]), month = Number(match[2]), day = Number(match[3]);
  const date = new Date(0);
  date.setUTCFullYear(year, month - 1, day);
  return date.getUTCFullYear() === year && date.getUTCMonth() === month - 1 && date.getUTCDate() === day
    && Number(match[4]) < 24 && Number(match[5]) < 60 && Number(match[6]) < 60
    && Number(match[7] ?? 0) <= 24 && Number(match[8] ?? 0) <= 60;
}

export function pagePath(path: string, prefix: string, perPage: number, after: string, maxSize: number,
  filters: Record<string, string> = {}): string {
  if (!Number.isInteger(perPage) || perPage < 1 || perPage > maxSize || (after && !isValidID(after, prefix))) return '';
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries({ after, per_page: String(perPage), ...filters }).sort()) {
    if (value) params.set(key, value);
  }
  return `${path}?${params}`;
}

function object(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('Paddle returned a non-object');
  return value as Record<string, unknown>;
}

function string(value: Record<string, unknown>, key: string): string {
  const field = value[key];
  if (field == null) return '';
  if (typeof field !== 'string') throw new TypeError('Paddle returned a non-string');
  return field;
}

function resourceID(value: Record<string, unknown>, prefix: string, expected: string, key = 'id'): string {
  const id = string(value, key);
  if (!isValidID(id, prefix) || (expected && id !== expected)) throw new TypeError('Paddle returned an invalid resource identity');
  return id;
}

function resourceStatus(value: Record<string, unknown>, allowed = catalogStates): string {
  const status = string(value, 'status');
  if (!allowed.includes(status)) throw new TypeError('Paddle returned an invalid resource status');
  return status;
}

export function page(raw: unknown, path: string, prefix: string): { items: unknown[]; hasMore: boolean; nextCursor: string } {
  const envelope = object(raw);
  if (!Array.isArray(envelope.data)) throw new TypeError('Paddle returned an invalid page');
  const pagination = object(object(envelope.meta ?? {}).pagination ?? {});
  const hasMore = pagination.has_more ?? false;
  if (typeof hasMore !== 'boolean') throw new TypeError('Paddle returned an invalid pagination flag');
  const next = string(pagination, 'next');
  if (!hasMore) return { items: envelope.data, hasMore, nextCursor: '' };
  const parts = /^(?:[a-z][a-z0-9+.-]*:)?(?:\/\/[^/?#]*)?([^?#]*)(?:\?([^#]*))?/i.exec(next);
  const nextCursor = new URLSearchParams(parts?.[2]).get('after');
  if (decodeURIComponent(parts?.[1] ?? '') !== path || !isValidID(nextCursor, prefix))
    throw new TypeError('Paddle returned an invalid next cursor');
  return { items: envelope.data, hasMore, nextCursor };
}

/** Check the Paddle provider contract for customer. */
export function customer(raw: unknown, expected = ''): models.PaddleCustomer {
  const data = object(raw), email = string(data, 'email');
  if (!isValidEmail(email)) throw new TypeError('Paddle returned an invalid customer email');
  return { id: resourceID(data, 'ctm_', expected), email, name: string(data, 'name'), status: resourceStatus(data) };
}

/** Check the Paddle provider contract for discount. */
export function discount(raw: unknown, expected = ''): models.PaddleDiscount {
  const data = object(raw), description = string(data, 'description'), type = string(data, 'type'), amount = string(data, 'amount');
  if (!description || !type || !amount) throw new TypeError('Paddle returned incomplete discount data');
  return { id: resourceID(data, 'dsc_', expected), code: string(data, 'code'), description, type, amount, status: resourceStatus(data) };
}

/** Check the Paddle provider contract for product. */
export function product(raw: unknown, expected = ''): models.PaddleProduct {
  const data = object(raw), name = string(data, 'name'), taxCategory = string(data, 'tax_category');
  if (!name.trim() || Buffer.byteLength(name) > 200 || !taxCategories.includes(taxCategory))
    throw new TypeError('Paddle returned invalid product details');
  return { id: resourceID(data, 'pro_', expected), name, taxCategory, status: resourceStatus(data) };
}

/** Check the Paddle provider contract for price. */
export function price(raw: unknown, expected = ''): models.PaddlePrice {
  const data = object(raw), unit = object(data.unit_price), cycle = object(data.billing_cycle ?? {});
  const description = string(data, 'description'), amount = string(unit, 'amount'), currencyCode = string(unit, 'currency_code');
  const billingInterval = string(cycle, 'interval'), billingFrequency = cycle.frequency ?? 0;
  const descriptionSize = Buffer.byteLength(description);
  if (descriptionSize < 2 || descriptionSize > 500 || !description.trim() || !/^[1-9][0-9]{0,15}$/.test(amount)
    || !/^[A-Z]{3}$/.test(currencyCode) || typeof billingFrequency !== 'number' || !Number.isSafeInteger(billingFrequency)
    || !((billingInterval === '' && billingFrequency === 0)
      || (['day', 'week', 'month', 'year'].includes(billingInterval) && billingFrequency >= 1)))
    throw new TypeError('Paddle returned invalid price details');
  return { id: resourceID(data, 'pri_', expected), productId: resourceID(data, 'pro_', '', 'product_id'),
    description, amount, currencyCode, status: resourceStatus(data), billingInterval, billingFrequency };
}

/** Check the Paddle provider contract for subscription. */
export function subscription(raw: unknown, expected = ''): models.PaddleSubscription {
  const data = object(raw), nextBilledAt = string(data, 'next_billed_at');
  if (data.next_billed_at != null && !isValidTimestamp(nextBilledAt)) throw new TypeError('Paddle returned an invalid renewal time');
  return { id: resourceID(data, 'sub_', expected), status: resourceStatus(data, subscriptionStates), nextBilledAt };
}

function transaction(raw: unknown): models.TransactionStatus {
  const data = object(raw), currencyCode = string(data, 'currency_code');
  if (Buffer.byteLength(currencyCode) !== 3) throw new TypeError('Paddle returned an invalid transaction currency');
  return { id: resourceID(data, 'txn_', ''), status: resourceStatus(data, transactionStates), currencyCode };
}

/** List Paddle customers. */
export class ListCustomersOperation extends ResourceQuery<models.ListCustomersInput, models.CustomerPage> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.ListCustomersDefinition, () => ({"items": [], "hasMore": false, "nextCursor": ""}), 'listed');
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.ListCustomersInput): Promise<QueryAttempt<models.CustomerPage>> {
    const filter = input.email ?? '';
    const filters = { email: filter };
    const path = filter && !isValidEmail(filter) ? '' : pagePath('/customers', 'ctm_', input.perPage, input.after ?? '', 200, filters);
    return this.read(call, path, raw => {
      const result = page(raw, '/customers', 'ctm_');
      return { ...result, items: result.items.map(item => customer(item)) };
    });
  }
}

/** Read Paddle customer. */
export class GetCustomerOperation extends ResourceQuery<models.CustomerIDInput, models.PaddleCustomer> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.GetCustomerDefinition, () => ({"id": "", "email": "", "name": "", "status": ""}), 'found');
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.CustomerIDInput): Promise<QueryAttempt<models.PaddleCustomer>> {
    const identity = input.customerId;
    const path = isValidID(identity, 'ctm_') ? `/customers/${identity}` : '';
    return this.read(call, path, raw => customer(object(raw).data, identity));
  }
}

/** List Paddle discounts. */
export class ListDiscountsOperation extends ResourceQuery<models.ListDiscountsInput, models.DiscountPage> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.ListDiscountsDefinition, () => ({"items": [], "hasMore": false, "nextCursor": ""}), 'listed');
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.ListDiscountsInput): Promise<QueryAttempt<models.DiscountPage>> {
    const filter = input.code ?? '';
    const filters = { code: filter };
    const path = filter && !isValidCode(filter) ? '' : pagePath('/discounts', 'dsc_', input.perPage, input.after ?? '', 200, filters);
    return this.read(call, path, raw => {
      const result = page(raw, '/discounts', 'dsc_');
      return { ...result, items: result.items.map(item => discount(item)) };
    });
  }
}

/** Read Paddle discount. */
export class GetDiscountOperation extends ResourceQuery<models.DiscountIDInput, models.PaddleDiscount> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.GetDiscountDefinition, () => ({"id": "", "code": "", "description": "", "type": "", "amount": "", "status": ""}), 'found');
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.DiscountIDInput): Promise<QueryAttempt<models.PaddleDiscount>> {
    const identity = input.discountId;
    const path = isValidID(identity, 'dsc_') ? `/discounts/${identity}` : '';
    return this.read(call, path, raw => discount(object(raw).data, identity));
  }
}

/** List Paddle products. */
export class ListProductsOperation extends ResourceQuery<models.ListProductsInput, models.ProductPage> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.ListProductsDefinition, () => ({"items": [], "hasMore": false, "nextCursor": ""}), 'listed');
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.ListProductsInput): Promise<QueryAttempt<models.ProductPage>> {
    const path = pagePath('/products', 'pro_', input.perPage, input.after ?? '', 200);
    return this.read(call, path, raw => {
      const result = page(raw, '/products', 'pro_');
      return { ...result, items: result.items.map(item => product(item)) };
    });
  }
}

/** Read Paddle product. */
export class GetProductOperation extends ResourceQuery<models.ProductIDInput, models.PaddleProduct> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.GetProductDefinition, () => ({"id": "", "name": "", "taxCategory": "", "status": ""}), 'found');
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.ProductIDInput): Promise<QueryAttempt<models.PaddleProduct>> {
    const identity = input.productId;
    const path = isValidID(identity, 'pro_') ? `/products/${identity}` : '';
    return this.read(call, path, raw => product(object(raw).data, identity));
  }
}

/** List Paddle prices. */
export class ListPricesOperation extends ResourceQuery<models.ListPricesInput, models.PricePage> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.ListPricesDefinition, () => ({"items": [], "hasMore": false, "nextCursor": ""}), 'listed');
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.ListPricesInput): Promise<QueryAttempt<models.PricePage>> {
    const filter = input.productId ?? '';
    const filters = { product_id: filter };
    const path = filter && !isValidID(filter, 'pro_') ? '' : pagePath('/prices', 'pri_', input.perPage, input.after ?? '', 200, filters);
    return this.read(call, path, raw => {
      const result = page(raw, '/prices', 'pri_');
      return { ...result, items: result.items.map(item => price(item)) };
    });
  }
}

/** Read Paddle price. */
export class GetPriceOperation extends ResourceQuery<models.PriceIDInput, models.PaddlePrice> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.GetPriceDefinition, () => ({"id": "", "productId": "", "description": "", "amount": "", "currencyCode": "", "status": "", "billingInterval": "", "billingFrequency": 0}), 'found');
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.PriceIDInput): Promise<QueryAttempt<models.PaddlePrice>> {
    const identity = input.priceId;
    const path = isValidID(identity, 'pri_') ? `/prices/${identity}` : '';
    return this.read(call, path, raw => price(object(raw).data, identity));
  }
}

/** List Paddle transactions. */
export class ListTransactionsOperation extends ResourceQuery<models.ListTransactionsInput, models.TransactionPage> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.ListTransactionsDefinition, () => ({"items": [], "hasMore": false, "nextCursor": ""}), 'listed');
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.ListTransactionsInput): Promise<QueryAttempt<models.TransactionPage>> {
    const filter = input.status ?? '';
    const filters = { status: filter };
    const path = filter && !transactionStates.includes(filter) ? '' : pagePath('/transactions', 'txn_', input.perPage, input.after ?? '', 30, filters);
    return this.read(call, path, raw => {
      const result = page(raw, '/transactions', 'txn_');
      return { ...result, items: result.items.map(item => transaction(item)) };
    });
  }
}

/** List Paddle subscriptions. */
export class ListSubscriptionsOperation extends ResourceQuery<models.ListSubscriptionsInput, models.SubscriptionPage> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.ListSubscriptionsDefinition, () => ({"items": [], "hasMore": false, "nextCursor": ""}), 'listed');
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.ListSubscriptionsInput): Promise<QueryAttempt<models.SubscriptionPage>> {
    const path = pagePath('/subscriptions', 'sub_', input.perPage, input.after ?? '', 200);
    return this.read(call, path, raw => {
      const result = page(raw, '/subscriptions', 'sub_');
      return { ...result, items: result.items.map(item => subscription(item)) };
    });
  }
}

/** Read Paddle subscription. */
export class GetSubscriptionOperation extends ResourceQuery<models.SubscriptionIDInput, models.PaddleSubscription> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.GetSubscriptionDefinition, () => ({"id": "", "status": "", "nextBilledAt": ""}), 'found');
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.SubscriptionIDInput): Promise<QueryAttempt<models.PaddleSubscription>> {
    const identity = input.subscriptionId;
    const path = isValidID(identity, 'sub_') ? `/subscriptions/${identity}` : '';
    return this.read(call, path, raw => subscription(object(raw).data, identity));
  }
}
