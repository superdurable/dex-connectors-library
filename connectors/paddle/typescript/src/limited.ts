// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { definitionMaxSends, newMutationBranch, newMutationUncertain, type Call, type Failure, type MutationAttempt } from '@superdurable/connectors-sdk';
import { CheckpointError, DispatchNotAllowedError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import type { PaddleClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { envelope, isDefiniteRefusal, isValidPercentage, PaddleMutation, requiredTransaction } from './mutations.js';
import { customer, discount, isValidCode, isValidEmail, isValidID, page, pagePath, price, product, taxCategories } from './queries.js';

type Exchange = Awaited<ReturnType<PaddleClient['request']>>;
type Search<Output> = (atCap: boolean, canResend: boolean) => Promise<MutationAttempt<Output> | undefined>;

abstract class LimitedMutation<Input, Output extends { id: string; status: string }> extends PaddleMutation<Input, Output> {
  protected async create(
    call: Call, path: string, payload: Record<string, unknown>,
    decode: (body: Uint8Array, id: string) => Output, confirmsCreation: (value: Output) => boolean,
    options: { confirmsReadBack?: (value: Output) => boolean; search?: Search<Output> } = {},
  ): Promise<MutationAttempt<Output>> {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
    catch { return this.terminal('defect', 'LOCAL_DEFECT', 'Paddle dispatch fence is unavailable'); }
    const decision = await fence.decide();
    if (decision.kind === 'failClosed') return this.retry('AVAILABILITY', 'Paddle dispatch checkpoint is unreadable');
    const prior = decision.priorSendUpperBound ?? 0;
    const atCap = decision.kind === 'readBackRequired' || prior >= maxSends;
    const canResend = prior + 1 < maxSends;
    const providerID = decision.marker?.providerId;
    if (options.search) {
      if (decision.kind !== 'sendAllowed') {
        const recovered = await options.search(atCap, canResend);
        if (recovered) return recovered;
      }
    } else if (providerID) {
      return this.readBack(call, path, providerID, canResend, decode, options.confirmsReadBack);
    }
    if (atCap) return this.unknown(false, 'TRANSPORT');
    const retryAfterSend = Boolean(options.search) || canResend;
    let exchange: Exchange;
    try { exchange = await fence.dispatch(signal => this.client.request(call, 'POST', path, payload, signal)); }
    catch { return this.retry('TRANSPORT', 'Paddle dispatch did not complete'); }
    if (exchange.error === 'credential') {
      if (prior) return this.retry('AUTHENTICATION', 'Paddle credentials are unavailable for resend');
      try { await fence.recordNotSent(); }
      catch { return this.retry('AVAILABILITY', 'Paddle no-send checkpoint failed'); }
      return this.terminal('defect', 'AUTHENTICATION', 'Paddle credentials are invalid');
    }
    if (exchange.status === 429 || exchange.status === 503) return this.recordResend(fence, exchange.retryAfterMs);
    if (isRetryable(exchange)) return this.unknown(retryAfterSend, 'AVAILABILITY', exchange.retryAfterMs);
    if (exchange.status !== 201) {
      if (!isDefiniteRefusal(exchange)) return this.unknown(retryAfterSend, 'TRANSPORT', exchange.retryAfterMs);
      if (prior) return this.unknown(retryAfterSend, 'TRANSPORT');
      try { await fence.recordCanResend(); }
      catch { return this.retry('AVAILABILITY', 'Paddle refusal checkpoint failed'); }
      return this.terminal('providerRejected', 'PROVIDER_REJECTION', 'Paddle rejected creation');
    }
    let value: Output;
    try {
      if (exchange.error || Object.entries(envelope(exchange.body)).some(([key, value]) => key.toLowerCase() === 'error' && value != null))
        throw new TypeError('Paddle returned contradictory creation data');
      value = decode(exchange.body, '');
      if (!confirmsCreation(value)) throw new TypeError('Paddle returned a different resource');
    } catch { return this.unknown(retryAfterSend, 'PROTOCOL'); }
    try { await fence.recordProviderId(value.id); }
    catch (error) {
      if (!(error instanceof CheckpointError || error instanceof DispatchNotAllowedError)) throw error;
      // The provider already confirmed the created ID.
    }
    return this.created(value);
  }

  private async recordResend(fence: Fence, delay: number): Promise<MutationAttempt<Output>> {
    try { await fence.recordCanResend(); }
    catch { return this.retry('AVAILABILITY', 'Paddle resend checkpoint failed'); }
    return this.retry('AVAILABILITY', 'Paddle requested a retry', delay);
  }

  private async readBack(
    call: Call, path: string, providerID: string, canResend: boolean,
    decode: (body: Uint8Array, id: string) => Output, confirms?: (value: Output) => boolean,
  ): Promise<MutationAttempt<Output>> {
    const response = await this.client.getPath(call, `${path}/${encodeURIComponent(providerID)}`);
    if (isRetryable(response)) return this.retry('AVAILABILITY', 'Paddle read-back is unavailable', response.retryAfterMs);
    if (response.status === 200 && !response.error) {
      try {
        const value = decode(response.body, providerID);
        if (!confirms || confirms(value)) return this.created(value);
      } catch { /* A response without matching resource data cannot confirm the write. */ }
    }
    return this.unknown(canResend, 'PROTOCOL');
  }

  protected created(value: Output): MutationAttempt<Output> {
    return newMutationBranch(this.branch, value, { providerObjectId: value.id });
  }

  protected unknown(retry: boolean, kind: Failure['kind'], delay = 0): MutationAttempt<Output> {
    const message = 'Paddle creation outcome is unknown';
    return retry ? this.retry(kind, message, delay) : newMutationUncertain(this.empty(), this.failure(kind, message));
  }
}

function isRetryable(exchange: Exchange): boolean {
  return exchange.error === 'request' || exchange.status === 408 || exchange.status === 429 || exchange.status >= 500;
}

function matchesCallID(item: unknown, call: Call): boolean {
  if (!item || typeof item !== 'object' || !('custom_data' in item)) return false;
  const custom = item.custom_data;
  return !!custom && typeof custom === 'object' && !Array.isArray(custom)
    && Object.values(custom).every(value => value == null || typeof value === 'string')
    && 'dex_connector_call_id' in custom && custom.dex_connector_call_id === call.id;
}

/** Create a Paddle customer. */
export class CreateCustomerOperation extends LimitedMutation<models.CreateCustomerInput, models.PaddleCustomer> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.CreateCustomerDefinition, () => ({"id": "", "email": "", "name": "", "status": ""}), 'created');
  }

  /** Validate input and dispatch a bounded create. */
  async invoke(call: Call, input: models.CreateCustomerInput): Promise<MutationAttempt<models.PaddleCustomer>> {
    if (!isValidEmail(input.email) || Buffer.byteLength(input.name ?? '') > 1024) return this.invalid();
    const payload: Record<string, unknown> = { email: input.email, name: input.name ?? '', custom_data: { dex_connector_call_id: call.id } };
    return this.create(call, "/customers", payload, (body, identity) => customer(envelope(body).data, identity), value => value.email === input.email, { search: atCap => this.search(call, input, atCap) });
  }

  private async search(call: Call, input: models.CreateCustomerInput, atCap: boolean): Promise<MutationAttempt<models.PaddleCustomer> | undefined> {
    let cursor = '';
    const seenCursors = new Set<string>();
    for (;;) {
      const path = pagePath('/customers', 'ctm_', 1, cursor, 200, { email: input.email });
      const response = await this.client.getPath(call, path);
      if (response.status !== 200 || response.error) {
        if (isRetryable(response)) {
          if (atCap) return this.unknown(false, 'TRANSPORT');
          return this.retry('AVAILABILITY', 'Paddle customer read-back is unavailable', response.retryAfterMs);
        }
        break;
      }
      try {
        const { items, hasMore, nextCursor } = page(envelope(response.body), '/customers', 'ctm_');
        const values = items.map(item => customer(item));
        const candidate = values[0];
        if (values.length === 1 && candidate?.email === input.email && candidate.name === (input.name ?? '')
          && matchesCallID(items[0], call)) return this.created(candidate);
        if (!hasMore || seenCursors.has(nextCursor)) break;
        seenCursors.add(nextCursor);
        cursor = nextCursor;
      } catch { return atCap ? this.unknown(false, 'TRANSPORT') : this.unknown(true, 'PROTOCOL'); }
    }
    return atCap ? this.unknown(false, 'TRANSPORT') : undefined;
  }
}

