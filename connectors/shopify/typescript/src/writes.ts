// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash } from 'node:crypto';
import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain,
  type Call, type CallID, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type ReceiptDraft,
} from '@superdurable/connectors-sdk';
import { encodeQueryValues } from '@superdurable/connectors-sdk/providerhttp';
import { newFence } from '@superdurable/connectors-sdk/singledispatch';
import type { ShopifyClient, ShopifyExchange } from './client.js';
import {
  CreateOrderDefinition, CreateProductDefinition, DeleteOrderDefinition,
  DeleteProductDefinition, UpdateOrderDefinition, UpdateProductDefinition,
} from './generated/definitions.js';
import type {
  CreateOrderInput, CreateProductInput, DeletedOrder, DeletedProduct, DeleteOrderInput, DeleteProductInput,
  Order, Product, UpdateOrderInput, UpdateProductInput,
} from './generated/models.js';
import {
  arrayField, decodeOrder, decodeOrderEnvelope, decodeProduct, decodeProductEnvelope, emptyOrder, emptyProduct,
  integerText, integerValue, numericID, parseObject, positiveID, productStatuses, record, text,
} from './operations.js';

abstract class ShopifyMutation {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the authenticated Shopify client. */
  constructor(protected readonly client: ShopifyClient) {}
  /** Return the manifest operation and defaults. */
  definition(): MutationDefinition { return this.contract; }
  /** Derive a stable receipt key from the Dex call ID. */
  idempotencyKey(callID: CallID): string { return callID; }
}

/** Create an unpaid Shopify order without sending a customer receipt. */
export class CreateOrderOperation extends ShopifyMutation implements Mutation<CreateOrderInput, Order> {
  protected readonly contract = CreateOrderDefinition;
  /** Create the order or recover it using its Dex call marker. */
  async invoke(call: Call, input: CreateOrderInput): Promise<MutationAttempt<Order>> {
    const items = input.lineItems ?? [];
    const note = input.note ?? '';
    const tags = input.tags ?? '';
    if (items.length < 1 || items.length > 250 || Buffer.byteLength(note) > 5000 || Buffer.byteLength(tags) > 255
      || items.some(item => !item.title.trim() || !Number.isSafeInteger(item.quantity)
        || item.quantity < 1 || item.quantity > 100000 || !validPrice(item.price))) {
      return branch('createOrder', 'defect', emptyOrder, 'VALIDATION', 'order line items are invalid');
    }
    return create(this.client, call, orderCreation, {
      line_items: items, note, tags, note_attributes: [{ name: 'dex_call_id', value: call.idempotencyKey }],
      send_receipt: false, inventory_behaviour: 'bypass',
    });
  }
}

/** Create a Shopify product. */
export class CreateProductOperation extends ShopifyMutation implements Mutation<CreateProductInput, Product> {
  protected readonly contract = CreateProductDefinition;
  /** Create the product or recover it using its Dex call handle and tag. */
  async invoke(call: Call, input: CreateProductInput): Promise<MutationAttempt<Product>> {
    const fields = productFields(input);
    if (!input.title || !validProductFields(fields, false)) {
      return branch('createProduct', 'defect', emptyProduct, 'VALIDATION', 'product fields are invalid');
    }
    const tags = input.tags ? `${input.tags}, ${productTag(call)}` : productTag(call);
    const provided = Object.fromEntries(Object.entries(fields).filter(([, value]) => value));
    return create(this.client, call, productCreation, { ...provided, handle: productHandle(call), tags });
  }
}

/** Replace a Shopify order's note and tags. */
export class UpdateOrderOperation extends ShopifyMutation implements Mutation<UpdateOrderInput, Order> {
  protected readonly contract = UpdateOrderDefinition;
  /** Repeat the same absolute replacement on retry. */
  async invoke(call: Call, input: UpdateOrderInput): Promise<MutationAttempt<Order>> {
    const { orderId, note = '', tags = '' } = input;
    if (!positiveID(orderId) || Buffer.byteLength(note) > 5000 || Buffer.byteLength(tags) > 255) {
      return branch('updateOrder', 'defect', emptyOrder, 'VALIDATION', 'order update input is invalid');
    }
    return safeWrite(this.client, call, 'updateOrder', 'PUT', `/orders/${integerText(orderId)}.json`,
      { order: { id: orderId, note, tags } }, emptyOrder, 'updated', decodeOrderEnvelope);
  }
}

