// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import type { Config, Credentials, GetPaymentInput, ListPaymentsInput, Payment, PaymentPage } from './generated/models.js';
import { GetPaymentDefinition, ListPaymentsDefinition } from './generated/definitions.js';

import * as mutations from './mutations.js';
import * as queries from './queries.js';

const defaultBaseUrl = 'https://connect.squareup.com/v2';
const zeroPayment: Payment = { id: '', status: '', amount_money: { amount: 0, currency: '' } };
const zeroPage: PaymentPage = { payments: [], cursor: '' };

/** Sender used by Square; supply one in provider tests. */
export type SquareRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;
/** Optional sender and clock for deterministic tests. */
export interface SquareClientOptions {
  /** Provider transport; defaults to the SDK sender. */ send?: SquareRequestSender;
  /** Clock used for Retry-After dates. */ now?: () => Date;
}

interface WriteExchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'construction' | 'transport' | 'oversize';
}

/** Square HTTP client with immutable request configuration. */
export class Client {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: SquareRequestSender;
  private readonly now: () => Date;

  /** Validate configuration without contacting Square. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: SquareClientOptions = {}) {
    if (!credentials) throw new TypeError('Square credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || defaultBaseUrl);
    this.timeoutMs = config.timeoutMs ?? 15_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('timeout and maxResponseBytes must be positive');
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Query one payment page. */ listPayments(): ListPaymentsOperation { return new ListPaymentsOperation(this); }
  /** Query one payment by ID. */ getPayment(): GetPaymentOperation { return new GetPaymentOperation(this); }

  /** Bind the listRefunds Query. */ listRefunds(): queries.ListRefundsOperation { return new queries.ListRefundsOperation(this); }
  /** Bind the getRefund Query. */ getRefund(): queries.GetRefundOperation { return new queries.GetRefundOperation(this); }
  /** Bind the listCustomers Query. */ listCustomers(): queries.ListCustomersOperation { return new queries.ListCustomersOperation(this); }
  /** Bind the searchCustomers Query. */ searchCustomers(): queries.SearchCustomersOperation { return new queries.SearchCustomersOperation(this); }
  /** Bind the getCustomer Query. */ getCustomer(): queries.GetCustomerOperation { return new queries.GetCustomerOperation(this); }
  /** Bind the searchOrders Query. */ searchOrders(): queries.SearchOrdersOperation { return new queries.SearchOrdersOperation(this); }
  /** Bind the getOrder Query. */ getOrder(): queries.GetOrderOperation { return new queries.GetOrderOperation(this); }
  /** Bind the listCatalogObjects Query. */ listCatalogObjects(): queries.ListCatalogObjectsOperation { return new queries.ListCatalogObjectsOperation(this); }
  /** Bind the searchCatalogObjects Query. */ searchCatalogObjects(): queries.SearchCatalogObjectsOperation { return new queries.SearchCatalogObjectsOperation(this); }
  /** Bind the getCatalogObject Query. */ getCatalogObject(): queries.GetCatalogObjectOperation { return new queries.GetCatalogObjectOperation(this); }
  /** Bind the retrieveInventoryCount Query. */ retrieveInventoryCount(): queries.RetrieveInventoryCountOperation { return new queries.RetrieveInventoryCountOperation(this); }
  /** Bind the listInvoices Query. */ listInvoices(): queries.ListInvoicesOperation { return new queries.ListInvoicesOperation(this); }
  /** Bind the getInvoice Query. */ getInvoice(): queries.GetInvoiceOperation { return new queries.GetInvoiceOperation(this); }
  /** Bind the listLocations Query. */ listLocations(): queries.ListLocationsOperation { return new queries.ListLocationsOperation(this); }
  /** Bind the getLocation Query. */ getLocation(): queries.GetLocationOperation { return new queries.GetLocationOperation(this); }

  /** Bind the createPayment Mutation. */ createPayment(): mutations.CreatePaymentOperation { return new mutations.CreatePaymentOperation(this); }
  /** Bind the updatePayment Mutation. */ updatePayment(): mutations.UpdatePaymentOperation { return new mutations.UpdatePaymentOperation(this); }
  /** Bind the cancelPayment Mutation. */ cancelPayment(): mutations.CancelPaymentOperation { return new mutations.CancelPaymentOperation(this); }
  /** Bind the completePayment Mutation. */ completePayment(): mutations.CompletePaymentOperation { return new mutations.CompletePaymentOperation(this); }
  /** Bind the refundPayment Mutation. */ refundPayment(): mutations.RefundPaymentOperation { return new mutations.RefundPaymentOperation(this); }


