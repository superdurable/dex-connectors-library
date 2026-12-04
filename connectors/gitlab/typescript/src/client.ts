// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { BodyTooLargeError, ProviderTransportError, ProviderStalledError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ReauthorizationRequiredError, SecretString, type Call, type CredentialProvider, type Failure } from '@superdurable/connectors-sdk';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import { isCredentialMaterialError, type Config, type Credentials } from './generated/models.js';
import { CreateIssueOperation, CreateIssueCommentOperation, GetIssueOperation, EditIssueOperation, LockIssueOperation, DeleteIssueOperation, CreateReleaseOperation, GetReleaseOperation, ListReleasesOperation, UpdateReleaseOperation, DeleteReleaseOperation, ListRepositoryTreeOperation, ListUserProjectsOperation } from './management.js';
import { GetProjectOperation, ListIssuesOperation, UpdateIssueLabelsOperation } from './operations.js';

const defaultBaseUrl = 'https://gitlab.com/api/v4';
const defaultMaxResponseBytes = 2_097_152;
const defaultTimeoutMs = 15_000;

/** Injectable bounded HTTP sender. */
export type GitLabRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;
/** Optional transport and clock for deterministic provider tests. */
export interface GitLabClientOptions {
  /** Override the production HTTP sender. */ send?: GitLabRequestSender;
  /** Override the clock used for Retry-After dates. */ now?: () => Date;
}
/** Classified response from one GitLab exchange. */
export type GitLabExchange = { response: ProviderResponse } | { branch: 'retry' | 'notFound' | 'providerRejected' | 'invalidResponse' | 'defect'; failure: Failure; retryAfterMs: number };

/** Bounded exchange used by GitLab Queries and Mutations. */
export interface RawExchange {
  /** HTTP status, or zero before response headers. */ status: number;
  /** Bounded response bytes. */ body: Uint8Array;
  /** Provider response headers. */ headers?: ProviderResponse['headers'];
  /** Retry-After, in milliseconds. */ retryAfterMs: number;
  /** Local or response read failure classification. */ error?: 'credential' | 'unreadable' | 'request' | 'tooLarge' | 'interrupted';
}

/** Validated GitLab client with credentials resolved for each call. */
export class GitLabClient {
  private readonly baseUrl: string;
  private readonly maxResponseBytes: number;
  private readonly timeoutMs: number;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: GitLabRequestSender;
  private readonly now: () => Date;

  /** Validate local configuration without contacting GitLab. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: GitLabClientOptions = {}) {
    if (!credentials) throw new TypeError('GitLab credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || defaultBaseUrl);
    this.maxResponseBytes = config.maxResponseBytes || defaultMaxResponseBytes;
    this.timeoutMs = config.timeoutMs || defaultTimeoutMs;
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('maxResponseBytes must be positive');
    if (!Number.isFinite(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('timeoutMs must be positive');
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the project query. */ getProject() { return new GetProjectOperation(this); }
  /** Bind the issue page query. */ listIssues() { return new ListIssuesOperation(this); }
  /** Bind the absolute label replacement mutation. */ updateIssueLabels() { return new UpdateIssueLabelsOperation(this); }

  /** Bind the create issue operation. */
  createIssue(): CreateIssueOperation { return new CreateIssueOperation(this); }

  /** Bind the create issue comment operation. */
  createIssueComment(): CreateIssueCommentOperation { return new CreateIssueCommentOperation(this); }

  /** Bind the get issue operation. */
  getIssue(): GetIssueOperation { return new GetIssueOperation(this); }

  /** Bind the edit issue operation. */
  editIssue(): EditIssueOperation { return new EditIssueOperation(this); }

  /** Bind the lock issue operation. */
  lockIssue(): LockIssueOperation { return new LockIssueOperation(this); }

  /** Bind the delete issue operation. */
  deleteIssue(): DeleteIssueOperation { return new DeleteIssueOperation(this); }

  /** Bind the create release operation. */
  createRelease(): CreateReleaseOperation { return new CreateReleaseOperation(this); }

  /** Bind the get release operation. */
  getRelease(): GetReleaseOperation { return new GetReleaseOperation(this); }

  /** Bind the list releases operation. */
  listReleases(): ListReleasesOperation { return new ListReleasesOperation(this); }

  /** Bind the update release operation. */
  updateRelease(): UpdateReleaseOperation { return new UpdateReleaseOperation(this); }

  /** Bind the delete release operation. */
  deleteRelease(): DeleteReleaseOperation { return new DeleteReleaseOperation(this); }

  /** Bind the list repository tree operation. */
  listRepositoryTree(): ListRepositoryTreeOperation { return new ListRepositoryTreeOperation(this); }

  /** Bind the list user projects operation. */
  listUserProjects(): ListUserProjectsOperation { return new ListUserProjectsOperation(this); }

