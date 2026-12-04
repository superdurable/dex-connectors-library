// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, type Call, type Failure, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import type { ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import type { ShopifyClient } from './client.js';
import { CountOrdersDefinition, GetOrderDefinition, GetProductDefinition, ListOrdersDefinition, ListProductsDefinition } from './generated/definitions.js';
import {
  decodeSignedInteger, parseJSONNumberTokens,
  type CountOrdersInput, type GetOrderInput, type GetProductInput, type ListOrdersInput, type ListProductsInput,
  type Order, type OrderCount, type OrderPage, type Product, type ProductPage, type SignedInteger,
} from './generated/models.js';

export const emptyOrder: Order = { id: 0, name: '', financial_status: '', total_price: '', currency: '' };
export const emptyProduct: Product = { id: 0, title: '', status: '' };
const emptyOrders: OrderPage = { orders: [] };
const emptyProducts: ProductPage = { products: [] };
const orderStatuses = new Set(['', 'any', 'open', 'closed', 'cancelled']);
const financialStatuses = new Set(['', 'any', 'authorized', 'pending', 'paid', 'partially_paid', 'refunded', 'voided', 'partially_refunded', 'unpaid']);
const fulfillmentStatuses = new Set(['', 'any', 'shipped', 'partial', 'unshipped', 'unfulfilled']);
export const productStatuses = new Set(['', 'active', 'draft', 'archived']);

/** Read one Shopify order. */
export class GetOrderOperation implements Query<GetOrderInput, Order> {
  /** Bind the validated client. */ constructor(private readonly client: ShopifyClient) {}
  /** Return the manifest operation definition. */ definition() { return GetOrderDefinition; }
  /** Validate and read one order. */
  async invoke(call: Call, input: GetOrderInput): Promise<QueryAttempt<Order>> {
    if (!positiveID(input.orderId)) return failed('defect', 'getOrder', 'VALIDATION', 'orderId must be positive', emptyOrder);
    return readResource(this.client, call, 'getOrder', `/orders/${integerText(input.orderId)}.json`,
      undefined, emptyOrder, 'found', decodeOrderEnvelope);
  }
}

/** Read one bounded Shopify order page. */
export class ListOrdersOperation implements Query<ListOrdersInput, OrderPage> {
  /** Bind the validated client. */ constructor(private readonly client: ShopifyClient) {}
  /** Return the manifest operation definition. */ definition() { return ListOrdersDefinition; }
  /** Validate and read one order page. */
  async invoke(call: Call, input: ListOrdersInput): Promise<QueryAttempt<OrderPage>> {
    const operation = 'listOrders';
    const limit = input.limit ?? 0;
    if (typeof limit !== 'number' || !validLimit(limit)) {
      return failed('defect', operation, 'VALIDATION', 'limit must be 1 through 250, or zero for provider default', emptyOrders);
    }
    const status = input.status ?? '';
    const financial = input.financialStatus ?? '';
    const fulfillment = input.fulfillmentStatus ?? '';
    const sinceID = input.sinceId ?? 0;
    const ids = input.ids ?? '';
    const appID = input.attributionAppId ?? '';
    const timestamps = {
      created_at_min: input.createdAtMin, created_at_max: input.createdAtMax,
      updated_at_min: input.updatedAtMin, updated_at_max: input.updatedAtMax,
      processed_at_min: input.processedAtMin, processed_at_max: input.processedAtMax,
    };
    const filters = { ...timestamps, status, financial_status: financial, fulfillment_status: fulfillment,
      since_id: sinceID === 0 ? undefined : integerText(sinceID), ids, attribution_app_id: appID };
    if (input.pageInfo) {
      if (!validCursor(input.pageInfo, filters)) {
        return failed('defect', operation, 'VALIDATION', 'pageInfo cannot be combined with filters and must be a bounded opaque cursor', emptyOrders);
      }
    } else if (!orderStatuses.has(status) || !financialStatuses.has(financial) || !fulfillmentStatuses.has(fulfillment)
      || Object.values(timestamps).some(value => value && !validTimestamp(value)) || sinceID !== 0 && !positiveID(sinceID)
      || !validIDList(ids) || appID !== '' && appID !== 'current' && !numericID(appID)) {
      return failed('defect', operation, 'VALIDATION', 'order filters are invalid', emptyOrders);
    }
    const query = pageQuery(limit, input.pageInfo ? { page_info: input.pageInfo } : { ...filters, status: status || 'any' });
    return readResource(this.client, call, operation, '/orders.json', query, emptyOrders, 'listed', (body, headers) => {
      const orders = arrayField(parseObject(body), 'orders').map(decodeOrder);
      return { orders, ...nextPage(headers) };
    });
  }
}

