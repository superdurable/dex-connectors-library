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
  parseRetryAfter,
  type ProviderRequest,
  type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import { parseTree, type ParseError } from 'jsonc-parser';
import type { CloseRequestSender } from './client.js';

/** Dispatch one DELETE. A previous unconfirmed attempt keeps a later refusal retryable. */
export async function deleteRecord<Output>(
  call: Call,
  operation: string,
  buildRequest: () => Promise<ProviderRequest>,
  send: CloseRequestSender,
  limit: number,
  absent: Output,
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
  let oversized = false;
  try {
    response = await send(request);
  } catch (error) {
    if (!(error instanceof BodyTooLargeError) || error.status === undefined) {
      return newMutationRetry(failure('TRANSPORT', 'provider request failed'));
    }
    response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
    oversized = true;
  }
  const { status, body } = response;
  const header = response.headers['retry-after'];
  const after = parseRetryAfter(Array.isArray(header) ? (header[0] ?? '') : (header ?? ''));
  if (status === 429) return newMutationRetry(failure('RATE_LIMIT', 'provider rate limit'), after);
  if (status === 408 || status === 409 || status >= 500) {
    return newMutationRetry(failure('AVAILABILITY', 'provider temporarily unavailable'), after);
  }
  const tooLarge = oversized || body.length > limit;
  if (status !== 200) {
    if (tooLarge || priorAttempt || !isDefiniteRefusal(status, body)) {
      return newMutationRetry(failure('TRANSPORT', 'provider write outcome is unknown'));
    }
    if (status === 404) return newMutationBranch('deleted', absent, {});
    const kind = status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION';
    return newMutationBranch(
      'providerRejected',
      empty,
      {},
      failure(kind, `provider rejected HTTP ${status}`),
    );
  }
  if (tooLarge)
    return newMutationRetry(failure('RESPONSE_TOO_LARGE', 'provider response exceeded configured limit'));
  const envelope = rawEnvelope(body);
  if (!envelope) return newMutationRetry(failure('PROTOCOL', 'provider returned unusable JSON'));
  if (
    envelope.get('success') === 'false' ||
    ['error', 'errors'].some((key) => hasContent(envelope.get(key)))
  ) {
    return newMutationRetry(failure('PROTOCOL', 'provider write response is contradictory'));
  }
  return newMutationBranch('deleted', absent, {});
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function isDefiniteRefusal(status: number, body: Uint8Array): boolean {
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
