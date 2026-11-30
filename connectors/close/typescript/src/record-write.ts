// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  newMutationBranch,
  newMutationRetry,
  type Call,
  type Failure,
  type MutationAttempt,
} from '@superdurable/connectors-sdk';
import {
  BodyTooLargeError,
  ProviderStalledError,
  ProviderTransportError,
  parseRetryAfter,
  type ProviderRequest,
  type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import { parseTree, type ParseError } from 'jsonc-parser';
import type { CloseRequestSender } from './client.js';

/** HTTP status evidence remains available when the transport fails while reading the body. */
export function isResponseReadError(
  error: unknown,
): error is BodyTooLargeError | ProviderTransportError | ProviderStalledError {
  return (
    error instanceof BodyTooLargeError ||
    error instanceof ProviderTransportError ||
    error instanceof ProviderStalledError
  );
}

type Confirmation<Output> = { deleted: Output } | { updated: (body: Uint8Array) => Output };

/** Classify an absolute replacement or deletion, retaining uncertainty from a previous attempt. */
export async function writeRecord<Output>(
  call: Call,
  operation: string,
  buildRequest: () => Promise<ProviderRequest>,
  send: CloseRequestSender,
  limit: number,
  confirmation: Confirmation<Output>,
  empty: Output,
): Promise<MutationAttempt<Output>> {
  const failure = (kind: Failure['kind'], message: string): Failure => ({
    kind,
    provider: 'close',
    operation,
    message,
  });
  const priorAttempt = call.context.attempt > 1;
  let request: ProviderRequest;
  try {
    request = await buildRequest();
  } catch {
    if (priorAttempt) return newMutationRetry(failure('TRANSPORT', 'an earlier write remains unconfirmed'));
    return newMutationBranch(
      'defect',
      empty,
      {},
      failure('AUTHENTICATION', 'connection credentials are unavailable or invalid'),
    );
  }
  let response: ProviderResponse;
  let readFailure: Failure['kind'] | undefined;
  try {
    response = await send(request);
  } catch (error) {
    if (!isResponseReadError(error) || error.status === undefined) {
      return newMutationRetry(failure('TRANSPORT', 'provider request failed'));
    }
    response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
    readFailure = error instanceof BodyTooLargeError ? 'RESPONSE_TOO_LARGE' : 'TRANSPORT';
  }
  const { status, body } = response;
  const header = response.headers['retry-after'];
  const after = parseRetryAfter(Array.isArray(header) ? (header[0] ?? '') : (header ?? ''));
  if (status === 429) return newMutationRetry(failure('RATE_LIMIT', 'provider rate limit'), after);
  if (status === 408 || status === 409 || status >= 500) {
    return newMutationRetry(failure('AVAILABILITY', 'provider temporarily unavailable'), after);
  }
  if (body.length > limit) readFailure = 'RESPONSE_TOO_LARGE';
  if (status !== 200) {
    if (readFailure || priorAttempt || !isDefiniteRefusal(status, body)) {
      return newMutationRetry(failure('TRANSPORT', 'provider write outcome is unknown'));
    }
    if (status === 404) {
      if ('deleted' in confirmation) return newMutationBranch('deleted', confirmation.deleted, {});
      return newMutationBranch(
        'notFound',
        empty,
        {},
        failure('NOT_FOUND', 'provider resource was not found'),
      );
    }
    const kind = status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION';
    return newMutationBranch(
      'providerRejected',
      empty,
      {},
      failure(kind, `provider rejected HTTP ${status}`),
    );
  }
  if (readFailure) return newMutationRetry(failure(readFailure, 'Provider response was incomplete'));
  const envelope = rawEnvelope(body);
  if (!envelope) return newMutationRetry(failure('PROTOCOL', 'provider returned unusable JSON'));
  if (
    envelope.get('success') === 'false' ||
    ['error', 'errors'].some((key) => hasContent(envelope.get(key)))
  ) {
    return newMutationRetry(failure('PROTOCOL', 'provider write response is contradictory'));
  }
  if ('deleted' in confirmation) return newMutationBranch('deleted', confirmation.deleted, {});
  try {
    return newMutationBranch('updated', confirmation.updated(body), {});
  } catch {
    return newMutationRetry(failure('PROTOCOL', 'provider returned unusable JSON'));
  }
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

export function isDefiniteRefusal(status: number, body: Uint8Array): boolean {
  if (!refusalStatuses.has(status)) return false;
  const envelope = rawEnvelope(body);
  if (!envelope || envelope.get('success') === 'true') return false;
  if (['data', 'result', 'results'].some((key) => hasContent(envelope.get(key)))) return false;
  return ['code', 'message', 'error', 'errors', 'errorInfo'].some((key) => {
    const value = envelope.get(key);
    return value !== '""' && hasContent(value);
  });
}

function hasContent(value: string | undefined): boolean {
  return value !== undefined && value !== 'null' && value !== '[]' && value !== '{}';
}

function rawEnvelope(body: Uint8Array): Map<string, string> | undefined {
  // Go tests refusal evidence against raw field bytes, including whitespace inside empty containers.
  const source = Buffer.from(body).toString('utf8');
  const errors: ParseError[] = [];
  try {
    const tree = parseTree(source, errors, { disallowComments: true, allowTrailingComma: false });
    if (!tree || tree.type !== 'object' || errors.length) return undefined;
    const fields = new Map<string, string>();
    for (const property of tree.children ?? []) {
      const [key, value] = property.children ?? [];
      if (!key || typeof key.value !== 'string' || !value) return undefined;
      fields.set(key.value, source.slice(value.offset, value.offset + value.length));
    }
    return fields;
  } catch {
    return undefined;
  }
}
