// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { definitionMaxSends, newMutationBranch, newMutationUncertain, type Call, type Failure, type MutationAttempt } from '@superdurable/connectors-sdk';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import type { KeapClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { isDefiniteRefusal, KeapMutation, requiredText, validIDs } from './mutations.js';
import { company, email, note, order, product } from './queries.js';

type ProviderResponse = Awaited<ReturnType<KeapClient['request']>>;
const orderTimestamp = /^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))$/;

abstract class LimitedWrite<Input, Output> extends KeapMutation<Input, Output> {
  protected async sendLimited(call: Call, path: string, payload: Record<string, unknown>,
    decode: (response: ProviderResponse) => Output, statuses: number[] = [200, 201]): Promise<MutationAttempt<Output>> {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
    catch { return this.terminal('defect', 'LOCAL_DEFECT', 'Keap dispatch fence unavailable'); }
    const decision = await fence.decide();
    const prior = decision.priorSendUpperBound ?? 0;
    if (decision.kind === 'failClosed') return this.retry('TRANSPORT', 'Keap dispatch checkpoint is unreadable');
    if (decision.kind === 'readBackRequired') return this.uncertain('TRANSPORT', 'An earlier Keap write may have succeeded');

    const canResend = prior + 1 < maxSends;
    let response: ProviderResponse;
    try { response = await fence.dispatch(signal => this.client.request(call, 'POST', path, payload, signal)); }
    catch (error) {
      if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError)
        return this.retry('AVAILABILITY', 'Keap request could not start');
      return this.unconfirmed(canResend, 'TRANSPORT', 'Keap write outcome is unknown', 0);
    }

    const { status, body, error, retryAfterMs } = response;
    if (error === 'credential') {
      if (prior) return this.uncertain('AUTHENTICATION', 'An earlier Keap write may have succeeded');
      return this.terminal('defect', 'AUTHENTICATION', 'Keap credentials are unavailable');
    }
    if (status === 429 || status === 503) {
      try { await fence.recordCanResend(); }
      catch { return this.retry('AVAILABILITY', 'Keap resend checkpoint is unavailable'); }
      return this.retry('AVAILABILITY', 'Keap did not process the request', retryAfterMs);
    }
    if (error || status === 408 || status >= 500)
      return this.unconfirmed(canResend, 'TRANSPORT', 'Keap write outcome is unknown', retryAfterMs);
    if (!statuses.includes(status)) {
      if (path.startsWith('/rest/v2/emails') && status >= 200 && status < 300)
        return this.unconfirmed(canResend, 'PROTOCOL', 'Keap write confirmation is invalid', retryAfterMs);
      if (!isDefiniteRefusal(status, body))
        return this.unconfirmed(canResend, 'TRANSPORT', 'Keap write outcome is unknown', retryAfterMs);
      if (prior) return this.uncertain('TRANSPORT', 'An earlier Keap write may have succeeded');
      try { await fence.recordCanResend(); }
      catch { return this.retry('AVAILABILITY', 'Keap refusal checkpoint is unavailable'); }
      return this.terminal('providerRejected', 'PROVIDER_REJECTION', 'Keap rejected the write');
    }
    try { return newMutationBranch(this.branch, decode(response)); }
    catch { return this.unconfirmed(canResend, 'PROTOCOL', 'Keap write confirmation is invalid', retryAfterMs); }
  }

  private uncertain(kind: Failure['kind'], message: string): MutationAttempt<Output> {
    return newMutationUncertain(this.empty(), this.failure(kind, message));
  }

  private unconfirmed(canResend: boolean, kind: Failure['kind'], message: string, delay: number): MutationAttempt<Output> {
    return canResend ? this.retry(kind, message, delay) : this.uncertain(kind, message);
  }
}

function readJSON(response: ProviderResponse): unknown {
  return JSON.parse(Buffer.from(response.body).toString('utf8'));
}

function isValidOrderTime(value: string): boolean {
  const parts = orderTimestamp.exec(value);
  if (!parts || parts[0] !== value) return false;
  const [year, month, day, hour, minute, second] = parts.slice(1, 7).map(Number) as [number, number, number, number, number, number];
  if (hour > 23 || minute > 59 || second > 59 || Number(parts[7] ?? 0) > 24 || Number(parts[8] ?? 0) > 60) return false;
  const date = new Date(0);
  date.setUTCFullYear(year, month - 1, day);
  return date.getUTCFullYear() === year && date.getUTCMonth() === month - 1 && date.getUTCDate() === day;
}


/** Create a Keap company with a bounded resend budget. */
export class CreateCompanyOperation extends LimitedWrite<models.CompanyNameInput, models.CompanyProfile> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.CreateCompanyDefinition, () => ({ id: '', name: '' }), 'created');
  }

  /** Validate inputs and execute the bounded Keap write. */
  async invoke(call: Call, input: models.CompanyNameInput): Promise<MutationAttempt<models.CompanyProfile>> {
    if (!requiredText(input.name)) return this.invalid();
    return this.sendLimited(call, '/rest/v2/companies', { company_name: input.name }, response => company(readJSON(response)));
  }
}


