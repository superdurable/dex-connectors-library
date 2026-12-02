// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash } from 'node:crypto';
import { newMutationBranch, newMutationRetry, type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition } from '@superdurable/connectors-sdk';
import { decodePaymentResponse, escapePathSegment, isValidPathSegment, type Client } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { refund, typedResource } from './queries.js';

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

interface WriteOptions<Output> {
  payload?: Record<string, unknown>;
  authFailures?: boolean;
  honorServerDelay?: boolean;
  confirm?: () => Promise<Output | undefined>;
}

abstract class SquareMutation<Input, Output> implements Mutation<Input, Output> {
  constructor(protected readonly client: Client, private readonly contract: MutationDefinition,
    private readonly empty: () => Output) {}

  /** Return the manifest-generated Mutation contract. */
  definition(): MutationDefinition { return this.contract; }

  /** Derive the same provider-compatible key as Go. */
  idempotencyKey(callID: string, input: Input): string {
    void input;
    return 'dex-' + createHash('sha256').update(callID, 'utf8').digest('hex').slice(0, 40);
  }

  abstract invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;

  protected async send(
    call: Call, method: string, path: string, decode: (body: Uint8Array) => Output,
    options: WriteOptions<Output> = {},
  ): Promise<MutationAttempt<Output>> {
    const { authFailures = false, honorServerDelay = true, confirm, payload } = options;
    const { status, body, retryAfterMs, error } = await this.client.writeExchange(call, method, path, payload);
    if (error === 'credential') return this.terminal('defect', 'AUTHENTICATION', 'Square credentials are unavailable');
    if (error === 'construction') return this.invalid('Square request could not be encoded');
    if (status === 429) return this.retry('RATE_LIMIT', 'Square rate limited the write', retryAfterMs);
    if (status === 503) return this.retry('AVAILABILITY', 'Square is unavailable', retryAfterMs);
    if (status === 0 || status === 408 || status >= 500)
      return this.unavailable(confirm, honorServerDelay ? retryAfterMs : 0);
    if (status < 200 || status >= 300) {
      if (error || !isDefiniteRefusal(status, body)) return this.retry('AVAILABILITY', 'Square write outcome is unknown');
      if (status === 404 && this.contract.branches.some(branch => branch.id === 'notFound'))
        return this.terminal('notFound', 'NOT_FOUND', 'Square resource was not found');
      const kind = authFailures && status === 401 ? 'AUTHENTICATION' : authFailures && status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION';
      return this.terminal('providerRejected', kind, 'Square rejected the write');
    }
    if (error === 'oversize') return this.retry('RESPONSE_TOO_LARGE', 'Square response exceeded its configured limit');
    if (error) return this.unavailable(confirm);
    try { return this.success(decode(body)); }
    catch { return this.retry('PROTOCOL', 'Square response could not confirm the write'); }
  }

  protected invalid(message: string): MutationAttempt<Output> {
    return this.terminal('defect', 'VALIDATION', message);
  }

  private async unavailable(confirm?: () => Promise<Output | undefined>, delay = 0): Promise<MutationAttempt<Output>> {
    const value = await confirm?.();
    return value !== undefined ? this.success(value) : this.retry('AVAILABILITY', 'Square write outcome is unavailable', delay);
  }

  private success(value: Output): MutationAttempt<Output> {
    return newMutationBranch(this.contract.branches[0]!.id, value);
  }

  private terminal(branch: string, kind: Failure['kind'], message: string): MutationAttempt<Output> {
    return newMutationBranch(branch, this.empty(), {}, this.failure(kind, message));
  }

  private retry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }

  private failure(kind: Failure['kind'], message: string): Failure {
    return { kind, provider: 'square', operation: this.contract.operation.operationId, message };
  }
}

interface PaymentOptions {
  payload?: Record<string, unknown>;
  paymentId?: string;
  confirmationStatus?: string;
}

