// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type Query, type QueryAttempt,
} from '@superdurable/connectors-sdk';
import { CheckpointError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import { CreateMonitorDefinition, DeleteMonitorDefinition, GetMonitorDefinition, UpdateMonitorDefinition } from './generated/definitions.js';
import type { CreateMonitorInput, DeleteMonitorInput, DeletedMonitor, GetMonitorInput, Monitor, UpdateMonitorInput } from './generated/models.js';
import type { DatadogClient, MonitorExchange } from './client.js';

const emptyMonitor = (): Monitor => ({ id: 0, name: '', type: '', overall_state: '' });
const emptyDeletedMonitor = (): DeletedMonitor => ({ monitorId: 0 });
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** Read one monitor's public identity and state. */
export class GetMonitorOperation implements Query<GetMonitorInput, Monitor> {
  /** Bind one Datadog client. */
  constructor(private readonly client: DatadogClient) {}
  /** Return the generated lookup contract. */
  definition() { return GetMonitorDefinition; }
  /** Validate one monitor ID and return the matching metadata. */
  async invoke(call: Call, input: GetMonitorInput): Promise<QueryAttempt<Monitor>> {
    const operation = 'getMonitor';
    if (!isMonitorID(input.monitorId))
      return newQueryBranch('defect', emptyMonitor(), {}, failure(operation, 'VALIDATION', 'monitorId must be positive'));
    const reply = await this.client.exchange(call, operation, monitorPath(input.monitorId), new URLSearchParams());
    if ('retry' in reply) return newQueryRetry(reply.failure, reply.retryAfterMs);
    if ('branch' in reply) {
      const branch = reply.branch === 'providerRejected' && reply.failure.kind === 'NOT_FOUND' ? 'notFound' : reply.branch;
      return newQueryBranch(branch, emptyMonitor(), {}, reply.failure);
    }
    const value = monitorForID(input.monitorId, reply.response.body);
    if (!value) return newQueryBranch('invalidResponse', emptyMonitor(), {}, failure(operation, 'PROTOCOL', 'response was malformed'));
    return newQueryBranch('found', value);
  }
}

/** Set supplied monitor fields to absolute values. */
export class UpdateMonitorOperation implements Mutation<UpdateMonitorInput, Monitor> {
  /** Bind one Datadog client. */
  constructor(private readonly client: DatadogClient) {}
  /** Return the generated update contract. */
  definition() { return UpdateMonitorDefinition; }
  /** Correlate a repeat-safe update with its Dex call. */
  idempotencyKey(callId: string): string { return callId; }
  /** Send an absolute update and verify the returned monitor ID. */
  async invoke(call: Call, input: UpdateMonitorInput): Promise<MutationAttempt<Monitor>> {
    const operation = 'updateMonitor';
    const { name, message, query } = input;
    if (!isMonitorID(input.monitorId) || (name == null && message == null && query == null) ||
        (name != null && !validMonitorText(name)) || (message != null && !validMonitorText(message, true)) ||
        (query != null && !validMonitorText(query)))
      return monitorBranch(operation, 'defect', emptyMonitor(), 'VALIDATION', 'a positive monitorId and at least one valid field are required');
    const body = encodeBody({ ...(name != null ? { name } : {}), ...(message != null ? { message } : {}), ...(query != null ? { query } : {}) });
    if (body.length > 1 << 20)
      return monitorBranch(operation, 'defect', emptyMonitor(), 'VALIDATION', 'monitor update exceeds the 1 MiB request limit');
    const response = await this.client.monitorExchange(call, operation, 'PUT', monitorPath(input.monitorId), body);
    return writeResult(operation, response, 'updated', emptyMonitor(), value => monitorForID(input.monitorId, value));
  }
}

/** Delete a monitor by ID without forcing dependent deletions. */
export class DeleteMonitorOperation implements Mutation<DeleteMonitorInput, DeletedMonitor> {
  /** Bind one Datadog client. */
  constructor(private readonly client: DatadogClient) {}
  /** Return the generated deletion contract. */
  definition() { return DeleteMonitorDefinition; }
  /** Correlate a repeat-safe delete with its Dex call. */
  idempotencyKey(callId: string): string { return callId; }
  /** Confirm the provider's deletion ID. */
  async invoke(call: Call, input: DeleteMonitorInput): Promise<MutationAttempt<DeletedMonitor>> {
    const operation = 'deleteMonitor';
    if (!isMonitorID(input.monitorId))
      return monitorBranch(operation, 'defect', emptyDeletedMonitor(), 'VALIDATION', 'monitorId must be positive');
    const response = await this.client.monitorExchange(call, operation, 'DELETE', monitorPath(input.monitorId));
    return writeResult(operation, response, 'deleted', emptyDeletedMonitor(), value =>
      decodeObject(value)?.deleted_monitor_id === input.monitorId ? { monitorId: input.monitorId } : undefined);
  }
}

/** Create a metric alert monitor with a durable limit on possible sends. */
export class CreateMonitorOperation implements Mutation<CreateMonitorInput, Monitor> {
  /** Bind one Datadog client. */
  constructor(private readonly client: DatadogClient) {}
  /** Return the generated creation contract. */
  definition() { return CreateMonitorDefinition; }
  /** Use the stable Dex call identity for dispatch checkpoints. */
  idempotencyKey(callId: string): string { return callId; }
  /** Confirm any checkpointed monitor before sending another request. */
  async invoke(call: Call, input: CreateMonitorInput): Promise<MutationAttempt<Monitor>> {
    const operation = 'createMonitor';
    if (![input.name, input.query, input.message].every(value => validMonitorText(value)))
      return monitorBranch(operation, 'defect', emptyMonitor(), 'VALIDATION', 'name, metric query, and message must be valid nonblank UTF-8');
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(CreateMonitorDefinition);
    let fence: ReturnType<typeof newFence>;
    try { fence = newFence(call, CreateMonitorDefinition.stepDefaults?.executeMethodTimeoutMs ?? 0, { maxSends }); }
    catch {
      return monitorBranch(operation, 'defect', emptyMonitor(), 'LOCAL_DEFECT', 'monitor creation checkpoint could not be initialized');
    }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return monitorRetry(operation, 'AVAILABILITY', 'monitor creation checkpoint is unreadable');
    if (decision.marker?.providerId) return this.readCreatedMonitor(call, input.name, decision.marker.providerId);
    if (decision.kind === 'readBackRequired') return uncertainMonitor('earlier monitor creation may have applied without a confirmed ID');
    const prior = decision.priorSendUpperBound ?? 0;
    if (!await this.client.hasMonitorCredentials(call)) {
      if (prior) return monitorRetry(operation, 'AVAILABILITY', 'earlier monitor creation may have succeeded');
      if (decision.kind === 'sendAllowed') {
        try { await fence.recordNotSent(); }
        catch (error) { if (!(error instanceof CheckpointError)) throw error; }
      }
      return monitorBranch(operation, 'defect', emptyMonitor(), 'AUTHENTICATION', 'Datadog credentials are unavailable or invalid');
    }
    const body = encodeBody({ name: input.name, type: 'metric alert', query: input.query, message: input.message });
    if (body.length > 1 << 20)
      return monitorBranch(operation, 'defect', emptyMonitor(), 'VALIDATION', 'monitor request exceeds the size limit');
    const send = this.client.monitorExchange.bind(this.client, call, operation, 'POST', '/api/v1/monitor', body);
    let response: MonitorExchange;
    try { response = await fence.dispatch(send); }
    catch (error) {
      if (error instanceof CheckpointError || error instanceof InsufficientTimeError ||
          error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError))
        return monitorRetry(operation, 'AVAILABILITY', 'monitor creation was not dispatched after checkpoint');
      throw error;
    }
    if (response.localFailure) {
      await recordResend(fence);
      return monitorRetry(operation, response.localFailure.kind, 'Datadog credentials became unavailable before dispatch');
    }
    if (response.status === 429 || response.status === 503) {
      await recordResend(fence);
      return statusRetry(operation, response);
    }
    if (response.error === 'request' || response.status === 408 || response.status >= 500)
      return unknownMonitor(prior, maxSends, 'Datadog monitor creation outcome is unknown', response.retryAfterMs);
    if (response.status !== 200 && response.status !== 201) {
      if (response.error || prior || !isDefiniteRefusal(response))
        return unknownMonitor(prior, maxSends, 'earlier monitor creation may have applied before a later refusal');
      if (!await recordResend(fence)) return monitorRetry(operation, 'AVAILABILITY', 'refusal checkpoint unavailable');
      return monitorBranch(operation, 'providerRejected', emptyMonitor(), statusFailureKind(response.status), `Datadog rejected monitor creation with HTTP ${response.status}`);
    }
    if (response.error) return unknownMonitor(prior, maxSends, 'Datadog accepted monitor creation without a usable response');
    const monitor = decodeMonitor(response.body);
    if (!monitor || !isMonitorID(monitor.id))
      return unknownMonitor(prior, maxSends, 'Datadog accepted monitor creation without a confirmed monitor ID');
    const monitorID = String(monitor.id);
    try { await fence.recordProviderId(monitorID); }
    catch (error) { if (!(error instanceof CheckpointError)) throw error; }
    if (monitor.name !== input.name || monitor.type !== 'metric alert')
      return this.readCreatedMonitor(call, input.name, monitorID);
    return newMutationBranch('created', monitor, { providerObjectId: monitorID });
  }

  private async readCreatedMonitor(call: Call, name: string, monitorID: string): Promise<MutationAttempt<Monitor>> {
    const operation = 'createMonitor';
    if (!/^[0-9]+$/.test(monitorID) || !isMonitorID(Number(monitorID)))
      return uncertainMonitor('created monitor identity differs from the request');
    const response = await this.client.monitorExchange(call, operation, 'GET', '/api/v1/monitor/' + monitorID);
    if (response.localFailure || response.error === 'request')
      return monitorRetry(operation, 'AVAILABILITY', 'created monitor read-back is unavailable');
    if (shouldRetry(response.status)) return statusRetry(operation, response);
    if (response.status !== 200) return uncertainMonitor('created monitor could not be read back');
    if (response.error) return monitorRetry(operation, 'PROTOCOL', 'created monitor read-back was interrupted');
    const monitor = decodeMonitor(response.body);
    if (!monitor || String(monitor.id) !== monitorID || monitor.name !== name || monitor.type !== 'metric alert')
      return uncertainMonitor('created monitor identity differs from the request');
    return newMutationBranch('created', monitor, { providerObjectId: monitorID });
  }
}

