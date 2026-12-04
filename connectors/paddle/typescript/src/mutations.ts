// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newMutationBranch, newMutationRetry, type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition } from '@superdurable/connectors-sdk';
import { decodeTransaction, type PaddleClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { customer, discount, isValidEmail, isValidID, isValidTimestamp, price, product, subscription } from './queries.js';

type Exchange = Awaited<ReturnType<PaddleClient['request']>>;
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** Shared identity and failure handling for Paddle mutations. */
export abstract class PaddleMutation<Input, Output extends { id: string; status: string }> implements Mutation<Input, Output> {
  constructor(protected readonly client: PaddleClient, protected readonly contract: MutationDefinition,
    protected readonly empty: () => Output, protected readonly branch: string) {}

  /** Return the manifest-generated Mutation definition. */
  definition(): MutationDefinition { return this.contract; }
  /** Preserve the same logical call ID across retries. */
  idempotencyKey(callID: string, input: Input): string {
    void input;
    return callID;
  }
  abstract invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;

  protected async replace(
    call: Call, path: string, payload: Record<string, unknown>, decode: (body: Uint8Array) => Output,
    status = '', matches?: (value: Output) => boolean,
  ): Promise<MutationAttempt<Output>> {
    const exchange = await this.client.request(call, 'PATCH', path, payload);
    if (exchange.error === 'credential') return this.terminal('defect', 'AUTHENTICATION', 'Paddle credentials are invalid');
    if (exchange.error === 'request' || exchange.status === 429 || exchange.status === 408 || exchange.status >= 500)
      return this.retry('AVAILABILITY', 'Paddle update is unavailable', exchange.retryAfterMs);
    if (exchange.status !== 200) {
      if (isDefiniteRefusal(exchange)) {
        if (exchange.status === 404) return this.terminal('notFound', 'NOT_FOUND', 'Paddle did not expose the resource');
        return this.terminal('providerRejected', 'PROVIDER_REJECTION', 'Paddle rejected the write');
      }
      return this.retry('TRANSPORT', 'Paddle did not confirm the write', exchange.retryAfterMs);
    }
    try {
      if (exchange.error || Object.entries(envelope(exchange.body)).some(([key, value]) => key.toLowerCase() === 'error' && value != null))
        throw new TypeError('Paddle returned a contradictory or incomplete write response');
      const value = decode(exchange.body);
      if ((status && value.status !== status) || (matches && !matches(value)))
        throw new TypeError('Paddle did not confirm the requested state');
      return newMutationBranch(this.branch, value, { providerObjectId: value.id });
    } catch {
      return this.retry('PROTOCOL', 'Paddle returned an invalid write response');
    }
  }

  protected invalid(): MutationAttempt<Output> {
    return this.terminal('defect', 'VALIDATION', 'Paddle mutation input is invalid');
  }

  protected terminal(branch: string, kind: Failure['kind'], message: string): MutationAttempt<Output> {
    return newMutationBranch(branch, this.empty(), {}, this.failure(kind, message));
  }

  protected retry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }

  protected failure(kind: Failure['kind'], message: string): Failure {
    return { provider: 'paddle', operation: this.contract.operation.operationId, kind, message };
  }
}

/** Decode a Paddle response object without trusting unknown fields. */
export function envelope(body: Uint8Array): Record<string, unknown> {
  const value: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('Paddle returned a non-object');
  return value as Record<string, unknown>;
}

/** Confirm provider rejection without a conflicting resource response. */
export function isDefiniteRefusal(exchange: Exchange): boolean {
  if (exchange.error || !refusalStatuses.has(exchange.status)) return false;
  try {
    const fields = Object.fromEntries(Object.entries(envelope(exchange.body)).map(([key, value]) => [key.toLowerCase(), value]));
    const error = fields.error;
    if (Object.hasOwn(fields, 'data') || !error || typeof error !== 'object' || Array.isArray(error)) return false;
    const detail = Object.fromEntries(Object.entries(error).map(([key, value]) => [key.toLowerCase(), value])).detail;
    return typeof detail === 'string' && !!detail.trim();
  } catch { return false; }
}

