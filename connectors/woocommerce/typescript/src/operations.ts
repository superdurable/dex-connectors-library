// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type CallID, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { newFence } from '@superdurable/connectors-sdk/singledispatch';
import type { AuthorizedExchange, WooCommerceClient } from './client.js';
import * as contract from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';
import type {
  CreateCustomerInput,
  CreateOrderInput,
  CreateProductInput,
  Customer,
  CustomerPage,
  DeleteCustomerInput,
  DeleteOrderInput,
  DeleteProductInput,
  GetCustomerInput,
  GetOrderInput,
  GetProductInput,
  ListCustomersInput,
  ListOrdersInput,
  ListProductsInput,
  Order,
  OrderPage,
  Product,
  ProductPage,
  SignedInteger,
  UpdateCustomerInput,
  UpdateOrderInput,
  UpdateProductInput,
} from './generated/models.js';

type JSONRecord = Record<string, unknown>;
type Resource = Order | Customer | Product;
const emptyOrder: Order = { id: 0, status: '', total: '', currency: '' };
const emptyCustomer: Customer = { id: 0, email: '', first_name: '', last_name: '' };
const emptyProduct: Product = { id: 0, name: '', sku: '', regular_price: '' };
const emptyOrders: OrderPage = { orders: [] };
const emptyCustomers: CustomerPage = { customers: [] };
const emptyProducts: ProductPage = { products: [] };

abstract class StoreQuery {
  protected abstract readonly contract: QueryDefinition;
  /** Bind the authenticated WooCommerce client. */
  constructor(protected readonly client: WooCommerceClient) {}
  /** Return the manifest operation definition. */
  definition(): QueryDefinition { return this.contract; }
}

abstract class StoreMutation {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the authenticated WooCommerce client. */
  constructor(protected readonly client: WooCommerceClient) {}
  /** Return the manifest operation definition. */
  definition(): MutationDefinition { return this.contract; }
  /** Use the same Dex call ID across attempts. */
  idempotencyKey(callID: CallID): string { return callID; }
}

/** Read one order page. */
export class ListOrdersOperation extends StoreQuery implements Query<ListOrdersInput, OrderPage> {
  protected readonly contract = contract.ListOrdersDefinition;
  /** Read one order page. */
  async invoke(call: Call, input: ListOrdersInput): Promise<QueryAttempt<OrderPage>> {
    const name = 'listOrders';
    const query = pageQuery(input.page ?? 0, input.perPage ?? 0);
    if (query === undefined) return queryDefect(name, emptyOrders);
    return read(this.client, call, name, '/orders', query, emptyOrders, 'listed',
      value => ({ orders: decodePage(value, decodeOrder) }));
  }
}

/** Read one order by ID. */
export class GetOrderOperation extends StoreQuery implements Query<GetOrderInput, Order> {
  protected readonly contract = contract.GetOrderDefinition;
  /** Read one order by ID. */
  async invoke(call: Call, input: GetOrderInput): Promise<QueryAttempt<Order>> {
    const name = 'getOrder';
    if (!positive(input.orderId)) return queryDefect(name, emptyOrder);
    return read(this.client, call, name, `/orders/${integerText(input.orderId)}`, '', emptyOrder, 'found',
      value => completeResource(decodeOrder(value)));
  }
}

/** Create an order with product line items. */
export class CreateOrderOperation extends StoreMutation implements Mutation<CreateOrderInput, Order> {
  protected readonly contract = contract.CreateOrderDefinition;
  /** Create an order with product line items. */
  async invoke(call: Call, input: CreateOrderInput): Promise<MutationAttempt<Order>> {
    const name = 'createOrder';
    const customerID = input.customerId ?? 0;
    const lineItems = input.lineItems ?? [];
    if (!nonnegative(customerID) || !lineItems.length
        || lineItems.some(item => !positive(item.product_id) || !positive(item.quantity))) {
      return writeBranch(name, 'defect', emptyOrder, 'VALIDATION');
    }
    const fields = {
      line_items: lineItems.map(item => ({ product_id: item.product_id, quantity: item.quantity })),
      ...(positive(customerID) ? { customer_id: customerID } : {}),
      ...(input.status ? { status: input.status } : {}),
    };
    return write(this.client, call, name, 'POST', '/orders', fields, emptyOrder, 'created',
      decodeOrder, this.contract);
  }
}