/** Replace selected fields of a Shopify product. */
export class UpdateProductOperation extends ShopifyMutation implements Mutation<UpdateProductInput, Product> {
  protected readonly contract = UpdateProductDefinition;
  /** Repeat the same selected replacements on retry. */
  async invoke(call: Call, input: UpdateProductInput): Promise<MutationAttempt<Product>> {
    const fields = productFields(input);
    if (!positiveID(input.productId) || !Object.keys(fields).length || !validProductFields(fields, true)) {
      return branch('updateProduct', 'defect', emptyProduct, 'VALIDATION', 'product update fields are invalid');
    }
    return safeWrite(this.client, call, 'updateProduct', 'PUT', `/products/${integerText(input.productId)}.json`,
      { product: { id: input.productId, ...fields } }, emptyProduct, 'updated', decodeProductEnvelope);
  }
}

/** Remove a Shopify order by ID. */
export class DeleteOrderOperation extends ShopifyMutation implements Mutation<DeleteOrderInput, DeletedOrder> {
  protected readonly contract = DeleteOrderDefinition;
  /** Delete the order and return its ID on confirmation. */
  async invoke(call: Call, input: DeleteOrderInput): Promise<MutationAttempt<DeletedOrder>> {
    const empty = { orderId: 0 };
    if (!positiveID(input.orderId)) return branch('deleteOrder', 'defect', empty, 'VALIDATION', 'order ID must be positive');
    return safeWrite<DeletedOrder>(this.client, call, 'deleteOrder', 'DELETE', `/orders/${integerText(input.orderId)}.json`,
      undefined, empty, 'deleted', () => ({ orderId: input.orderId }));
  }
}

/** Remove a Shopify product by ID. */
export class DeleteProductOperation extends ShopifyMutation implements Mutation<DeleteProductInput, DeletedProduct> {
  protected readonly contract = DeleteProductDefinition;
  /** Delete the product and return its ID on confirmation. */
  async invoke(call: Call, input: DeleteProductInput): Promise<MutationAttempt<DeletedProduct>> {
    const empty = { productId: 0 };
    if (!positiveID(input.productId)) return branch('deleteProduct', 'defect', empty, 'VALIDATION', 'product ID must be positive');
    return safeWrite<DeletedProduct>(this.client, call, 'deleteProduct', 'DELETE', `/products/${integerText(input.productId)}.json`,
      undefined, empty, 'deleted', () => ({ productId: input.productId }));
  }
}

async function safeWrite<Output>(client: ShopifyClient, call: Call, operation: string, method: string, path: string,
  payload: Record<string, unknown> | undefined, empty: Output, success: string,
  decode: (body: Uint8Array) => Output): Promise<MutationAttempt<Output>> {
  const response = await client.exchange(call, method, path, payload ? Buffer.from(JSON.stringify(payload)) : undefined);
  if (response.error === 'auth') {
    return branch(operation, 'defect', empty, 'AUTHENTICATION', 'Shopify credentials are unavailable');
  }
  const status = response.status;
  if (status === 429) return retry(operation, 'RATE_LIMIT', 'Shopify rate limited the write', response.retryAfterMs);
  if (status === 0 || status === 408 || status >= 500) {
    return retry(operation, 'AVAILABILITY', 'Shopify write is temporarily unavailable', response.retryAfterMs);
  }
  if (status !== 200) {
    if (!definiteRefusal(response)) return retry(operation, 'TRANSPORT', 'Shopify write outcome is unknown');
    if (status === 404) return branch(operation, 'notFound', empty, 'NOT_FOUND', 'resource was not found');
    return branch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', `Shopify rejected write with HTTP ${status}`);
  }
  if (response.error === 'tooLarge') return retry(operation, 'RESPONSE_TOO_LARGE', 'Shopify response exceeded the configured limit');
  if (response.error) return retry(operation, 'AVAILABILITY', 'Shopify response was interrupted');
  try {
    return newMutationBranch(success, decode(response.body), receipt(call));
  } catch {
    return retry(operation, 'PROTOCOL', 'Shopify returned invalid JSON');
  }
}

interface Creation<Output extends Order | Product> {
  resource: 'order' | 'product';
  operation: 'createOrder' | 'createProduct';
  definition: MutationDefinition;
  empty: Output;
  decode: (body: Uint8Array) => Output;
  readMarker: (client: ShopifyClient, call: Call) => Promise<Output | undefined>;
}