abstract class PaymentMutation<Input> extends SquareMutation<Input, models.Payment> {
  protected sendPayment(
    call: Call, method: string, path: string, options: PaymentOptions = {},
  ): Promise<MutationAttempt<models.Payment>> {
    const { paymentId, confirmationStatus, payload } = options;
    const matches = (payment: models.Payment): boolean =>
      (!paymentId || payment.id === paymentId) && (!confirmationStatus || payment.status === confirmationStatus);
    const decode = (body: Uint8Array): models.Payment => {
      const payment = decodePaymentResponse(body);
      if (!matches(payment)) throw new TypeError('Square returned a different payment or payment status');
      return payment;
    };
    const confirm = async (): Promise<models.Payment | undefined> => {
      const outcome = await this.client.getPayment().invoke(call, { paymentId: paymentId! });
      return outcome.kind === 'branch' && outcome.branch === 'found' && matches(outcome.value) ? outcome.value : undefined;
    };
    return this.send(call, method, path, decode, { authFailures: true, honorServerDelay: false,
      ...(payload === undefined ? {} : { payload }), ...(confirmationStatus ? { confirm } : {}) });
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function isDefiniteRefusal(status: number, body: Uint8Array): boolean {
  if (!refusalStatuses.has(status)) return false;
  let envelope: unknown;
  try { envelope = JSON.parse(Buffer.from(body).toString('utf8')); }
  catch { return false; }
  if (!isRecord(envelope) || Object.keys(envelope).length !== 1 || !Array.isArray(envelope.errors)) return false;
  const [first] = envelope.errors as unknown[];
  return isRecord(first) && typeof first.category === 'string' && !!first.category
    && typeof first.code === 'string' && !!first.code && envelope.errors.every((entry: unknown) =>
      entry === null || (isRecord(entry) && ['category', 'code'].every(field => entry[field] == null || typeof entry[field] === 'string')));
}

function positiveMoney(amount: models.Money): boolean {
  return Number.isSafeInteger(amount.amount) && amount.amount > 0 && !!amount.currency;
}

function emptyPayment(): models.Payment {
  return { id: '', status: '', amount_money: { amount: 0, currency: '' } };
}

/** Record a cash or external Square payment. */
export class CreatePaymentOperation extends PaymentMutation<models.CreatePaymentInput> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.CreatePaymentDefinition, emptyPayment); }

  /** Send a cash or external payment with the stable call key. */
  invoke(call: Call, input: models.CreatePaymentInput): Promise<MutationAttempt<models.Payment>> {
    if (!['CASH', 'EXTERNAL'].includes(input.sourceId) || !positiveMoney(input.amountMoney))
      return Promise.resolve(this.invalid('a cash or external source and positive payment amount are required'));
    return this.sendPayment(call, 'POST', '/payments', {
      payload: { source_id: input.sourceId, amount_money: input.amountMoney, idempotency_key: call.idempotencyKey ?? '' },
    });
  }
}

/** Replace the amount of an approved Square payment. */
export class UpdatePaymentOperation extends PaymentMutation<models.UpdatePaymentInput> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.UpdatePaymentDefinition, emptyPayment); }

  /** Send an absolute amount replacement with the stable call key. */
  invoke(call: Call, input: models.UpdatePaymentInput): Promise<MutationAttempt<models.Payment>> {
    if (!isValidPathSegment(input.paymentId) || !positiveMoney(input.amountMoney))
      return Promise.resolve(this.invalid('a payment ID and positive payment amount are required'));
    return this.sendPayment(call, 'PUT', `/payments/${escapePathSegment(input.paymentId)}`, {
      payload: { payment: { amount_money: input.amountMoney }, idempotency_key: call.idempotencyKey ?? '' },
      paymentId: input.paymentId,
    });
  }
}

/** Void an approved Square payment. */
export class CancelPaymentOperation extends PaymentMutation<models.CancelPaymentInput> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.CancelPaymentDefinition, emptyPayment); }

  /** Void one payment and confirm a lost response by reading its status. */
  invoke(call: Call, input: models.CancelPaymentInput): Promise<MutationAttempt<models.Payment>> {
    if (!isValidPathSegment(input.paymentId)) return Promise.resolve(this.invalid('a Square payment ID is required'));
    return this.sendPayment(call, 'POST', `/payments/${escapePathSegment(input.paymentId)}/cancel`, {
      paymentId: input.paymentId, confirmationStatus: 'CANCELED',
    });
  }
}

/** Capture an approved Square payment. */
export class CompletePaymentOperation extends PaymentMutation<models.CompletePaymentInput> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.CompletePaymentDefinition, emptyPayment); }

  /** Capture one payment and confirm a lost response by reading its status. */
  invoke(call: Call, input: models.CompletePaymentInput): Promise<MutationAttempt<models.Payment>> {
    if (!isValidPathSegment(input.paymentId)) return Promise.resolve(this.invalid('a Square payment ID is required'));
    return this.sendPayment(call, 'POST', `/payments/${escapePathSegment(input.paymentId)}/complete`, {
      payload: {}, paymentId: input.paymentId, confirmationStatus: 'COMPLETED',
    });
  }
}

/** Refund part or all of a completed Square payment. */
export class RefundPaymentOperation extends SquareMutation<models.RefundPaymentInput, models.Refund> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.RefundPaymentDefinition, () => ({ ...emptyPayment(), payment_id: '' }));
  }

  /** Send a refund with the stable call key. */
  invoke(call: Call, input: models.RefundPaymentInput): Promise<MutationAttempt<models.Refund>> {
    if (!isValidPathSegment(input.paymentId) || !positiveMoney(input.amountMoney))
      return Promise.resolve(this.invalid('a payment ID and positive refund amount are required'));
    return this.send(call, 'POST', '/refunds', body => typedResource(JSON.parse(Buffer.from(body).toString('utf8')), 'refund', refund), {
      payload: { payment_id: input.paymentId, amount_money: input.amountMoney, idempotency_key: call.idempotencyKey ?? '' },
      authFailures: true,
    });
  }
}
