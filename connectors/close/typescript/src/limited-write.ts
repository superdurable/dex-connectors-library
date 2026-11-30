// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  newMutationBranch,
  newMutationRetry,
  newMutationUncertain,
  type Call,
  type Failure,
  type Mutation,
  type MutationAttempt,
  type MutationDefinition,
} from '@superdurable/connectors-sdk';
import { Fence, CheckpointError, InsufficientTimeError } from '@superdurable/connectors-sdk/singledispatch';
import {
  ProviderTransportError,
  parseRetryAfter,
  type ProviderRequest,
  type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import type { CloseRequestSender } from './client.js';
import { hasRecordID } from './records.js';
import { isDefiniteRefusal, isResponseReadError } from './record-write.js';

import type { RecordTarget } from './write-targets.js';

type RequestBuilder = (
  call: Call,
  method: string,
  path: string,
  body: Uint8Array,
) => Promise<ProviderRequest>;
type WriteTarget<Input, Output> = RecordTarget<Output> &
  (
    | { kind: 'create'; success?: 'logged'; encode: (input: Input) => Uint8Array }
    | { kind: 'sendDraft'; identify: (input: Input) => string; sent: (output: Output) => boolean }
  );

/** Track possible sends across attempts and recover confirmed writes using the persisted provider ID. */
export class LimitedRecordWrite<Input, Output extends { id: string }> implements Mutation<Input, Output> {
  constructor(
    private readonly contract: MutationDefinition,
    private readonly target: WriteTarget<Input, Output>,
    private readonly requestFor: RequestBuilder,
    private readonly send: CloseRequestSender,
    private readonly limit: number,
  ) {}
  definition(): MutationDefinition {
    return this.contract;
  }
  idempotencyKey(callId: string): string {
    return callId;
  }
  async invoke(call: Call, input: Input): Promise<MutationAttempt<Output>> {
    let path = this.target.collection;
    let body: Uint8Array;
    try {
      if (this.target.kind === 'create') body = this.target.encode(input);
      else {
        const id = this.target.identify(input);
        if (!hasRecordID(id, this.target.prefix)) throw new TypeError('invalid draft ID');
        path += id + '/';
        body = Buffer.from('{"status":"outbox"}');
      }
    } catch {
      return newMutationBranch(
        'defect',
        this.target.empty(),
        {},
        this.failure('VALIDATION', 'Invalid Close write input'),
      );
    }
    const cap = call.maxSendsOverride ?? this.contract.maxSends ?? 3;
    let fence: Fence;
    try {
      fence = new Fence(call, this.contract.stepDefaults.executeMethodTimeoutMs ?? 45000, { maxSends: cap });
    } catch {
      return newMutationBranch(
        'defect',
        this.target.empty(),
        {},
        this.failure('LOCAL_DEFECT', 'Invalid dispatch fence'),
      );
    }
    const decision = fence.decide();
    if (decision.kind === 'failClosed')
      return this.retry('TRANSPORT', 'Dispatch checkpoint could not be trusted');
    const prior = decision.priorSendUpperBound;
    if (prior === undefined) return this.retry('TRANSPORT', 'Dispatch checkpoint lacks a send count');
    let request: ProviderRequest;
    try {
      request = await this.requestFor(call, this.target.kind === 'create' ? 'POST' : 'PUT', path, body);
    } catch {
      return prior
        ? this.retry('TRANSPORT', 'Earlier write remains unconfirmed')
        : newMutationBranch(
            'defect',
            this.target.empty(),
            {},
            this.failure('AUTHENTICATION', 'Connection credentials unavailable'),
          );
    }
    const saved = decision.marker?.providerId;
    if ((this.target.kind === 'sendDraft' && prior > 0) || (this.target.kind === 'create' && saved)) {
      if (this.target.kind === 'create' && !hasRecordID(saved, this.target.prefix))
        return this.unknown(false, 'PROTOCOL', 'Invalid saved provider ID');
      const readURL = this.target.kind === 'create' ? request.url + saved + '/' : request.url;
      const readRequest = { ...request, method: 'GET', url: readURL, headers: { ...request.headers } };
      delete readRequest.body;
      delete readRequest.headers['Content-Type'];
      const result = await this.readBack(readRequest);
      if (result) return result;
    }
    if (decision.kind === 'readBackRequired')
      return this.unknown(false, 'TRANSPORT', 'Earlier write cannot be confirmed');
    return this.dispatch(request, fence, prior, cap);
  }
  private async dispatch(
    request: ProviderRequest,
    fence: Fence,
    prior: number,
    cap: number,
  ): Promise<MutationAttempt<Output>> {
    const canResend = prior + 1 < cap;
    let response: ProviderResponse;
    let incomplete = false;
    try {
      response = await fence.dispatch((signal) => this.send({ ...request, signal }));
    } catch (error) {
      if (error instanceof CheckpointError || error instanceof InsufficientTimeError)
        return this.retry('AVAILABILITY', 'Write was not dispatched');
      if (error instanceof ProviderTransportError && error.isProvablyNotSent) {
        try {
          await fence.recordCanResend();
        } catch {
          return this.retry('AVAILABILITY', 'Dispatch checkpoint unavailable');
        }
        return this.retry('TRANSPORT', 'Write was not dispatched');
      }
      if (!isResponseReadError(error) || error.status === undefined)
        return this.unknown(canResend, 'TRANSPORT', 'Write outcome is unknown');
      response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
      incomplete = true;
    }
    return this.classify(response, incomplete, fence, prior, canResend);
  }
  private async classify(
    response: ProviderResponse,
    incomplete: boolean,
    fence: Fence,
    prior: number,
    canResend: boolean,
  ): Promise<MutationAttempt<Output>> {
    const status = response.status;
    if (status === 429 || status === 503) {
      try {
        await fence.recordCanResend();
      } catch {
        return this.retry('AVAILABILITY', 'Retry checkpoint unavailable');
      }
      const header = response.headers['retry-after'];
      const delay = parseRetryAfter(Array.isArray(header) ? (header[0] ?? '') : (header ?? ''));
      return this.retry(
        status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY',
        'Provider did not process write',
        delay,
      );
    }
    if (status >= 500 || status === 408)
      return this.unknown(canResend, 'AVAILABILITY', 'Write outcome is unknown');
    const isAccepted = status === 200 || (this.target.kind === 'create' && status === 201);
    if (incomplete || response.body.length > this.limit)
      return this.unknown(canResend || !isAccepted, 'TRANSPORT', 'Write response incomplete');
    if (!isAccepted) {
      if (prior || !isDefiniteRefusal(status, response.body))
        return this.retry('TRANSPORT', 'Write outcome is unknown');
      try {
        await fence.recordCanResend();
      } catch {
        return this.retry('AVAILABILITY', 'Refusal checkpoint unavailable');
      }
      return newMutationBranch(
        'providerRejected',
        this.target.empty(),
        {},
        this.failure(
          status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION',
          'Provider rejected write',
        ),
      );
    }
    let value: Output;
    try {
      value = this.target.decode(response.body);
    } catch {
      return this.unknown(canResend, 'PROTOCOL', 'Provider did not confirm write');
    }
    if (this.target.kind === 'sendDraft' && !this.target.sent(value))
      return this.unknown(canResend, 'PROTOCOL', 'Provider did not confirm draft send');
    if (this.target.kind === 'create') {
      try {
        await fence.recordProviderId(value.id);
      } catch {
        /* The provider response already confirms creation. */
      }
    }
    return this.accepted(value);
  }
  private async readBack(request: ProviderRequest): Promise<MutationAttempt<Output> | undefined> {
    try {
      const response = await this.send(request);
      if (response.status === 404)
        return this.target.kind === 'sendDraft'
          ? this.unknown(false, 'NOT_FOUND', 'Draft disappeared after a possible send')
          : undefined;
      if (response.status !== 200 || response.body.length > this.limit)
        return this.retry('AVAILABILITY', 'Write read-back unavailable');
      const value = this.target.decode(response.body);
      return this.target.kind === 'sendDraft' && !this.target.sent(value) ? undefined : this.accepted(value);
    } catch (error) {
      if (isResponseReadError(error) && error.status === 404)
        return this.target.kind === 'sendDraft'
          ? this.unknown(false, 'NOT_FOUND', 'Draft disappeared after a possible send')
          : undefined;
      return this.retry('AVAILABILITY', 'Write read-back unavailable');
    }
  }

  private accepted(value: Output): MutationAttempt<Output> {
    return newMutationBranch(
      this.target.kind === 'create' ? (this.target.success ?? 'created') : 'sent',
      value,
      {},
    );
  }
  private unknown(canResend: boolean, kind: Failure['kind'], message: string): MutationAttempt<Output> {
    return canResend
      ? this.retry(kind, message)
      : newMutationUncertain(this.target.empty(), this.failure(kind, message));
  }
  private retry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }
  private failure(kind: Failure['kind'], message: string): Failure {
    return { kind, provider: 'close', operation: this.contract.operation.operationId, message };
  }
}