/** Replace an order status. */
export class UpdateOrderOperation extends StoreMutation implements Mutation<UpdateOrderInput, Order> {
  protected readonly contract = contract.UpdateOrderDefinition;
  /** Replace an order status. */
  async invoke(call: Call, input: UpdateOrderInput): Promise<MutationAttempt<Order>> {
    const name = 'updateOrder';
    if (!positive(input.orderId)) return writeBranch(name, 'defect', emptyOrder, 'VALIDATION');
    if (!input.status) return writeBranch(name, 'defect', emptyOrder, 'VALIDATION');
    const fields = { status: input.status };
    return write(this.client, call, name, 'PUT', `/orders/${integerText(input.orderId)}`, fields, emptyOrder, 'updated', decodeOrder);
  }
}

/** Read one customer page. */
export class ListCustomersOperation extends StoreQuery implements Query<ListCustomersInput, CustomerPage> {
  protected readonly contract = contract.ListCustomersDefinition;
  /** Read one customer page. */
  async invoke(call: Call, input: ListCustomersInput): Promise<QueryAttempt<CustomerPage>> {
    const name = 'listCustomers';
    const query = pageQuery(input.page ?? 0, input.perPage ?? 0);
    if (query === undefined) return queryDefect(name, emptyCustomers);
    return read(this.client, call, name, '/customers', query, emptyCustomers, 'listed',
      value => ({ customers: decodePage(value, decodeCustomer) }));
  }
}

/** Read one customer by ID. */
export class GetCustomerOperation extends StoreQuery implements Query<GetCustomerInput, Customer> {
  protected readonly contract = contract.GetCustomerDefinition;
  /** Read one customer by ID. */
  async invoke(call: Call, input: GetCustomerInput): Promise<QueryAttempt<Customer>> {
    const name = 'getCustomer';
    if (!positive(input.customerId)) return queryDefect(name, emptyCustomer);
    return read(this.client, call, name, `/customers/${integerText(input.customerId)}`, '', emptyCustomer, 'found',
      value => completeResource(decodeCustomer(value)));
  }
}

/** CreateCustomer in WooCommerce. */
export class CreateCustomerOperation extends StoreMutation implements Mutation<CreateCustomerInput, Customer> {
  protected readonly contract = contract.CreateCustomerDefinition;
  /** CreateCustomer in WooCommerce. */
  async invoke(call: Call, input: CreateCustomerInput): Promise<MutationAttempt<Customer>> {
    const name = 'createCustomer';
    if (!input.email.trim() || !input.email.includes('@')) return writeBranch(name, 'defect', emptyCustomer, 'VALIDATION');
    const fields = { email: input.email, first_name: input.firstName ?? '', last_name: input.lastName ?? '' };
    return write(this.client, call, name, 'POST', '/customers', fields, emptyCustomer, 'created',
      decodeCustomer, this.contract);
  }
}

/** UpdateCustomer in WooCommerce. */
export class UpdateCustomerOperation extends StoreMutation implements Mutation<UpdateCustomerInput, Customer> {
  protected readonly contract = contract.UpdateCustomerDefinition;
  /** UpdateCustomer in WooCommerce. */
  async invoke(call: Call, input: UpdateCustomerInput): Promise<MutationAttempt<Customer>> {
    const name = 'updateCustomer';
    if (!positive(input.customerId)) return writeBranch(name, 'defect', emptyCustomer, 'VALIDATION');
    const fields = { first_name: input.firstName ?? '', last_name: input.lastName ?? '' };
    return write(this.client, call, name, 'PUT', `/customers/${integerText(input.customerId)}`, fields, emptyCustomer, 'updated', decodeCustomer);
  }
}

/** DeleteCustomer in WooCommerce. */
export class DeleteCustomerOperation extends StoreMutation implements Mutation<DeleteCustomerInput, Customer> {
  protected readonly contract = contract.DeleteCustomerDefinition;
  /** DeleteCustomer in WooCommerce. */
  async invoke(call: Call, input: DeleteCustomerInput): Promise<MutationAttempt<Customer>> {
    const name = 'deleteCustomer';
    if (!positive(input.customerId)) return writeBranch(name, 'defect', emptyCustomer, 'VALIDATION');
    return write(this.client, call, name, 'DELETE', `/customers/${integerText(input.customerId)}?force=true`,
      undefined, emptyCustomer, 'deleted', decodeCustomer);
  }
}

