// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, type Call, type CredentialProvider, type Failure } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import type { Config, Credentials } from './generated/models.js';
import { CountOrdersOperation, GetOrderOperation, GetProductOperation, ListOrdersOperation, ListProductsOperation } from './operations.js';
import { CreateOrderOperation, CreateProductOperation, DeleteOrderOperation, DeleteProductOperation, UpdateOrderOperation, UpdateProductOperation } from './writes.js';

/** Injectable HTTP sender for provider replay. */
export type ShopifyRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;

/** Transport dependency for deterministic tests. */
export interface ShopifyClientOptions {
  /** Override the default bounded HTTP sender. */
  send?: ShopifyRequestSender;
}

/** One classified provider exchange. */
export interface ShopifyExchangeFailure {
  /** Retry or a manifest branch. */
  branch: 'retry' | 'notFound' | 'providerRejected' | 'invalidResponse' | 'defect';
  /** Secret-safe failure. */
  failure: Failure;
  /** Provider delay in milliseconds. */
  retryAfterMs: number;
}

/** Bounded successful body or classified failure. */
export type ShopifyExchangeResult = { body: Uint8Array; headers: ProviderResponse["headers"] } | { outcome: ShopifyExchangeFailure };

/** Bounded exchange for reads, writes, and creation read-back. */
export interface ShopifyExchange extends ProviderResponse {
  /** Delay derived from Retry-After. */
  retryAfterMs: number;
  /** Why a complete response could not be read. */
  error?: 'auth' | 'transport' | 'tooLarge';
}

const emptyExchange = { status: 0, headers: {}, body: new Uint8Array(), retryAfterMs: 0 };