/** Create a Paddle discount. */
export class CreateDiscountOperation extends LimitedMutation<models.CreateDiscountInput, models.PaddleDiscount> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.CreateDiscountDefinition, () => ({"id": "", "code": "", "description": "", "type": "", "amount": "", "status": ""}), 'created');
  }

  /** Validate input and dispatch a bounded create. */
  async invoke(call: Call, input: models.CreateDiscountInput): Promise<MutationAttempt<models.PaddleDiscount>> {
    if (!isValidCode(input.code) || !input.description.trim() || Buffer.byteLength(input.description) > 500 || !isValidPercentage(input.amount)) return this.invalid();
    const payload: Record<string, unknown> = { code: input.code, description: input.description, type: "percentage", amount: input.amount, custom_data: { dex_connector_call_id: call.id } };
    return this.create(call, "/discounts", payload, (body, identity) => discount(envelope(body).data, identity), value => value.code.toLowerCase() === input.code.toLowerCase(), { search: (atCap, canResend) => this.search(call, input, atCap, canResend) });
  }

  private async search(call: Call, input: models.CreateDiscountInput, atCap: boolean, canResend: boolean): Promise<MutationAttempt<models.PaddleDiscount> | undefined> {
    const path = pagePath('/discounts', 'dsc_', 1, '', 200, { code: input.code });
    const response = await this.client.getPath(call, path);
    if (isRetryable(response)) return this.retry('AVAILABILITY', 'Paddle discount read-back is unavailable', response.retryAfterMs);
    if (response.status !== 200 || response.error) return this.unknown(canResend, 'TRANSPORT');
    try {
      const { items } = page(envelope(response.body), '/discounts', 'dsc_');
      const values = items.map(item => discount(item));
      const candidate = values[0];
      if (values.length === 1 && candidate?.code.toLowerCase() === input.code.toLowerCase()
        && candidate.description === input.description && candidate.amount === input.amount
        && matchesCallID(items[0], call)) return this.created(candidate);
      if (values.length) return this.unknown(canResend, 'PROTOCOL');
      return atCap ? this.unknown(canResend, 'TRANSPORT') : undefined;
    } catch { return this.unknown(canResend, 'PROTOCOL'); }
  }
}

