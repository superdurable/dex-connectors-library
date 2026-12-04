// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { defaultTriggerLogger, type TriggerLogger, newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry, ReauthorizationRequiredError, SecretString, type Call, type CredentialProvider, type Failure, type MutationAttempt, type QueryAttempt, type ReceiptDraft } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import { isCredentialMaterialError, type Config, type Credentials } from './generated/models.js';

/** A credential failure no later attempt resolves without a person. */
function isTerminalCredentialError(error: unknown): boolean {
  return isCredentialMaterialError(error) || error instanceof ReauthorizationRequiredError || error instanceof ObjectNotFoundError
    || error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError;
}

// Typeform documents 402 as a plan without the feature, a definite refusal.
const definiteRefusalStatuses = new Set([400, 401, 402, 403, 404, 411, 413, 414, 415, 422]);

/** An allowlisted refusal status whose fully read body does not carry a stored webhook. */
function isDefiniteRefusal(status: number, body: Uint8Array): boolean {
  if (!definiteRefusalStatuses.has(status)) return false;
  try {
    const document = JSON.parse(Buffer.from(body).toString('utf8')) as unknown;
    if (!document || typeof document !== 'object' || Array.isArray(document)) return true;
    const id = (document as { id?: unknown }).id;
    return id === undefined || id === null || id === '';
  } catch { return true; }
}
import { DeleteWebhookOperation, GetWebhookOperation, ListWebhooksOperation, GetFormOperation, ListFormsOperation, ListResponsesOperation, UpsertWebhookOperation } from './operations.js';

const hosts: Record<string, string> = { us: 'https://api.typeform.com', eu: 'https://api.eu.typeform.com', newEu: 'https://api.typeform.eu' };

/** Injectable sender for provider tests. */
export type TypeformRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;
/** Connector dependencies for deterministic tests. */
export interface TypeformClientOptions {
  /** HTTP sender; omitted uses the SDK transport. */ send?: TypeformRequestSender;
  /** Receipt and Retry-After clock. */ now?: () => Date;
  /** Destination of secret-safe Trigger records. */ logger?: TriggerLogger;
}
/** One Typeform API client with live credentials. */
export class TypeformClient {
  private readonly baseURL: string;
  private readonly maxResponseBytes: number;
  /** Provider credentials, resolved for each webhook. */ readonly credentials: CredentialProvider<Credentials>;
  /** Maximum accepted webhook body in bytes. */ readonly webhookMaxBodyBytes: number;
  /** Destination of Trigger records. */ readonly triggerLogger: TriggerLogger;
  /** Webhook receipt clock. */ readonly triggerNow: () => Date;
  private readonly send: TypeformRequestSender;
  private readonly now: () => Date;

  /** Validate manifest configuration without contacting Typeform. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: TypeformClientOptions = {}) {
    if (!credentials) throw new TypeError('Typeform credential provider is required');
    this.baseURL = hosts[config.dataCenter || 'us'] ?? '';
    if (!this.baseURL) throw new TypeError('Typeform dataCenter is invalid');
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Typeform maxResponseBytes must be positive');
    this.webhookMaxBodyBytes = config.webhookMaxBodyBytes ?? 1_048_576;
    if (!Number.isSafeInteger(this.webhookMaxBodyBytes) || this.webhookMaxBodyBytes <= 0) throw new TypeError('Typeform webhookMaxBodyBytes must be positive');
    this.triggerLogger = options.logger ?? defaultTriggerLogger;
    this.triggerNow = options.now ?? (() => new Date());
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }
  /** List a form’s webhook registrations. */ listWebhooks(): ListWebhooksOperation {
    return new ListWebhooksOperation(this);
  }
  /** Read a form webhook by tag. */ getWebhook(): GetWebhookOperation {
    return new GetWebhookOperation(this);
  }
  /** Remove a form webhook by tag. */ deleteWebhook(): DeleteWebhookOperation {
    return new DeleteWebhookOperation(this);
  }
  /** Bind form listing. */ listForms(): ListFormsOperation { return new ListFormsOperation(this); }
  /** Bind one form read. */ getForm(): GetFormOperation { return new GetFormOperation(this); }
  /** Bind response listing. */ listResponses(): ListResponsesOperation { return new ListResponsesOperation(this); }
  /** Bind idempotent webhook upsert. */ upsertWebhook(): UpsertWebhookOperation { return new UpsertWebhookOperation(this); }

