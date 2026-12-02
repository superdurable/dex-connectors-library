// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { definitionMaxSends, newMutationUncertain, type Call, type Failure, type MutationAttempt } from '@superdurable/connectors-sdk';
import { CheckpointError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { isValidDecimalID, parseJSON, type FreshsalesClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { FreshsalesMutation, isDefiniteRefusal, isValidText, note, receipt } from './mutations.js';
import { appointment, contactRecord, crmRecord, object, salesActivity } from './queries.js';

type ProviderResponse = Awaited<ReturnType<FreshsalesClient['request']>>;
const amountPattern = /^[0-9]{1,13}(?:\.[0-9]{1,2})?$/;
const timestampPattern = /^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,]([0-9]+))?(Z|([+-])([0-9]{2}):([0-9]{2}))$/;

abstract class LimitedCreate<Input, Output extends { id: number }> extends FreshsalesMutation<Input, Output> {
  protected async create(call: Call, path: string, envelope: string, fields: Record<string, unknown>,
    decode: (raw: unknown) => Output, hasReadBack = true): Promise<MutationAttempt<Output>> {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
    catch { return this.terminal('defect', 'LOCAL_DEFECT', 'Freshsales dispatch fence unavailable'); }
    const decision = await fence.decide();
    if (decision.kind === 'failClosed') return this.retry('AVAILABILITY', 'Freshsales dispatch checkpoint is unreadable');
    const providerID = decision.marker?.providerId ?? '';
    if (decision.kind === 'readBackRequired' || (decision.kind === 'readBackThenResendAllowed' && providerID))
      return this.readBack(call, path, providerID, envelope, decode, hasReadBack);

    const prior = decision.priorSendUpperBound ?? 0;
    const canResend = prior + 1 < maxSends;
    let response: ProviderResponse;
    try { response = await fence.dispatch(signal => this.client.request(call, 'POST', path, { [envelope]: fields }, signal)); }
    catch (error) {
      if (error instanceof CheckpointError || error instanceof InsufficientTimeError)
        return this.retry('AVAILABILITY', 'Freshsales dispatch checkpoint is unavailable');
      return this.uncertain(call, 'TRANSPORT', 'Freshsales dispatch outcome is unknown');
    }
    if (response.error === 'credential') {
      if (prior) return this.uncertain(call, 'AUTHENTICATION', 'Earlier Freshsales creation may have succeeded');
      try { await fence.recordNotSent(); }
      catch { return this.retry('AVAILABILITY', 'Freshsales no-send checkpoint is unavailable'); }
      return this.terminal('defect', 'AUTHENTICATION', 'Freshsales credentials are unavailable');
    }
    if (response.status === 429 || response.status === 503) {
      try { await fence.recordCanResend(); }
      catch { return this.retry('AVAILABILITY', 'Freshsales resend checkpoint is unavailable'); }
      return this.retry(response.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Freshsales did not accept the request', response.retryAfterMs);
    }
    if (response.status === 408 || response.status >= 500 || response.error === 'request')
      return this.unconfirmed(call, canResend, 'AVAILABILITY', response.retryAfterMs);
    if (response.status < 200 || response.status >= 300) {
      if (!isDefiniteRefusal(response)) return this.unconfirmed(call, canResend, 'AVAILABILITY', response.retryAfterMs);
      if (prior) return this.unconfirmed(call, canResend, 'PROVIDER_REJECTION', response.retryAfterMs);
      try { await fence.recordCanResend(); }
      catch { return this.retry('AVAILABILITY', 'Freshsales refusal checkpoint is unavailable'); }
      return this.terminal('providerRejected', 'PROVIDER_REJECTION', 'Freshsales rejected creation');
    }
    if (response.error) return this.unconfirmed(call, canResend, 'PROTOCOL');
    let created: Output;
    try { created = decode(object(parseJSON(response.body))[envelope]); }
    catch { return this.unconfirmed(call, canResend, 'PROTOCOL'); }
    const resourceID = String(created.id);
    try { await fence.recordProviderId(resourceID); }
    catch { /* The provider response already proves success. */ }
    return this.succeeded(call, 'created', created, resourceID);
  }

  private async readBack(call: Call, path: string, resourceID: string, envelope: string,
    decode: (raw: unknown) => Output, hasReadBack: boolean): Promise<MutationAttempt<Output>> {
    if (!isValidDecimalID(resourceID)) return this.uncertain(call, 'PROTOCOL', 'Freshsales read-back ID is unavailable');
    if (!hasReadBack) return this.uncertain(call, 'AVAILABILITY', 'Freshsales has no read-back endpoint', resourceID);
    const response = await this.client.request(call, 'GET', `${path}/${resourceID}`);
    if (response.error || response.status === 404 || response.status === 429 || response.status >= 500)
      return this.retry('AVAILABILITY', 'Created Freshsales resource is not yet readable', response.retryAfterMs);
    if (response.status !== 200) return this.uncertain(call, 'PROVIDER_REJECTION', 'Freshsales read-back was rejected', resourceID);
    try {
      const value = decode(object(parseJSON(response.body))[envelope]);
      if (String(value.id) === resourceID) return this.succeeded(call, 'created', value, resourceID);
    } catch { /* A malformed lookup cannot confirm the saved ID. */ }
    return this.uncertain(call, 'PROTOCOL', 'Freshsales read-back did not match', resourceID);
  }

  private unconfirmed(call: Call, canResend: boolean, kind: Failure['kind'], delay = 0): MutationAttempt<Output> {
    const message = 'Freshsales creation outcome is unknown';
    return canResend ? this.retry(kind, message, delay) : this.uncertain(call, kind, message);
  }

  private uncertain(call: Call, kind: Failure['kind'], message: string, resourceID = ''): MutationAttempt<Output> {
    return newMutationUncertain(this.empty(), this.failure(kind, message), receipt(call, resourceID));
  }
}

function isValidTarget(targetType: string, targetID: string): boolean {
  return (targetType === 'Contact' || targetType === 'SalesAccount' || targetType === 'Deal') && isValidDecimalID(targetID);
}

function rawNumber(value: string): unknown {
  return (JSON as JSON & { rawJSON(text: string): unknown }).rawJSON(value);
}

function instant(value: string): bigint | undefined {
  const parts = timestampPattern.exec(value);
  if (!parts || parts[0] !== value) return undefined;
  const [year, month, day, hour, minute, second] = parts.slice(1, 7).map(Number) as [number, number, number, number, number, number];
  if (hour > 23 || minute > 59 || second > 59) return undefined;
  const date = new Date(0);
  date.setUTCFullYear(year, month - 1, day);
  if (date.getUTCFullYear() !== year || date.getUTCMonth() !== month - 1 || date.getUTCDate() !== day) return undefined;
  let offset = 0;
  if (parts[8] !== 'Z') {
    const offsetHours = Number(parts[10]);
    const offsetMinutes = Number(parts[11]);
    if (offsetHours > 24 || offsetMinutes > 60) return undefined;
    offset = (offsetHours * 60 + offsetMinutes) * (parts[9] === '-' ? -1 : 1);
  }
  const seconds = date.getTime() / 1000 + (hour * 60 + minute - offset) * 60 + second;
  return BigInt(seconds) * 1_000_000_000n + BigInt((parts[7] ?? '').padEnd(9, '0').slice(0, 9));
}

function isValidTimeRange(start: string, end: string): boolean {
  const first = instant(start);
  const last = instant(end);
  return first !== undefined && last !== undefined && first < last;
}


/** Create a contact with bounded duplicate sends. */
export class CreateContactOperation extends LimitedCreate<models.CreateContactInput, models.ContactMetadata> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.CreateContactDefinition, () => ({ id: 0, firstName: '', lastName: '', emailAddress: '' })); }

  /** Validate the creation input and dispatch within the send cap. */
  async invoke(call: Call, input: models.CreateContactInput): Promise<MutationAttempt<models.ContactMetadata>> {
    const email = input.emailAddress ?? '';
    if (!isValidText(input.lastName) || Buffer.byteLength(input.firstName) > 255 || Buffer.byteLength(email) > 320) return this.invalid();
    const fields = { first_name: input.firstName, last_name: input.lastName, email };
    return this.create(call, '/contacts', 'contact', fields, contactRecord);
  }
}


