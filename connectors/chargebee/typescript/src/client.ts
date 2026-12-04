// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  SecretString,
  newQueryBranch,
  newQueryRetry,
  type Call,
  type CredentialProvider,
  type Failure,
  type Query,
  type QueryAttempt,
  type QueryDefinition,
} from '@superdurable/connectors-sdk';
import {
  BodyTooLargeError,
  isHeaderSafeCredential,
  parseRetryAfter,
  sendProviderRequest,
  validateBaseURL,
  type ProviderRequest,
  type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import {
  GetSubscriptionDefinition,
  ListSubscriptionsDefinition,
  GetCustomerDefinition,
  ListCustomersDefinition,
  GetInvoiceDefinition,
  ListInvoicesDefinition,
  GetEventDefinition,
  ListEventsDefinition,
} from './generated/definitions.js';
import type {
  Config,
  Credentials,
  CustomerIdentity,
  CustomerPage,
  EventPage,
  EventSummary,
  GetCustomerInput,
  GetEventInput,
  GetInvoiceInput,
  GetSubscriptionInput,
  InvoicePage,
  InvoiceStatus,
  ListCustomersInput,
  ListEventsInput,
  ListInvoicesInput,
  ListSubscriptionsInput,
  SubscriptionPage,
  SubscriptionStatus,
} from './generated/models.js';

import { parseJSONNumberTokens, decodeSignedInteger } from './generated/models.js';

type Resource = 'subscription' | 'customer' | 'invoice' | 'event';
type PageSelection = { limit?: number; offset?: string };
const readPath = Symbol('readChargebeePath');
const containsCredential = Symbol('containsChargebeeCredential');

/** Injectable provider sender for tests and local applications. */
export interface ChargebeeClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (
    request: ProviderRequest,
  ) => Promise<ProviderResponse>;
}

interface Exchange {
  [containsCredential]?: (output: unknown) => boolean;
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'tooLarge';
}

