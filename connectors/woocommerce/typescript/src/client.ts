// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { BodyTooLargeError, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { SecretString, type Call, type CredentialProvider, type Failure } from '@superdurable/connectors-sdk';
import type { Config, Credentials } from './generated/models.js';
import { GetOrderOperation, ListOrdersOperation, CreateOrderOperation, UpdateOrderOperation, ListCustomersOperation, GetCustomerOperation, CreateCustomerOperation, UpdateCustomerOperation, DeleteCustomerOperation, ListProductsOperation, GetProductOperation, CreateProductOperation, UpdateProductOperation, DeleteProductOperation, DeleteOrderOperation } from './operations.js';

/** Injectable HTTP sender for provider tests. */
export type WooCommerceRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;
/** Optional transport and clock dependencies. */
export interface WooCommerceClientOptions {
  /** Omit for the Connector SDK's redirect-safe transport. */ send?: WooCommerceRequestSender;
  /** Clock for Retry-After dates. */ now?: () => Date;
}
/** Classified result of a provider read. */
export type WooCommerceExchange =
  | { response: ProviderResponse }
  | { branch: 'defect' | 'notFound' | 'providerRejected' | 'invalidResponse'; failure: Failure }
  | { retry: true; failure: Failure; retryAfterMs: number };

/** One bounded provider response with the HTTP status preserved across body errors. */
export interface AuthorizedExchange {
  /** Complete response or the headers preceding a body error. */
  response: ProviderResponse;
  /** Parsed Retry-After delay in milliseconds. */
  retryAfterMs: number;
  /** Classification of an unavailable response body. */
  error?: 'tooLarge' | 'interrupted' | 'request';
}

const missingResponse: ProviderResponse = { status: 0, headers: {}, body: new Uint8Array() };

