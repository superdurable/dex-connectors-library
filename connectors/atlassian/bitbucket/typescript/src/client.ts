// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { SecretString, defaultTriggerLogger, type TriggerLogger, type Call, type CredentialProvider, type Failure } from '@superdurable/connectors-sdk';
import type { Config, Credentials } from './generated/models.js';
import { ListPullRequestsOperation, ListRepositoriesOperation } from './operations.js';
import * as management from './management.js';
import { prepareWrite, type WriteExchange } from './transport.js';

const defaultBaseURL = 'https://api.bitbucket.org/2.0';
const defaultMaxResponseBytes = 2_097_152;
const defaultTimeoutMs = 15_000;

/** Injectable HTTP sender for deterministic Bitbucket provider tests. */
export type BitbucketRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;

/** Dependencies for provider tests. */
export interface BitbucketClientOptions {
  /** Secret configured on the Bitbucket webhook. It stays outside the API credential store. */
  webhookSecret?: SecretString;
  /** Destination for Trigger delivery diagnostics. */
  logger?: TriggerLogger;
  /** Sender; defaults to the SDK's bounded, no redirect transport. */
  send?: BitbucketRequestSender;
  /** Clock for Retry-After parsing. */
  now?: () => Date;
}

/** One provider exchange classified against the Go connector contract. */
export type ReadResult = { response: ProviderResponse } | { branch: 'notFound' | 'providerRejected' | 'invalidResponse' | 'defect'; failure: Failure } | { retry: true; failure: Failure; retryAfterMs: number };

/** Bitbucket client with immutable settings and call-time credential resolution. */
export class BitbucketClient {
  private readonly baseURL: string;
  /** Maximum webhook and API response size in bytes. */ readonly maxResponseBytes: number;
  private readonly timeoutMs: number;
  /** Call-time API credentials shared by operations and webhooks. */ readonly credentials: CredentialProvider<Credentials>;
  /** Process-local webhook signing secret. */ readonly webhookSecret: SecretString | undefined;
  /** Trigger logger shared by bindings. */ readonly triggerLogger: TriggerLogger;
  private readonly send: BitbucketRequestSender;
  /** Clock for webhook receipt and retry delays. */ readonly now: () => Date;

  /** Validate settings without contacting Bitbucket. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: BitbucketClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Bitbucket configuration and credential provider are required');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL);
    this.maxResponseBytes = config.maxResponseBytes || defaultMaxResponseBytes;
    this.timeoutMs = config.timeoutMs || defaultTimeoutMs;
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0 || !Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) {
      throw new TypeError('timeout and maxResponseBytes must be positive');
    }
    this.credentials = credentials;
    this.webhookSecret = options.webhookSecret;
    this.triggerLogger = options.logger ?? defaultTriggerLogger;
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the repository listing Query. */
  listRepositories(): ListRepositoriesOperation { return new ListRepositoriesOperation(this); }
  /** Bind the pull request listing Query. */
  listPullRequests(): ListPullRequestsOperation { return new ListPullRequestsOperation(this); }

  /** Bind the listBranches operation. */
  listBranches(): management.ListBranchesOperation { return new management.ListBranchesOperation(this); }

  /** Bind the getBranch operation. */
  getBranch(): management.GetBranchOperation { return new management.GetBranchOperation(this); }

  /** Bind the createBranch operation. */
  createBranch(): management.CreateBranchOperation { return new management.CreateBranchOperation(this); }

  /** Bind the deleteBranch operation. */
  deleteBranch(): management.DeleteBranchOperation { return new management.DeleteBranchOperation(this); }

  /** Bind the listPullRequestComments operation. */
  listPullRequestComments(): management.ListPullRequestCommentsOperation { return new management.ListPullRequestCommentsOperation(this); }

  /** Bind the getPullRequestComment operation. */
  getPullRequestComment(): management.GetPullRequestCommentOperation { return new management.GetPullRequestCommentOperation(this); }

  /** Bind the createPullRequestComment operation. */
  createPullRequestComment(): management.CreatePullRequestCommentOperation { return new management.CreatePullRequestCommentOperation(this); }

  /** Bind the updatePullRequestComment operation. */
  updatePullRequestComment(): management.UpdatePullRequestCommentOperation { return new management.UpdatePullRequestCommentOperation(this); }

  /** Bind the deletePullRequestComment operation. */
  deletePullRequestComment(): management.DeletePullRequestCommentOperation { return new management.DeletePullRequestCommentOperation(this); }

  /** Bind the resolvePullRequestComment operation. */
  resolvePullRequestComment(): management.ResolvePullRequestCommentOperation { return new management.ResolvePullRequestCommentOperation(this); }

  /** Bind the unresolvePullRequestComment operation. */
  unresolvePullRequestComment(): management.UnresolvePullRequestCommentOperation { return new management.UnresolvePullRequestCommentOperation(this); }

  /** Bind the createPullRequest operation. */
  createPullRequest(): management.CreatePullRequestOperation { return new management.CreatePullRequestOperation(this); }

  /** Bind the mergePullRequest operation. */
  mergePullRequest(): management.MergePullRequestOperation { return new management.MergePullRequestOperation(this); }

  /** Bind the declinePullRequest operation. */
  declinePullRequest(): management.DeclinePullRequestOperation { return new management.DeclinePullRequestOperation(this); }

  /** Bind the createRepository operation. */
  createRepository(): management.CreateRepositoryOperation { return new management.CreateRepositoryOperation(this); }