  /** Resolve credentials, send one request, and classify the provider response. */
  async exchange(call: Call, operation: string, method: 'GET' | 'PUT', path: string, body?: string, contentType = 'application/x-www-form-urlencoded'): Promise<GitLabExchange> {
    const result = await this.request(call, method, path, body, contentType);
    if (result.error === 'credential') return this.failure('defect', operation, 'AUTHENTICATION', 'connection credentials are unavailable');
    if (!result.status) return this.failure('retry', operation, 'AVAILABILITY', 'GitLab request failed');
    if (retryableStatus(result.status))
      return this.failure('retry', operation, result.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', `GitLab returned HTTP ${result.status}`, result.retryAfterMs);
    if (result.status !== 200) {
      if (method === 'PUT' && !definiteRefusal(result))
        return this.failure('retry', operation, 'AVAILABILITY', `GitLab answered HTTP ${result.status}, so the outcome is unknown`);
      const branch = result.status === 404 ? 'notFound' : 'providerRejected';
      return this.failure(branch, operation, statusKind(result.status), `GitLab returned HTTP ${result.status}`);
    }
    if (result.error === 'tooLarge') return this.failure(method === 'PUT' ? 'retry' : 'invalidResponse', operation, 'RESPONSE_TOO_LARGE', 'response exceeded the configured limit');
    if (result.error) return this.failure('retry', operation, 'AVAILABILITY', 'response was interrupted');
    return { response: { status: result.status, body: result.body, headers: result.headers ?? {} } };
  }

  /** Resolve an API token for an operation, without contacting GitLab. */
  async credential(call: Call): Promise<{ token: string } | { error: 'credential' | 'unreadable' }> {
    let credentials: Credentials;
    try { credentials = await this.credentials.resolve(call, call.context.cancellationSignal); }
    catch (error) { return { error: isTerminalCredentialError(error) ? 'credential' : 'unreadable' }; }
    const token = credentials?.accessToken instanceof SecretString ? credentials.accessToken.reveal() : '';
    return token && isHeaderSafeCredential(token) ? { token } : { error: 'credential' };
  }

  /** Send one bounded provider request using the current credentials. */
  async request(call: Call, method: string, path: string, body?: string, contentType = 'application/x-www-form-urlencoded',
    signal = call.context.cancellationSignal, token?: string): Promise<RawExchange> {
    if (token === undefined) {
      const selected = await this.credential(call);
      if ('error' in selected) return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error: selected.error };
      token = selected.token;
    }
    try {
      const response = await this.send({
        url: this.baseUrl + path, method,
        headers: { 'PRIVATE-TOKEN': token, Accept: 'application/json', ...(body !== undefined ? { 'Content-Type': contentType } : {}) },
        ...(body !== undefined ? { body: Buffer.from(body, 'utf8') } : {}),
        maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
        addressPolicy: this.baseUrl === defaultBaseUrl ? 'publicHTTPS' : 'privateNetworkHTTP', signal,
      });
      return { status: response.status, body: response.body, headers: response.headers, retryAfterMs: parseRetryAfter(header(response.headers, 'retry-after'), this.now()) };
    } catch (error) {
      if (error instanceof BodyTooLargeError || error instanceof ProviderTransportError || error instanceof ProviderStalledError) {
        return { status: error.status ?? 0, body: new Uint8Array(),
          retryAfterMs: parseRetryAfter(header(error.headers, 'retry-after'), this.now()),
          error: error instanceof BodyTooLargeError ? 'tooLarge' : error.status ? 'interrupted' : 'request' };
      }
      return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error: 'request' };
    }
  }

  private failure(branch: Exclude<GitLabExchange, { response: ProviderResponse }>['branch'], operation: string, kind: Failure['kind'], message: string, retryAfterMs = 0): GitLabExchange {
    return { branch, failure: { kind, provider: 'gitlab', operation, message }, retryAfterMs };
  }
}

/** Report a credential resolution failure that no retry fixes; every other error is transient. */
function isTerminalCredentialError(error: unknown): boolean {
  return error instanceof ReauthorizationRequiredError || error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError || error instanceof ObjectNotFoundError
    || isCredentialMaterialError(error);
}

const definiteRefusalStatuses: ReadonlySet<number> = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** Report a provider status that uses GitLab's regular safe-operation retry policy. */
export function retryableStatus(status: number): boolean {
  return status === 408 || status === 409 || status === 429 || status >= 500;
}

/** Map a provider status to its public failure category. */
export function statusKind(status: number): Failure['kind'] {
  if (status === 401) return 'AUTHENTICATION';
  if (status === 403) return 'AUTHORIZATION';
  if (status === 404) return 'NOT_FOUND';
  if (status === 400 || status === 422) return 'VALIDATION';
  return 'PROVIDER_REJECTION';
}

/** Require a recognized refusal response without a contradictory resource identity. */
export function definiteRefusal(result: RawExchange): boolean {
  if (result.error || !definiteRefusalStatuses.has(result.status)) return false;
  try {
    const document = JSON.parse(Buffer.from(result.body).toString()) as { id?: unknown; iid?: unknown; tag_name?: unknown; message?: unknown } | null;
    return !!document && document.id == null && document.iid == null && document.tag_name == null &&
      document.message != null && document.message !== '';
  } catch { return false; }
}

function header(headers: ProviderResponse['headers'] | undefined, name: string): string {
  const value = Object.entries(headers ?? {}).find(([key]) => key.toLowerCase() === name)?.[1];
  return Array.isArray(value) ? (value[0] ?? '') : (value ?? '');
}

/** Encode one Go url.PathEscape segment, preserving its RFC 3986 path subdelimiters. */
export function pathEscape(value: string): string {
  return encodeURIComponent(value).replace(/%24/g, '$').replace(/%26/g, '&').replace(/%2B/g, '+').replace(/%3A/g, ':').replace(/%3D/g, '=').replace(/%40/g, '@').replace(/[!'()*]/g, character => `%${character.charCodeAt(0).toString(16).toUpperCase()}`);
}
