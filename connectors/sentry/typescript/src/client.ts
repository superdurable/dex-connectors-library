// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { BodyTooLargeError, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ReauthorizationRequiredError, SecretString, type Call, type CredentialProvider, type Failure } from '@superdurable/connectors-sdk';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import { isCredentialMaterialError, type Config, type Credentials } from './generated/models.js';
import { GetIssueOperation, ListIssuesOperation, UpdateIssueStatusOperation } from './operations.js';

import * as managed from './management.js';

const defaultBaseURL = 'https://sentry.io/api/0';
const defaultMaxResponseBytes = 2_097_152;
const defaultTimeoutMs = 15_000;

/** HTTP sender injectable for deterministic provider tests. */
export type SentryRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;
/** Dependencies for deterministic provider tests. */
export interface SentryClientOptions {
  /** Sender; omit to use the SDK's bounded, no-redirect transport. */
  send?: SentryRequestSender;
  /** Clock used to parse Retry-After. */
  now?: () => Date;
}
/** Classified outcome of one provider exchange. */
export type SentryExchange = { body: Uint8Array } | { branch: 'retry' | 'notFound' | 'providerRejected' | 'invalidResponse' | 'defect'; failure: Failure; retryAfterMs: number };

/** Response metadata retained through fenced writes. */
export interface SentryResponse {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  failure?: 'bodyTooLarge' | 'transport' | 'request';
}
type Method = 'GET' | 'PUT' | 'POST' | 'DELETE';