/** Count matching orders. */
export class CountOrdersOperation implements Query<CountOrdersInput, OrderCount> {
  /** Bind the validated client. */ constructor(private readonly client: ShopifyClient) {}
  /** Return the manifest operation definition. */ definition() { return CountOrdersDefinition; }
  /** Read the number of orders matching the status filter. */
  async invoke(call: Call, input: CountOrdersInput): Promise<QueryAttempt<OrderCount>> {
    const status = input.status ?? '';
    const empty = { count: 0 };
    if (!orderStatuses.has(status)) {
      return failed('defect', 'countOrders', 'VALIDATION', 'status must be open, closed, cancelled, or any', empty);
    }
    return readResource(this.client, call, 'countOrders', '/orders/count.json',
      new URLSearchParams({ status: status || 'any' }), empty, 'counted', body => {
        const count = decodeSignedInteger(parseObject(body).count);
        if (integerValue(count) < 0n) throw new TypeError('invalid count');
        return { count };
      });
  }
}

/** Read one Shopify product. */
export class GetProductOperation implements Query<GetProductInput, Product> {
  /** Bind the validated client. */ constructor(private readonly client: ShopifyClient) {}
  /** Return the manifest operation definition. */ definition() { return GetProductDefinition; }
  /** Validate and read one product. */
  async invoke(call: Call, input: GetProductInput): Promise<QueryAttempt<Product>> {
    if (!positiveID(input.productId)) return failed('defect', 'getProduct', 'VALIDATION', 'product ID must be positive', emptyProduct);
    return readResource(this.client, call, 'getProduct', `/products/${integerText(input.productId)}.json`,
      undefined, emptyProduct, 'found', decodeProductEnvelope);
  }
}

/** Read one bounded Shopify product page. */
export class ListProductsOperation implements Query<ListProductsInput, ProductPage> {
  /** Bind the validated client. */ constructor(private readonly client: ShopifyClient) {}
  /** Return the manifest operation definition. */ definition() { return ListProductsDefinition; }
  /** Read the selected product page and its cursor. */
  async invoke(call: Call, input: ListProductsInput): Promise<QueryAttempt<ProductPage>> {
    const operation = 'listProducts';
    const limit = input.limit ?? 0;
    if (!validLimit(limit)) return failed('defect', operation, 'VALIDATION', 'limit must be 1 through 250 or zero', emptyProducts);
    const filters = { ids: input.ids, status: input.status, vendor: input.vendor, product_type: input.productType, title: input.title };
    if (input.pageInfo) {
      if (!validCursor(input.pageInfo, filters)) {
        return failed('defect', operation, 'VALIDATION', 'pageInfo cannot be combined with filters', emptyProducts);
      }
    } else if (!validIDList(input.ids ?? '') || !productStatuses.has(input.status ?? '')
      || [input.vendor, input.productType, input.title].some(value => Buffer.byteLength(value ?? '') > 255)) {
      return failed('defect', operation, 'VALIDATION', 'product filters are invalid', emptyProducts);
    }
    const query = pageQuery(limit, input.pageInfo ? { page_info: input.pageInfo } : filters);
    return readResource(this.client, call, operation, '/products.json', query, emptyProducts, 'listed', (body, headers) => {
      const products = arrayField(parseObject(body), 'products').map(value => requireProduct(decodeProduct(value)));
      return { products, ...nextPage(headers) };
    });
  }
}

async function readResource<Output>(client: ShopifyClient, call: Call, operation: string, path: string,
  query: URLSearchParams | undefined, empty: Output, success: string,
  decode: (body: Uint8Array, headers: ProviderResponse['headers']) => Output): Promise<QueryAttempt<Output>> {
  const result = await client.read(call, operation, path, query);
  if ('outcome' in result) {
    const { branch, failure, retryAfterMs } = result.outcome;
    return branch === 'retry' ? newQueryRetry(failure, retryAfterMs) : newQueryBranch(branch, empty, {}, failure);
  }
  try {
    return newQueryBranch(success, decode(result.body, result.headers));
  } catch {
    return failed('invalidResponse', operation, 'PROTOCOL', 'provider returned invalid JSON', empty);
  }
}

function validLimit(limit: number): boolean {
  return Number.isSafeInteger(limit) && limit >= 0 && limit <= 250;
}