  /** Resolve credentials, preserving Go's Retry on a temporarily unreadable connection. */
  async resolve(call: Call, operation: string): Promise<{ credentials: Credentials } | { outcome: ExchangeFailure }> {
    let credentials: Credentials;
    try { credentials = await this.credentials.resolve(call, call.context.cancellationSignal); }
    catch (error) {
      // A later upsertWebhook attempt retries: defect would hide a PUT an earlier attempt may have sent.
      if (isTerminalCredentialError(error) && !(operation === 'upsertWebhook' && call.context.attempt > 1)) {
        return { outcome: { branch: 'defect', failure: this.failure(operation, 'AUTHENTICATION', 'the Typeform connection needs reauthorization or is no longer available; reconnect it') } };
      }
      return { outcome: { retry: true, failure: this.failure(operation, 'AVAILABILITY', 'the Typeform connection could not be loaded yet') } };
    }
    if (!(credentials.accessToken instanceof SecretString) || !isHeaderSafeCredential(credentials.accessToken.reveal())) {
      return { outcome: { branch: 'defect', failure: this.failure(operation, 'AUTHENTICATION', 'the Typeform access token is blank or contains characters a header cannot carry') } };
    }
    return { credentials };
  }
  /**
   * Send one request and classify the response without reading an error body past the SDK bound.
   * With isIdempotentWrite, any answer short of a definite refusal returns Retry, so the PUT repeats.
   */
  async exchange(call: Call, operation: string, credentials: Credentials, method: string, path: string, body?: unknown, isIdempotentWrite = false): Promise<{ response: ProviderResponse } | { outcome: ExchangeFailure }> {
    const result = await this.doExchange(call, operation, credentials, method, path, body);
    if (!isIdempotentWrite || !('outcome' in result) || result.outcome.retry || result.outcome.branch === 'defect' || result.isDefiniteRefusal) return result;
    return { outcome: this.unsettledWrite(operation) };
  }
  /** Retry an idempotent write whose answer did not settle its effect. */
  unsettledWrite(operation: string): ExchangeFailure {
    return { retry: true, failure: this.failure(operation, 'PROTOCOL', "Typeform's answer did not confirm the webhook PUT, so the idempotent PUT is repeated") };
  }
  private async doExchange(call: Call, operation: string, credentials: Credentials, method: string, path: string, body?: unknown): Promise<{ response: ProviderResponse } | { outcome: ExchangeFailure; isDefiniteRefusal?: boolean }> {
    let encoded: Uint8Array | undefined;
    try { if (body !== undefined) encoded = Buffer.from(JSON.stringify(body)); }
    catch { return { outcome: { branch: 'defect', failure: this.failure(operation, 'LOCAL_DEFECT', 'Typeform request could not be built') } }; }
    let response: ProviderResponse;
    try {
      response = await this.send({ url: this.baseURL + path, method,
        headers: { Authorization: `Bearer ${credentials.accessToken.reveal()}`, Accept: 'application/json', ...(encoded ? { 'Content-Type': 'application/json' } : {}) },
        ...(encoded ? { body: encoded } : {}), maxResponseBytes: this.maxResponseBytes, timeoutMs: 25_000,
        addressPolicy: 'publicHTTPS', signal: call.context.cancellationSignal });
    } catch (error) {
      if (
        error instanceof BodyTooLargeError &&
        method === 'DELETE' &&
        error.status !== undefined &&
        (error.status < 200 || error.status >= 300)
      ) {
        return this.classifyDelete(operation, {
          status: error.status,
          headers: error.headers ?? {},
          body: new Uint8Array(),
        });
      }
      if (error instanceof BodyTooLargeError && method !== 'DELETE') {
        if (error.status !== undefined && (error.status < 200 || error.status >= 300)) return { outcome: this.classifyStatus(operation, error.status, error.headers ?? {}) };
        return { outcome: { branch: 'invalidResponse', receipt: true, failure: this.failure(operation, 'RESPONSE_TOO_LARGE', 'Typeform response exceeds the configured maxResponseBytes') } };
      }
      return { outcome: { retry: true, failure: this.failure(operation, 'TRANSPORT', 'Typeform could not be reached or its answer was lost') } };
    }
    if (method === 'DELETE') return this.classifyDelete(operation, response);
    if (response.status >= 200 && response.status < 300) return { response };
    return { outcome: this.classifyStatus(operation, response.status, response.headers, response.body), isDefiniteRefusal: isDefiniteRefusal(response.status, response.body) };
  }
  private classifyDelete(
    operation: string,
    response: ProviderResponse,
  ): { response: ProviderResponse } | { outcome: ExchangeFailure } {
    if (response.status === 204 && response.body.length === 0) return { response };
    if (response.status === 429 || response.status === 503) {
      const value = response.headers['retry-after'] ?? response.headers['Retry-After'];
      return {
        outcome: {
          retry: true,
          retryAfterMs: parseRetryAfter(Array.isArray(value) ? (value[0] ?? '') : (value ?? ''), this.now()),
          failure: this.failure(operation, 'AVAILABILITY', 'Typeform temporarily refused the webhook delete'),
        },
      };
    }
    if (
      [400, 401, 403, 404, 411, 413, 414, 415, 422].includes(response.status) &&
      response.body.length <= 65536
    ) {
      let body: unknown;
      try {
        body = JSON.parse(Buffer.from(response.body).toString());
      } catch {
        body = null;
      }
      if (body && typeof body === 'object') {
        const fields = Object.entries(body);
        if (
          fields.length === 1 &&
          fields[0]![0].toLowerCase() === 'code' &&
          typeof fields[0]![1] === 'string' &&
          fields[0]![1]
        ) {
          if (response.status === 404 && fields[0]![1] === 'NOT_EXISTING_ID') return { response };
          return {
            outcome: {
              branch: 'providerRejected',
              receipt: true,
              failure: this.failure(operation, 'PROVIDER_REJECTION', 'Typeform rejected the webhook delete'),
            },
          };
        }
      }
    }
    return {
      outcome: {
        retry: true,
        failure: this.failure(operation, 'AVAILABILITY', 'Typeform webhook delete outcome is unknown'),
      },
    };
  }
  /** Produce the same provider object receipt as Go after a provider answer. */
  receipt(call: Call, objectID: string): ReceiptDraft {
    return { callId: call.id, provider: 'typeform', observedAt: this.now().toISOString(), ...(objectID ? { providerObjectId: objectID } : {}) };
  }
  /** Translate a classified outcome into the SDK attempt shape. */
  queryOutcome<Output>(call: Call, outcome: ExchangeFailure, empty: Output, objectID: string, hasNotFound: boolean): QueryAttempt<Output> {
    if (outcome.retry) return newQueryRetry(outcome.failure, outcome.retryAfterMs);
    return newQueryBranch(outcome.branch === 'notFound' && !hasNotFound ? 'providerRejected' : outcome.branch!, empty, outcome.receipt ? this.receipt(call, objectID) : {}, outcome.failure);
  }
  /** Translate a classified outcome into the mutation attempt shape. */
  mutationOutcome<Output>(call: Call, outcome: ExchangeFailure, empty: Output, objectID: string): MutationAttempt<Output> {
    if (outcome.retry) return newMutationRetry(outcome.failure, outcome.retryAfterMs);
    return newMutationBranch(outcome.branch!, empty, outcome.receipt ? this.receipt(call, objectID) : {}, outcome.failure);
  }
  /** Make a connector failure without leaking provider text. */
  failure(operation: string, kind: Failure['kind'], message: string): Failure { return { kind, provider: 'typeform', operation, message }; }
  /** Classify a malformed 2xx response. */
  malformed(operation: string): ExchangeFailure { return { branch: 'invalidResponse', receipt: true, failure: this.failure(operation, 'PROTOCOL', 'Typeform returned a malformed response') }; }
  private classifyStatus(operation: string, status: number, headers: Record<string, string | string[] | undefined>, body?: Uint8Array): ExchangeFailure {
    const rawRetryAfter = headers['retry-after'] ?? headers['Retry-After'];
    const retryAfter = Array.isArray(rawRetryAfter) ? rawRetryAfter[0] ?? '' : rawRetryAfter ?? '';
    if (status === 429) return { retry: true, retryAfterMs: parseRetryAfter(retryAfter, this.now()), failure: this.failure(operation, 'RATE_LIMIT', 'Typeform rate limited the request; it allows two requests per second per account') };
    if (status === 408 || status >= 500) return { retry: true, failure: this.failure(operation, 'AVAILABILITY', `Typeform answered HTTP ${status}`) };
    let kind: Failure['kind'] = 'PROVIDER_REJECTION';
    let message = `Typeform rejected the request with HTTP ${status}`;
    if (status === 401) { kind = 'AUTHENTICATION'; message = 'Typeform rejected the access token; generate a new personal access token'; }
    else if (status === 403) { kind = 'AUTHORIZATION'; message = 'Typeform denied the request; check that the token is valid and has the scopes in the connector guide'; }
    else if (status === 402) message = "the Typeform account's plan does not include a feature this request uses";
    else if (status === 404) { kind = 'NOT_FOUND'; message = 'the Typeform form was not found'; }
    else if (status === 409) { kind = 'CONFLICT'; message = 'Typeform reported a conflicting change'; }
    else if (status === 400 && body) {
      try { const value = JSON.parse(Buffer.from(body).toString()) as { code?: unknown }; if (value?.code === 'webhook_url_https_required') { kind = 'VALIDATION'; message = 'Typeform requires an HTTPS webhook URL'; } } catch { /* An unreadable error body keeps its HTTP classification. */ }
    }
    return { branch: status === 404 ? 'notFound' : 'providerRejected', receipt: true, failure: this.failure(operation, kind, message) };
  }
}
/** Classified provider outcome. */
export interface ExchangeFailure {
  /** Retry until Dex's policy is exhausted. */ retry?: boolean;
  /** Terminal branch. */ branch?: string;
  /** Connector failure. */ failure: Failure;
  /** Whether a provider answer was received. */ receipt?: boolean;
  /** Provider-directed delay. */ retryAfterMs?: number;
}
