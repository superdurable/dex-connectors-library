// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { isIP } from 'node:net';
import { newMutationBranch, newMutationRetry, type Call, type Failure, type MutationAttempt, type MutationDefinition } from '@superdurable/connectors-sdk';
import { isValidGraphQLID, type BraintreeClient, type Exchange } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { arrayOrEmpty, isValidByteLength, isValidOrderID, object, string } from './queries.js';

type Fields = Record<string, unknown>;

/** Shared Braintree mutation classification. @internal */
export abstract class BraintreeMutation<Input, Output> {
  constructor(
    protected readonly client: BraintreeClient, protected readonly contract: MutationDefinition,
    protected readonly query: string, protected readonly empty: () => Output,
    protected readonly success: string, private readonly isFinancial = false, private readonly hasNotFoundBranch = true,
  ) {}

  /** Return the manifest-generated mutation contract. */
  definition(): MutationDefinition { return this.contract; }

  /** Return the stable call ID for provider correlation. */
  idempotencyKey(callID: string, input: Input): string { void input; return callID; }

  protected async write(call: Call, values: Fields, decode: (payload: unknown) => Output): Promise<MutationAttempt<Output>> {
    const request = { clientMutationId: call.id, ...values, ...(this.isFinancial ? { apiRequestKey: call.idempotencyKey ?? '' } : {}) };
    const response = await this.client.graphQL(call, this.query, { input: request });
    const hasPrior = call.context.attempt > 1;
    return this.complete(response, hasPrior, decode);
  }

  protected complete(response: Exchange, hasPrior: boolean, decode: (payload: unknown) => Output): MutationAttempt<Output> {
    const failure = this.wireFailure(response, hasPrior);
    if (failure) return failure;
    try {
      const document = object(json(response.body));
      const { data } = document;
      if (this.isFinancial && data != null) {
        for (const entry of Object.values(object(data))) if (entry != null) object(entry);
      }
      const errors = arrayOrEmpty(document.errors);
      if (errors.length) {
        if (this.isFinancial) {
          if (hasPrior || (data != null && Object.keys(object(data)).length)) return this.protocol();
        } else if (data != null) return this.protocol();
        return this.graphQLFailure(errors, hasPrior, response.retryAfterMs);
      }
      const payload = object(data)[this.contract.operation.operationId];
      if (payload == null) return this.protocol();
      return newMutationBranch(this.success, decode(payload));
    } catch {
      return this.protocol();
    }
  }

  private wireFailure(response: Exchange, hasPrior: boolean): MutationAttempt<Output> | undefined {
    if (response.error === 'credential') {
      return hasPrior ? this.retry('TRANSPORT', 'an earlier Braintree write remains unconfirmed')
        : this.branch('defect', 'AUTHENTICATION', 'Braintree credentials are unavailable');
    }
    if (response.error && response.error !== 'tooLarge') return this.retry('TRANSPORT', 'Braintree write outcome is unknown');
    if (response.status === 429) return this.retry('RATE_LIMIT', 'Braintree rate limited the mutation', response.retryAfterMs);
    if (response.status === 408 || response.status >= 500) return this.retry('AVAILABILITY', 'Braintree write outcome is unknown', response.retryAfterMs);
    if (response.status !== 200) {
      if (hasPrior || !isDefiniteRefusal(response)) {
        return this.retry('TRANSPORT', 'Braintree write outcome is unknown', this.isFinancial ? response.retryAfterMs : 0);
      }
      return this.branch('providerRejected', 'PROVIDER_REJECTION', `Braintree rejected HTTP ${response.status}`);
    }
    if (response.error === 'tooLarge') return this.retry('RESPONSE_TOO_LARGE', 'Braintree write response exceeded the configured limit');
    return undefined;
  }

  private graphQLFailure(errors: unknown[], hasPrior: boolean, delay: number): MutationAttempt<Output> {
    const outcome = writeErrorOutcome(errors);
    if (outcome === 'RATE_LIMIT') return this.retry(outcome, 'Braintree reported a resource limit', delay);
    if (outcome === 'AVAILABILITY') return this.retry(outcome, 'Braintree reported a temporary failure', delay);
    if (!hasPrior && this.hasNotFoundBranch && outcome === 'NOT_FOUND') return this.branch('notFound', outcome, 'Braintree did not find the resource');
    if (!hasPrior && outcome === 'PROVIDER_REJECTION') return this.branch('providerRejected', outcome, 'Braintree rejected the mutation');
    return this.isFinancial ? this.protocol() : this.retry('TRANSPORT', 'Braintree write outcome is unknown');
  }