function isMonitorID(value: unknown): value is number {
  return typeof value === 'number' && Number.isSafeInteger(value) && value > 0;
}

function monitorPath(id: number): string { return `/api/v1/monitor/${id}`; }

function validMonitorText(value: string, allowBlank = false): boolean {
  return (allowBlank || value.trim().length > 0) && Buffer.byteLength(value) <= 100_000 && Buffer.from(value).toString('utf8') === value;
}

function encodeBody(fields: Record<string, string>): Uint8Array {
  return Buffer.from(JSON.stringify(fields).replace(/[<>&\u2028\u2029]/g, character =>
    '\\u' + character.charCodeAt(0).toString(16).padStart(4, '0')));
}

function decodeObject(body: Uint8Array): Record<string, unknown> | undefined {
  try {
    const value: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
    return typeof value === 'object' && value !== null && !Array.isArray(value) ? value as Record<string, unknown> : undefined;
  } catch { return undefined; }
}

function decodeMonitor(body: Uint8Array): Monitor | undefined {
  const fields = decodeObject(body);
  if (!fields) return undefined;
  const { id = 0, name = '', type = '', overall_state: overallState = '' } = fields;
  if (typeof (id ?? 0) !== 'number' || !Number.isSafeInteger(id ?? 0) ||
      typeof (name ?? '') !== 'string' || typeof (type ?? '') !== 'string' || typeof (overallState ?? '') !== 'string') return undefined;
  return { id: (id ?? 0) as number, name: (name ?? '') as string, type: (type ?? '') as string, overall_state: (overallState ?? '') as string };
}