  /** Bind the createCustomer Mutation. */ createCustomer(): mutations.CreateCustomerOperation { return new mutations.CreateCustomerOperation(this); }
  /** Bind the updateCustomer Mutation. */ updateCustomer(): mutations.UpdateCustomerOperation { return new mutations.UpdateCustomerOperation(this); }
  /** Bind the deleteCustomer Mutation. */ deleteCustomer(): mutations.DeleteCustomerOperation { return new mutations.DeleteCustomerOperation(this); }
  /** Bind the createOrder Mutation. */ createOrder(): mutations.CreateOrderOperation { return new mutations.CreateOrderOperation(this); }
  /** Bind the updateOrder Mutation. */ updateOrder(): mutations.UpdateOrderOperation { return new mutations.UpdateOrderOperation(this); }
  /** Bind the upsertCatalogObject Mutation. */ upsertCatalogObject(): mutations.UpsertCatalogObjectOperation { return new mutations.UpsertCatalogObjectOperation(this); }
  /** Bind the deleteCatalogObject Mutation. */ deleteCatalogObject(): mutations.DeleteCatalogObjectOperation { return new mutations.DeleteCatalogObjectOperation(this); }
  /** Bind the createInvoice Mutation. */ createInvoice(): mutations.CreateInvoiceOperation { return new mutations.CreateInvoiceOperation(this); }
  /** Bind the updateInvoice Mutation. */ updateInvoice(): mutations.UpdateInvoiceOperation { return new mutations.UpdateInvoiceOperation(this); }
  /** Bind the publishInvoice Mutation. */ publishInvoice(): mutations.PublishInvoiceOperation { return new mutations.PublishInvoiceOperation(this); }
  /** Bind the cancelInvoice Mutation. */ cancelInvoice(): mutations.CancelInvoiceOperation { return new mutations.CancelInvoiceOperation(this); }
  /** Bind the deleteInvoice Mutation. */ deleteInvoice(): mutations.DeleteInvoiceOperation { return new mutations.DeleteInvoiceOperation(this); }
  /** Bind the setInventoryPhysicalCount Mutation. */ setInventoryPhysicalCount(): mutations.SetInventoryPhysicalCountOperation { return new mutations.SetInventoryPhysicalCountOperation(this); }

  /** Send one bounded, authenticated Square mutation request. */
  async writeExchange(call: Call, method: string, path: string, payload?: Record<string, unknown>): Promise<WriteExchange> {
    const empty = new Uint8Array();
    const token = await this.authorize(call);
    if (!token) return { status: 0, body: empty, retryAfterMs: 0, error: 'credential' };

    let body: Buffer | undefined;
    try { body = payload === undefined ? undefined : Buffer.from(JSON.stringify(payload, (_name, value: unknown) => {
      if (typeof value === 'number' && !Number.isFinite(value)) throw new TypeError('non-finite Square input');
      return value;
    })); }
    catch { return { status: 0, body: empty, retryAfterMs: 0, error: 'construction' }; }

    let response: ProviderResponse;
    try {
      response = await this.send({
        url: this.baseUrl + path, method,
        headers: { Accept: 'application/json', Authorization: `Bearer ${token}`, 'Square-Version': '2026-09-16',
          ...(body ? { 'Content-Type': 'application/json' } : {}) },
        ...(body ? { body } : {}),
        maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
        addressPolicy: this.baseUrl === defaultBaseUrl ? 'publicHTTPS' : 'privateNetworkHTTP',
        signal: call.context.cancellationSignal,
      });
    } catch (error) {
      if (error instanceof BodyTooLargeError || error instanceof ProviderTransportError || error instanceof ProviderStalledError) {
        return { status: error.status ?? 0, body: empty, retryAfterMs: retryDelay(error.headers?.['retry-after'], this.now()),
          error: error instanceof BodyTooLargeError ? 'oversize' : 'transport' };
      }
      return { status: 0, body: empty, retryAfterMs: 0, error: 'transport' };
    }
    const retryAfterMs = retryDelay(response.headers['retry-after'], this.now());
    if (response.body.length > this.maxResponseBytes)
      return { status: response.status, body: empty, retryAfterMs, error: 'oversize' };
    return { status: response.status, body: response.body, retryAfterMs };
  }