  protected failure(kind: Failure['kind'], message: string): Failure {
    return { provider: 'braintree', operation: this.contract.operation.operationId, kind, message };
  }

  protected branch(branch: string, kind: Failure['kind'], message: string): MutationAttempt<Output> {
    return newMutationBranch(branch, this.empty(), {}, this.failure(kind, message));
  }

  protected invalid(message: string): MutationAttempt<Output> { return this.branch('defect', 'VALIDATION', message); }

  protected retry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }

  private protocol(): MutationAttempt<Output> { return this.retry('PROTOCOL', 'Braintree returned invalid mutation confirmation'); }
}

abstract class TransactionMutation<Input> extends BraintreeMutation<Input, models.TransactionProfile> {
  constructor(client: BraintreeClient, contract: MutationDefinition, query: string, success: string) {
    super(client, contract, query, emptyStatus, success, true);
  }

  protected transaction(call: Call, values: Fields, expectedID = ''): Promise<MutationAttempt<models.TransactionProfile>> {
    return this.write(call, values, payload => financialProfile(payload, 'transaction', expectedID));
  }
}

/** Charge one Braintree payment method with provider deduplication. */
export class ChargePaymentMethodOperation extends TransactionMutation<models.ChargePaymentMethodInput> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, definitions.ChargePaymentMethodDefinition,
      'mutation ChargePaymentMethod($input: ChargePaymentMethodInput!) { chargePaymentMethod(input: $input) { transaction { id status } } }',
      'charged');
  }

  /** Send an amount and optional merchant routing fields. */
  async invoke(call: Call, input: models.ChargePaymentMethodInput): Promise<MutationAttempt<models.TransactionProfile>> {
    const { paymentMethodId, amount, merchantAccountId = '', orderId = '' } = input;
    if (!isValidGraphQLID(paymentMethodId) || !isValidAmount(amount) || (merchantAccountId && !isValidGraphQLID(merchantAccountId)) || !isValidOrderID(orderId)) {
      return this.invalid('financial mutation input is invalid');
    }
    const transaction = { amount, ...(merchantAccountId ? { merchantAccountId } : {}), ...(orderId ? { orderId } : {}) };
    return this.transaction(call, { paymentMethodId, transaction });
  }
}

/** Capture an existing authorization with provider deduplication. */
export class CaptureTransactionOperation extends TransactionMutation<models.CaptureTransactionInput> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, definitions.CaptureTransactionDefinition,
      'mutation CaptureTransaction($input: CaptureTransactionInput!) { captureTransaction(input: $input) { transaction { id status } } }',
      'captured');
  }

  /** Capture the specified amount or the full authorization. */
  async invoke(call: Call, input: models.CaptureTransactionInput): Promise<MutationAttempt<models.TransactionProfile>> {
    const { transactionId, amount = '' } = input;
    if (!isValidGraphQLID(transactionId) || (amount && !isValidAmount(amount))) return this.invalid('financial mutation input is invalid');
    return this.transaction(call, { transactionId, ...(amount ? { transaction: { amount } } : {}) }, transactionId);
  }
}

/** Void a selected transaction with provider deduplication. */
export class VoidTransactionOperation extends TransactionMutation<models.GetTransactionInput> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, definitions.VoidTransactionDefinition,
      'mutation VoidTransaction($input: VoidTransactionInput!) { voidTransaction(input: $input) { transaction { id status } } }',
      'voided');
  }

  /** Void the selected transaction and confirm its identity. */
  async invoke(call: Call, input: models.GetTransactionInput): Promise<MutationAttempt<models.TransactionProfile>> {
    if (!isValidGraphQLID(input.transactionId)) return this.invalid('financial mutation input is invalid');
    return this.transaction(call, { transactionId: input.transactionId }, input.transactionId);
  }
}

/** Refund a transaction using a stable provider request key. */
export class RefundTransactionOperation extends BraintreeMutation<models.RefundTransactionInput, models.RefundProfile> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, definitions.RefundTransactionDefinition,
      'mutation RefundTransaction($input: RefundTransactionInput!) { refundTransaction(input: $input) { refund { id status } } }',
      emptyStatus, 'refunded', true);
  }

  /** Refund the supplied amount or the full eligible transaction. */
  async invoke(call: Call, input: models.RefundTransactionInput): Promise<MutationAttempt<models.RefundProfile>> {
    const { transactionId, amount = '', orderId = '' } = input;
    if (!isValidGraphQLID(transactionId) || (amount && !isValidAmount(amount)) || !isValidOrderID(orderId)) {
      return this.invalid('financial mutation input is invalid');
    }
    const refund = { ...(amount ? { amount } : {}), ...(orderId ? { orderId } : {}) };
    return this.write(call, { transactionId, ...(amount || orderId ? { refund } : {}) }, payload => financialProfile(payload, 'refund'));
  }
}

