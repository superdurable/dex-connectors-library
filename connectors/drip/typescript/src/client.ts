// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { GetSubscriberDefinition, ListAccountsDefinition } from './generated/definitions.js';
import type { AccountMetadata, AccountsList, Config, Credentials, GetSubscriberInput, ListAccountsInput, SubscriberMetadata } from './generated/models.js';

import { ListCampaignsOperation, GetCampaignOperation, ActivateCampaignOperation, PauseCampaignOperation, ListCampaignSubscribersOperation, ListSubscriberCampaignSubscriptionsOperation, SubscribeToCampaignOperation, RemoveSubscriberFromCampaignOperation, UnsubscribeSubscriberFromAllOperation, ListSubscribersOperation, UpsertSubscriberOperation, DeleteSubscriberOperation, decodeSubscriber, isValidID, isValidSubscriber, subscriberPath } from './operations.js';

const emptyAccounts = (): AccountsList => ({ accounts: [] });
const emptySubscriber = (): SubscriberMetadata => ({ id: '', email: '', firstName: '', lastName: '', status: '' });
const userAgent = 'Dex Connector (https://superdurable.io)';

/** Optional transport dependency for provider tests and local Dex examples. */
export interface DripClientOptions {
  /** One bounded provider request sender. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface ProviderOutcome {
  body?: Uint8Array;
  branch?: string;
  failure?: Failure;
  retry?: boolean;
  retryAfterMs?: number;
}

/** Bounded Drip response or a classified transport failure. */
export interface Exchange {
  /** HTTP status, or zero before a response arrives. */
  status: number;
  /** Bounded bytes. */
  body: Uint8Array;
  /** Suggested provider delay in milliseconds. */
  retryAfterMs: number;
  /** Reason the exchange could not finish. */
  error?: 'credential' | 'request' | 'tooLarge' | 'interrupted';
}
const emptyExchange = { status: 0, body: new Uint8Array(), retryAfterMs: 0 };

/** Authenticated Drip API v2 client with call-time API token resolution. */
export class DripClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate account configuration without contacting Drip. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: DripClientOptions = {}) {
    if (!credentials) throw new TypeError('Drip credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://api.getdrip.com/v2');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('Drip timeout is invalid');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Drip response limit is invalid');
    this.sendRequest = options.send ?? sendProviderRequest;
  }

  /** Bind the account discovery Query. */ listAccounts(): ListAccountsOperation { return new ListAccountsOperation(this); }
  /** Bind the subscriber metadata Query. */ getSubscriber(): GetSubscriberOperation { return new GetSubscriberOperation(this); }

  /** Bind the list campaigns operation. */
  listCampaigns(): ListCampaignsOperation { return new ListCampaignsOperation(this); }
  /** Bind the get campaign operation. */
  getCampaign(): GetCampaignOperation { return new GetCampaignOperation(this); }
  /** Bind the activate campaign operation. */
  activateCampaign(): ActivateCampaignOperation { return new ActivateCampaignOperation(this); }
  /** Bind the pause campaign operation. */
  pauseCampaign(): PauseCampaignOperation { return new PauseCampaignOperation(this); }
  /** Bind the list campaign subscribers operation. */
  listCampaignSubscribers(): ListCampaignSubscribersOperation { return new ListCampaignSubscribersOperation(this); }
  /** Bind the list subscriber campaign subscriptions operation. */
  listSubscriberCampaignSubscriptions(): ListSubscriberCampaignSubscriptionsOperation { return new ListSubscriberCampaignSubscriptionsOperation(this); }
  /** Bind the subscribe to campaign operation. */
  subscribeToCampaign(): SubscribeToCampaignOperation { return new SubscribeToCampaignOperation(this); }
  /** Bind the remove subscriber from campaign operation. */
  removeSubscriberFromCampaign(): RemoveSubscriberFromCampaignOperation { return new RemoveSubscriberFromCampaignOperation(this); }
  /** Bind the unsubscribe subscriber from all operation. */
  unsubscribeSubscriberFromAll(): UnsubscribeSubscriberFromAllOperation { return new UnsubscribeSubscriberFromAllOperation(this); }
  /** Bind the list subscribers operation. */
  listSubscribers(): ListSubscribersOperation { return new ListSubscribersOperation(this); }
  /** Bind the upsert subscriber operation. */
  upsertSubscriber(): UpsertSubscriberOperation { return new UpsertSubscriberOperation(this); }
  /** Bind the delete subscriber operation. */
  deleteSubscriber(): DeleteSubscriberOperation { return new DeleteSubscriberOperation(this); }
  /** Send one read and classify transport, HTTP, and response-size outcomes. */
  async exchange(call: Call, operation: string, path: string, hasNotFound: boolean): Promise<ProviderOutcome> {
    const response = await this.send(call, 'GET', path);
    const { status, retryAfterMs, error } = response;
    if (error === 'credential') return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid') };
    if (error === 'request') return { retry: true, failure: failure(operation, 'TRANSPORT', 'Drip request failed') };
    if (status === 429) return { retry: true, retryAfterMs, failure: failure(operation, 'RATE_LIMIT', 'Drip rate limited the request') };
    if (status === 408 || status >= 500) return { retry: true, retryAfterMs, failure: failure(operation, 'AVAILABILITY', 'Drip is temporarily unavailable') };
    if (status === 404 && hasNotFound) return { branch: 'notFound', failure: failure(operation, 'NOT_FOUND', 'Drip did not find the resource') };
    if (status !== 200) return { branch: 'providerRejected', failure: failure(operation, 'PROVIDER_REJECTION', `Drip rejected HTTP ${status}`) };
    if (error === 'tooLarge') return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'Drip response exceeded the configured limit') };
    if (error) return { retry: true, failure: failure(operation, 'TRANSPORT', 'Drip response was interrupted') };
    return { body: response.body };
  }

  /** Resolve credentials and send one bounded provider request. */
  async send(call: Call, method: string, path: string, payload?: Record<string, unknown>,
    signal = call.context.cancellationSignal): Promise<Exchange> {
    let apiKey: string;
    try {
      const resolved = await this.credentials.resolve(call, signal);
      apiKey = resolved.apiKey instanceof SecretString ? resolved.apiKey.reveal() : '';
    } catch { return { ...emptyExchange, error: 'credential' }; }
    if (!apiKey || !isHeaderSafeCredential(apiKey)) return { ...emptyExchange, error: 'credential' };
    const request: ProviderRequest = {
      url: `${this.baseUrl}${path}`, method,
      headers: { Accept: 'application/json', Authorization: `Basic ${Buffer.from(`${apiKey}:`, 'utf8').toString('base64')}`,
        'User-Agent': userAgent, ...(payload ? { 'Content-Type': 'application/json' } : {}) },
      ...(payload ? { body: Buffer.from(JSON.stringify(payload)) } : {}),
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseUrl.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP', signal,
    };
    try {
      const response = await this.sendRequest(request);
      const retryAfterMs = readRetryAfter(response.headers);
      if (response.body.length > this.maxResponseBytes) {
        return { ...emptyExchange, status: response.status, retryAfterMs, error: 'tooLarge' };
      }
      return { status: response.status, body: response.body, retryAfterMs };
    } catch (error) {
      if (error instanceof BodyTooLargeError) {
        return { ...emptyExchange, status: error.status ?? 0,
          retryAfterMs: readRetryAfter(error.headers ?? {}), error: 'tooLarge' };
      }
      if ((error instanceof ProviderTransportError || error instanceof ProviderStalledError) && error.status !== undefined) {
        return { ...emptyExchange, status: error.status, retryAfterMs: readRetryAfter(error.headers ?? {}), error: 'interrupted' };
      }
      return { ...emptyExchange, error: 'request' };
    }
  }

}