/** Create a sales account with bounded duplicate sends. */
export class CreateAccountOperation extends LimitedCreate<models.CreateAccountInput, models.CRMRecordMetadata> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.CreateAccountDefinition, () => ({ id: 0, name: '' })); }

  /** Validate the creation input and dispatch within the send cap. */
  async invoke(call: Call, input: models.CreateAccountInput): Promise<MutationAttempt<models.CRMRecordMetadata>> {
    if (!isValidText(input.name)) return this.invalid();
    const fields = { name: input.name };
    return this.create(call, '/sales_accounts', 'sales_account', fields, crmRecord);
  }
}


/** Create a deal with amount and sales account, with bounded duplicate sends. */
export class CreateDealOperation extends LimitedCreate<models.CreateDealInput, models.CRMRecordMetadata> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.CreateDealDefinition, () => ({ id: 0, name: '' })); }

  /** Validate the creation input and dispatch within the send cap. */
  async invoke(call: Call, input: models.CreateDealInput): Promise<MutationAttempt<models.CRMRecordMetadata>> {
    if (!isValidText(input.name) || amountPattern.exec(input.amount)?.[0] !== input.amount || !isValidDecimalID(input.salesAccountId)) return this.invalid();
    if (/^0[0-9]/.test(input.amount)) return this.terminal('defect', 'LOCAL_DEFECT', 'Freshsales deal amount cannot be encoded');
    const fields = { name: input.name, amount: rawNumber(input.amount), sales_account_id: rawNumber(String(BigInt(input.salesAccountId))) };
    return this.create(call, '/deals', 'deal', fields, crmRecord);
  }
}