async function create<Output extends Order | Product>(client: ShopifyClient, call: Call, creation: Creation<Output>,
  fields: Record<string, unknown>): Promise<MutationAttempt<Output>> {
  const { resource, operation, definition, empty, decode, readMarker } = creation;
  const defaultMaxSends = definitionMaxSends(definition);
  const maxSends = call.maxSendsOverride ?? defaultMaxSends;
  let fence: ReturnType<typeof newFence>;
  try {
    fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs!, { maxSends: defaultMaxSends });
  } catch {
    return branch(operation, 'defect', empty, 'LOCAL_DEFECT', `${resource} dispatch fence could not be built`);
  }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return retry(operation, 'AVAILABILITY', `${resource} dispatch checkpoint could not be trusted`);
  const priorSends = decision.priorSendUpperBound ?? 0;
  const providerID = decision.marker?.providerId;
  if (providerID) {
    if (!numericID(providerID)) return uncertain(operation, call, empty, `created ${resource} checkpoint is invalid`);
    const response = await client.exchange(call, 'GET', `/${resource}s/${providerID}.json`);
    let kind: Failure['kind'] = 'AVAILABILITY';
    if (response.status === 200 && !response.error) {
      try {
        const value = decode(response.body);
        if (integerValue(value.id) === BigInt(providerID)) return newMutationBranch('created', value, receipt(call, providerID));
      } catch { /* Confirmation requires a valid response with the same provider ID. */ }
      kind = 'PROTOCOL';
    }
    const message = `previously created ${resource} could not be confirmed`;
    return priorSends < maxSends ? retry(operation, kind, message) : uncertain(operation, call, empty, message);
  }
  if (priorSends > 0) {
    try {
      const found = await readMarker(client, call);
      if (found) return newMutationBranch('created', found, receipt(call, integerText(found.id)));
    } catch {
      const message = `earlier ${resource} creation could not be checked`;
      return priorSends < maxSends ? retry(operation, 'AVAILABILITY', message) : uncertain(operation, call, empty, message);
    }
  }
  if (decision.kind === 'readBackRequired') return uncertain(operation, call, empty, `an earlier ${resource} creation may have succeeded`);
  const payload = Buffer.from(JSON.stringify({ [resource]: fields }));
  let response: ShopifyExchange;
  try {
    response = await fence.dispatch(signal => client.exchange(call, 'POST', `/${resource}s.json`, payload, signal));
  } catch {
    return retry(operation, 'AVAILABILITY', `${resource} request was not sent`);
  }
  const { status, error, retryAfterMs } = response;
  if (error === 'auth') {
    if (!priorSends) return branch(operation, 'defect', empty, 'AUTHENTICATION', 'Shopify credentials are unavailable');
    if (priorSends < maxSends) {
      return retry(operation, 'AUTHENTICATION', `credentials are unavailable after an earlier possible ${resource} creation`);
    }
    return uncertain(operation, call, empty, `an earlier ${resource} creation may have succeeded; credentials are unavailable`);
  }
  if (status === 429 || status === 503) {
    try { await fence.recordCanResend(); }
    catch {
      const message = `${resource} retry checkpoint failed`;
      return resource === 'order' ? uncertain(operation, call, empty, message) : retry(operation, 'AVAILABILITY', message);
    }
    return retry(operation, 'AVAILABILITY', `${resource} creation was not processed`, retryAfterMs);
  }
  if (error || status !== 201 && !definiteRefusal(response)) {
    return priorSends + 1 < maxSends ? retry(operation, 'TRANSPORT', `${resource} creation outcome is unknown`)
      : uncertain(operation, call, empty, `${resource} creation outcome is unknown after bounded sends`);
  }
  if (status !== 201) {
    try { await fence.recordCanResend(); }
    catch { return retry(operation, 'AVAILABILITY', `${resource} refusal checkpoint failed`); }
    if (priorSends > 0) {
      const message = `an earlier ${resource} creation may have succeeded`;
      return priorSends < maxSends ? retry(operation, 'TRANSPORT', message) : uncertain(operation, call, empty, message);
    }
    return branch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', `Shopify rejected ${resource} creation`);
  }
  let value: Output;
  try { value = decode(response.body); }
  catch {
    const message = `created ${resource} response could not be confirmed`;
    return priorSends + 1 < maxSends ? retry(operation, 'PROTOCOL', message) : uncertain(operation, call, empty, message);
  }
  const id = integerText(value.id);
  try { await fence.recordProviderId(id); }
  catch { return retry(operation, 'AVAILABILITY', `${resource} checkpoint failed`); }
  return newMutationBranch('created', value, receipt(call, id));
}