/** Read one product page. */
export class ListProductsOperation extends StoreQuery implements Query<ListProductsInput, ProductPage> {
  protected readonly contract = contract.ListProductsDefinition;
  /** Read one product page. */
  async invoke(call: Call, input: ListProductsInput): Promise<QueryAttempt<ProductPage>> {
    const name = 'listProducts';
    const query = pageQuery(input.page ?? 0, input.perPage ?? 0);
    if (query === undefined) return queryDefect(name, emptyProducts);
    return read(this.client, call, name, '/products', query, emptyProducts, 'listed',
      value => ({ products: decodePage(value, decodeProduct) }));
  }
}

/** Read one product by ID. */
export class GetProductOperation extends StoreQuery implements Query<GetProductInput, Product> {
  protected readonly contract = contract.GetProductDefinition;
  /** Read one product by ID. */
  async invoke(call: Call, input: GetProductInput): Promise<QueryAttempt<Product>> {
    const name = 'getProduct';
    if (!positive(input.productId)) return queryDefect(name, emptyProduct);
    return read(this.client, call, name, `/products/${integerText(input.productId)}`, '', emptyProduct, 'found',
      value => completeResource(decodeProduct(value)));
  }
}

/** CreateProduct in WooCommerce. */
export class CreateProductOperation extends StoreMutation implements Mutation<CreateProductInput, Product> {
  protected readonly contract = contract.CreateProductDefinition;
  /** CreateProduct in WooCommerce. */
  async invoke(call: Call, input: CreateProductInput): Promise<MutationAttempt<Product>> {
    const name = 'createProduct';
    if (!input.name.trim() || !input.sku.trim() || !input.regularPrice.trim()) {
      return writeBranch(name, 'defect', emptyProduct, 'VALIDATION');
    }
    const fields = { name: input.name, sku: input.sku, regular_price: input.regularPrice, type: 'simple' };
    return write(this.client, call, name, 'POST', '/products', fields, emptyProduct, 'created',
      decodeProduct, this.contract);
  }
}

/** UpdateProduct in WooCommerce. */
export class UpdateProductOperation extends StoreMutation implements Mutation<UpdateProductInput, Product> {
  protected readonly contract = contract.UpdateProductDefinition;
  /** UpdateProduct in WooCommerce. */
  async invoke(call: Call, input: UpdateProductInput): Promise<MutationAttempt<Product>> {
    const name = 'updateProduct';
    if (!positive(input.productId)) return writeBranch(name, 'defect', emptyProduct, 'VALIDATION');
    if (!input.name.trim() || !input.regularPrice.trim()) return writeBranch(name, 'defect', emptyProduct, 'VALIDATION');
    const fields = { name: input.name, regular_price: input.regularPrice };
    return write(this.client, call, name, 'PUT', `/products/${integerText(input.productId)}`, fields, emptyProduct, 'updated', decodeProduct);
  }
}

/** DeleteProduct in WooCommerce. */
export class DeleteProductOperation extends StoreMutation implements Mutation<DeleteProductInput, Product> {
  protected readonly contract = contract.DeleteProductDefinition;
  /** DeleteProduct in WooCommerce. */
  async invoke(call: Call, input: DeleteProductInput): Promise<MutationAttempt<Product>> {
    const name = 'deleteProduct';
    if (!positive(input.productId)) return writeBranch(name, 'defect', emptyProduct, 'VALIDATION');
    return write(this.client, call, name, 'DELETE', `/products/${integerText(input.productId)}?force=true`,
      undefined, emptyProduct, 'deleted', decodeProduct);
  }
}

/** Permanently delete an order. */
export class DeleteOrderOperation extends StoreMutation implements Mutation<DeleteOrderInput, Order> {
  protected readonly contract = contract.DeleteOrderDefinition;
  /** Permanently delete an order. */
  async invoke(call: Call, input: DeleteOrderInput): Promise<MutationAttempt<Order>> {
    const name = 'deleteOrder';
    if (!positive(input.orderId)) return writeBranch(name, 'defect', emptyOrder, 'VALIDATION');
    return write(this.client, call, name, 'DELETE', `/orders/${integerText(input.orderId)}?force=true`,
      undefined, emptyOrder, 'deleted', decodeOrder);
  }
}