function validCursor(cursor: string, filters: Record<string, string | undefined>): boolean {
  return Buffer.byteLength(cursor) <= 2048 && !/[ \r\n]/.test(cursor) && !Object.values(filters).some(Boolean);
}

function pageQuery(limit: number, fields: Record<string, string | undefined>): URLSearchParams {
  const query = new URLSearchParams();
  if (limit) query.set('limit', String(limit));
  for (const [name, value] of Object.entries(fields)) if (value) query.set(name, value);
  query.sort();
  return query;
}

function validTimestamp(value: string): boolean {
  const match = /^(\d{4}-\d{2}-\d{2})T(\d{1,2}:\d{2}:\d{2})(?:[.,]\d+)?(?:Z|[+-]\d{2}:\d{2})$/.exec(value);
  if (!match) return false;
  const date = new Date(`${match[1]}T${match[2]!.padStart(8, '0')}Z`);
  return !Number.isNaN(date.valueOf()) && date.toISOString().slice(0, 19) === `${match[1]}T${match[2]!.padStart(8, '0')}`;
}

function validIDList(value: string): boolean {
  if (!value) return true;
  const ids = value.split(',');
  return ids.length <= 250 && ids.every(numericID);
}

export function numericID(value: string): boolean {
  if (!/^\+?0*[0-9]{1,19}$/.test(value)) return false;
  const integer = BigInt(value);
  return integer > 0n && integer < (1n << 63n);
}

export function positiveID(value: unknown): boolean {
  try { return integerValue(decodeSignedInteger(value)) > 0n; }
  catch { return false; }
}

export function integerText(value: SignedInteger): string {
  return typeof value === 'number' ? String(value) : value.rawJSON;
}

export function integerValue(value: SignedInteger): bigint {
  return BigInt(integerText(value));
}

function nextPage(headers: ProviderResponse['headers']): { nextPageInfo?: string } {
  const linkHeader = Array.isArray(headers.link) ? headers.link[0] : headers.link;
  for (const link of (linkHeader ?? '').split(',')) {
    const target = /<([^>]+)>/.exec(link)?.[1];
    if (target && link.includes('rel="next"')) {
      try {
        const cursor = new URL(target, 'https://unused.invalid').searchParams.get('page_info');
        return cursor ? { nextPageInfo: cursor } : {};
      } catch { continue; }
    }
  }
  return {};
}

export function parseObject(body: Uint8Array): Record<string, unknown> {
  return record(parseJSONNumberTokens(Buffer.from(body).toString('utf8')));
}

export function arrayField(value: Record<string, unknown>, field: string): unknown[] {
  const entries = value[field];
  if (!Array.isArray(entries)) throw new TypeError('array expected');
  return entries;
}

export function record(value: unknown): Record<string, unknown> {
  if (value === null || Array.isArray(value) || typeof value !== 'object'
    || Object.getPrototypeOf(value) === null) throw new TypeError('object expected');
  return value as Record<string, unknown>;
}

export function text(value: Record<string, unknown>, field: string): string {
  const entry = value[field] ?? '';
  if (typeof entry !== 'string') throw new TypeError('string expected');
  return entry;
}

export function decodeOrderEnvelope(body: Uint8Array): Order {
  const order = decodeOrder(parseObject(body).order);
  if (integerValue(order.id) <= 0n) throw new TypeError('missing order');
  return order;
}

export function decodeOrder(value: unknown): Order {
  const order = record(value ?? {});
  return { id: decodeSignedInteger(order.id ?? 0), name: text(order, 'name'),
    financial_status: text(order, 'financial_status'), total_price: text(order, 'total_price'), currency: text(order, 'currency') };
}

export function decodeProductEnvelope(body: Uint8Array): Product {
  return requireProduct(decodeProduct(parseObject(body).product));
}

export function decodeProduct(value: unknown): Product {
  const product = record(value ?? {});
  const fields = ['body_html', 'vendor', 'product_type', 'handle', 'tags'] as const;
  const output: Product = { id: decodeSignedInteger(product.id ?? 0), title: text(product, 'title'), status: text(product, 'status') };
  for (const field of fields) {
    const value = text(product, field);
    if (value) output[field] = value;
  }
  return output;
}

function requireProduct(product: Product): Product {
  if (integerValue(product.id) <= 0n || !product.title) throw new TypeError('missing product');
  return product;
}

function failed<Output>(branch: string, operation: string, kind: Failure['kind'], message: string, empty: Output): QueryAttempt<Output> {
  return newQueryBranch(branch, empty, {}, { kind, provider: 'shopify', operation, message });
}