/** Validate Paddle percentage amount syntax and range. */
export function isValidPercentage(value: string): boolean {
  if (value.length > 8 || /\s/.test(value)) return false;
  const digits = '[0-9](?:_?[0-9])*', hex = '[a-f0-9](?:_?[a-f0-9])*';
  if (new RegExp(`^[+-]?(?:${digits}(?:\\.(?:${digits})?)?|\\.${digits})(?:e[+-]?${digits})?$`, 'i').test(value)) {
    const number = Number(value.replaceAll('_', ''));
    return number >= 0.01 && number <= 100;
  }
  if (!new RegExp(`^[+-]?0x_?(?:${hex}(?:\\.(?:${hex})?)?|\\.${hex})p[+-]?${digits}$`, 'i').test(value)) return false;
  const [mantissa = '', exponent = '0'] = value.replaceAll('_', '').toLowerCase().split('p');
  const [whole = '', fraction = ''] = mantissa.replace(/^[+-]?0x/, '').split('.');
  const number = (Number.parseInt(whole + fraction, 16) / 16 ** fraction.length) * 2 ** Number(exponent);
  return !value.startsWith('-') && number >= 0.01 && number <= 100;
}

export function requiredTransaction(body: Uint8Array, identity: string): models.TransactionStatus {
  const transaction = decodeTransaction(body, identity);
  if (!transaction) throw new TypeError('Paddle returned an invalid transaction');
  return transaction;
}

function isFutureBillingDate(value: string): boolean {
  if (!isValidTimestamp(value)) return false;
  const parts = /^(\d{4})-(\d{2})-(\d{2})T(\d{1,2}):(\d{2}):(\d{2})(?:[.,](\d+))?(?:Z|([+-])(\d{2}):(\d{2}))$/.exec(value);
  if (!parts) return false;
  const date = new Date(0);
  date.setUTCFullYear(Number(parts[1]), Number(parts[2]) - 1, Number(parts[3]));
  date.setUTCHours(Number(parts[4]), Number(parts[5]), Number(parts[6]));
  const nanos = BigInt((parts[7] ?? '').slice(0, 9).padEnd(9, '0'));
  const offset = (parts[8] === '-' ? -1 : 1) * (Number(parts[9] ?? 0) * 60 + Number(parts[10] ?? 0)) * 60_000;
  return BigInt(date.getTime() - offset) * 1_000_000n + nanos > BigInt(Date.now() + 1_800_000) * 1_000_000n;
}

/** Update a Paddle customer. */
export class UpdateCustomerOperation extends PaddleMutation<models.UpdateCustomerInput, models.PaddleCustomer> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.UpdateCustomerDefinition, () => ({"id": "", "email": "", "name": "", "status": ""}), 'updated');
  }

  /** Validate the requested replacement and send it to Paddle. */
  async invoke(call: Call, input: models.UpdateCustomerInput): Promise<MutationAttempt<models.PaddleCustomer>> {
    const identity = input.customerId;
    if (!isValidID(identity, 'ctm_') || !isValidEmail(input.email) || Buffer.byteLength(input.name) > 1024) return this.invalid();
    const payload = { email: input.email, name: input.name };
    return this.replace(call, `/customers/${identity}`, payload, body => customer(envelope(body).data, identity));
  }
}

/** Archive a Paddle customer. */
export class ArchiveCustomerOperation extends PaddleMutation<models.CustomerIDInput, models.PaddleCustomer> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.ArchiveCustomerDefinition, () => ({"id": "", "email": "", "name": "", "status": ""}), 'archived');
  }

  /** Validate the requested replacement and send it to Paddle. */
  async invoke(call: Call, input: models.CustomerIDInput): Promise<MutationAttempt<models.PaddleCustomer>> {
    const identity = input.customerId;
    if (!isValidID(identity, 'ctm_')) return this.invalid();
    const payload = { status: "archived" };
    return this.replace(call, `/customers/${identity}`, payload, body => customer(envelope(body).data, identity), "archived");
  }
}

