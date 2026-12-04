// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { ReauthorizationRequiredError, SecretString, type Call, type CredentialProvider, type Failure, type ReceiptDraft, type TriggerLogger } from '@superdurable/connectors-sdk';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import { AddressRefusal, BodyTooLargeError, MaxErrorBodyBytes, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { isCredentialMaterialError, type Config, type Credentials } from './generated/models.js';
import { ListTasksOperation, GetTaskOperation, CreateTaskOperation, UpdateTaskOperation, AddCommentOperation } from './operations.js';

const publicEndpoint = 'https://app.asana.com/api/1.0';
/** Keeps taskChanged polls from spending the Asana user's per-minute request quota. */
const minimumPollIntervalMs = 5_000;

/** Injectable transport and clock for deterministic provider tests. */
export interface ClientOptions {
  /** Provider request sender; the default pins DNS and refuses redirects. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Receipt, Retry-After, and Trigger event clock. */ now?: () => Date;
  /**
   * Receives the taskChanged Trigger runner's records: seeds, reseeds after an expired sync token, failed
   * polls, rate-limit pauses, and the durable inboxes newProjectTaskTriggerRunner opens. Records carry binding
   * identity, never event payloads or credentials. Omitted uses the SDK's default Trigger logger; operation
   * Steps do not log.
   */
  logger?: TriggerLogger;
}

/** Bounded provider exchange, including failures before or after dispatch. */
export type Exchange =
  | { response: ProviderResponse; isTooLarge: boolean; reflectsSecret: boolean; hasBodyReadFailed?: boolean }
  | { error: 'beforeSend' | 'afterSend' | 'notBuilt' | 'interrupted' };

/**
 * Authenticated Asana API client shared by operation-specific Step factories and the taskChanged Trigger.
 * The constructor throws TypeError for an invalid endpoint, a non-positive maxResponseBytes, or a
 * pollIntervalMs under 5000.
 */