async function read<Output>(client: WooCommerceClient, call: Call, name: string, path: string, query: string,
  empty: Output, success: string, decode: (value: unknown) => Output): Promise<QueryAttempt<Output>> {
  const exchange = await client.exchange(call, name, path, query);
  if ('retry' in exchange) return newQueryRetry(exchange.failure, exchange.retryAfterMs);
  if ('branch' in exchange) return newQueryBranch(exchange.branch, empty, {}, exchange.failure);
  try {
    return newQueryBranch(success, decode(parseBody(exchange.response.body)));
  } catch {
    return newQueryBranch('invalidResponse', empty, {}, failure(name, 'PROTOCOL'));
  }
}

async function write<Output extends Resource>(client: WooCommerceClient, call: Call, name: string,
  method: string, path: string, fields: JSONRecord | undefined, empty: Output, success: string,
  decode: (value: unknown) => Output, definition?: MutationDefinition): Promise<MutationAttempt<Output>> {
  let fence: ReturnType<typeof newFence> | undefined;
  let priorSends = 0;
  if (definition) {
    try { fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs!, { maxSends: definitionMaxSends(definition) }); }
    catch { return writeBranch(name, 'defect', empty, 'LOCAL_DEFECT'); }
    const decision = fence.decide();
    priorSends = decision.priorSendUpperBound ?? 0;
    if (decision.kind === 'failClosed') return writeRetry(name, 'AVAILABILITY');
    if (decision.marker?.providerId) return readBack(client, call, name, path, decision.marker.providerId, success, decode);
    if (decision.kind === 'readBackRequired') return newMutationUncertain(empty, failure(name, 'TRANSPORT'));
  }
  const authorization = await client.authorize(call);
  if (!authorization) {
    if (priorSends) return writeRetry(name, 'AUTHENTICATION');
    try { await fence?.recordNotSent(); }
    catch { return writeRetry(name, 'AVAILABILITY'); }
    return writeBranch(name, 'defect', empty, 'AUTHENTICATION');
  }
  const payload = fields ? Buffer.from(JSON.stringify(fields)) : undefined;
  let exchange: AuthorizedExchange;
  try {
    exchange = fence
      ? await fence.dispatch(signal => client.request(call, method, path, authorization, payload, signal))
      : await client.request(call, method, path, authorization, payload);
  } catch {
    return writeRetry(name, 'AVAILABILITY');
  }
  const { status, body } = exchange.response;
  if (status === 429 || status === 503) {
    try { await fence?.recordCanResend(); }
    catch { return writeRetry(name, 'AVAILABILITY'); }
    return writeRetry(name, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', exchange.retryAfterMs);
  }
  if (!status || status === 408 || status >= 500) return writeRetry(name, 'AVAILABILITY');
  if (status < 200 || status >= 300) {
    if (priorSends || !definiteRefusal(exchange)) return writeRetry(name, 'AVAILABILITY');
    try { await fence?.recordCanResend(); }
    catch { return writeRetry(name, 'AVAILABILITY'); }
    if (status === 404 && name !== 'createOrder') return writeBranch(name, 'notFound', empty, 'PROVIDER_REJECTION');
    const kind = status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION';
    return writeBranch(name, 'providerRejected', empty, kind);
  }
  if (exchange.error) return writeRetry(name, 'RESPONSE_TOO_LARGE');
  let value: Output;
  try { value = completeResource(decode(parseBody(body))); }
  catch { return writeRetry(name, 'PROTOCOL'); }
  try { await fence?.recordProviderId(integerText(value.id)); }
  catch { return writeRetry(name, 'AVAILABILITY'); }
  return newMutationBranch(success, value);
}