  /** Bind the updateRepository operation. */
  updateRepository(): management.UpdateRepositoryOperation { return new management.UpdateRepositoryOperation(this); }

  /** Bind the deleteRepository operation. */
  deleteRepository(): management.DeleteRepositoryOperation { return new management.DeleteRepositoryOperation(this); }

  /** Bind the getRepository operation. */
  getRepository(): management.GetRepositoryOperation { return new management.GetRepositoryOperation(this); }

  /** Bind the getPullRequest operation. */
  getPullRequest(): management.GetPullRequestOperation { return new management.GetPullRequestOperation(this); }

  /** Bind the updatePullRequestTitle operation. */
  updatePullRequestTitle(): management.UpdatePullRequestTitleOperation { return new management.UpdatePullRequestTitleOperation(this); }

  /** Resolve credentials, send one bounded GET, and classify the exchange. */
  async read(call: Call, operation: string, path: string): Promise<ReadResult> {
    const token = await this.resolveToken(call);
    if (!token) return this.branch(operation, 'defect', 'AUTHENTICATION', 'Bitbucket credentials are unavailable');
    let response: ProviderResponse;
    try {
      response = await this.send({
        url: this.baseURL + path, method: 'GET',
        headers: { Accept: 'application/json', Authorization: `Bearer ${token}` },
        maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
        ignoreErrorBodyReadFailure: true,
        addressPolicy: this.baseURL === defaultBaseURL ? 'publicHTTPS' : 'privateNetworkHTTP',
        signal: call.context.cancellationSignal,
      });
    } catch (error) {
      if (error instanceof BodyTooLargeError) {
        if (error.status !== undefined && error.status !== 200) response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        else return this.branch(operation, 'invalidResponse', 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit');
      } else return this.retry(operation, 'AVAILABILITY', 'provider read failed');
    }
    const status = response.status;
    if (status === 429) return this.retry(operation, 'RATE_LIMIT', 'provider rate limited the read', this.retryAfter(response));
    if (status === 408 || status >= 500) return this.retry(operation, 'AVAILABILITY', 'provider read is temporarily unavailable', this.retryAfter(response));
    if (status === 404) return this.branch(operation, 'notFound', 'PROVIDER_REJECTION', 'resource was not found');
    if (status === 401) return this.branch(operation, 'providerRejected', 'AUTHENTICATION', 'provider rejected credentials');
    if (status === 403) return this.branch(operation, 'providerRejected', 'AUTHORIZATION', 'provider denied access');
    if (status !== 200) return this.branch(operation, 'providerRejected', 'PROVIDER_REJECTION', `provider rejected read with HTTP ${status}`);
    return { response };
  }

  /** Resolve OAuth credentials before a Mutation claims a send. */
  async [prepareWrite](call: Call, method: string, path: string, payload?: object):
    Promise<((signal: AbortSignal) => Promise<WriteExchange>) | WriteExchange> {
    const token = await this.resolveToken(call);
    if (!token) return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error: 'credential' };
    return signal => this.sendWrite(method, path, token, signal, payload);
  }

  private async resolveToken(call: Call): Promise<string | undefined> {
    try {
      const resolved = await this.credentials.resolve(call, call.context.cancellationSignal);
      if (!(resolved.accessToken instanceof SecretString)) return undefined;
      const token = resolved.accessToken.reveal();
      return isHeaderSafeCredential(token) ? token : undefined;
    } catch { return undefined; }
  }

  private async sendWrite(method: string, path: string, token: string, signal: AbortSignal, payload?: object): Promise<WriteExchange> {
    const headers = { Accept: 'application/json', Authorization: `Bearer ${token}`,
      ...(payload === undefined ? {} : { 'Content-Type': 'application/json' }) };
    let response: ProviderResponse;
    try {
      response = await this.send({
        url: this.baseURL + path, method, headers,
        ...(payload === undefined ? {} : { body: Buffer.from(JSON.stringify(payload)) }),
        maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
        addressPolicy: this.baseURL === defaultBaseURL ? 'publicHTTPS' : 'privateNetworkHTTP', signal,
      });
    } catch (error) {
      if ((error instanceof BodyTooLargeError || error instanceof ProviderTransportError) && error.status !== undefined) {
        const unavailable = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        return { ...unavailable, retryAfterMs: this.retryAfter(unavailable),
          error: error instanceof BodyTooLargeError ? 'tooLarge' : 'read' };
      }
      return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error: 'transport' };
    }
    const retryAfterMs = this.retryAfter(response);
    if (response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    return { status: response.status, body: response.body, retryAfterMs };
  }

  private retryAfter(response: ProviderResponse): number {
    const value = Object.entries(response.headers).find(([name]) => name.toLowerCase() === 'retry-after')?.[1];
    return parseRetryAfter(Array.isArray(value) ? value[0] ?? '' : value ?? '', this.now());
  }

  private branch(operation: string, branch: 'notFound' | 'providerRejected' | 'invalidResponse' | 'defect', kind: Failure['kind'], message: string): ReadResult {
    return { branch, failure: { kind, provider: 'bitbucket', operation, message } };
  }

  private retry(operation: string, kind: Failure['kind'], message: string, retryAfterMs = 0): ReadResult {
    return { retry: true, failure: { kind, provider: 'bitbucket', operation, message }, retryAfterMs };
  }
}