/** Create a note on a contact, sales account, or deal with bounded duplicate sends. */
export class CreateNoteOperation extends LimitedCreate<models.CreateNoteInput, models.NoteMetadata> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.CreateNoteDefinition, () => ({ id: 0, description: '' })); }

  /** Validate the creation input and dispatch within the send cap. */
  async invoke(call: Call, input: models.CreateNoteInput): Promise<MutationAttempt<models.NoteMetadata>> {
    if (!isValidText(input.description, 10_000) || !isValidTarget(input.targetType, input.targetId)) return this.invalid();
    const fields = { description: input.description, targetable_type: input.targetType, targetable_id: rawNumber(String(BigInt(input.targetId))) };
    return this.create(call, '/notes', 'note', fields, note, false);
  }
}


/** Create an appointment with bounded duplicate sends. */
export class CreateAppointmentOperation extends LimitedCreate<models.CreateAppointmentInput, models.AppointmentMetadata> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.CreateAppointmentDefinition, () => ({ id: 0, title: '', fromDate: '', endDate: '' })); }

  /** Validate the creation input and dispatch within the send cap. */
  async invoke(call: Call, input: models.CreateAppointmentInput): Promise<MutationAttempt<models.AppointmentMetadata>> {
    if (!isValidText(input.title) || !isValidTimeRange(input.fromDate, input.endDate) || !isValidTarget(input.targetType, input.targetId)) return this.invalid();
    const fields = { title: input.title, from_date: input.fromDate, end_date: input.endDate,
      targetable_type: input.targetType, targetable_id: rawNumber(String(BigInt(input.targetId))) };
    return this.create(call, '/appointments', 'appointment', fields, appointment);
  }
}


/** Create a sales activity with bounded duplicate sends. */
export class CreateSalesActivityOperation extends LimitedCreate<models.CreateSalesActivityInput, models.SalesActivityMetadata> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.CreateSalesActivityDefinition, () => ({ id: 0, title: '', startDate: '', endDate: '' })); }

  /** Validate the creation input and dispatch within the send cap. */
  async invoke(call: Call, input: models.CreateSalesActivityInput): Promise<MutationAttempt<models.SalesActivityMetadata>> {
    if (!isValidText(input.title) || !isValidTimeRange(input.startDate, input.endDate) || !isValidTarget(input.targetType, input.targetId)
      || !isValidDecimalID(input.ownerId) || !isValidDecimalID(input.activityTypeId)) return this.invalid();
    const fields = { title: input.title, start_date: input.startDate, end_date: input.endDate,
      targetable_type: input.targetType, targetable_id: rawNumber(String(BigInt(input.targetId))),
      owner_id: rawNumber(String(BigInt(input.ownerId))), sales_activity_type_id: rawNumber(String(BigInt(input.activityTypeId))) };
    return this.create(call, '/sales_activities', 'sales_activity', fields, salesActivity);
  }
}