/** Replace the selected customer's contact fields. */
export class UpdateCustomerOperation extends BraintreeMutation<models.UpdateCustomerInput, models.CustomerProfile> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, definitions.UpdateCustomerDefinition,
      'mutation UpdateCustomer($input: UpdateCustomerInput!) { updateCustomer(input: $input) { customer { id firstName lastName email } } }',
      () => ({ id: '', firstName: '', lastName: '', email: '' }), 'updated');
  }

  /** Write absolute contact fields, including explicit blanks. */
  async invoke(call: Call, input: models.UpdateCustomerInput): Promise<MutationAttempt<models.CustomerProfile>> {
    const { customerId, firstName = '', lastName = '', email = '' } = input;
    if (!isValidGraphQLID(customerId) || !isValidOrderID(firstName) || !isValidOrderID(lastName) || !isValidCustomerEmail(email)) {
      return this.invalid('customer contact fields are invalid');
    }
    return this.write(call, { customerId, customer: { firstName, lastName, email } }, payload => customerProfile(payload, customerId));
  }
}

/** Delete a customer whose payment methods were removed. */
export class DeleteCustomerOperation extends BraintreeMutation<models.GetCustomerInput, models.CustomerDeleteResult> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, definitions.DeleteCustomerDefinition,
      'mutation DeleteCustomer($input: DeleteCustomerInput!) { deleteCustomer(input: $input) { clientMutationId } }',
      () => ({ customerId: '', deleted: false }), 'deleted');
  }

  /** Delete the selected customer and confirm the payload. */
  async invoke(call: Call, input: models.GetCustomerInput): Promise<MutationAttempt<models.CustomerDeleteResult>> {
    if (!isValidGraphQLID(input.customerId)) return this.invalid('customerId is invalid');
    return this.write(call, { customerId: input.customerId }, () => ({ customerId: input.customerId, deleted: true }));
  }
}

/** Remove one payment method from the vault. */
export class DeletePaymentMethodFromVaultOperation extends BraintreeMutation<models.GetPaymentMethodInput, models.PaymentMethodDeleteResult> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, definitions.DeletePaymentMethodFromVaultDefinition,
      'mutation DeletePaymentMethodFromVault($input: DeletePaymentMethodFromVaultInput!) { deletePaymentMethodFromVault(input: $input) { clientMutationId } }',
      () => ({ paymentMethodId: '', deleted: false }), 'deleted');
  }

  /** Delete the selected payment method and confirm the payload. */
  async invoke(call: Call, input: models.GetPaymentMethodInput): Promise<MutationAttempt<models.PaymentMethodDeleteResult>> {
    if (!isValidGraphQLID(input.paymentMethodId)) return this.invalid('paymentMethodId is invalid');
    return this.write(call, { paymentMethodId: input.paymentMethodId }, () => ({ paymentMethodId: input.paymentMethodId, deleted: true }));
  }
}

/** Remove one Braintree dispute evidence record. */
export class DeleteDisputeEvidenceOperation extends BraintreeMutation<models.DeleteDisputeEvidenceInput, models.DisputeEvidenceDeleteResult> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, definitions.DeleteDisputeEvidenceDefinition,
      'mutation DeleteDisputeEvidence($input: DeleteDisputeEvidenceInput!) { deleteDisputeEvidence(input: $input) { clientMutationId } }',
      () => ({ disputeId: '', evidenceId: '', deleted: false }), 'deleted');
  }

  /** Remove the evidence and return its identity. */
  async invoke(call: Call, input: models.DeleteDisputeEvidenceInput): Promise<MutationAttempt<models.DisputeEvidenceDeleteResult>> {
    const { disputeId, evidenceId } = input;
    if (!isValidGraphQLID(disputeId) || !isValidGraphQLID(evidenceId)) return this.invalid('dispute evidence IDs are invalid');
    return this.write(call, { disputeId, evidenceId }, () => ({ disputeId, evidenceId, deleted: true }));
  }
}

function emptyStatus(): { id: string; status: string } { return { id: '', status: '' }; }

