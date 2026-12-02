// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { Call, Query, QueryAttempt, QueryDefinition } from '@superdurable/connectors-sdk';
import { branch, escapePathSegment, integer, isValidPathSegment, object, string, withQuery, type Client } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';

abstract class SquareQuery<Input, Output> implements Query<Input, Output> {
  constructor(private readonly client: Client, private readonly contract: QueryDefinition,
    private readonly empty: () => Output, private readonly decode: (value: unknown) => Output) {}

  /** Return the generated Query contract. */
  definition(): QueryDefinition { return this.contract; }

  abstract invoke(call: Call, input: Input): Promise<QueryAttempt<Output>>;

  protected read(call: Call, path: string, query?: Record<string, string | undefined>,
    payload?: Record<string, unknown>): Promise<QueryAttempt<Output>> {
    const branches = this.contract.branches;
    return this.client.read(call, this.contract.operation.operationId, query ? withQuery(path, query) : path,
      branches[0]!.id, this.empty(), body => this.decode(JSON.parse(Buffer.from(body).toString('utf8'))),
      { ...(payload === undefined ? {} : { payload }),
        notFound: branches.some(branch => branch.id === 'notFound') ? 'notFound' : 'providerRejected' });
  }

  protected invalid(message: string): Promise<QueryAttempt<Output>> {
    return Promise.resolve(branch(this.contract.operation.operationId, 'defect', this.empty(), 'VALIDATION', message));
  }
}

function items<T>(row: Record<string, unknown>, name: string, decode: (value: unknown) => T): T[] {
  const values = row[name];
  if (values == null) return [];
  if (!Array.isArray(values)) throw new TypeError('Square page collection must be an array');
  return values.map(decode);
}

function nullableObject(value: unknown): Record<string, unknown> | null {
  return value == null ? null : object(value);
}

function record(value: unknown): Record<string, unknown> {
  return value == null ? {} : object(value);
}

/** Require an ID on a complete Square provider object. */
export function identified(value: unknown, name: string): Record<string, unknown> {
  const resource = object(object(value)[name]);
  if (resource.id == null) throw new TypeError('Square resource ID is missing');
  return resource;
}

/** Require an identified provider resource before decoding its typed fields. */
export function typedResource<T>(value: unknown, name: string, decode: (value: unknown) => T): T {
  const resource = object(object(value)[name]);
  if (!string(resource.id)) throw new TypeError('Square resource ID is missing');
  return decode(resource);
}

function money(value: unknown): models.Money {
  const row = record(value);
  return { amount: integer(row.amount), currency: string(row.currency) };
}

/** Decode Square refund fields from a validated envelope. */
export function refund(value: unknown): models.Refund {
  const row = record(value);
  return { id: string(row.id), payment_id: string(row.payment_id), status: string(row.status), amount_money: money(row.amount_money) };
}

/** Decode the Square customer profile fields. */
export function customer(value: unknown): models.Customer {
  const row = record(value);
  const givenName = string(row.given_name), familyName = string(row.family_name);
  const emailAddress = string(row.email_address), referenceID = string(row.reference_id);
  return { id: string(row.id), ...(givenName ? { given_name: givenName } : {}),
    ...(familyName ? { family_name: familyName } : {}), ...(emailAddress ? { email_address: emailAddress } : {}),
    ...(referenceID ? { reference_id: referenceID } : {}) };
}

/** Decode the Square summary for one order. */
export function order(value: unknown): models.Order {
  const row = record(value);
  const referenceID = string(row.reference_id);
  return { id: string(row.id), location_id: string(row.location_id), state: string(row.state), version: integer(row.version),
    ...(referenceID ? { reference_id: referenceID } : {}) };
}

function count(value: unknown): models.InventoryCount {
  const row = record(value);
  return { catalog_object_id: string(row.catalog_object_id), location_id: string(row.location_id),
    state: string(row.state), quantity: string(row.quantity) };
}


function refundPage(value: unknown): models.RefundPage {
  const row = record(value);
  return { refunds: items(row, 'refunds', refund), cursor: string(row.cursor) };
}


function customerPage(value: unknown): models.CustomerPage {
  const row = record(value);
  return { customers: items(row, 'customers', customer), cursor: string(row.cursor) };
}


function orderPage(value: unknown): models.OrderPage {
  const row = record(value);
  return { orders: items(row, 'orders', order), cursor: string(row.cursor) };
}


function catalogPage(value: unknown): models.CatalogPage {
  const row = record(value);
  return { objects: items(row, 'objects', nullableObject), cursor: string(row.cursor) };
}


/** Decode one Square inventory-count page. */
export function inventoryCounts(value: unknown): models.InventoryCounts {
  const row = record(value);
  return { counts: items(row, 'counts', count), cursor: string(row.cursor) };
}


