// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { ReauthorizationRequiredError, SecretString, newQueryBranch, newQueryRetry, resolveCredential, type Call, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { ManifestCredentialRefreshDriver } from '@superdurable/connectors-sdk/oauthtoken';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { GetLeadDefinition } from './generated/definitions.js';
import { Authorization, CredentialFields } from './generated/refresh.js';
import type { Config, CredentialSource, Credentials, GetLeadInput, LeadProfile } from './generated/models.js';

import * as management from './management.js';
import { decodeSignedInteger, parseJSONNumberTokens, type SignedInteger } from './generated/models.js';

const emptyProfile = (): LeadProfile => ({ id: 0, firstName: '', lastName: '' });

/** Injectable provider sender for tests and local applications. */
export interface MarketoClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

/** One bounded Marketo response or sanitized transport outcome. */
export interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'refresh' | 'request' | 'tooLarge' | 'read';
}

function subscriptionURL(value: string, suffix: string): string {
  const checked = validateBaseURL(value);
  const parsed = new URL(checked);
  const isSubscription = parsed.protocol === 'https:' && parsed.hostname.toLowerCase().endsWith('.mktorest.com');
  if (!isSubscription || parsed.pathname !== suffix || parsed.search || parsed.hash || parsed.username || parsed.password || parsed.port)
    throw new TypeError(`Marketo endpoint must end in ${suffix} on a subscription host`);
  return checked.replace(/\/$/, '');
}

/** Authenticated Marketo client for selected lead fields. */
export class MarketoClient {
  private readonly restEndpoint: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly refreshDriver: ManifestCredentialRefreshDriver<Credentials>;

  /** Validate subscription endpoints without contacting Marketo. */
  constructor(config: Config, private readonly credentials: CredentialSource, options: MarketoClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Marketo configuration and credentials are required');
    this.restEndpoint = subscriptionURL(config.restEndpoint, '/rest');
    const tokenEndpoint = subscriptionURL(config.tokenEndpoint, '/identity/oauth/token');
    if (new URL(this.restEndpoint).hostname !== new URL(tokenEndpoint).hostname)
      throw new TypeError('Marketo REST and Identity URLs must use the same subscription host');
    this.timeoutMs = config.timeoutMs ?? 15_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Marketo request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
    this.refreshDriver = new ManifestCredentialRefreshDriver<Credentials>({
      providerName: 'Adobe Marketo Engage', auth: Authorization, credentialFields: CredentialFields,
      settings: { tokenEndpoint: config.tokenEndpoint },
    });
  }

  /** Bind the getLead Query. */ getLead(): GetLeadOperation { return new GetLeadOperation(this); }

  /** Bind the getOpportunityByExternalID operation. */
  getOpportunityByExternalID(): management.GetOpportunityByExternalIDOperation { return new management.GetOpportunityByExternalIDOperation(this); }

  /** Bind the createOpportunity operation. */
  createOpportunity(): management.CreateOpportunityOperation { return new management.CreateOpportunityOperation(this); }

  /** Bind the upsertOpportunity operation. */
  upsertOpportunity(): management.UpsertOpportunityOperation { return new management.UpsertOpportunityOperation(this); }

  /** Bind the deleteOpportunity operation. */
  deleteOpportunity(): management.DeleteOpportunityOperation { return new management.DeleteOpportunityOperation(this); }

  /** Bind the getCompanyByExternalID operation. */
  getCompanyByExternalID(): management.GetCompanyByExternalIDOperation { return new management.GetCompanyByExternalIDOperation(this); }

  /** Bind the createCompany operation. */
  createCompany(): management.CreateCompanyOperation { return new management.CreateCompanyOperation(this); }

  /** Bind the upsertCompany operation. */
  upsertCompany(): management.UpsertCompanyOperation { return new management.UpsertCompanyOperation(this); }

  /** Bind the deleteCompany operation. */
  deleteCompany(): management.DeleteCompanyOperation { return new management.DeleteCompanyOperation(this); }

  /** Bind the getActivityPagingToken operation. */
  getActivityPagingToken(): management.GetActivityPagingTokenOperation { return new management.GetActivityPagingTokenOperation(this); }

  /** Bind the listActivityTypes operation. */
  listActivityTypes(): management.ListActivityTypesOperation { return new management.ListActivityTypesOperation(this); }

  /** Bind the listActivities operation. */
  listActivities(): management.ListActivitiesOperation { return new management.ListActivitiesOperation(this); }

  /** Bind the createLead operation. */
  createLead(): management.CreateLeadOperation { return new management.CreateLeadOperation(this); }

  /** Bind the upsertLeadByEmail operation. */
  upsertLeadByEmail(): management.UpsertLeadByEmailOperation { return new management.UpsertLeadByEmailOperation(this); }

  /** Bind the findLeadsByEmail operation. */
  findLeadsByEmail(): management.FindLeadsByEmailOperation { return new management.FindLeadsByEmailOperation(this); }

  /** Bind the updateLead operation. */
  updateLead(): management.UpdateLeadOperation { return new management.UpdateLeadOperation(this); }

  /** Resolve the token and perform one bounded lead lookup. */
  get(call: Call, leadID: SignedInteger): Promise<Exchange> {
    const query = new URLSearchParams({ fields: 'id,firstName,lastName' });
    return this.request(call, 'GET', `/v1/lead/${canonicalID(leadID)}.json?${query}`);
  }