/** Authenticated Chargebee REST API client for billing metadata. */
export class ChargebeeClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate provider configuration without contacting Chargebee. */
  constructor(
    config: Config,
    private readonly credentials: CredentialProvider<Credentials>,
    options: ChargebeeClientOptions = {},
  ) {
    if (!config || !credentials) throw new TypeError('Chargebee configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (
      !Number.isSafeInteger(this.timeoutMs) ||
      this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) ||
      this.maxResponseBytes <= 0
    )
      throw new TypeError('Chargebee request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the getSubscription Query. */
  getSubscription(): GetSubscriptionOperation {
    return new GetSubscriptionOperation(this);
  }
  /** Bind the listSubscriptions Query. */
  listSubscriptions(): ListSubscriptionsOperation {
    return new ListSubscriptionsOperation(this);
  }
  /** Bind the getCustomer Query. */
  getCustomer(): GetCustomerOperation {
    return new GetCustomerOperation(this);
  }
  /** Bind the listCustomers Query. */
  listCustomers(): ListCustomersOperation {
    return new ListCustomersOperation(this);
  }
  /** Bind the getInvoice Query. */
  getInvoice(): GetInvoiceOperation {
    return new GetInvoiceOperation(this);
  }
  /** Bind the listInvoices Query. */
  listInvoices(): ListInvoicesOperation {
    return new ListInvoicesOperation(this);
  }
  /** Bind the getEvent Query. */
  getEvent(): GetEventOperation {
    return new GetEventOperation(this);
  }
  /** Bind the listEvents Query. */
  listEvents(): ListEventsOperation {
    return new ListEventsOperation(this);
  }
  /** Resolve the API key and send one bounded subscription lookup. */
  async get(call: Call, subscriptionID: string): Promise<Exchange> {
    return this[readPath](call, '/subscriptions/' + encodeURIComponent(subscriptionID));
  }
  async [readPath](call: Call, path: string): Promise<Exchange> {
    let apiKey: string;
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      apiKey = credentials.apiKey instanceof SecretString ? credentials.apiKey.reveal() : '';
    } catch {
      return emptyExchange('credential');
    }
    if (!apiKey || !isHeaderSafeCredential(apiKey) || apiKey.includes(':'))
      return emptyExchange('credential');
    const basic = Buffer.from(apiKey + ':').toString('base64');
    const request: ProviderRequest = {
      url: this.baseURL + path,
      method: 'GET',
      headers: { Accept: 'application/json', Authorization: `Basic ${basic}` },
      maxResponseBytes: this.maxResponseBytes,
      timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    let isTooLarge = false;
    try {
      response = await this.send(request);
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        isTooLarge = true;
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    return {
      status: response.status,
      body: response.body,
      retryAfterMs,
      [containsCredential]: (value) => reflectsCredential(value, apiKey, basic),
    };
  }
}

function reflectsCredential(value: unknown, key: string, basic: string): boolean {
  if (typeof value === 'string') return value.includes(key) || value.includes(basic);
  if (Array.isArray(value)) return value.some((item) => reflectsCredential(item, key, basic));
  if (
    value &&
    typeof value === 'object' &&
    !(JSON as typeof JSON & { isRawJSON(x: unknown): boolean }).isRawJSON(value)
  )
    return Object.values(value).some((item) => reflectsCredential(item, key, basic));
  return false;
}

function object(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== 'object' || Array.isArray(value))
    throw new TypeError('expected a billing object');
  return Object.fromEntries(Object.entries(value).map(([key, item]) => [key.toLowerCase(), item]));
}
function text(data: Record<string, unknown>, key: string): string {
  const value = data[key];
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('expected a string');
  return value;
}
function idOf(data: Record<string, unknown>, requested: string): string {
  const id = text(data, 'id');
  if (!id || (requested && requested !== id)) throw new TypeError('resource identity differs');
  return id;
}
function subscription(data: Record<string, unknown>, requested: string): SubscriptionStatus {
  const id = idOf(data, requested),
    currencyCode = text(data, 'currency_code'),
    status = text(data, 'status');
  if (Buffer.byteLength(currencyCode) !== 3 || /^\p{White_Space}*$/u.test(status))
    throw new TypeError('invalid subscription metadata');
  return { id, currencyCode, status };
}
function customer(data: Record<string, unknown>, requested: string): CustomerIdentity {
  const id = idOf(data, requested),
    email = text(data, 'email');
  return email ? { id, email } : { id };
}
function invoice(data: Record<string, unknown>, requested: string): InvoiceStatus {
  const id = idOf(data, requested),
    currencyCode = text(data, 'currency_code'),
    status = text(data, 'status');
  if (!status || Buffer.byteLength(currencyCode) !== 3) throw new TypeError('invalid invoice metadata');
  return { id, currencyCode, status, total: decodeSignedInteger(data.total) };
}
function event(data: Record<string, unknown>, requested: string): EventSummary {
  const id = idOf(data, requested),
    eventType = text(data, 'event_type'),
    occurredAt = decodeSignedInteger(data.occurred_at);
  if (!eventType || BigInt(typeof occurredAt === 'number' ? occurredAt : occurredAt.rawJSON) <= 0n)
    throw new TypeError('invalid event metadata');
  return { id, eventType, occurredAt };
}
function page<R extends string, T>(
  wire: Record<string, unknown>,
  resource: Resource,
  rows: R,
  decode: (data: Record<string, unknown>, requested: string) => T,
): Record<R, T[]> & { nextOffset?: string } {
  if (!Array.isArray(wire.list)) throw new TypeError('missing Chargebee list');
  const items = wire.list.map((row) => decode(object(object(row)[resource]), ''));
  const nextOffset = text(wire, 'next_offset');
  return Object.assign({ [rows]: items } as Record<R, T[]>, nextOffset ? { nextOffset } : {});
}
function pagePath(resource: Resource, selection: PageSelection): string {
  const limit = selection.limit === undefined ? 0 : selection.limit,
    offset = selection.offset === undefined ? '' : selection.offset;
  if (
    !Number.isInteger(limit) ||
    limit < 0 ||
    limit > 100 ||
    typeof offset !== 'string' ||
    /[\r\n]/.test(offset) ||
    /[\uD800-\uDFFF]/u.test(offset) ||
    Buffer.byteLength(offset) > 1000
  )
    throw new TypeError('invalid page selection');
  const params = new URLSearchParams();
  if (limit) params.set('limit', String(limit));
  if (offset) params.set('offset', offset);
  const query = params.toString().replace(/\*/g, '%2A').replace(/%7E/g, '~');
  return '/' + resource + 's' + (query ? '?' + query : '');
}
function resourcePath(resource: Resource, id: string): string {
  if (typeof id !== 'string' || !/^[a-zA-Z0-9_-]{1,50}$/.test(id)) throw new TypeError('invalid resource ID');
  return '/' + resource + 's/' + id;
}
class ChargebeeRead<Input, Output> implements Query<Input, Output> {
  constructor(
    private readonly client: ChargebeeClient,
    private readonly contract: QueryDefinition,
    private readonly empty: () => Output,
    private readonly branch: 'found' | 'listed',
    private readonly path: (input: Input) => string,
    private readonly decode: (wire: Record<string, unknown>, input: Input) => Output,
  ) {}
  /** Return the manifest definition for this Query. */
  definition(): QueryDefinition {
    return this.contract;
  }
  /** Perform one provider read and classify its observed outcome. */
  async invoke(call: Call, input: Input): Promise<QueryAttempt<Output>> {
    const failure = (kind: Failure['kind'], message: string): Failure => ({
      provider: 'chargebee',
      operation: this.contract.operation.operationId,
      kind,
      message,
    });
    const failed = (branch: string, kind: Failure['kind'], message: string) =>
      newQueryBranch(branch, this.empty(), {}, failure(kind, message));
    const retry = (kind: Failure['kind'], delay = 0) =>
      newQueryRetry<Output>(failure(kind, 'Chargebee request failed'), delay);
    let path: string;
    try {
      path = this.path(input);
    } catch {
      return failed('defect', 'VALIDATION', 'Invalid resource ID or page selection');
    }
    const exchange =
      this.contract.operation.operationId === 'getSubscription'
        ? await this.client.get(call, path.slice('/subscriptions/'.length))
        : await this.client[readPath](call, path);
    if (exchange.error === 'credential')
      return failed('defect', 'AUTHENTICATION', 'Chargebee credential unavailable');
    if (exchange.error === 'request') return retry('TRANSPORT');
    if (exchange.status === 429) return retry('RATE_LIMIT', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500)
      return retry('AVAILABILITY', exchange.retryAfterMs);
    if (exchange.status === 404 && this.branch === 'found')
      return failed('notFound', 'NOT_FOUND', 'Chargebee did not find the resource');
    if (exchange.status !== 200)
      return failed('providerRejected', 'PROVIDER_REJECTION', `Chargebee rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge')
      return failed('invalidResponse', 'RESPONSE_TOO_LARGE', 'Chargebee response exceeded the limit');
    let output: Output;
    try {
      output = this.decode(object(parseJSONNumberTokens(Buffer.from(exchange.body).toString('utf8'))), input);
    } catch {
      return failed('invalidResponse', 'PROTOCOL', 'Chargebee returned invalid metadata');
    }
    if (exchange[containsCredential]?.(output))
      return failed('defect', 'AUTHENTICATION', 'Chargebee returned the connection credential');
    return newQueryBranch(this.branch, output);
  }
}

/** Read one subscription from Chargebee. */
export class GetSubscriptionOperation extends ChargebeeRead<GetSubscriptionInput, SubscriptionStatus> {
  /** Bind the provider client. */
  constructor(client: ChargebeeClient) {
    super(
      client,
      GetSubscriptionDefinition,
      () => ({ id: '', status: '', currencyCode: '' }),
      'found',
      (input) => resourcePath('subscription', input.subscriptionId),
      (wire, input) => subscription(object(wire.subscription), input.subscriptionId),
    );
  }
}

/** Read one page of subscriptions from Chargebee. */
export class ListSubscriptionsOperation extends ChargebeeRead<ListSubscriptionsInput, SubscriptionPage> {
  /** Bind the provider client. */
  constructor(client: ChargebeeClient) {
    super(
      client,
      ListSubscriptionsDefinition,
      () => ({ subscriptions: [] }),
      'listed',
      (input) => pagePath('subscription', input),
      (wire) => page(wire, 'subscription', 'subscriptions', subscription),
    );
  }
}

/** Read one customer from Chargebee. */
export class GetCustomerOperation extends ChargebeeRead<GetCustomerInput, CustomerIdentity> {
  /** Bind the provider client. */
  constructor(client: ChargebeeClient) {
    super(
      client,
      GetCustomerDefinition,
      () => ({ id: '' }),
      'found',
      (input) => resourcePath('customer', input.customerId),
      (wire, input) => customer(object(wire.customer), input.customerId),
    );
  }
}

/** Read one page of customers from Chargebee. */
export class ListCustomersOperation extends ChargebeeRead<ListCustomersInput, CustomerPage> {
  /** Bind the provider client. */
  constructor(client: ChargebeeClient) {
    super(
      client,
      ListCustomersDefinition,
      () => ({ customers: [] }),
      'listed',
      (input) => pagePath('customer', input),
      (wire) => page(wire, 'customer', 'customers', customer),
    );
  }
}

/** Read one invoice from Chargebee. */
export class GetInvoiceOperation extends ChargebeeRead<GetInvoiceInput, InvoiceStatus> {
  /** Bind the provider client. */
  constructor(client: ChargebeeClient) {
    super(
      client,
      GetInvoiceDefinition,
      () => ({ id: '', currencyCode: '', status: '', total: 0 }),
      'found',
      (input) => resourcePath('invoice', input.invoiceId),
      (wire, input) => invoice(object(wire.invoice), input.invoiceId),
    );
  }
}

/** Read one page of invoices from Chargebee. */
export class ListInvoicesOperation extends ChargebeeRead<ListInvoicesInput, InvoicePage> {
  /** Bind the provider client. */
  constructor(client: ChargebeeClient) {
    super(
      client,
      ListInvoicesDefinition,
      () => ({ invoices: [] }),
      'listed',
      (input) => pagePath('invoice', input),
      (wire) => page(wire, 'invoice', 'invoices', invoice),
    );
  }
}

/** Read one event from Chargebee. */
export class GetEventOperation extends ChargebeeRead<GetEventInput, EventSummary> {
  /** Bind the provider client. */
  constructor(client: ChargebeeClient) {
    super(
      client,
      GetEventDefinition,
      () => ({ id: '', eventType: '', occurredAt: 0 }),
      'found',
      (input) => resourcePath('event', input.eventId),
      (wire, input) => event(object(wire.event), input.eventId),
    );
  }
}

/** Read one page of events from Chargebee. */
export class ListEventsOperation extends ChargebeeRead<ListEventsInput, EventPage> {
  /** Bind the provider client. */
  constructor(client: ChargebeeClient) {
    super(
      client,
      ListEventsDefinition,
      () => ({ events: [] }),
      'listed',
      (input) => pagePath('event', input),
      (wire) => page(wire, 'event', 'events', event),
    );
  }
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange {
  return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error };
}
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? (entry[0] ?? '') : (entry ?? '');
}
