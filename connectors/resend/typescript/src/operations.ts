// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  newMutationBranch,
  newMutationRetry,
  newMutationUncertain,
  newQueryBranch,
  newQueryRetry,
  type Call,
  type Failure,
  type Mutation,
  type MutationAttempt,
  type MutationDefinition,
  type QueryDefinition,
  type Query,
  type QueryAttempt,
} from '@superdurable/connectors-sdk';
import { Fence, InsufficientTimeError, CheckpointError } from '@superdurable/connectors-sdk/singledispatch';
import {
  parseRetryAfter,
  ProviderStalledError,
  ProviderTransportError,
} from '@superdurable/connectors-sdk/providerhttp';
import {
  GetEmailDefinition,
  SendBatchEmailsDefinition,
  SendEmailDefinition,
} from './generated/definitions.js';
import { parseJSONNumberTokens } from './generated/models.js';
import type {
  Email,
  GetEmailInput,
  SendBatchEmailsInput,
  SendEmailInput,
  SentEmail,
  SentEmailPage,
} from './generated/models.js';
import * as routes from './resource-paths.js';
import * as records from './resource-fields.js';
import type { ResendClient, ResendResponse } from './client.js';

const definiteRefusalStatuses: ReadonlySet<number> = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

const emptySent: SentEmail = { id: '' };

/** Bind an idempotent resource mutation and validate its provider acknowledgement. */
export class ResendResourceMutation<I, O> implements Mutation<I, O> {
  constructor(
    private readonly client: ResendClient,
    private readonly contract: MutationDefinition,
    private readonly path: (input: I) => string,
    private readonly decode: (value: unknown, input: I) => O,
    private readonly empty: () => O,
    private readonly method: 'POST' | 'DELETE' | 'PATCH' | 'PUT' = 'DELETE',
    private readonly successBranch: string = 'deleted',
    private readonly requestFields?: (value: I) => unknown,
    private readonly usesProviderKey = false,
  ) {}

  definition(): MutationDefinition {
    return this.contract;
  }
  idempotencyKey(callId: string): string {
    return callId;
  }

  async invoke(call: Call, input: I): Promise<MutationAttempt<O>> {
    const operation = this.contract.operation.operationId;
    let path: string;
    let body: Uint8Array | undefined;
    try {
      if (this.usesProviderKey && (!call.idempotencyKey || Buffer.byteLength(call.idempotencyKey) > 256))
        throw new RangeError('invalid provider idempotency key');
      path = this.path(input);
      if (this.requestFields) body = new TextEncoder().encode(JSON.stringify(this.requestFields(input)));
    } catch {
      return newMutationBranch(
        'defect',
        this.empty(),
        {},
        failure(operation, 'VALIDATION', 'invalid Resend resource identifier'),
      );
    }
    const { apiKey, isTransient } = await this.client.resolveAPIKeyResolution(call);
    if (isTransient)
      return newMutationRetry(
        failure(operation, 'AVAILABILITY', 'connection credentials are temporarily unavailable'),
      );
    if (!apiKey) return credentialDefect(operation, this.empty());
    let response: ResendResponse;
    try {
      response = await this.client.exchange(call, apiKey, this.method, path, body, this.usesProviderKey);
    } catch {
      return newMutationRetry(failure(operation, 'AVAILABILITY', 'provider request failed'));
    }
    const retry = retryResponse(operation, response);
    if (retry) return newMutationRetry(retry.failure, retry.delay);
    if (![200, 201, 202].includes(response.status)) {
      if (
        definiteRefusalStatuses.has(response.status) &&
        !response.isTooLarge &&
        hasResendRefusal(response.body)
      ) {
        if (response.status === 404 && this.contract.branches?.some((branch) => branch.id === 'notFound'))
          return newMutationBranch(
            'notFound',
            this.empty(),
            {},
            failure(operation, 'NOT_FOUND', 'provider resource was not found'),
          );
        return newMutationBranch(
          'providerRejected',
          this.empty(),
          {},
          failure(
            operation,
            'PROVIDER_REJECTION',
            `provider rejected the request with HTTP ${response.status}`,
          ),
        );
      }
      return newMutationRetry(
        failure(
          operation,
          'AVAILABILITY',
          `provider answered HTTP ${response.status}, so the outcome is unknown`,
        ),
      );
    }
    if (response.isTooLarge)
      return newMutationRetry(
        failure(operation, 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit'),
      );
    try {
      return newMutationBranch(this.successBranch, this.decode(decodeObject(response.body), input), {});
    } catch {
      return newMutationRetry(failure(operation, 'PROTOCOL', 'provider response is incomplete or malformed'));
    }
  }
}

/** Bounded Resend writes that lack a request-specific lookup and a provider key. */
export class ResendLimitedWrite<I, O> implements Mutation<I, O> {
  constructor(
    private readonly client: ResendClient,
    private readonly contract: MutationDefinition,
    private readonly path: (input: I) => string,
    private readonly decode: (value: unknown) => O,
    private readonly empty: () => O,
    private readonly successBranch: string,
    private readonly requestFields?: (input: I) => unknown,
    private readonly readBack?: (
      lookup: (path: string, allowNullDetail?: boolean) => Promise<unknown>,
      input: I,
    ) => Promise<void>,
    private readonly accepts?: (input: I, output: O) => boolean,
  ) {}