function financialProfile(payload: unknown, resource: string, expectedID = ''): models.TransactionProfile {
  const entry = object(object(payload)[resource]);
  const id = string(entry.id), status = string(entry.status);
  if (!isValidGraphQLID(id) || !status || (expectedID && id !== expectedID)) throw new TypeError('invalid financial result identity');
  return { id, status };
}

/** Shared Braintree mutation handling. @internal */
export function customerProfile(payload: unknown, expectedID = ''): models.CustomerProfile {
  const customer = object(object(payload).customer);
  const id = string(customer.id);
  if (!isValidGraphQLID(id) || (expectedID && id !== expectedID)) throw new TypeError('invalid customer identity');
  return { id, firstName: string(customer.firstName), lastName: string(customer.lastName), email: string(customer.email) };
}

function isValidAmount(value: string): boolean {
  return /^[0-9]{1,10}(?:\.[0-9]{2,3})?$/.test(value) && /[1-9]/.test(value);
}

const emailWord = String.raw`[^\x00-\x20\x7f()<>\[\]:;@\\,."]+`;
const emailAtom = new RegExp(`^${emailWord}(?:\\.${emailWord})*$`, 'u');
/** Shared Braintree mutation handling. @internal */
export function isValidCustomerEmail(value: string): boolean {
  if (value === '') return true;
  if (!isValidByteLength(value, 254) || /^\p{White_Space}|\p{White_Space}$/u.test(value)) return false;
  const separator = value.indexOf('@');
  if (separator < 0 || !emailAtom.test(value.slice(0, separator))) return false;
  const domain = value.slice(separator + 1);
  return emailAtom.test(domain) || (domain.startsWith('[') && domain.endsWith(']') &&
    !domain.includes('%') && isIP(domain.slice(1, -1)) !== 0);
}

const errorClasses = new Map<string, Failure['kind']>([
  ['NOT_FOUND', 'NOT_FOUND'], ['VALIDATION', 'PROVIDER_REJECTION'], ['AUTHORIZATION', 'PROVIDER_REJECTION'],
  ['RESOURCE_LIMIT', 'RATE_LIMIT'], ['INTERNAL', 'AVAILABILITY'], ['SERVICE_AVAILABILITY', 'AVAILABILITY'],
]);

function writeErrorOutcome(errors: unknown[]): Failure['kind'] | undefined {
  let outcome: Failure['kind'] | undefined;
  for (const error of errors) {
    try {
      const fields = object(error);
      if (!string(fields.message).replace(/\p{White_Space}/gu, '')) return undefined;
      const current = errorClasses.get(string(object(fields.extensions).errorClass));
      if (!current || (outcome && outcome !== current)) return undefined;
      outcome = current;
    } catch { return undefined; }
  }
  return outcome;
}

function json(body: Uint8Array): unknown { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; }

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
/** Shared Braintree mutation handling. @internal */
export function isDefiniteRefusal(response: Exchange): boolean {
  if (!refusalStatuses.has(response.status)) return false;
  let fields: Map<string, string>;
  try { fields = rawFields(Buffer.from(response.body).toString('utf8')); }
  catch { return false; }
  if (fields.get('success') === 'true') return false;
  if (['data', 'result', 'results'].some(key => !['', 'null', '{}', '[]'].includes(fields.get(key) ?? ''))) return false;
  return ['code', 'message', 'error', 'errors', 'errorInfo'].some(key => !['', 'null', '""', '[]', '{}'].includes(fields.get(key) ?? ''));
}

function rawFields(text: string): Map<string, string> {
  // The refusal contract distinguishes exact empty JSON tokens.
  object(JSON.parse(text));
  const tokens = text.matchAll(/"(?:\\.|[^"\\])*"|[{}[\],:]|[^"{}[\],:\s]+/gu);
  const fields = new Map<string, string>();
  tokens.next();
  for (;;) {
    const key = tokens.next().value;
    if (!key || key[0] === '}') return fields;
    tokens.next();
    const first = tokens.next().value!;
    let last = first;
    let depth = first[0] === '{' || first[0] === '[' ? 1 : 0;
    while (depth > 0) {
      last = tokens.next().value!;
      if (last[0] === '}' || last[0] === ']') depth--;
      if (last[0] === '{' || last[0] === '[') depth++;
    }
    fields.set(JSON.parse(key[0]) as string, text.slice(first.index, last.index + last[0].length));
    if (tokens.next().value?.[0] === '}') return fields;
  }
}