/** WooCommerce client that resolves credentials for each provider request. */
export class WooCommerceClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: WooCommerceRequestSender;
  private readonly now: () => Date;

  /** Validate connection settings without contacting the store. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: WooCommerceClientOptions = {}) {
    if (!credentials) throw new TypeError('WooCommerce credential source is required');
    const storeURL = validateBaseURL(config.storeUrl);
    if (storeURL.toLowerCase().endsWith('/wp-json/wc/v3')) throw new TypeError('storeUrl must be the WordPress Site Address without /wp-json/wc/v3');
    this.baseURL = `${storeURL}/wp-json/wc/v3`;
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('timeout and maxResponseBytes must be positive');
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the listOrders query. */ listOrders(): ListOrdersOperation { return new ListOrdersOperation(this); }
  /** Bind the getOrder query. */ getOrder(): GetOrderOperation { return new GetOrderOperation(this); }

  /** Bind the create order operation. */
  createOrder(): CreateOrderOperation { return new CreateOrderOperation(this); }
  /** Bind the update order operation. */
  updateOrder(): UpdateOrderOperation { return new UpdateOrderOperation(this); }
  /** Bind the list customers operation. */
  listCustomers(): ListCustomersOperation { return new ListCustomersOperation(this); }
  /** Bind the get customer operation. */
  getCustomer(): GetCustomerOperation { return new GetCustomerOperation(this); }
  /** Bind the create customer operation. */
  createCustomer(): CreateCustomerOperation { return new CreateCustomerOperation(this); }
  /** Bind the update customer operation. */
  updateCustomer(): UpdateCustomerOperation { return new UpdateCustomerOperation(this); }
  /** Bind the delete customer operation. */
  deleteCustomer(): DeleteCustomerOperation { return new DeleteCustomerOperation(this); }
  /** Bind the list products operation. */
  listProducts(): ListProductsOperation { return new ListProductsOperation(this); }
  /** Bind the get product operation. */
  getProduct(): GetProductOperation { return new GetProductOperation(this); }
  /** Bind the create product operation. */
  createProduct(): CreateProductOperation { return new CreateProductOperation(this); }
  /** Bind the update product operation. */
  updateProduct(): UpdateProductOperation { return new UpdateProductOperation(this); }
  /** Bind the delete product operation. */
  deleteProduct(): DeleteProductOperation { return new DeleteProductOperation(this); }
  /** Bind the delete order operation. */
  deleteOrder(): DeleteOrderOperation { return new DeleteOrderOperation(this); }
  /** Send one authenticated GET and classify its status before reading the body. */
  async exchange(call: Call, operation: string, path: string, query = ''): Promise<WooCommerceExchange> {
    const authorization = await this.authorize(call);
    if (!authorization) return this.branchFailure(operation, 'defect', 'AUTHENTICATION', 'WooCommerce credentials are unavailable');
    const { response, error } = await this.request(call, 'GET', path + (query ? `?${query}` : ''), authorization);
    if (response.status === 0) return { retry: true, failure: this.failure(operation, 'AVAILABILITY', 'provider read failed'), retryAfterMs: 0 };
    const classified = this.classifyStatus(operation, response.status, response.headers);
    if (classified) return classified;
    if (error === 'tooLarge') return this.branchFailure(operation, 'invalidResponse', 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit');
    if (error) return { retry: true, failure: this.failure(operation, 'AVAILABILITY', 'provider response was interrupted'), retryAfterMs: 0 };
    return { response };
  }

  /** Resolve the Basic API authorization header for one provider attempt. */
  async authorize(call: Call): Promise<string | undefined> {
    try {
      const { consumerKey, consumerSecret } = await this.credentials.resolve(call, call.context.cancellationSignal);
      if (!(consumerKey instanceof SecretString) || !(consumerSecret instanceof SecretString)) return undefined;
      const key = consumerKey.reveal();
      const secret = consumerSecret.reveal();
      if (!isHeaderSafeCredential(key) || !isHeaderSafeCredential(secret)) return undefined;
      return `Basic ${Buffer.from(`${key}:${secret}`, 'utf8').toString('base64')}`;
    } catch { return undefined; }
  }

  /** Send one bounded authenticated request using the operation's cancellation signal. */
  async request(call: Call, method: string, path: string, authorization: string, body?: Uint8Array,
    signal = call.context.cancellationSignal, includeAccept = true): Promise<AuthorizedExchange> {
    const request: ProviderRequest = {
      url: `${this.baseURL}${path}`, method,
      headers: { ...(includeAccept ? { Accept: 'application/json' } : {}), Authorization: authorization,
        ...(body ? { 'Content-Type': 'application/json' } : {}) },
      ...(body ? { body } : {}),
      timeoutMs: this.timeoutMs, maxResponseBytes: this.maxResponseBytes, addressPolicy: 'privateNetworkHTTP', signal,
    };
    try {
      const response = await this.send(request);
      const retryAfterMs = this.retryAfter(response.headers);
      if (response.body.length > this.maxResponseBytes) {
        return { response: { ...response, body: new Uint8Array() }, retryAfterMs, error: 'tooLarge' };
      }
      return { response, retryAfterMs };
    } catch (error) {
      if (error instanceof BodyTooLargeError || error instanceof ProviderTransportError || error instanceof ProviderStalledError) {
        if (error.status !== undefined) {
          const response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
          return { response, retryAfterMs: this.retryAfter(response.headers),
            error: error instanceof BodyTooLargeError ? 'tooLarge' : 'interrupted' };
        }
      }
      return { response: missingResponse, retryAfterMs: 0, error: 'request' };
    }
  }

  private retryAfter(headers: ProviderResponse['headers']): number {
    const header = Object.entries(headers).find(([name]) => name.toLowerCase() === 'retry-after')?.[1];
    return parseRetryAfter(Array.isArray(header) ? header[0] ?? '' : header ?? '', this.now());
  }

  private classifyStatus(operation: string, status: number, headers: ProviderResponse['headers']): WooCommerceExchange | undefined {
    if (status === 429 || status === 408 || status >= 500) {
      return { retry: true, failure: this.failure(operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', status === 429 ? 'provider rate limited the read' : 'provider read is temporarily unavailable'), retryAfterMs: this.retryAfter(headers) };
    }
    if (status === 404) return this.branchFailure(operation, 'notFound', 'PROVIDER_REJECTION', 'resource was not found');
    if (status === 401) return this.branchFailure(operation, 'providerRejected', 'AUTHENTICATION', 'provider rejected credentials');
    if (status === 403) return this.branchFailure(operation, 'providerRejected', 'AUTHORIZATION', 'provider denied access');
    if (status !== 200) return this.branchFailure(operation, 'providerRejected', 'PROVIDER_REJECTION', `provider rejected read with HTTP ${status}`);
    return undefined;
  }

  private branchFailure(operation: string, branch: 'defect' | 'notFound' | 'providerRejected' | 'invalidResponse', kind: Failure['kind'], message: string): WooCommerceExchange {
    return { branch, failure: this.failure(operation, kind, message) };
  }
  private failure(operation: string, kind: Failure['kind'], message: string): Failure { return { kind, provider: 'woocommerce', operation, message }; }
}