function monitorForID(monitorID: number, body: Uint8Array): Monitor | undefined {
  const monitor = decodeMonitor(body);
  return monitor?.id === monitorID && monitor.name.trim() && monitor.type.trim() ? monitor : undefined;
}

function isDefiniteRefusal(response: MonitorExchange): boolean {
  if (!refusalStatuses.has(response.status)) return false;
  const body = decodeObject(response.body);
  const errors = body?.errors;
  return body !== undefined && !Object.hasOwn(body, 'id') && Array.isArray(errors) &&
    errors.every(value => value === null || typeof value === 'string') &&
    errors.some(value => typeof value === 'string' && value.trim());
}

function shouldRetry(status: number): boolean {
  return status === 408 || status === 409 || status === 429 || status >= 500;
}

function writeResult<Output>(
  operation: string, response: MonitorExchange, happy: string, empty: Output,
  decode: (body: Uint8Array) => Output | undefined,
): MutationAttempt<Output> {
  if (response.localFailure) return newMutationBranch('defect', empty, {}, response.localFailure);
  if (response.error === 'request') return monitorRetry(operation, 'TRANSPORT', 'Datadog request failed');
  if (shouldRetry(response.status)) return statusRetry(operation, response);
  if (response.status !== 200) {
    if (response.error || !isDefiniteRefusal(response)) return monitorRetry(operation, 'AVAILABILITY', 'Datadog write outcome is unknown');
    return monitorBranch(operation, response.status === 404 ? 'notFound' : 'providerRejected', empty, statusFailureKind(response.status), `Datadog returned HTTP ${response.status}`);
  }
  if (response.error === 'tooLarge') return monitorRetry(operation, 'RESPONSE_TOO_LARGE', 'Datadog response exceeded the configured limit');
  if (response.error) return monitorRetry(operation, 'TRANSPORT', 'Datadog response was interrupted');
  const value = decode(response.body);
  if (value === undefined) return monitorRetry(operation, 'PROTOCOL', 'Datadog returned an invalid monitor response');
  return newMutationBranch(happy, value);
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { provider: 'datadog', operation, kind, message };
}

function monitorBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind'], message: string): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, failure(operation, kind, message));
}

function monitorRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind, message), delay);
}

function statusFailureKind(status: number): Failure['kind'] {
  switch (status) {
    case 401: return 'AUTHENTICATION';
    case 403: return 'AUTHORIZATION';
    case 404: return 'NOT_FOUND';
    case 400: case 422: return 'VALIDATION';
    default: return 'PROVIDER_REJECTION';
  }
}

function statusRetry<Output>(operation: string, response: MonitorExchange): MutationAttempt<Output> {
  return monitorRetry(operation, response.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', `Datadog returned HTTP ${response.status}`, response.retryAfterMs);
}

function uncertainMonitor(message: string): MutationAttempt<Monitor> {
  return newMutationUncertain(emptyMonitor(), failure('createMonitor', 'TRANSPORT', message));
}

function unknownMonitor(prior: number, maxSends: number, message: string, delay = 0): MutationAttempt<Monitor> {
  return prior + 1 >= maxSends ? uncertainMonitor(message) : monitorRetry('createMonitor', 'AVAILABILITY', message, delay);
}

async function recordResend(fence: ReturnType<typeof newFence>): Promise<boolean> {
  try { await fence.recordCanResend(); return true; }
  catch (error) {
    if (!(error instanceof CheckpointError)) throw error;
    return false;
  }
}
