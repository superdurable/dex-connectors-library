// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, ProviderStalledError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ListCampaignsOperation, GetCampaignSummaryOperation, CreateDraftCampaignOperation, SendCampaignOperation, SendCampaignPreviewOperation, UnscheduleCampaignOperation, DeleteCampaignOperation, ListSegmentsOperation, GetSegmentOperation, CreateSegmentOperation, UpdateSegmentOperation, DeleteSegmentOperation, GetListOperation, CreateListOperation, UpdateListOperation, DeleteListOperation, ListSubscribersOperation, ListSubscriberListsOperation, GetSubscriberOperation, UpsertSubscriberOperation, UpdateSubscriberOperation, DeleteSubscriberOperation, UnsubscribeSubscriberOperation } from './management.js';
import { ListClientsDefinition } from './generated/definitions.js';
import type { ClientMetadata, ClientsList, Config, Credentials, ListClientsInput } from './generated/models.js';

const emptyClients = (): ClientsList => ({ clients: [] });

/** Optional transport dependency for provider tests and local Dex examples. */
export interface CampaignMonitorClientOptions {
  /** One bounded provider request sender. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface ProviderOutcome {
  body?: Uint8Array;
  branch?: string;
  failure?: Failure;
  retry?: boolean;
  retryAfterMs?: number;
}

/** Bounded HTTP result with status retained after headers arrive. */
export interface CampaignMonitorExchange {
  /** HTTP status, or zero if the request did not receive headers. */ status: number;
  /** Complete raw body when available. */ body: Uint8Array;
  /** Delay requested by the provider in milliseconds. */ retryAfterMs: number;
  /** Request or response failure. */ error?: 'credential' | 'request' | 'tooLarge' | 'interrupted';
}

/** Authenticated Campaign Monitor API v3.3 client with call-time API key resolution. */
export class CampaignMonitorClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate account configuration without contacting Campaign Monitor. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: CampaignMonitorClientOptions = {}) {
    if (!credentials) throw new TypeError('Campaign Monitor credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://api.createsend.com/api/v3.3');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('Campaign Monitor timeout is invalid');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Campaign Monitor response limit is invalid');
    this.sendRequest = options.send ?? sendProviderRequest;
  }

  /** Bind the client discovery Query. */ listClients(): ListClientsOperation { return new ListClientsOperation(this); }

  /** List draft, scheduled, or sent campaigns for one client. */
  listCampaigns(): ListCampaignsOperation { return new ListCampaignsOperation(this); }

  /** Read sent campaign result counts. */
  getCampaignSummary(): GetCampaignSummaryOperation { return new GetCampaignSummaryOperation(this); }

  /** Create a draft campaign with hosted HTML and selected recipients. */
  createDraftCampaign(): CreateDraftCampaignOperation { return new CreateDraftCampaignOperation(this); }

  /** Send or schedule an existing draft campaign in the client's timezone. */
  sendCampaign(): SendCampaignOperation { return new SendCampaignOperation(this); }

  /** Send a draft campaign preview to selected addresses. */
  sendCampaignPreview(): SendCampaignPreviewOperation { return new SendCampaignPreviewOperation(this); }

  /** Move a scheduled campaign back to drafts. */
  unscheduleCampaign(): UnscheduleCampaignOperation { return new UnscheduleCampaignOperation(this); }

  /** Delete a campaign by ID. */
  deleteCampaign(): DeleteCampaignOperation { return new DeleteCampaignOperation(this); }

  /** List segment IDs and names for one subscriber list. */
  listSegments(): ListSegmentsOperation { return new ListSegmentsOperation(this); }

  /** Read a segment's title, list, rules, and active count. */
  getSegment(): GetSegmentOperation { return new GetSegmentOperation(this); }

  /** Create a segment with optional rule groups. */
  createSegment(): CreateSegmentOperation { return new CreateSegmentOperation(this); }

  /** Replace a segment's title and optionally its complete rule groups. */
  updateSegment(): UpdateSegmentOperation { return new UpdateSegmentOperation(this); }

  /** Delete one segment by ID. */
  deleteSegment(): DeleteSegmentOperation { return new DeleteSegmentOperation(this); }

  /** Read one subscriber list's settings. */
  getList(): GetListOperation { return new GetListOperation(this); }

  /** Create a subscriber list for one client. */
  createList(): CreateListOperation { return new CreateListOperation(this); }

  /** Replace one list's basic settings without suppression-list scrubbing. */
  updateList(): UpdateListOperation { return new UpdateListOperation(this); }

  /** Delete one subscriber list by ID. */
  deleteList(): DeleteListOperation { return new DeleteListOperation(this); }

  /** List one page of subscribers in a selected list state. */
  listSubscribers(): ListSubscribersOperation { return new ListSubscribersOperation(this); }

  /** List subscriber list IDs and names for one client. */
  listSubscriberLists(): ListSubscriberListsOperation { return new ListSubscriberListsOperation(this); }

  /** Read one subscriber's email, name, and state. */
  getSubscriber(): GetSubscriberOperation { return new GetSubscriberOperation(this); }

  /** Add a subscriber or replace the existing subscriber's name. */
  upsertSubscriber(): UpsertSubscriberOperation { return new UpsertSubscriberOperation(this); }

  /** Replace one existing subscriber's name without resubscribing. */
  updateSubscriber(): UpdateSubscriberOperation { return new UpdateSubscriberOperation(this); }

  /** Mark one active subscriber deleted in a list. */
  deleteSubscriber(): DeleteSubscriberOperation { return new DeleteSubscriberOperation(this); }

  /** Unsubscribe one active subscriber and apply the list's suppression policy. */
  unsubscribeSubscriber(): UnsubscribeSubscriberOperation { return new UnsubscribeSubscriberOperation(this); }

  /** Send one read and classify transport, HTTP, and response-size outcomes. */
  async exchange(call: Call): Promise<ProviderOutcome> {
    const result = await this.request(call, 'GET', '/clients.json');
    if (result.error === 'credential') return { branch: 'defect', failure: failure('AUTHENTICATION', 'connection credentials are unavailable or invalid') };
    if (result.error === 'request') return { retry: true, failure: failure('TRANSPORT', 'Campaign Monitor request failed') };
    if (result.status === 429 || result.status === 408 || result.status >= 500)
      return { retry: true, retryAfterMs: result.retryAfterMs, failure: failure(result.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Campaign Monitor asked to retry the read') };
    if (result.status !== 200) return { branch: 'providerRejected', failure: failure('PROVIDER_REJECTION', `Campaign Monitor rejected HTTP ${result.status}`) };
    if (result.error === 'tooLarge') return { branch: 'invalidResponse', failure: failure('RESPONSE_TOO_LARGE', 'Campaign Monitor response exceeded the configured limit') };
    if (result.error) return { retry: true, failure: failure('TRANSPORT', 'Campaign Monitor response was interrupted') };
    return { body: result.body };
  }

  /** Resolve credentials and send one bounded provider request. */
  async request(call: Call, method: string, path: string, payload?: Record<string, unknown>,
    signal = call.context.cancellationSignal): Promise<CampaignMonitorExchange> {
    const empty = (error: NonNullable<CampaignMonitorExchange['error']>): CampaignMonitorExchange =>
      ({ status: 0, body: new Uint8Array(), retryAfterMs: 0, error });
    let apiKey: string;
    try {
      const resolved = await this.credentials.resolve(call, signal);
      apiKey = resolved.apiKey instanceof SecretString ? resolved.apiKey.reveal() : '';
    } catch { return empty('credential'); }
    if (!apiKey || !isHeaderSafeCredential(apiKey)) return empty('credential');
    try {
      const request: ProviderRequest = {
        url: this.baseUrl + path, method,
        headers: { Accept: 'application/json', Authorization: `Basic ${Buffer.from(`${apiKey}:`, 'utf8').toString('base64')}`,
          ...(payload === undefined ? {} : { 'Content-Type': 'application/json' }) },
        ...(payload === undefined ? {} : { body: Buffer.from(JSON.stringify(payload)) }),
        maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
        addressPolicy: this.baseUrl.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP', signal,
      };
      const response = await this.sendRequest(request);
      const retryAfterMs = providerRetryAfter(response.headers);
      if (response.body.length > this.maxResponseBytes)
        return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
      return { status: response.status, body: response.body, retryAfterMs };
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined)
        return { status: error.status, body: new Uint8Array(), retryAfterMs: providerRetryAfter(error.headers), error: 'tooLarge' };
      if ((error instanceof ProviderTransportError || error instanceof ProviderStalledError) && error.status !== undefined)
        return { status: error.status, body: new Uint8Array(), retryAfterMs: providerRetryAfter(error.headers), error: 'interrupted' };
      return empty('request');
    }
  }
}

