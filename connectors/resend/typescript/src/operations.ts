// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  newMutationBranch,
  newMutationRetry,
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
import { parseRetryAfter } from '@superdurable/connectors-sdk/providerhttp';
import { GetEmailDefinition, SendEmailDefinition } from './generated/definitions.js';
import { parseJSONNumberTokens } from './generated/models.js';
import type { Email, GetEmailInput, SendEmailInput, SentEmail } from './generated/models.js';
import * as routes from './resource-paths.js';
import * as records from './resource-fields.js';
import type { ResendClient, ResendResponse } from './client.js';

const emptySent: SentEmail = { id: '' };

/** Bind an idempotent resource mutation and validate its provider acknowledgement. */
export class ResendResourceMutation<I, O> implements Mutation<I, O> {
  constructor(
    private readonly client: ResendClient,
    private readonly contract: MutationDefinition,
    private readonly path: (input: I) => string,
    private readonly decode: (value: unknown) => O,
    private readonly empty: () => O,
    private readonly method: 'POST' | 'DELETE' | 'PATCH' | 'PUT' = 'DELETE',
    private readonly successBranch: string = 'deleted',
    private readonly requestFields?: (value: I) => Record<string, unknown>,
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
      response = await this.client.exchange(call, apiKey, this.method, path, body, false);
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
        if (response.status === 404)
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
      return newMutationBranch(this.successBranch, this.decode(decodeObject(response.body)), {});
    } catch {
      return newMutationRetry(failure(operation, 'PROTOCOL', 'provider response is incomplete or malformed'));
    }
  }
}

function hasResendRefusal(body: Uint8Array): boolean {
  try {
    return records.hasRefusalName(decodeObject(body));
  } catch {
    return false;
  }
}

/** Send one email with the stable Dex call ID as Resend's idempotency key. */
export class SendEmailOperation implements Mutation<SendEmailInput, SentEmail> {
  /** Bind a validated Resend client. */ constructor(private readonly client: ResendClient) {}
  /** Return the generated operation contract. */ definition() {
    return SendEmailDefinition;
  }
  /** Derive the provider key from the stable call ID. */ idempotencyKey(callId: string): string {
    return callId;
  }
  /** Validate, send, and classify one attempt. */
  async invoke(call: Call, input: SendEmailInput): Promise<MutationAttempt<SentEmail>> {
    const operation = 'sendEmail';
    if (!input || !input.from || !input.to?.length || !input.subject || !input.html)
      return newMutationBranch(
        'defect',
        emptySent,
        {},
        failure(operation, 'VALIDATION', 'from, to, subject, and html are required'),
      );
    if (input.to.some((recipient) => !recipient))
      return newMutationBranch(
        'defect',
        emptySent,
        {},
        failure(operation, 'VALIDATION', 'recipient cannot be blank'),
      );
    if (!call.idempotencyKey || Buffer.byteLength(call.idempotencyKey) > 256)
      return newMutationBranch(
        'defect',
        emptySent,
        {},
        failure(operation, 'VALIDATION', 'idempotency key is invalid'),
      );
    const { apiKey, isTransient } = await this.client.resolveAPIKeyResolution(call);
    if (isTransient)
      return newMutationRetry(
        failure(
          operation,
          'AVAILABILITY',
          'connection credentials are temporarily unavailable; nothing was sent',
        ),
      );
    if (!apiKey) return credentialDefect(operation, emptySent);
    let response: ResendResponse;
    try {
      response = await this.client.exchange(
        call,
        apiKey,
        'POST',
        '/emails',
        Buffer.from(
          JSON.stringify({ from: input.from, to: input.to, subject: input.subject, html: input.html }),
        ),
      );
    } catch {
      return newMutationRetry(failure(operation, 'AVAILABILITY', 'provider request failed'));
    }
    const retry = retryResponse(operation, response);
    if (retry) return newMutationRetry(retry.failure, retry.delay);
    // The Idempotency-Key makes a resend replay the first send, so an unknown answer, including 409, retries.
    if (![200, 201, 202].includes(response.status) && !definiteRefusalStatuses.has(response.status))
      return newMutationRetry(
        failure(
          operation,
          'AVAILABILITY',
          `provider answered HTTP ${response.status}, so the outcome is unknown`,
        ),
      );
    if (![200, 201, 202].includes(response.status))
      return newMutationBranch(
        'providerRejected',
        emptySent,
        {},
        failure(
          operation,
          'PROVIDER_REJECTION',
          `provider rejected the request with HTTP ${response.status}`,
        ),
      );
    if (response.isTooLarge)
      return newMutationRetry(
        failure(operation, 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit'),
      );
    try {
      const document = decodeObject(response.body);
      if (typeof document.id !== 'string' || !document.id) throw new TypeError('email ID missing');
      return newMutationBranch('sent', { id: document.id }, {});
    } catch {
      return newMutationRetry(failure(operation, 'PROTOCOL', 'provider response is incomplete or malformed'));
    }
  }
}

const definiteRefusalStatuses: ReadonlySet<number> = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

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
function decodeObject(body: Uint8Array): Record<string, unknown> {
  const value: unknown = parseJSONNumberTokens(Buffer.from(body).toString('utf8'));
  if (!value || typeof value !== 'object' || Object.getPrototypeOf(value) !== Object.prototype)
    throw new TypeError('invalid response object');
  return value as Record<string, unknown>;
}