  /** Send one provider read and classify its outcome. */
  async read<T>(call: Call, operation: string, path: string, successBranch: string, zero: T, decode: (body: Uint8Array) => T,
    options: { payload?: Record<string, unknown>; notFound?: string } = {},
  ): Promise<QueryAttempt<T>> {
    const { payload, notFound = 'notFound' } = options;
    const isSearch = payload !== undefined;
    const isSuccess = (status: number) => isSearch ? status >= 200 && status < 300 : status === 200;
    const token = await this.authorize(call);
    if (!token) return branch(operation, 'defect', zero, 'AUTHENTICATION', 'Square credentials are unavailable');
    let response: ProviderResponse;
    try {
      response = await this.send({
        url: this.baseUrl + path, method: isSearch ? 'POST' : 'GET',
        ...(isSearch ? { body: Buffer.from(JSON.stringify(payload)) } : {}),
        headers: { Accept: 'application/json', Authorization: `Bearer ${token}`, 'Square-Version': '2026-09-16',
          ...(isSearch ? { 'Content-Type': 'application/json' } : {}) },
        maxResponseBytes: Math.max(this.maxResponseBytes, 65_536), timeoutMs: this.timeoutMs,
        addressPolicy: this.baseUrl === defaultBaseUrl ? 'publicHTTPS' : 'privateNetworkHTTP',
        signal: call.context.cancellationSignal,
      });
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined && !isSuccess(error.status)) {
        return classifyStatus(operation, error.status, error.headers?.['retry-after'], zero, this.now(), notFound, isSearch);
      }
      if (error instanceof BodyTooLargeError) return branch(operation, 'invalidResponse', zero, 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit');
      return newQueryRetry(failure(operation, 'AVAILABILITY', 'provider read failed'));
    }
    if (!isSuccess(response.status)) return classifyStatus(operation, response.status, response.headers['retry-after'], zero, this.now(), notFound, isSearch);
    if (response.body.length > this.maxResponseBytes) return branch(operation, 'invalidResponse', zero, 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit');
    try { return newQueryBranch(successBranch, decode(response.body)); }
    catch { return branch(operation, 'invalidResponse', zero, 'PROTOCOL', 'provider returned invalid JSON'); }
  }

  private async authorize(call: Call): Promise<string | undefined> {
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      if (!(credentials.accessToken instanceof SecretString)) return undefined;
      const token = credentials.accessToken.reveal();
      return isHeaderSafeCredential(token) ? token : undefined;
    } catch { return undefined; }
  }
}

/** Square listPayments Query. */
export class ListPaymentsOperation implements Query<ListPaymentsInput, PaymentPage> {
  /** Bind a client. */ constructor(private readonly client: Client) {}
  /** Manifest operation definition. */ definition() { return ListPaymentsDefinition; }
  /** Read one payment page. */
  invoke(call: Call, input: ListPaymentsInput): Promise<QueryAttempt<PaymentPage>> {
    return this.client.read(call, 'listPayments', withQuery('/payments', { cursor: input.cursor }), 'listed', zeroPage, decodePage);
  }
}

/** Square getPayment Query. */
export class GetPaymentOperation implements Query<GetPaymentInput, Payment> {
  /** Bind a client. */ constructor(private readonly client: Client) {}
  /** Manifest operation definition. */ definition() { return GetPaymentDefinition; }
  /** Read one payment by valid path segment. */
  invoke(call: Call, input: GetPaymentInput): Promise<QueryAttempt<Payment>> {
    if (!isValidPathSegment(input.paymentId))
      return Promise.resolve(branch('getPayment', 'defect', zeroPayment, 'VALIDATION', 'paymentId must be a path segment'));
    return this.client.read(call, 'getPayment', `/payments/${escapePathSegment(input.paymentId)}`, 'found', zeroPayment, decodePaymentResponse);
  }
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider: 'square', operation, kind, message }; }
/** Construct a Square Query failure. */
export function branch<T>(operation: string, name: string, zero: T, kind: Failure['kind'], message: string): QueryAttempt<T> {
  return newQueryBranch(name, zero, {}, failure(operation, kind, message));
}
function retryDelay(header: string | string[] | undefined, now: Date): number {
  return parseRetryAfter(Array.isArray(header) ? header[0] ?? '' : header ?? '', now);
}