/** Add a note to a Keap contact with bounded sends. */
export class CreateContactNoteOperation extends LimitedWrite<models.CreateContactNoteInput, models.ContactNote> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.CreateContactNoteDefinition, () => ({ id: '', contactId: '', title: '', text: '' }), 'created');
  }

  /** Validate inputs and execute the bounded Keap write. */
  async invoke(call: Call, input: models.CreateContactNoteInput): Promise<MutationAttempt<models.ContactNote>> {
    if (!validIDs(input.contactId, input.userId) || !requiredText(input.title) || Buffer.byteLength(input.text) > 16_384)
      return this.invalid();
    const payload = { user_id: input.userId, title: input.title, text: input.text };
    return this.sendLimited(call, `/rest/v2/contacts/${input.contactId}/notes`, payload, response => note(readJSON(response)));
  }
}


/** Create an order with one product and bounded sends. */
export class CreateOrderOperation extends LimitedWrite<models.CreateOrderInput, models.OrderProfile> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.CreateOrderDefinition, () => ({ id: '', title: '', status: '' }), 'created');
  }

  /** Validate inputs and execute the bounded Keap write. */
  async invoke(call: Call, input: models.CreateOrderInput): Promise<MutationAttempt<models.OrderProfile>> {
    if (!validIDs(input.contactId, input.productId) || !Number.isInteger(input.quantity)
      || input.quantity < 1 || input.quantity > 1000 || !requiredText(input.title)
      || !['ONLINE', 'OFFLINE'].includes(input.orderType) || !isValidOrderTime(input.orderTime)) return this.invalid();
    const payload = { contact_id: input.contactId, order_title: input.title, order_time: input.orderTime,
      order_type: input.orderType, order_items: [{ product_id: input.productId, quantity: input.quantity }] };
    return this.sendLimited(call, '/rest/v2/orders', payload, response => order(readJSON(response)));
  }
}


/** Create a Keap product with bounded sends. */
export class CreateProductOperation extends LimitedWrite<models.CreateProductInput, models.ProductProfile> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.CreateProductDefinition, () => ({ id: '', name: '', sku: '', priceMinor: 0 }), 'created');
  }

  /** Validate inputs and execute the bounded Keap write. */
  async invoke(call: Call, input: models.CreateProductInput): Promise<MutationAttempt<models.ProductProfile>> {
    const sku = input.sku ?? '';
    if (!requiredText(input.name) || !requiredText(input.shortDescription, 4096)
      || Buffer.byteLength(sku) > 128 || !Number.isSafeInteger(input.priceMinor) || input.priceMinor < 0)
      return this.invalid();
    const payload = { name: input.name, short_description: input.shortDescription, sku, price: input.priceMinor };
    return this.sendLimited(call, '/rest/v2/products', payload, response => product(readJSON(response)));
  }
}


/** Record an email that was already sent outside Keap. */
export class CreateEmailRecordOperation extends LimitedWrite<models.CreateEmailRecordInput, models.EmailRecord> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.CreateEmailRecordDefinition, () => ({ id: '', subject: '', contactId: '', sentToAddress: '' }), 'created');
  }

  /** Validate inputs and execute the bounded Keap write. */
  async invoke(call: Call, input: models.CreateEmailRecordInput): Promise<MutationAttempt<models.EmailRecord>> {
    const address = input.sentToAddress;
    if (!validIDs(input.contactId) || Buffer.byteLength(address) > 254 || !address.includes('@')
      || /[ \r\n\t]/.test(address) || !requiredText(input.subject, 998)) return this.invalid();
    const payload = { contact_id: input.contactId, sent_to_address: address, subject: input.subject };
    return this.sendLimited(call, '/rest/v2/emails', payload, response => email(readJSON(response)));
  }
}


/** Send one email to one Keap contact with bounded sends. */
export class SendEmailOperation extends LimitedWrite<models.SendEmailInput, models.EmailSendReceipt> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.SendEmailDefinition, () => ({ contactId: '', accepted: false }), 'sent');
  }

  /** Validate inputs and execute the bounded Keap write. */
  async invoke(call: Call, input: models.SendEmailInput): Promise<MutationAttempt<models.EmailSendReceipt>> {
    if (!validIDs(input.contactId, input.userId) || !requiredText(input.subject, 998)
      || !requiredText(input.plainContent, 65_536)) return this.invalid();
    const payload = { contacts: [input.contactId], user_id: input.userId, subject: input.subject,
      plain_content: Buffer.from(input.plainContent, 'utf8').toString('base64') };
    return this.sendLimited(call, '/rest/v2/emails:send', payload, () => ({ contactId: input.contactId, accepted: true }), [200, 204]);
  }
}