/** Update a Paddle discount. */
export class UpdateDiscountOperation extends PaddleMutation<models.UpdateDiscountInput, models.PaddleDiscount> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.UpdateDiscountDefinition, () => ({"id": "", "code": "", "description": "", "type": "", "amount": "", "status": ""}), 'updated');
  }

  /** Validate the requested replacement and send it to Paddle. */
  async invoke(call: Call, input: models.UpdateDiscountInput): Promise<MutationAttempt<models.PaddleDiscount>> {
    const identity = input.discountId;
    if (!isValidID(identity, 'dsc_') || !input.description.trim() || Buffer.byteLength(input.description) > 500 || !isValidPercentage(input.amount)) return this.invalid();
    const payload = { description: input.description, amount: input.amount };
    return this.replace(call, `/discounts/${identity}`, payload, body => discount(envelope(body).data, identity));
  }
}

/** Archive a Paddle discount. */
export class ArchiveDiscountOperation extends PaddleMutation<models.DiscountIDInput, models.PaddleDiscount> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.ArchiveDiscountDefinition, () => ({"id": "", "code": "", "description": "", "type": "", "amount": "", "status": ""}), 'archived');
  }

  /** Validate the requested replacement and send it to Paddle. */
  async invoke(call: Call, input: models.DiscountIDInput): Promise<MutationAttempt<models.PaddleDiscount>> {
    const identity = input.discountId;
    if (!isValidID(identity, 'dsc_')) return this.invalid();
    const payload = { status: "archived" };
    return this.replace(call, `/discounts/${identity}`, payload, body => discount(envelope(body).data, identity), "archived");
  }
}

/** Update a Paddle product. */
export class UpdateProductOperation extends PaddleMutation<models.UpdateProductInput, models.PaddleProduct> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.UpdateProductDefinition, () => ({"id": "", "name": "", "taxCategory": "", "status": ""}), 'updated');
  }

  /** Validate the requested replacement and send it to Paddle. */
  async invoke(call: Call, input: models.UpdateProductInput): Promise<MutationAttempt<models.PaddleProduct>> {
    const identity = input.productId;
    if (!isValidID(identity, 'pro_') || !input.name.trim() || Buffer.byteLength(input.name) > 200 || Buffer.byteLength(input.description) > 2048) return this.invalid();
    const payload = { name: input.name, description: input.description };
    return this.replace(call, `/products/${identity}`, payload, body => product(envelope(body).data, identity));
  }
}

/** Archive a Paddle product. */
export class ArchiveProductOperation extends PaddleMutation<models.ProductIDInput, models.PaddleProduct> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.ArchiveProductDefinition, () => ({"id": "", "name": "", "taxCategory": "", "status": ""}), 'archived');
  }

  /** Validate the requested replacement and send it to Paddle. */
  async invoke(call: Call, input: models.ProductIDInput): Promise<MutationAttempt<models.PaddleProduct>> {
    const identity = input.productId;
    if (!isValidID(identity, 'pro_')) return this.invalid();
    const payload = { status: "archived" };
    return this.replace(call, `/products/${identity}`, payload, body => product(envelope(body).data, identity), "archived");
  }
}