/** Create a Paddle product. */
export class CreateProductOperation extends LimitedMutation<models.CreateProductInput, models.PaddleProduct> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.CreateProductDefinition, () => ({"id": "", "name": "", "taxCategory": "", "status": ""}), 'created');
  }

  /** Validate input and dispatch a bounded create. */
  async invoke(call: Call, input: models.CreateProductInput): Promise<MutationAttempt<models.PaddleProduct>> {
    if (!input.name.trim() || Buffer.byteLength(input.name) > 200 || !taxCategories.includes(input.taxCategory) || Buffer.byteLength(input.description ?? '') > 2048) return this.invalid();
    const payload: Record<string, unknown> = { name: input.name, tax_category: input.taxCategory };
    if (input.description) payload.description = input.description;
    const confirms = (value: models.PaddleProduct) => value.name === input.name && value.taxCategory === input.taxCategory;
    return this.create(call, "/products", payload, (body, identity) => product(envelope(body).data, identity), confirms, { confirmsReadBack: confirms });
  }
}

/** Create a Paddle price. */
export class CreatePriceOperation extends LimitedMutation<models.CreatePriceInput, models.PaddlePrice> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.CreatePriceDefinition, () => ({"id": "", "productId": "", "description": "", "amount": "", "currencyCode": "", "status": "", "billingInterval": "", "billingFrequency": 0}), 'created');
  }

  /** Validate input and dispatch a bounded create. */
  async invoke(call: Call, input: models.CreatePriceInput): Promise<MutationAttempt<models.PaddlePrice>> {
    if (!isValidID(input.productId, "pro_") || Buffer.byteLength(input.description) < 2 || Buffer.byteLength(input.description) > 500 || !input.description.trim() || !/^[1-9][0-9]{0,15}$/.test(input.amount) || !/^[A-Z]{3}$/.test(input.currencyCode) || input.currencyCode.length !== 3) return this.invalid();
    const payload: Record<string, unknown> = { product_id: input.productId, description: input.description, unit_price: { amount: input.amount, currency_code: input.currencyCode } };
    if (input.billingCycle != null) {
      const { interval, frequency } = input.billingCycle;
      if (!['day', 'week', 'month', 'year'].includes(interval) || !Number.isSafeInteger(frequency) || frequency < 1)
        return this.invalid();
      payload.billing_cycle = { interval, frequency };
    }
    const confirms = (value: models.PaddlePrice) => value.productId === input.productId && value.amount === input.amount;
    return this.create(call, "/prices", payload, (body, identity) => price(envelope(body).data, identity), confirms, { confirmsReadBack: confirms });
  }
}

/** Create a draft Paddle transaction. */
export class CreateTransactionOperation extends LimitedMutation<models.CreateTransactionInput, models.TransactionStatus> {
  /** Bind the provider client. */
  constructor(client: PaddleClient) {
    super(client, definitions.CreateTransactionDefinition, () => ({"id": "", "status": "", "currencyCode": ""}), 'created');
  }

  /** Validate input and dispatch a bounded create. */
  async invoke(call: Call, input: models.CreateTransactionInput): Promise<MutationAttempt<models.TransactionStatus>> {
    if (!isValidID(input.priceId, "pri_") || !Number.isInteger(input.quantity) || input.quantity < 1 || input.quantity > 100000) return this.invalid();
    const payload: Record<string, unknown> = { items: [{ price_id: input.priceId, quantity: input.quantity }] };
    return this.create(call, "/transactions", payload, requiredTransaction, value => value.status === "draft" || value.status === "ready");
  }
}