/** Immutable Sentry HTTP settings with call-time credential resolution. */
export class SentryClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: SentryRequestSender;
  private readonly now: () => Date;

  /** Validate configuration without contacting Sentry. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: SentryClientOptions = {}) {
    if (!credentials) throw new TypeError('Sentry credential provider is required');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL);
    this.timeoutMs = config.timeoutMs || defaultTimeoutMs;
    this.maxResponseBytes = config.maxResponseBytes || defaultMaxResponseBytes;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs < 0) throw new TypeError('Sentry timeout is invalid');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes < 0) throw new TypeError('Sentry maxResponseBytes is invalid');
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the issue list query. */ listIssues(): ListIssuesOperation { return new ListIssuesOperation(this); }
  /** Bind the issue detail query. */ getIssue(): GetIssueOperation { return new GetIssueOperation(this); }
  /** Bind the absolute status mutation. */ updateIssueStatus(): UpdateIssueStatusOperation { return new UpdateIssueStatusOperation(this); }


  /** Bind the create team operation. */
  createTeam(): managed.CreateTeamOperation { return new managed.CreateTeamOperation(this); }

  /** Bind the get team operation. */
  getTeam(): managed.GetTeamOperation { return new managed.GetTeamOperation(this); }

  /** Bind the list teams operation. */
  listTeams(): managed.ListTeamsOperation { return new managed.ListTeamsOperation(this); }

  /** Bind the update team operation. */
  updateTeam(): managed.UpdateTeamOperation { return new managed.UpdateTeamOperation(this); }

  /** Bind the delete team operation. */
  deleteTeam(): managed.DeleteTeamOperation { return new managed.DeleteTeamOperation(this); }

  /** Bind the create release operation. */
  createRelease(): managed.CreateReleaseOperation { return new managed.CreateReleaseOperation(this); }

  /** Bind the get release operation. */
  getRelease(): managed.GetReleaseOperation { return new managed.GetReleaseOperation(this); }

  /** Bind the list releases operation. */
  listReleases(): managed.ListReleasesOperation { return new managed.ListReleasesOperation(this); }

  /** Bind the update release operation. */
  updateRelease(): managed.UpdateReleaseOperation { return new managed.UpdateReleaseOperation(this); }

  /** Bind the delete release operation. */
  deleteRelease(): managed.DeleteReleaseOperation { return new managed.DeleteReleaseOperation(this); }

  /** Bind the create project operation. */
  createProject(): managed.CreateProjectOperation { return new managed.CreateProjectOperation(this); }

  /** Bind the assign issue operation. */
  assignIssue(): managed.AssignIssueOperation { return new managed.AssignIssueOperation(this); }

  /** Bind the delete issue operation. */
  deleteIssue(): managed.DeleteIssueOperation { return new managed.DeleteIssueOperation(this); }

  /** Bind the rename project operation. */
  renameProject(): managed.RenameProjectOperation { return new managed.RenameProjectOperation(this); }

  /** Bind the delete project operation. */
  deleteProject(): managed.DeleteProjectOperation { return new managed.DeleteProjectOperation(this); }

  /** Bind the list issue events operation. */
  listIssueEvents(): managed.ListIssueEventsOperation { return new managed.ListIssueEventsOperation(this); }

  /** Bind the get issue event operation. */
  getIssueEvent(): managed.GetIssueEventOperation { return new managed.GetIssueEventOperation(this); }

  /** Bind the list projects operation. */
  listProjects(): managed.ListProjectsOperation { return new managed.ListProjectsOperation(this); }

  /** Bind the get project operation. */
  getProject(): managed.GetProjectOperation { return new managed.GetProjectOperation(this); }

  /** Bind the list organizations operation. */
  listOrganizations(): managed.ListOrganizationsOperation { return new managed.ListOrganizationsOperation(this); }

  /** Bind the create organization operation. */
  createOrganization(): managed.CreateOrganizationOperation { return new managed.CreateOrganizationOperation(this); }

  /** Bind the get organization operation. */
  getOrganization(): managed.GetOrganizationOperation { return new managed.GetOrganizationOperation(this); }

  /** Bind the update organization operation. */
  updateOrganization(): managed.UpdateOrganizationOperation { return new managed.UpdateOrganizationOperation(this); }

  /** Bind the update issue operation. */
  updateIssue(): managed.UpdateIssueOperation { return new managed.UpdateIssueOperation(this); }

  /** Bind the update project operation. */
  updateProject(): managed.UpdateProjectOperation { return new managed.UpdateProjectOperation(this); }

  /** Bind the list project events operation. */
  listProjectEvents(): managed.ListProjectEventsOperation { return new managed.ListProjectEventsOperation(this); }

  /** Bind the get project event operation. */
  getProjectEvent(): managed.GetProjectEventOperation { return new managed.GetProjectEventOperation(this); }

  /** Send one request and classify Go-compatible provider failures. */
  async exchange(call: Call, operation: string, method: Method, path: string, body?: Uint8Array, hasNotFoundBranch = false): Promise<SentryExchange> {
    const token = await this.resolveToken(call, operation);
    if (typeof token !== 'string') return token;
    const response = await this.sendResolved(call.context.cancellationSignal, token, method, path, body);
    const { status, retryAfterMs, failure } = response;
    if (failure === 'request') return this.failure(operation, 'defect', 'AUTHENTICATION', 'connection credentials or request are invalid');
    if (status === 429) return this.failure(operation, 'retry', 'RATE_LIMIT', 'provider rate limited the request', retryAfterMs);
    if (status === 408 || status >= 500) return this.failure(operation, 'retry', 'AVAILABILITY', 'provider is temporarily unavailable', retryAfterMs);
    if (!status) return this.failure(operation, 'retry', 'AVAILABILITY', 'provider request failed');
    const writes = method !== 'GET';
    const success = writes ? [200, 201, 202].includes(status) || (method === 'DELETE' && status === 204) : status === 200;
    if (!success) {
      if (writes && (failure || !definiteRefusalStatuses.has(status) || !hasRefusalDetail(response.body))) {
        return this.failure(operation, 'retry', 'AVAILABILITY', `provider answered HTTP ${status}, so the outcome is unknown`);
      }
      if (status === 404 && hasNotFoundBranch) return this.failure(operation, 'notFound', 'NOT_FOUND', 'provider resource was not found');
      return this.failure(operation, 'providerRejected', 'PROVIDER_REJECTION', `provider rejected the request with HTTP ${status}`);
    }
    if (failure === 'bodyTooLarge') return this.failure(operation, writes ? 'retry' : 'invalidResponse',
      'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit');
    if (failure) return this.failure(operation, 'retry', 'AVAILABILITY', 'provider response was interrupted');
    return { body: response.body };
  }

  /** Resolve one header-safe token immediately before the request. */
  async resolveToken(call: Call, operation: string): Promise<string | Exclude<SentryExchange, { body: Uint8Array }>> {
    let resolved: Credentials;
    try { resolved = await this.credentials.resolve(call, call.context.cancellationSignal); }
    catch (error) {
      if (isTerminalCredentialError(error)) return this.failure(operation, 'defect', 'AUTHENTICATION', 'connection credentials or request are invalid');
      return this.failure(operation, 'retry', 'AVAILABILITY', 'connection credentials could not be read, so nothing was sent');
    }
    if (!(resolved?.apiKey instanceof SecretString)) return this.failure(operation, 'defect', 'AUTHENTICATION', 'connection credentials or request are invalid');
    const token = resolved.apiKey.reveal();
    return token.trim() && isHeaderSafeCredential(token)
      ? token : this.failure(operation, 'defect', 'AUTHENTICATION', 'connection credentials or request are invalid');
  }

  /** Send a bounded provider request with the token resolved for this attempt. */
  async sendResolved(signal: AbortSignal | undefined, token: string, method: Method, path: string, body?: Uint8Array): Promise<SentryResponse> {
    const url = this.baseURL + path;
    try { new URL(url); } catch { return { status: 0, retryAfterMs: 0, body: new Uint8Array(), failure: 'request' }; }
    try {
      const response = await this.send({
        url, method,
        headers: { Authorization: `Bearer ${token}`, Accept: 'application/json', 'User-Agent': 'superdurable-sentry/0.1',
          ...(body ? { 'Content-Type': 'application/json' } : {}) },
        ...(body ? { body } : {}), maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
        addressPolicy: this.baseURL === defaultBaseURL ? 'publicHTTPS' : 'privateNetworkHTTP', ...(signal ? { signal } : {}),
      });
      return { status: response.status, body: response.body,
        retryAfterMs: parseRetryAfter(header(response, 'retry-after'), this.now()) };
    } catch (error) {
      if (error instanceof BodyTooLargeError || error instanceof ProviderTransportError || error instanceof ProviderStalledError) {
        const response = { status: error.status ?? 0, headers: error.headers ?? {}, body: new Uint8Array() };
        return { status: response.status, body: response.body, retryAfterMs: parseRetryAfter(header(response, 'retry-after'), this.now()),
          failure: error instanceof BodyTooLargeError ? 'bodyTooLarge' : 'transport' };
      }
      return { status: 0, retryAfterMs: 0, body: new Uint8Array(), failure: 'transport' };
    }
  }

  private failure(operation: string, branch: Exclude<SentryExchange, { body: Uint8Array }>['branch'], kind: Failure['kind'], message: string, retryAfterMs = 0): Exclude<SentryExchange, { body: Uint8Array }> {
    return { branch, failure: { kind, provider: 'sentry', operation, message }, retryAfterMs };
  }
}

/** Report a credential resolution failure that no retry fixes; every other error is transient. */
function isTerminalCredentialError(error: unknown): boolean {
  return error instanceof ReauthorizationRequiredError || error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError || error instanceof ObjectNotFoundError
    || isCredentialMaterialError(error);
}

/** Statuses that can establish a refusal given a readable provider detail. */
export const definiteRefusalStatuses: ReadonlySet<number> = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** Require a readable nonempty refusal detail and absence of a provider identity. */
export function hasRefusalDetail(body: Uint8Array): boolean {
  try {
    const value = JSON.parse(Buffer.from(body).toString('utf8')) as unknown;
    if (!value || typeof value !== 'object' || Array.isArray(value)) return false;
    const refusal = value as Record<string, unknown>;
    const field = (name: string) => refusal[name] ?? Object.entries(refusal).find(([key]) => key.toLowerCase() === name)?.[1];
    const detail = field('detail'), id = field('id');
    return typeof detail === 'string' && detail !== '' && (id == null || id === '');
  } catch { return false; }
}

function header(response: ProviderResponse, name: string): string {
  const value = response.headers[name];
  return Array.isArray(value) ? (value[0] ?? '') : (value ?? '');
}