/** Update a Paddle price. */
export class UpdatePriceOperation extends PaddleMutation<models.UpdatePriceInput, models.PaddlePrice> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.UpdatePriceDefinition, () => ({"id": "", "productId": "", "description": "", "amount": "", "currencyCode": "", "status": "", "billingInterval": "", "billingFrequency": 0}), 'updated');
  }

  /** Validate the requested replacement and send it to Paddle. */
  async invoke(call: Call, input: models.UpdatePriceInput): Promise<MutationAttempt<models.PaddlePrice>> {
    const identity = input.priceId;
    if (!isValidID(identity, 'pri_') || Buffer.byteLength(input.description) < 2 || Buffer.byteLength(input.description) > 500 || !input.description.trim() || !/^[1-9][0-9]{0,15}$/.test(input.amount) || !/^[A-Z]{3}$/.test(input.currencyCode) || input.currencyCode.length !== 3) return this.invalid();
    const payload = { description: input.description, unit_price: { amount: input.amount, currency_code: input.currencyCode } };
    return this.replace(call, `/prices/${identity}`, payload, body => price(envelope(body).data, identity));
  }
}

/** Archive a Paddle price. */
export class ArchivePriceOperation extends PaddleMutation<models.PriceIDInput, models.PaddlePrice> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.ArchivePriceDefinition, () => ({"id": "", "productId": "", "description": "", "amount": "", "currencyCode": "", "status": "", "billingInterval": "", "billingFrequency": 0}), 'archived');
  }

  /** Validate the requested replacement and send it to Paddle. */
  async invoke(call: Call, input: models.PriceIDInput): Promise<MutationAttempt<models.PaddlePrice>> {
    const identity = input.priceId;
    if (!isValidID(identity, 'pri_')) return this.invalid();
    const payload = { status: "archived" };
    return this.replace(call, `/prices/${identity}`, payload, body => price(envelope(body).data, identity), "archived");
  }
}

/** Update a Paddle transaction. */
export class UpdateTransactionOperation extends PaddleMutation<models.UpdateTransactionInput, models.TransactionStatus> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.UpdateTransactionDefinition, () => ({"id": "", "currencyCode": "", "status": ""}), 'updated');
  }

  /** Validate the requested replacement and send it to Paddle. */
  async invoke(call: Call, input: models.UpdateTransactionInput): Promise<MutationAttempt<models.TransactionStatus>> {
    const identity = input.transactionId;
    if (!isValidID(identity, 'txn_') || !isValidID(input.customerId, 'ctm_') || !isValidID(input.addressId, 'add_')) return this.invalid();
    const payload = { customer_id: input.customerId, address_id: input.addressId };
    return this.replace(call, `/transactions/${identity}`, payload, body => requiredTransaction(body, identity));
  }
}

/** Cancel a Paddle transaction. */
export class CancelTransactionOperation extends PaddleMutation<models.GetTransactionInput, models.TransactionStatus> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.CancelTransactionDefinition, () => ({"id": "", "currencyCode": "", "status": ""}), 'canceled');
  }

  /** Validate the requested replacement and send it to Paddle. */
  async invoke(call: Call, input: models.GetTransactionInput): Promise<MutationAttempt<models.TransactionStatus>> {
    const identity = input.transactionId;
    if (!isValidID(identity, 'txn_')) return this.invalid();
    const payload = { status: "canceled" };
    return this.replace(call, `/transactions/${identity}`, payload, body => requiredTransaction(body, identity), "canceled");
  }
}

/** Change the next Paddle renewal without immediate billing. */
export class SetNextBillingDateOperation extends PaddleMutation<models.SetNextBillingDateInput, models.PaddleSubscription> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.SetNextBillingDateDefinition, () => ({"id": "", "nextBilledAt": "", "status": ""}), 'updated');
  }

  /** Validate the requested replacement and send it to Paddle. */
  async invoke(call: Call, input: models.SetNextBillingDateInput): Promise<MutationAttempt<models.PaddleSubscription>> {
    const identity = input.subscriptionId;
    if (!isValidID(identity, 'sub_') || !isFutureBillingDate(input.nextBilledAt)) return this.invalid();
    const payload = { next_billed_at: input.nextBilledAt, proration_billing_mode: 'do_not_bill' };
    return this.replace(call, `/subscriptions/${identity}`, payload, body => subscription(envelope(body).data, identity), '', result => result.nextBilledAt === input.nextBilledAt);
  }
}