function invoicePage(value: unknown): models.InvoicePage {
  const row = record(value);
  return { invoices: items(row, 'invoices', nullableObject), cursor: string(row.cursor) };
}


function locationList(value: unknown): models.LocationList {
  const row = record(value);
  return { locations: items(row, 'locations', nullableObject) };
}


/** List one page of Square payment refunds. */
export class ListRefundsOperation extends SquareQuery<models.ListRefundsInput, models.RefundPage> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.ListRefundsDefinition, () => ({ refunds: [], cursor: '' }), refundPage);
  }

  /** Send the validated Square query. */
  invoke(call: Call, input: models.ListRefundsInput): Promise<QueryAttempt<models.RefundPage>> {
    return this.read(call, '/refunds', { cursor: input.cursor });
  }
}


/** Read one Square payment refund. */
export class GetRefundOperation extends SquareQuery<models.GetRefundInput, models.Refund> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.GetRefundDefinition, () => ({ id: '', payment_id: '', status: '', amount_money: { amount: 0, currency: '' } }), value => typedResource(value, 'refund', refund));
  }

  /** Send the validated Square query. */
  invoke(call: Call, input: models.GetRefundInput): Promise<QueryAttempt<models.Refund>> {
    if (!isValidPathSegment(input.refundId)) return this.invalid('refundId must be a path segment');
    return this.read(call, `/refunds/${escapePathSegment(input.refundId)}`);
  }
}


/** List one page of Square customers. */
export class ListCustomersOperation extends SquareQuery<models.ListCustomersInput, models.CustomerPage> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.ListCustomersDefinition, () => ({ customers: [], cursor: '' }), customerPage);
  }

  /** Send the validated Square query. */
  invoke(call: Call, input: models.ListCustomersInput): Promise<QueryAttempt<models.CustomerPage>> {
    return this.read(call, '/customers', { cursor: input.cursor });
  }
}


/** Search Square customers by email or reference ID. */
export class SearchCustomersOperation extends SquareQuery<models.SearchCustomersInput, models.CustomerPage> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.SearchCustomersDefinition, () => ({ customers: [], cursor: '' }), customerPage);
  }

  /** Send the validated Square query. */
  invoke(call: Call, input: models.SearchCustomersInput): Promise<QueryAttempt<models.CustomerPage>> {
    if (!(input.emailAddress || input.referenceId)) return this.invalid('emailAddress or referenceId is required');
    return this.read(call, '/customers/search', undefined, {
      query: { filter: { ...(input.emailAddress ? { email_address: { exact: input.emailAddress } } : {}),
        ...(input.referenceId ? { reference_id: { exact: input.referenceId } } : {}) } },
      ...(input.cursor ? { cursor: input.cursor } : {}),
    });
  }
}


/** Read one Square customer. */
export class GetCustomerOperation extends SquareQuery<models.GetCustomerInput, models.Customer> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.GetCustomerDefinition, () => ({ id: '' }), value => typedResource(value, 'customer', customer));
  }

  /** Send the validated Square query. */
  invoke(call: Call, input: models.GetCustomerInput): Promise<QueryAttempt<models.Customer>> {
    if (!isValidPathSegment(input.customerId)) return this.invalid('customerId must be a path segment');
    return this.read(call, `/customers/${escapePathSegment(input.customerId)}`);
  }
}


/** Search one page of Square orders for a location. */
export class SearchOrdersOperation extends SquareQuery<models.SearchOrdersInput, models.OrderPage> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.SearchOrdersDefinition, () => ({ orders: [], cursor: '' }), orderPage);
  }

  /** Send the validated Square query. */
  invoke(call: Call, input: models.SearchOrdersInput): Promise<QueryAttempt<models.OrderPage>> {
    if (!isValidPathSegment(input.locationId)) return this.invalid('locationId is required');
    return this.read(call, '/orders/search', undefined, {
      location_ids: [input.locationId], ...(input.cursor ? { cursor: input.cursor } : {}),
    });
  }
}


/** Read one Square order. */
export class GetOrderOperation extends SquareQuery<models.GetOrderInput, models.Order> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.GetOrderDefinition, () => ({ id: '', location_id: '', state: '', version: 0 }), value => typedResource(value, 'order', order));
  }

  /** Send the validated Square query. */
  invoke(call: Call, input: models.GetOrderInput): Promise<QueryAttempt<models.Order>> {
    if (!isValidPathSegment(input.orderId)) return this.invalid('orderId must be a path segment');
    return this.read(call, `/orders/${escapePathSegment(input.orderId)}`);
  }
}