  definition(): MutationDefinition {
    return this.contract;
  }
  idempotencyKey(callId: string): string {
    return callId;
  }

  async invoke(call: Call, input: I): Promise<MutationAttempt<O>> {
    const operation = this.contract.operation.operationId;
    let path: string;
    let body: Uint8Array | undefined;
    try {
      path = this.path(input);
      const fields = this.requestFields?.(input);
      if (fields !== undefined)
        body = new TextEncoder().encode(JSON.stringify(fields, finiteJSONNumber));
    } catch {
      return newMutationBranch(
        'defect',
        this.empty(),
        {},
        failure(operation, 'VALIDATION', 'invalid Resend write input'),
      );
    }
    const configuredCap = this.contract.maxSends ?? 1;
    let fence: Fence;
    try {
      fence = new Fence(call, this.contract.stepDefaults.executeMethodTimeoutMs ?? 0, {
        maxSends: configuredCap,
      });
    } catch {
      return newMutationBranch(
        'defect',
        this.empty(),
        {},
        failure(operation, 'LOCAL_DEFECT', 'dispatch fence is unavailable'),
      );
    }
    // The Go connector preserves an unreadable heartbeat and retries without sending.
    try {
      if (call.context.hasLastHeartbeatValue()) {
        const checkpoint = call.context.getLastHeartbeatValue();
        if (checkpoint == null || typeof checkpoint !== 'object' || Array.isArray(checkpoint))
          return newMutationRetry(failure(operation, 'AVAILABILITY', 'create checkpoint cannot be trusted'));
      }
    } catch {
      return newMutationRetry(failure(operation, 'AVAILABILITY', 'create checkpoint cannot be read'));
    }
    const decision = fence.decide();
    const priorSends = decision.priorSendUpperBound ?? 0;
    if (decision.kind === 'failClosed')
      return newMutationRetry(
        failure(operation, 'AVAILABILITY', 'create checkpoint cannot be trusted'),
      );
    if (decision.kind === 'readBackRequired' || decision.kind === 'readBackThenResendAllowed') {
      if (!(await this.canFinishLookup(call, input)))
        return newMutationRetry(
          failure(operation, 'AVAILABILITY', 'provider read-back is temporarily unavailable'),
        );
      if (decision.kind === 'readBackRequired') return this.uncertain();
    }
    const key = await this.client.resolveAPIKey(call);
    if (!key) {
      if (priorSends > 0)
        return newMutationRetry(
          failure(operation, 'AVAILABILITY', 'connection unavailable after a possible create'),
        );
      try {
        await fence.recordNotSent();
      } catch {
        return newMutationRetry(failure(operation, 'AVAILABILITY', 'no-send checkpoint unavailable'));
      }
      return credentialDefect(operation, this.empty());
    }
    let response: ResendResponse | undefined;
    try {
      response = await fence.dispatch((signal) =>
        this.client.exchange(call, key, 'POST', path, body, false, signal),
      );
    } catch (error) {
      if (error instanceof CheckpointError || error instanceof InsufficientTimeError)
        return newMutationRetry(failure(operation, 'AVAILABILITY', 'create dispatch did not start'));
      if (
        (error instanceof ProviderTransportError || error instanceof ProviderStalledError) &&
        error.status !== undefined
      ) {
        response = {
          status: error.status,
          headers: error.headers ?? {},
          body: new Uint8Array(),
          isTooLarge: true,
        };
      }
    }
    const status = response?.status ?? 0;
    const retryHeader = response?.headers['retry-after'];
    const delay = parseRetryAfter(Array.isArray(retryHeader) ? (retryHeader[0] ?? '') : (retryHeader ?? ''));
    if (status === 429 || status === 503) {
      try {
        await fence.recordCanResend();
      } catch {
        return newMutationRetry(failure(operation, 'AVAILABILITY', 'retry checkpoint unavailable'));
      }
      return newMutationRetry(
        failure(operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'provider did not process create'),
        delay,
      );
    }
    if (response && !response.isTooLarge) {
      if ([200, 201, 202].includes(status)) {
        try {
          const output = this.decode(decodeObject(response.body));
          if (!this.accepts || this.accepts(input, output))
            return newMutationBranch(this.successBranch, output, {});
        } catch {
          // A malformed acknowledgement leaves this send unconfirmed.
        }
      } else if (!priorSends && definiteRefusalStatuses.has(status) && hasResendRefusal(response.body)) {
        try {
          await fence.recordCanResend();
        } catch {
          return newMutationRetry(failure(operation, 'AVAILABILITY', 'refusal checkpoint unavailable'));
        }
        if (status === 404 && this.contract.branches?.some((branch) => branch.id === 'notFound')) {
          return newMutationBranch(
            'notFound',
            this.empty(),
            {},
            failure(operation, 'NOT_FOUND', 'provider resource was not found'),
          );
        }
        return newMutationBranch(
          'providerRejected',
          this.empty(),
          {},
          failure(operation, 'PROVIDER_REJECTION', `provider rejected the request with HTTP ${status}`),
        );
      }
    }
    const retryDelay = status === 408 || status >= 500 || response?.isTooLarge ? delay : 0;
    if (priorSends + 1 >= (call.maxSendsOverride ?? configuredCap)) {
      if (!(await this.canFinishLookup(call, input)))
        return newMutationRetry(
          failure(operation, 'AVAILABILITY', 'provider read-back is unavailable'),
          retryDelay,
        );
      return this.uncertain();
    }
    return newMutationRetry(
      failure(operation, 'AVAILABILITY', 'create outcome is unknown'),
      retryDelay,
    );
  }
  private async canFinishLookup(call: Call, input: I): Promise<boolean> {
    if (!this.readBack) return true;
    try {
      await this.readBack(async (path, allowNullDetail = false) => {
        const key = await this.client.resolveAPIKey(call);
        if (!key) throw new Error('connection unavailable');
        const response = await this.client.exchange(call, key, 'GET', path);
        if (response.status === 404) return undefined;
        if (response.status !== 200 || response.isTooLarge)
          throw new Error('resource lookup unavailable');
        return decodeObject(response.body, allowNullDetail);
      }, input);
      return true;
    } catch {
      return false;
    }
  }
  private uncertain(): MutationAttempt<O> {
    return newMutationUncertain(
      this.empty(),
      failure(this.contract.operation.operationId, 'TRANSPORT', 'send cap reached without confirmation'),
      {},
    );
  }
}
function finiteJSONNumber(_key: string, value: unknown): unknown {
  if (
    (typeof value === 'number' && !Number.isFinite(value)) ||
    ['undefined', 'function', 'symbol'].includes(typeof value)
  )
    throw new TypeError('invalid JSON event payload');
  return value;
}

function hasResendRefusal(body: Uint8Array): boolean {
  try {
    return records.hasRefusalName(decodeObject(body));
  } catch {
    return false;
  }
}

/** Send one email with the stable Dex call ID as Resend's idempotency key. */
export class SendEmailOperation extends ResendResourceMutation<SendEmailInput, SentEmail> {
  /** Bind one single-message delivery to a Resend client. */
  constructor(client: ResendClient) {
    super(
      client,
      SendEmailDefinition,
      () => '/emails',
      records.decodeEmailReference,
      () => emptySent,
      'POST',
      'sent',
      (input) => emailFields(input, false),
      true,
    );
  }
}

/** Deliver up to 100 ordered messages under a stable provider key. */
export class SendBatchEmailsOperation extends ResendResourceMutation<SendBatchEmailsInput, SentEmailPage> {
  /** Bind batch delivery to a Resend client. */
  constructor(client: ResendClient) {
    super(
      client,
      SendBatchEmailsDefinition,
      () => '/emails/batch',
      (value, input) => {
        const data = records.decodeSentEmailPage(value);
        if (data.length !== input.emails?.length) throw new RangeError('batch acknowledgement count differs');
        return { data };
      },
      () => ({ data: [] }),
      'POST',
      'sent',
      (input) => {
        if (!Array.isArray(input?.emails) || input.emails.length < 1 || input.emails.length > 100)
          throw new RangeError('invalid email batch size');
        return input.emails.map((message) => emailFields(message, true));
      },
      true,
    );
  }
}

function emailFields(message: SendEmailInput, batch: boolean) {
  const present = (value: unknown) =>
    typeof value === 'string' && value.length > 0 && (!batch || !/^\p{White_Space}*$/u.test(value));
  if (
    !message ||
    ![message.from, message.subject, message.html].every(present) ||
    !Array.isArray(message.to) ||
    !message.to.length ||
    (batch && message.to.length > 50) ||
    !message.to.every(present)
  )
    throw new TypeError('invalid email fields');
  return { from: message.from, to: message.to, subject: message.subject, html: message.html };
}

/** Bind a projected Resend read to its generated operation definition. */
export class ResendResourceQuery<I, O> implements Query<I, O> {
  constructor(
    private readonly client: ResendClient,
    private readonly contract: QueryDefinition,
    private readonly success: string,
    private readonly path: (input: I) => string,
    private readonly decode: (value: unknown) => O,
    private readonly required: readonly (keyof O)[] = [],
    private readonly emptyValue?: () => O,
    private readonly project?: (input: I, value: O) => O,
  ) {}
  /** Return the manifest identity, branches and retry defaults. */
  definition(): QueryDefinition {
    return this.contract;
  }
  /** Read once and classify the provider outcome for Dex. */
  async invoke(call: Call, input: I): Promise<QueryAttempt<O>> {
    const operation = this.contract.operation.operationId;
    const empty = this.emptyValue ? this.emptyValue() : this.decode({ data: [], actions: [] });
    let route: string;
    try {
      if (!input || typeof input !== 'object' || Array.isArray(input))
        throw new TypeError('invalid Resend input');
      route = this.path(input);
    } catch {
      return newQueryBranch('defect', empty, {}, failure(operation, 'VALIDATION', 'invalid Resend input'));
    }
    const { apiKey, isTransient } = await this.client.resolveAPIKeyResolution(call);
    if (isTransient)
      return newQueryRetry(
        failure(operation, 'AVAILABILITY', 'connection credentials are temporarily unavailable'),
      );
    if (!apiKey) return credentialDefect(operation, empty);
    let response: ResendResponse;
    try {
      response = await this.client.exchange(call, apiKey, 'GET', route);
    } catch {
      return newQueryRetry(failure(operation, 'AVAILABILITY', 'provider request failed'));
    }
    const retry = retryResponse(operation, response);
    if (retry) return newQueryRetry(retry.failure, retry.delay);
    if (response.status === 404 && this.contract.branches?.some((branch) => branch.id === 'notFound'))
      return newQueryBranch(
        'notFound',
        empty,
        {},
        failure(operation, 'NOT_FOUND', 'provider resource was not found'),
      );
    if (response.status !== 200)
      return newQueryBranch(
        'providerRejected',
        empty,
        {},
        failure(
          operation,
          'PROVIDER_REJECTION',
          `provider rejected the request with HTTP ${response.status}`,
        ),
      );
    if (response.isTooLarge)
      return newQueryBranch(
        'invalidResponse',
        empty,
        {},
        failure(operation, 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit'),
      );
    try {
      const value = this.decode(decodeObject(response.body));
      if (this.required.some((field) => !value[field])) throw new TypeError('incomplete Resend resource');
      return newQueryBranch(this.success, this.project ? this.project(input, value) : value, {});
    } catch {
      return newQueryBranch(
        'invalidResponse',
        empty,
        {},
        failure(operation, 'PROTOCOL', 'provider response is incomplete or malformed'),
      );
    }
  }
}

/** Read a stored email by its Resend identifier. */
export class GetEmailOperation extends ResendResourceQuery<GetEmailInput, Email> {
  constructor(client: ResendClient) {
    super(client, GetEmailDefinition, 'found', routes.getEmail, records.decodeEmail, ['id']);
  }
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { provider: 'resend', operation, kind, message };
}
function credentialDefect<T>(operation: string, empty: T): QueryAttempt<T> {
  return newQueryBranch(
    'defect',
    empty,
    {},
    failure(operation, 'AUTHENTICATION', 'connection credentials or request are invalid'),
  );
}
function retryResponse(
  operation: string,
  response: ResendResponse,
): { failure: Failure; delay: number } | undefined {
  if (response.status !== 429 && response.status !== 408 && response.status < 500) return undefined;
  const isRateLimit = response.status === 429;
  const header = response.headers['retry-after'];
  return {
    failure: failure(
      operation,
      isRateLimit ? 'RATE_LIMIT' : 'AVAILABILITY',
      isRateLimit ? 'provider rate limited the request' : 'provider is temporarily unavailable',
    ),
    delay: parseRetryAfter(Array.isArray(header) ? (header[0] ?? '') : (header ?? '')),
  };
}
function decodeObject(body: Uint8Array, allowNullDetail = false): Record<string, unknown> {
  const value: unknown = parseJSONNumberTokens(Buffer.from(body).toString('utf8'));
  if (allowNullDetail && value === null) return {};
  if (!value || typeof value !== 'object' || Object.getPrototypeOf(value) !== Object.prototype)
    throw new TypeError('invalid response object');
  return value as Record<string, unknown>;
}