async function readBack<Output extends Resource>(client: WooCommerceClient, call: Call, name: string,
  collection: string, providerID: string, success: string, decode: (value: unknown) => Output): Promise<MutationAttempt<Output>> {
  if (!/^\+?0*[0-9]{1,19}$/.test(providerID)) return writeRetry(name, 'PROTOCOL');
  const identifier = BigInt(providerID);
  if (identifier <= 0n || identifier >= 1n << 63n) return writeRetry(name, 'PROTOCOL');
  const authorization = await client.authorize(call);
  if (!authorization) return writeRetry(name, 'AVAILABILITY');
  const exchange = await client.request(call, 'GET', `${collection}/${providerID}`, authorization,
    undefined, call.context.cancellationSignal, false);
  const { status, body } = exchange.response;
  if (!status || status === 429 || status >= 500) return writeRetry(name, 'AVAILABILITY');
  if (status !== 200) return writeRetry(name, 'PROTOCOL');
  if (exchange.error) return writeRetry(name, 'AVAILABILITY');
  try {
    const value = decode(parseBody(body));
    if (integerValue(value.id) !== identifier) return writeRetry(name, 'PROTOCOL');
    return newMutationBranch(success, value);
  } catch {
    return writeRetry(name, 'PROTOCOL');
  }
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function definiteRefusal(exchange: AuthorizedExchange): boolean {
  if (exchange.error || !refusalStatuses.has(exchange.response.status)) return false;
  try {
    const document = record(parseBody(exchange.response.body));
    if (Object.keys(document).some(key => !['code', 'message', 'data'].includes(key))) return false;
    if (!goString(document.code).trim() || !goString(document.message).trim()) return false;
    if (!('data' in document)) return true;
    const data = record(document.data);
    return Object.keys(data).every(key => ['status', 'params', 'details'].includes(key))
      && decodeSignedInteger(data.status) === exchange.response.status;
  } catch {
    return false;
  }
}

function decodePage<Output>(document: unknown, decode: (value: unknown) => Output): Output[] {
  if (!Array.isArray(document)) throw new TypeError('missing resource page');
  return document.map(decode);
}

function completeResource<Output extends Resource>(value: Output): Output {
  if (integerValue(value.id) <= 0n) throw new TypeError('missing resource ID');
  return value;
}

function decodeOrder(value: unknown): Order {
  const item = record(value ?? {});
  return { id: decodeSignedInteger(item.id ?? 0), status: goString(item.status),
    total: goString(item.total), currency: goString(item.currency) };
}

function decodeCustomer(value: unknown): Customer {
  const item = record(value ?? {});
  return { id: decodeSignedInteger(item.id ?? 0), email: goString(item.email),
    first_name: goString(item.first_name), last_name: goString(item.last_name) };
}

function decodeProduct(value: unknown): Product {
  const item = record(value ?? {});
  return { id: decodeSignedInteger(item.id ?? 0), name: goString(item.name),
    sku: goString(item.sku), regular_price: goString(item.regular_price) };
}

function parseBody(body: Uint8Array): unknown {
  return parseJSONNumberTokens(Buffer.from(body).toString('utf8'));
}

function record(value: unknown): JSONRecord {
  if (typeof value !== 'object' || value === null || Array.isArray(value) || Object.getPrototypeOf(value) === null) {
    throw new TypeError('resource is not an object');
  }
  return value as JSONRecord;
}

function goString(value: unknown): string {
  if (value === undefined || value === null) return '';
  if (typeof value !== 'string') throw new TypeError('invalid string');
  return value;
}

function pageQuery(page: SignedInteger, perPage: SignedInteger): string | undefined {
  try {
    const pageNumber = integerValue(decodeSignedInteger(page));
    const pageSize = integerValue(decodeSignedInteger(perPage));
    if (pageNumber < 0n || pageSize < 0n || pageSize > 100n) return undefined;
    return [pageNumber ? `page=${pageNumber}` : '', pageSize ? `per_page=${pageSize}` : ''].filter(Boolean).join('&');
  } catch {
    return undefined;
  }
}

function positive(value: SignedInteger): boolean {
  try { return integerValue(decodeSignedInteger(value)) > 0n; }
  catch { return false; }
}

function nonnegative(value: SignedInteger): boolean {
  try { return integerValue(decodeSignedInteger(value)) >= 0n; }
  catch { return false; }
}

function integerText(value: SignedInteger): string { return typeof value === 'number' ? String(value) : value.rawJSON; }
function integerValue(value: SignedInteger): bigint { return BigInt(integerText(value)); }

function failure(operation: string, kind: Failure['kind']): Failure {
  return { kind, provider: 'woocommerce', operation, message: `WooCommerce ${operation} failed with ${kind}` };
}

function queryDefect<Output>(operation: string, empty: Output): QueryAttempt<Output> {
  return newQueryBranch('defect', empty, {}, failure(operation, 'VALIDATION'));
}

function writeBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind']): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, failure(operation, kind));
}

function writeRetry<Output>(operation: string, kind: Failure['kind'], delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind), delay);
}