export class Client {
  readonly endpoint: string;
  readonly maxResponseBytes: number;
  /** Delay between taskChanged polls of one binding, in milliseconds; at least 5000, 30000 by default. */ readonly pollIntervalMs: number;
  /** The taskChanged Trigger logger from ClientOptions, or undefined for the SDK default. */ readonly triggerLogger: TriggerLogger | undefined;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate settings and own the credential source without resolving a secret. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: ClientOptions = {}) {
    if (!credentials) throw new TypeError('Asana credential provider is required');
    this.endpoint = validateBaseURL(config.endpoint || publicEndpoint);
    this.maxResponseBytes = config.maxResponseBytes || 4_194_304;
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes < 1) throw new TypeError('Asana maxResponseBytes must be positive');
    this.pollIntervalMs = config.pollIntervalMs || 30_000;
    if (!Number.isSafeInteger(this.pollIntervalMs) || this.pollIntervalMs < minimumPollIntervalMs) throw new TypeError('Asana pollInterval must be at least 5s');
    this.triggerLogger = options.logger;
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the task list query. */ listTasks(): ListTasksOperation { return new ListTasksOperation(this); }
  /** Bind the task detail query. */ getTask(): GetTaskOperation { return new GetTaskOperation(this); }
  /** Bind the task create mutation. */ createTask(): CreateTaskOperation { return new CreateTaskOperation(this); }
  /** Bind the absolute task update mutation. */ updateTask(): UpdateTaskOperation { return new UpdateTaskOperation(this); }
  /** Bind the comment create mutation. */ addComment(): AddCommentOperation { return new AddCommentOperation(this); }

  /** Resolve the current personal token for exactly one operation attempt. */
  async token(call: Call): Promise<string | undefined> {
    const resolved = await this.tokenOrFailure(call, '');
    return 'token' in resolved ? resolved.token : undefined;
  }

  /**
   * Resolve the current personal token, or say why it is unavailable. A terminal failure, such as a
   * connection that needs reauthorization, has kind AUTHENTICATION; a transient one, such as a store or
   * credential broker read, has kind AVAILABILITY.
   */
  async tokenOrFailure(call: Call, operation: string): Promise<{ token: string } | { failure: Failure }> {
    const terminal = { failure: failure(operation, 'AUTHENTICATION', 'Asana connection credentials are unavailable') };
    let credentials: Credentials;
    try { credentials = await this.credentials.resolve(call, call.context.cancellationSignal); }
    catch (error) {
      if (isTerminalCredentialError(error)) return terminal;
      return { failure: failure(operation, 'AVAILABILITY', 'Asana connection credentials could not be read, so nothing was sent') };
    }
    if (!(credentials.accessToken instanceof SecretString)) return terminal;
    const token = credentials.accessToken.reveal();
    return isHeaderSafeCredential(token) ? { token } : terminal;
  }

  /** Send one Asana JSON request while bounding response bytes and elapsed time. */
  async exchange(call: Call, token: string, method: 'GET' | 'POST' | 'PUT', path: string, query: URLSearchParams, payload?: unknown, signal?: AbortSignal): Promise<Exchange> {
    const remaining = call.context.deadline ? call.context.deadline.getTime() - this.now().getTime() - 1_000 : 25_000;
    if (remaining < 2_500) return { error: 'beforeSend' };
    const sortedQuery = [...query.entries()].sort(([left], [right]) => Buffer.compare(Buffer.from(left), Buffer.from(right)));
    const search = new URLSearchParams(sortedQuery).toString();
    const request: ProviderRequest = {
      url: `${this.endpoint}${path}${search ? `?${search}` : ''}`,
      method,
      headers: { Authorization: `Bearer ${token}`, Accept: 'application/json', ...(payload === undefined ? {} : { 'Content-Type': 'application/json' }) },
      ...(payload === undefined ? {} : { body: Buffer.from(JSON.stringify(payload), 'utf8') }),
      maxResponseBytes: Math.max(this.maxResponseBytes, MaxErrorBodyBytes),
      timeoutMs: Math.min(20_000, remaining),
      addressPolicy: this.endpoint === publicEndpoint ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: signal ?? call.context.cancellationSignal,
    };
    try {
      const response = await this.send(request);
      const isTooLarge = response.status >= 200 && response.status < 300 && response.body.length > this.maxResponseBytes;
      return { response: { ...response, body: isTooLarge ? new Uint8Array() : response.body }, isTooLarge, reflectsSecret: Buffer.from(response.body).includes(Buffer.from(token)) };
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) return { response: { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() }, isTooLarge: true, reflectsSecret: false };
      if (error instanceof AddressRefusal || error instanceof TypeError) return { error: 'notBuilt' };
      // Keep a status that arrived before the body failed, so an accepted write is never resent.
      if ((error instanceof ProviderTransportError || error instanceof ProviderStalledError) && error.status !== undefined) return { response: { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() }, isTooLarge: false, reflectsSecret: false, hasBodyReadFailed: true };
      if (error instanceof ProviderTransportError) return { error: error.isProvablyNotSent ? 'beforeSend' : 'afterSend' };
      return { error: 'afterSend' };
    }
  }

  /** Return the current time from the client's clock. */
  currentTime(): Date { return this.now(); }

  /** Build a secret-free receipt, with no Asana request ID header. */
  receipt(call: Call, providerObjectId = ''): ReceiptDraft {
    return { callId: call.id, ...(call.idempotencyKey ? { idempotencyKey: call.idempotencyKey } : {}), provider: 'asana', ...(providerObjectId ? { providerObjectId } : {}), observedAt: this.now().toISOString() };
  }

  /** Interpret Retry-After with the same bounded SDK parser as other connectors. */
  retryAfter(exchange: Exchange): number {
    if (!('response' in exchange)) return 0;
    const value = exchange.response.headers['retry-after'];
    return parseRetryAfter(typeof value === 'string' ? value : '', this.now());
  }
}

/** Secret-free Asana failure for one manifest operation. */
/** Report a credential resolution failure that no retry fixes; others, such as store reads, may pass. */
function isTerminalCredentialError(error: unknown): boolean {
  return error instanceof ReauthorizationRequiredError || error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError || error instanceof ObjectNotFoundError
    || isCredentialMaterialError(error);
}

export function failure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { kind, provider: 'asana', operation, message };
}

/** Classify a conclusive provider status without reflecting its free-text body. */
export function rejection(operation: string, subject: string, status: number): Failure {
  const kind: Failure['kind'] = status === 400 ? 'VALIDATION' : status === 401 ? 'AUTHENTICATION' : status === 402 || status === 403 ? 'AUTHORIZATION' : status === 404 ? 'NOT_FOUND' : status === 409 ? 'CONFLICT' : 'PROVIDER_REJECTION';
  return failure(operation, kind, `Asana rejected the ${subject} with HTTP ${status}`);
}

/** Read the case-insensitive top-level fields of an Asana API response. */
export function responseEnvelope(exchange: Exchange): Record<string, unknown> {
  if (!('response' in exchange)) throw new TypeError('Asana response is unavailable');
  const parsed: unknown = JSON.parse(Buffer.from(exchange.response.body).toString('utf8'));
  if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) throw new TypeError('invalid Asana envelope');
  return Object.fromEntries(Object.entries(parsed).map(([key, value]) => [key.toLowerCase(), value]));
}

/** Decode the required Asana resource object. */
export function dataObject(exchange: Exchange): Record<string, unknown> {
  const data = responseEnvelope(exchange).data;
  if (!data || typeof data !== 'object' || Array.isArray(data)) throw new TypeError('response has no data object');
  return Object.fromEntries(Object.entries(data).map(([key, value]) => [key.toLowerCase(), value]));
}