/** Read client IDs and names without provider credentials or billing fields. */
export class ListClientsOperation implements Query<ListClientsInput, ClientsList> {
  /** Bind the provider client. */ constructor(private readonly client: CampaignMonitorClient) {}
  /** Return the manifest-generated operation definition. */ definition(): QueryDefinition { return ListClientsDefinition; }
  /** Read the account's accessible clients. */
  async invoke(call: Call, input: ListClientsInput): Promise<QueryAttempt<ClientsList>> {
    if (!input || typeof input !== 'object') return newQueryBranch('defect', emptyClients(), {}, failure('VALIDATION', 'client list input is invalid'));
    const result = await this.client.exchange(call);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyClients(), {}, result.failure);
    const document = parseJSON(result.body!);
    if (!Array.isArray(document)) return invalid();
    const clients: ClientMetadata[] = [];
    for (const item of document) {
      if (!isObject(item) || typeof item.ClientID !== 'string' || !item.ClientID || typeof item.Name !== 'string' || !item.Name) return invalid();
      clients.push({ id: item.ClientID, name: item.Name });
    }
    return newQueryBranch('listed', { clients });
  }
}

function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'campaignmonitor', operation: 'listClients', kind, message }; }
function invalid(): QueryAttempt<ClientsList> { return newQueryBranch('invalidResponse', emptyClients(), {}, failure('PROTOCOL', 'Campaign Monitor returned invalid JSON')); }
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function parseJSON(body: Uint8Array): unknown { try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; } }
function headerValue(value: string | string[] | undefined): string { return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }

function providerRetryAfter(headers: ProviderResponse['headers'] = {}): number {
  const value = Object.entries(headers).find(([name]) => name.toLowerCase() === 'retry-after')?.[1];
  return parseRetryAfter(headerValue(value));
}