/** List one page of Square catalog items. */
export class ListCatalogObjectsOperation extends SquareQuery<models.ListCatalogObjectsInput, models.CatalogPage> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.ListCatalogObjectsDefinition, () => ({ objects: [], cursor: '' }), catalogPage);
  }

  /** Send the validated Square query. */
  invoke(call: Call, input: models.ListCatalogObjectsInput): Promise<QueryAttempt<models.CatalogPage>> {
    return this.read(call, '/catalog/list', { cursor: input.cursor, types: 'ITEM' });
  }
}


/** Search Square catalog items by text. */
export class SearchCatalogObjectsOperation extends SquareQuery<models.SearchCatalogObjectsInput, models.CatalogPage> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.SearchCatalogObjectsDefinition, () => ({ objects: [], cursor: '' }), catalogPage);
  }

  /** Send the validated Square query. */
  invoke(call: Call, input: models.SearchCatalogObjectsInput): Promise<QueryAttempt<models.CatalogPage>> {
    if (!input.keyword) return this.invalid('keyword is required');
    return this.read(call, '/catalog/search', undefined, {
      object_types: ['ITEM'], query: { text_query: { keywords: [input.keyword] } },
      ...(input.cursor ? { cursor: input.cursor } : {}),
    });
  }
}


/** Read one Square catalog object. */
export class GetCatalogObjectOperation extends SquareQuery<models.GetCatalogObjectInput, models.CatalogObject> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.GetCatalogObjectDefinition, () => ({ object: {} }), value => ({ object: identified(value, 'object') }));
  }

  /** Send the validated Square query. */
  invoke(call: Call, input: models.GetCatalogObjectInput): Promise<QueryAttempt<models.CatalogObject>> {
    if (!isValidPathSegment(input.objectId)) return this.invalid('objectId must be a path segment');
    return this.read(call, `/catalog/object/${escapePathSegment(input.objectId)}`);
  }
}


/** Read inventory counts for one catalog variation and optional location. */
export class RetrieveInventoryCountOperation extends SquareQuery<models.RetrieveInventoryCountInput, models.InventoryCounts> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.RetrieveInventoryCountDefinition, () => ({ counts: [], cursor: '' }), inventoryCounts);
  }

  /** Send the validated Square query. */
  invoke(call: Call, input: models.RetrieveInventoryCountInput): Promise<QueryAttempt<models.InventoryCounts>> {
    if (!isValidPathSegment(input.catalogObjectId) || (input.locationId && !isValidPathSegment(input.locationId)))
      return this.invalid('valid catalogObjectId and locationId are required');
    return this.read(call, `/inventory/${escapePathSegment(input.catalogObjectId)}`,
      { cursor: input.cursor, location_ids: input.locationId });
  }
}


/** List one page of invoices at a Square location. */
export class ListInvoicesOperation extends SquareQuery<models.ListInvoicesInput, models.InvoicePage> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.ListInvoicesDefinition, () => ({ invoices: [], cursor: '' }), invoicePage);
  }

  /** Send the validated Square query. */
  invoke(call: Call, input: models.ListInvoicesInput): Promise<QueryAttempt<models.InvoicePage>> {
    if (!isValidPathSegment(input.locationId)) return this.invalid('locationId is required');
    return this.read(call, '/invoices', { cursor: input.cursor, location_id: input.locationId });
  }
}


/** Read one Square invoice. */
export class GetInvoiceOperation extends SquareQuery<models.GetInvoiceInput, models.Invoice> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.GetInvoiceDefinition, () => ({ invoice: {} }), value => ({ invoice: identified(value, 'invoice') }));
  }

  /** Send the validated Square query. */
  invoke(call: Call, input: models.GetInvoiceInput): Promise<QueryAttempt<models.Invoice>> {
    if (!isValidPathSegment(input.invoiceId)) return this.invalid('invoiceId must be a path segment');
    return this.read(call, `/invoices/${escapePathSegment(input.invoiceId)}`);
  }
}


/** List seller locations and their IDs. */
export class ListLocationsOperation extends SquareQuery<models.ListLocationsInput, models.LocationList> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.ListLocationsDefinition, () => ({ locations: [] }), locationList);
  }

  /** Send the validated Square query. */
  invoke(call: Call, input: models.ListLocationsInput): Promise<QueryAttempt<models.LocationList>> {
    void input;
    return this.read(call, '/locations');
  }
}


/** Read one seller location and its details. */
export class GetLocationOperation extends SquareQuery<models.GetLocationInput, models.Location> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.GetLocationDefinition, () => ({ location: {} }), value => ({ location: identified(value, 'location') }));
  }

  /** Send the validated Square query. */
  invoke(call: Call, input: models.GetLocationInput): Promise<QueryAttempt<models.Location>> {
    if (!isValidPathSegment(input.locationId)) return this.invalid('locationId must be a path segment');
    return this.read(call, `/locations/${escapePathSegment(input.locationId)}`);
  }
}