function classifyStatus<T>(operation: string, status: number, retryAfter: string | string[] | undefined, zero: T, now: Date, notFound: string, search: boolean): QueryAttempt<T> {
  if (status === 429) return newQueryRetry(failure(operation, 'RATE_LIMIT', 'provider rate limited the read'), retryDelay(retryAfter, now));
  if (status === 408 || status >= 500) return newQueryRetry(failure(operation, 'AVAILABILITY', 'provider read is temporarily unavailable'), retryDelay(retryAfter, now));
  if (search) return branch(operation, 'providerRejected', zero, 'PROVIDER_REJECTION', `provider rejected search with HTTP ${status}`);
  if (status === 404) return branch(operation, notFound, zero, 'PROVIDER_REJECTION', 'resource was not found');
  if (status === 401) return branch(operation, 'providerRejected', zero, 'AUTHENTICATION', 'provider rejected credentials');
  if (status === 403) return branch(operation, 'providerRejected', zero, 'AUTHORIZATION', 'provider denied access');
  return branch(operation, 'providerRejected', zero, 'PROVIDER_REJECTION', `provider rejected read with HTTP ${status}`);
}
/** Decode one received Square JSON object. */
export function object(value: unknown): Record<string, unknown> {
  if (value === null || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('expected object');
  return value as Record<string, unknown>;
}
/** Decode a Square field whose omitted value is blank. */
export function string(value: unknown): string { if (value === undefined || value === null) return ''; if (typeof value !== 'string') throw new TypeError('expected string'); return value; }
/** Decode a Square integer without rounding. */
export function integer(value: unknown): number { if (value === undefined || value === null) return 0; if (!Number.isSafeInteger(value)) throw new TypeError('expected integer'); return value as number; }
/** Test whether a Square identifier fits in one path segment. */
export function isValidPathSegment(value: string): boolean {
  return !!value && value !== '.' && value !== '..' && !/[/?#]/.test(value)
    && ![...value].some(character => character.codePointAt(0)! < 32);
}

/** Encode one Square identifier as a Go-compatible escaped path segment. */
export function escapePathSegment(value: string): string {
  return escapeURIComponent(value).replace(/%24|%26|%2B|%3D|%3A|%40/g,
    encoded => String.fromCharCode(parseInt(encoded.slice(1), 16)));
}

/** Append key-ordered, percent-encoded query parameters. */
export function withQuery(path: string, fields: Record<string, string | undefined>): string {
  const query = Object.keys(fields).sort().filter(key => fields[key]).map(key =>
    `${escapeURIComponent(key)}=${escapeURIComponent(fields[key]!).replace(/%20/g, '+')}`).join('&');
  return query ? `${path}?${query}` : path;
}

function escapeURIComponent(value: string): string {
  return encodeURIComponent(value).replace(/[!'()*]/g,
    character => `%${character.charCodeAt(0).toString(16).toUpperCase()}`);
}

function decodePayment(value: unknown): Payment {
  const fields = object(value); const money = fields.amount_money === undefined || fields.amount_money === null ? {} : object(fields.amount_money);
  return { id: string(fields.id), status: string(fields.status), amount_money: { amount: integer(money.amount), currency: string(money.currency) } };
}
function decodePage(body: Uint8Array): PaymentPage {
  const fields = object(JSON.parse(Buffer.from(body).toString('utf8')) as unknown);
  if (fields.payments !== undefined && fields.payments !== null && !Array.isArray(fields.payments)) throw new TypeError('payments must be an array');
  return { payments: fields.payments === undefined || fields.payments === null ? [] : (fields.payments as unknown[]).map(decodePayment), cursor: string(fields.cursor) };
}
/** Decode the payment envelope in a Square provider response. */
export function decodePaymentResponse(body: Uint8Array): Payment {
  const fields = object(JSON.parse(Buffer.from(body).toString('utf8')) as unknown);
  const payment = fields.payment === undefined || fields.payment === null ? zeroPayment : decodePayment(fields.payment);
  if (!payment.id) throw new TypeError('missing payment');
  return payment;
}