  /** Resolve the token and send a bounded Marketo REST request. */
  async request(call: Call, method: string, path: string, payload?: object,
    signal = call.context.cancellationSignal): Promise<Exchange> {
    if (!path.startsWith('/v1/')) return emptyExchange('request');
    let token: string;
    try {
      const credentials = await resolveCredential(this.credentials, call, this.refreshDriver, call.context.cancellationSignal);
      token = credentials.accessToken instanceof SecretString ? credentials.accessToken.reveal() : '';
    } catch (error) { return emptyExchange(error instanceof ReauthorizationRequiredError ? 'credential' : 'refresh'); }
    if (!isHeaderSafeCredential(token)) return emptyExchange('credential');
    const request: ProviderRequest = {
      url: this.restEndpoint + path, method,
      headers: { Accept: 'application/json', Authorization: `Bearer ${token}`,
        ...(payload === undefined ? {} : { 'Content-Type': 'application/json' }) },
      ...(payload === undefined ? {} : { body: Buffer.from(JSON.stringify(payload)) }),
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: 'publicHTTPS',
      signal,
    };
    let response: ProviderResponse;
    let isTooLarge = false;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        isTooLarge = true;
      } else if (error instanceof ProviderTransportError && error.status !== undefined) {
        return { status: error.status, body: new Uint8Array(),
          retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after')), error: 'read' };
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Read one lead's ID and names from Marketo. */
export class GetLeadOperation implements Query<GetLeadInput, LeadProfile> {
  /** Bind one Marketo client. */ constructor(private readonly client: MarketoClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetLeadDefinition; }
  /** Classify lead lookup outcomes consistently with Go. */
  async invoke(call: Call, input: GetLeadInput): Promise<QueryAttempt<LeadProfile>> {
    if (!input || !positiveID(input.leadId))
      return terminal('defect', 'VALIDATION', 'Marketo lead ID must be positive');
    const exchange = await this.client.get(call, input.leadId);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Marketo connection needs authorization');
    if (exchange.error === 'request' || exchange.error === 'refresh') return retry('TRANSPORT', 'Marketo request failed');
    if (exchange.status === 429) return retry('RATE_LIMIT', 'Marketo rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'Marketo is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `Marketo rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Marketo response exceeded the configured limit');
    if (exchange.error === 'read') return retry('TRANSPORT', 'Marketo response was interrupted');
    const decoded = decodeLead(exchange.body, input.leadId);
    if (decoded.kind === 'found') return newQueryBranch('found', decoded.profile);
    if (decoded.kind === 'rateLimit') return retry('RATE_LIMIT', 'Marketo quota or concurrency limit was reached', exchange.retryAfterMs);
    if (decoded.kind === 'availability') return retry('AVAILABILITY', 'Marketo is temporarily unavailable', exchange.retryAfterMs);
    // The token expired between resolution and use; the next attempt resolves the credential again.
    if (decoded.kind === 'tokenExpired') return retry('AUTHENTICATION', 'Marketo access token expired', exchange.retryAfterMs);
    return terminal(decoded.kind, decoded.failure, 'Marketo lead lookup did not return a profile');
  }
}

type Decoded = { kind: 'found'; profile: LeadProfile } | { kind: 'rateLimit' } | { kind: 'availability' } | { kind: 'tokenExpired' } |{ kind: 'notFound' | 'providerRejected' | 'invalidResponse'; failure: Failure['kind'] };
function decodeLead(body: Uint8Array, requestedID: SignedInteger): Decoded {
  let raw: unknown;
  try { raw = parseJSONNumberTokens(new TextDecoder('utf-8', { fatal: true }).decode(body)); }
  catch { return { kind: 'invalidResponse', failure: 'PROTOCOL' }; }
  if (!isObject(raw) || typeof raw.success !== 'boolean') return { kind: 'invalidResponse', failure: 'PROTOCOL' };
  if (!raw.success) {
    if (!Array.isArray(raw.errors) || raw.errors.length === 0 || !isObject(raw.errors[0]) || typeof raw.errors[0].code !== 'string')
      return { kind: 'invalidResponse', failure: 'PROTOCOL' };
    const code = raw.errors[0].code;
    if (['606', '607', '615'].includes(code)) return { kind: 'rateLimit' };
    if (['604', '608', '611', '614', '500', '502'].includes(code)) return { kind: 'availability' };
    if (code === '702') return { kind: 'notFound', failure: 'NOT_FOUND' };
    if (code === '602') return { kind: 'tokenExpired' };
    return { kind: 'providerRejected', failure: code === '601' ? 'AUTHENTICATION' : 'PROVIDER_REJECTION' };
  }
  if (!Array.isArray(raw.result) || raw.result.length > 1) return { kind: 'invalidResponse', failure: 'PROTOCOL' };
  if (raw.result.length === 0) return { kind: 'notFound', failure: 'NOT_FOUND' };
  const lead: unknown = raw.result[0];
  if (!isObject(lead) || !positiveID(lead.id) || canonicalID(lead.id) !== canonicalID(requestedID) || !optionalString(lead.firstName) || !optionalString(lead.lastName))
    return { kind: 'invalidResponse', failure: 'PROTOCOL' };
  return { kind: 'found', profile: { id: requestedID, firstName: typeof lead.firstName === 'string' ? lead.firstName : '', lastName: typeof lead.lastName === 'string' ? lead.lastName : '' } };
}
function positiveID(value: unknown): value is SignedInteger {
  try { return BigInt(canonicalID(decodeSignedInteger(value))) > 0n; } catch { return false; }
}
function canonicalID(value: SignedInteger): string { return typeof value === 'number' ? String(value) : value.rawJSON; }
function optionalString(value: unknown): boolean { return value === undefined || value === null || typeof value === 'string'; }
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'adobe-marketo', operation: 'getLead', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<LeadProfile> { return newQueryBranch(branch, emptyProfile(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<LeadProfile> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name)?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}