const orderCreation: Creation<Order> = {
  resource: 'order', operation: 'createOrder', definition: CreateOrderDefinition, empty: emptyOrder,
  decode: decodeOrderEnvelope, readMarker: readOrderMarker,
};
const productCreation: Creation<Product> = {
  resource: 'product', operation: 'createProduct', definition: CreateProductDefinition, empty: emptyProduct,
  decode: decodeProductEnvelope, readMarker: readProductMarker,
};

async function readOrderMarker(client: ShopifyClient, call: Call): Promise<Order | undefined> {
  const filters: Record<string, string[]> = { status: ['any'], limit: ['250'],
    fields: ['id,name,financial_status,total_price,currency,note_attributes'] };
  let sinceID = 0n;
  while (true) {
    const entries = await markerPage(client, call, 'orders', filters);
    for (const entry of entries) {
      const order = decodeOrder(entry);
      const id = integerValue(order.id);
      if (id <= sinceID) throw new TypeError('order marker page did not advance');
      sinceID = id;
      const attributes = record(entry).note_attributes ?? [];
      if (!Array.isArray(attributes)) throw new TypeError('invalid note attributes');
      for (const attribute of attributes) {
        const fields = record(attribute ?? {});
        if (text(fields, 'name') === 'dex_call_id' && text(fields, 'value') === call.idempotencyKey) return order;
      }
    }
    if (entries.length < 250) return undefined;
    filters.since_id = [sinceID.toString()];
  }
}

async function readProductMarker(client: ShopifyClient, call: Call): Promise<Product | undefined> {
  const handle = productHandle(call);
  const tag = productTag(call);
  const entries = await markerPage(client, call, 'products', { handle: [handle], limit: ['250'] });
  return entries.map(decodeProduct).find(product => integerValue(product.id) > 0n && product.handle === handle
    && product.tags?.split(',').some(entry => entry.trim() === tag));
}

async function markerPage(client: ShopifyClient, call: Call, collection: string, filters: Record<string, string[]>): Promise<unknown[]> {
  const response = await client.exchange(call, 'GET', `/${collection}.json?${encodeQueryValues(filters)}`);
  if (response.status !== 200 || response.error) throw new TypeError('marker read failed');
  return arrayField(parseObject(response.body), collection);
}

function productFields(input: CreateProductInput | UpdateProductInput): Record<string, string> {
  const mapped = { title: input.title, body_html: input.bodyHtml, vendor: input.vendor,
    product_type: input.productType, tags: input.tags, status: input.status };
  return Object.fromEntries(Object.entries(mapped).filter((entry): entry is [string, string] => typeof entry[1] === 'string'));
}

function validProductFields(fields: Record<string, string>, update: boolean): boolean {
  if (fields.title !== undefined && !fields.title.trim()) return false;
  if (fields.status !== undefined && (!productStatuses.has(fields.status) || update && !fields.status)) return false;
  return Object.entries(fields).every(([name, value]) => Buffer.byteLength(value) <= (name === 'body_html' ? 100000 : 255));
}

function validPrice(value: string): boolean {
  return value.length <= 20 && /^\+?(?:[0-9](?:_?[0-9])*(?:\.(?:[0-9](?:_?[0-9])*)?)?|\.[0-9](?:_?[0-9])*)$/.test(value)
    && Number.isFinite(Number(value.replaceAll('_', '')));
}

function productHandle(call: Call): string {
  return 'dex-' + createHash('sha256').update(call.idempotencyKey ?? "").digest('hex');
}

function productTag(call: Call): string {
  return `dex_call_id:${call.idempotencyKey}`;
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function definiteRefusal(response: ShopifyExchange): boolean {
  if (!refusalStatuses.has(response.status)) return false;
  try {
    const body = parseObject(response.body);
    const errors = body.errors ?? null;
    return !!text(body, 'error').trim() || errors !== null && JSON.stringify(errors).length > 2;
  } catch {
    return false;
  }
}

function receipt(call: Call, providerObjectId?: string): ReceiptDraft {
  return { callId: call.id, idempotencyKey: call.idempotencyKey, provider: 'shopify',
    ...(providerObjectId ? { providerObjectId } : {}) };
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { kind, operation, message, provider: 'shopify' };
}

function branch<Output>(operation: string, name: string, empty: Output, kind: Failure['kind'], message: string): MutationAttempt<Output> {
  return newMutationBranch(name, empty, {}, failure(operation, kind, message));
}

function retry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind, message), delay);
}

function uncertain<Output>(operation: string, call: Call, empty: Output, message: string): MutationAttempt<Output> {
  return newMutationUncertain(empty, failure(operation, 'TRANSPORT', message), receipt(call));
}