/** List Drip account IDs and names without private settings. */
export class ListAccountsOperation implements Query<ListAccountsInput, AccountsList> {
  /** Bind the provider client. */ constructor(private readonly client: DripClient) {}
  /** Return the manifest-generated operation definition. */ definition(): QueryDefinition { return ListAccountsDefinition; }
  /** Read accessible account identities. */
  async invoke(call: Call, input: ListAccountsInput): Promise<QueryAttempt<AccountsList>> {
    if (!input || typeof input !== 'object') return terminal('listAccounts', 'defect', 'VALIDATION', 'account list input is invalid', emptyAccounts());
    const result = await this.client.exchange(call, 'listAccounts', '/accounts', false);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyAccounts(), {}, result.failure);
    const document = parseJSON(result.body!);
    if (!isObject(document) || !Array.isArray(document.accounts)) return invalid('listAccounts', emptyAccounts());
    const accounts: AccountMetadata[] = [];
    for (const item of document.accounts) {
      if (!isObject(item) || typeof item.id !== 'string' || !item.id || typeof item.name !== 'string' || !item.name) return invalid('listAccounts', emptyAccounts());
      accounts.push({ id: item.id, name: item.name });
    }
    return newQueryBranch('listed', { accounts });
  }
}

/** Read one subscriber's identity and status without custom fields. */
export class GetSubscriberOperation implements Query<GetSubscriberInput, SubscriberMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: DripClient) {}
  /** Return the manifest-generated operation definition. */ definition(): QueryDefinition { return GetSubscriberDefinition; }
  /** Validate identifiers and read the selected subscriber. */
  async invoke(call: Call, input: GetSubscriberInput): Promise<QueryAttempt<SubscriberMetadata>> {
    if (!input || !isValidID(input.accountId) || !isValidSubscriber(input.subscriberIdOrEmail)) {
      return terminal('getSubscriber', 'defect', 'VALIDATION', 'account ID or subscriber identifier is invalid', emptySubscriber());
    }
    const path = subscriberPath(input.accountId, input.subscriberIdOrEmail);
    const result = await this.client.exchange(call, 'getSubscriber', path, true);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptySubscriber(), {}, result.failure);
    try { return newQueryBranch('found', decodeSubscriber(result.body!)); }
    catch { return invalid('getSubscriber', emptySubscriber()); }
  }
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider: 'drip', operation, kind, message }; }
function terminal<Output>(operation: string, branch: string, kind: Failure['kind'], message: string, empty: Output): QueryAttempt<Output> { return newQueryBranch(branch, empty, {}, failure(operation, kind, message)); }
function invalid<Output>(operation: string, empty: Output): QueryAttempt<Output> { return terminal(operation, 'invalidResponse', 'PROTOCOL', 'Drip returned invalid JSON', empty); }
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function parseJSON(body: Uint8Array): unknown { try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; } }
function readRetryAfter(headers: ProviderResponse['headers']): number {
  const value = Object.entries(headers).find(([name]) => name.toLowerCase() === 'retry-after')?.[1];
  return parseRetryAfter(headerValue(value));
}
function headerValue(value: string | string[] | undefined): string { return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }
