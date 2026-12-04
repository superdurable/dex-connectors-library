// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, ProviderStalledError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ListProfilesOperation, GetProfileOperation, GetBalanceOperation, CreateBalanceOperation, ListBalancesOperation, ListAvailableBalanceCurrenciesOperation, ListPayinCurrenciesOperation, ListRecipientsOperation, GetExchangeRatesOperation, CreateQuoteOperation, GetQuoteOperation, CreateTransferOperation, CancelTransferOperation } from './management.js';
import { GetTransferDefinition } from './generated/definitions.js';
import type { Config, Credentials, TransferStatus, GetTransferInput } from './generated/models.js';

const defaultBaseURL = 'https://api.wise.com/2026Q4';
const emptyTransfer = (): TransferStatus => ({ id: '', status: '', sourceCurrency: '' });

/** Injectable provider sender for tests and local applications. */
export interface WiseClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

/** Bounded result of one Wise API request. */
export interface Exchange {
  /** HTTP status, or zero when no headers arrived. */ status: number;
  /** Complete response body. */ body: Uint8Array;
  /** Retry-After header in milliseconds. */ retryAfterMs: number;
  /** Local request or response failure. */ error?: 'credential' | 'request' | 'tooLarge' | 'interrupted';
}

/** Authenticated Wise REST API client for profiles, balances, quotes, and transfers. */
export class WiseClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate provider configuration without contacting Wise. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: WiseClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Wise configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL).replace(/\/$/, '');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Wise request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the getTransfer Query. */ getTransfer(): GetTransferOperation { return new GetTransferOperation(this); }

  /** List accessible profile IDs and types without personal details. */
  listProfiles(): ListProfilesOperation { return new ListProfilesOperation(this); }

  /** Get a profile ID and type without personal details. */
  getProfile(): GetProfileOperation { return new GetProfileOperation(this); }

  /** Get one balance without bank account details. */
  getBalance(): GetBalanceOperation { return new GetBalanceOperation(this); }

  /** Open a standard or savings balance with Wise idempotency. */
  createBalance(): CreateBalanceOperation { return new CreateBalanceOperation(this); }

  /** List balance IDs, currencies, types, and available amounts. */
  listBalances(): ListBalancesOperation { return new ListBalancesOperation(this); }

  /** List currencies available for Wise balance accounts. */
  listAvailableBalanceCurrencies(): ListAvailableBalanceCurrenciesOperation { return new ListAvailableBalanceCurrenciesOperation(this); }

  /** List balance currencies with bank account details support. */
  listPayinCurrencies(): ListPayinCurrenciesOperation { return new ListPayinCurrenciesOperation(this); }

  /** List recipient IDs and currencies without bank details. */
  listRecipients(): ListRecipientsOperation { return new ListRecipientsOperation(this); }

  /** Get the current rates for a currency pair. */
  getExchangeRates(): GetExchangeRatesOperation { return new GetExchangeRatesOperation(this); }

  /** Create a profile quote for one currency pair and amount. */
  createQuote(): CreateQuoteOperation { return new CreateQuoteOperation(this); }

  /** Get an authenticated quote without account details. */
  getQuote(): GetQuoteOperation { return new GetQuoteOperation(this); }

  /** Create an unfunded transfer using a stable customer transaction ID. */
  createTransfer(): CreateTransferOperation { return new CreateTransferOperation(this); }

  /** Cancel an unfunded transfer when Wise permits cancellation. */
  cancelTransfer(): CancelTransferOperation { return new CancelTransferOperation(this); }

  /** Resolve the API token and send one bounded transfer lookup. */
  async get(call: Call, transferID: string): Promise<Exchange> {
    return this.request(call, 'GET', '/transfers/' + encodeURIComponent(transferID));
  }

  /** Resolve the API token and send a bounded Wise request. */
  async request(call: Call, method: string, path: string, body?: string, headers?: Record<string, string>,
    signal = call.context.cancellationSignal): Promise<Exchange> {
    let apiToken: string;
    try {
      const credentials = await this.credentials.resolve(call, signal);
      apiToken = credentials.apiToken instanceof SecretString ? credentials.apiToken.reveal() : '';
    } catch { return emptyExchange('credential'); }
    if (!apiToken || !isHeaderSafeCredential(apiToken)) return emptyExchange('credential');
    const request: ProviderRequest = {
      url: this.baseURL + path, method,
      headers: { Accept: 'application/json', Authorization: `Bearer ${apiToken}`, ...headers,
        ...(body === undefined ? {} : { 'Content-Type': 'application/json' }) },
      ...(body === undefined ? {} : { body: Buffer.from(body) }),
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal,
    };
    let response: ProviderResponse;
    let isTooLarge = false;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        isTooLarge = true;
      } else if ((error instanceof ProviderTransportError || error instanceof ProviderStalledError) && error.status !== undefined) {
        return { status: error.status, body: new Uint8Array(), retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after')), error: 'interrupted' };
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Read one transfer's ID, status, and source currency. */
export class GetTransferOperation implements Query<GetTransferInput, TransferStatus> {
  /** Bind the provider client. */ constructor(private readonly client: WiseClient) {}
  /** Return the generated Query transfer. */ definition(): QueryDefinition { return GetTransferDefinition; }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(call: Call, input: GetTransferInput): Promise<QueryAttempt<TransferStatus>> {
    if (!isValidTransferID(input?.transferId))
      return terminal('defect', 'VALIDATION', 'transfer ID must be a positive decimal integer');
    const exchange = await this.client.get(call, input.transferId);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Wise credentials are unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'Wise request failed');
    if (exchange.status === 429) return retry('RATE_LIMIT', 'Wise rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'Wise is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status === 404) return terminal('notFound', 'NOT_FOUND', 'Wise did not expose the transfer');
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `Wise rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Wise response exceeded the configured limit');
    if (exchange.error === 'interrupted') return retry('TRANSPORT', 'Wise response was interrupted');
    const transferStatus = decodeTransfer(exchange.body, input.transferId);
    if (!transferStatus) return terminal('invalidResponse', 'PROTOCOL', 'Wise returned invalid transfer JSON');
    return newQueryBranch('found', transferStatus);
  }
}

/** Check a positive Wise input ID within the supported decimal range. */
export function isValidTransferID(value: unknown): value is string {
  return typeof value === 'string' && /^[1-9][0-9]{0,18}(?![\s\S])/.test(value) && BigInt(value) <= 9007199254740991n;
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'wise', operation: 'getTransfer', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<TransferStatus> { return newQueryBranch(branch, emptyTransfer(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<TransferStatus> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function decodeTransfer(body: Uint8Array, transferID: string): TransferStatus | undefined {
  let raw: unknown;
  try { raw = JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; }
  if (!isObject(raw)) return undefined;
  if (typeof raw.id !== 'number' || !Number.isSafeInteger(raw.id) || String(raw.id) !== transferID ||
    typeof raw.status !== 'string' || !raw.status.trim() ||
    typeof raw.sourceCurrency !== 'string' || raw.sourceCurrency.length !== 3) return undefined;
  return { id: transferID, status: raw.status, sourceCurrency: raw.sourceCurrency };
}