/** Validated Shopify order and product client with call-time credential resolution. */
export class ShopifyClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: ShopifyRequestSender;

  /** Validate one shop connection without contacting Shopify. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: ShopifyClientOptions = {}) {
    if (!credentials) throw new TypeError('Shopify credential source is required');
    if (!/^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/.test(config.shopSubdomain)) throw new TypeError('shopSubdomain must contain lowercase letters, digits, or internal hyphens');
    this.baseURL = `https://${config.shopSubdomain}.myshopify.com/admin/api/2026-10`;
    this.timeoutMs = config.timeoutMs ?? 15_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('timeout must be positive');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('maxResponseBytes must be positive');
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind one order lookup. */
  getOrder(): GetOrderOperation { return new GetOrderOperation(this); }
  /** Bind one order page lookup. */
  listOrders(): ListOrdersOperation { return new ListOrdersOperation(this); }

  /** Bind one order count operation. */
  countOrders(): CountOrdersOperation { return new CountOrdersOperation(this); }
  /** Bind one product lookup. */
  getProduct(): GetProductOperation { return new GetProductOperation(this); }
  /** Bind one product page lookup. */
  listProducts(): ListProductsOperation { return new ListProductsOperation(this); }
  /** Bind order creation. */
  createOrder(): CreateOrderOperation { return new CreateOrderOperation(this); }
  /** Bind product creation. */
  createProduct(): CreateProductOperation { return new CreateProductOperation(this); }
  /** Bind an order update. */
  updateOrder(): UpdateOrderOperation { return new UpdateOrderOperation(this); }
  /** Bind a product update. */
  updateProduct(): UpdateProductOperation { return new UpdateProductOperation(this); }
  /** Bind order deletion. */
  deleteOrder(): DeleteOrderOperation { return new DeleteOrderOperation(this); }
  /** Bind product deletion. */
  deleteProduct(): DeleteProductOperation { return new DeleteProductOperation(this); }

  /** Send one Shopify read and apply Go's status classification. */
  async read(call: Call, operation: string, path: string, query?: URLSearchParams): Promise<ShopifyExchangeResult> {
    const response = await this.exchange(call, 'GET', path + (query?.size ? `?${query.toString()}` : ''));
    if (response.error === 'auth') {
      return { outcome: this.failure('defect', operation, 'AUTHENTICATION', 'Shopify credentials are unavailable') };
    }
    if (response.error === 'transport' && response.status === 0) {
      return { outcome: this.failure('retry', operation, 'AVAILABILITY', 'provider read failed') };
    }
    const statusFailure = response.status ? this.classifyStatus(operation, response.status, response.headers) : null;
    if (statusFailure) return { outcome: statusFailure };
    if (response.error === 'tooLarge') {
      return { outcome: this.failure('invalidResponse', operation, 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit') };
    }
    if (response.error === 'transport') {
      return { outcome: this.failure('retry', operation, 'AVAILABILITY', 'provider response was interrupted') };
    }
    return { body: response.body, headers: response.headers };
  }

  /** Resolve credentials and execute one bounded provider request. */
  async exchange(call: Call, method: string, path: string, body?: Uint8Array,
                 signal = call.context.cancellationSignal): Promise<ShopifyExchange> {
    let token: string;
    try {
      const credentials = await this.credentials.resolve(call, signal);
      if (!(credentials.accessToken instanceof SecretString)) throw new TypeError('invalid token');
      token = credentials.accessToken.reveal();
      if (!token || !isHeaderSafeCredential(token)) throw new TypeError('invalid token');
    } catch {
      return { ...emptyExchange, error: 'auth' };
    }
    const headers = { Accept: 'application/json', 'X-Shopify-Access-Token': token,
      ...(body ? { 'Content-Type': 'application/json' } : {}) };
    try {
      const response = await this.send({ url: this.baseURL + path, method, headers,
        ...(body ? { body } : {}), maxResponseBytes: this.maxResponseBytes,
        addressPolicy: 'publicHTTPS', timeoutMs: this.timeoutMs, signal });
      return { ...response, retryAfterMs: retryDelay(response.headers) };
    } catch (error) {
      if (error instanceof BodyTooLargeError) {
        return { ...emptyExchange, error: 'tooLarge', status: error.status ?? 0, headers: error.headers ?? {},
          retryAfterMs: retryDelay(error.headers ?? {}) };
      }
      if (error instanceof ProviderTransportError || error instanceof ProviderStalledError) {
        return { ...emptyExchange, error: 'transport', status: error.status ?? 0, headers: error.headers ?? {},
          retryAfterMs: retryDelay(error.headers ?? {}) };
      }
      return { ...emptyExchange, error: 'transport' };
    }
  }

  private classifyStatus(operation: string, status: number, headers: ProviderResponse['headers']): ShopifyExchangeFailure | null {
    const delay = retryDelay(headers);
    if (status === 429) return this.failure('retry', operation, 'RATE_LIMIT', 'provider rate limited the read', delay);
    if (status === 408 || status >= 500) return this.failure('retry', operation, 'AVAILABILITY', 'provider read is temporarily unavailable', delay);
    if (status === 404) return this.failure('notFound', operation, 'PROVIDER_REJECTION', 'resource was not found');
    if (status === 401) return this.failure('providerRejected', operation, 'AUTHENTICATION', 'provider rejected credentials');
    if (status === 403) return this.failure('providerRejected', operation, 'AUTHORIZATION', 'provider denied access');
    if (status !== 200) return this.failure('providerRejected', operation, 'PROVIDER_REJECTION', `provider rejected read with HTTP ${status}`);
    return null;
  }

  private failure(branch: ShopifyExchangeFailure['branch'], operation: string, kind: Failure['kind'], message: string, retryAfterMs = 0): ShopifyExchangeFailure {
    return { branch, failure: { kind, provider: 'shopify', operation, message }, retryAfterMs };
  }
}


function retryDelay(headers: ProviderResponse['headers']): number {
  const retryAfter = headers['retry-after'];
  return parseRetryAfter(Array.isArray(retryAfter) ? retryAfter[0] ?? '' : retryAfter ?? '');
}
