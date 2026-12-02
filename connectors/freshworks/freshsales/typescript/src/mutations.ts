// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newMutationBranch, newMutationRetry, type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition } from '@superdurable/connectors-sdk';
import { isValidDecimalID, parseJSON, type FreshsalesClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { appointment, contactRecord, crmRecord, object, positiveID, salesActivity, wireText } from './queries.js';

type ProviderResponse = Awaited<ReturnType<FreshsalesClient['request']>>;
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** Shared Freshsales Mutation contract and outcomes. */
export abstract class FreshsalesMutation<Input, Output> implements Mutation<Input, Output> {
  constructor(protected readonly client: FreshsalesClient, protected readonly contract: MutationDefinition,
    protected readonly empty: () => Output) {}

  /** Return the manifest-generated Mutation contract. */
  definition(): MutationDefinition { return this.contract; }

  /** Use the logical call ID across write attempts. */
  idempotencyKey(callID: string, input: Input): string {
    void input;
    return callID;
  }

  abstract invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;

  protected invalid(): MutationAttempt<Output> {
    return this.terminal('defect', 'VALIDATION', 'Freshsales write input is invalid');
  }

  protected terminal(branch: string, kind: Failure['kind'], message: string): MutationAttempt<Output> {
    return newMutationBranch(branch, this.empty(), {}, this.failure(kind, message));
  }

  protected retry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }

  protected failure(kind: Failure['kind'], message: string): Failure {
    return { provider: 'freshsales', operation: this.contract.operation.operationId, kind, message };
  }

  protected classifyTemporary(response: ProviderResponse): MutationAttempt<Output> | undefined {
    if (response.error === 'credential') return this.terminal('defect', 'AUTHENTICATION', 'Freshsales credentials are unavailable');
    if (response.status === 429) return this.retry('RATE_LIMIT', 'Freshsales rate limited the write', response.retryAfterMs);
    if (response.status === 408 || response.status >= 500 || response.error === 'request')
      return this.retry('AVAILABILITY', 'Freshsales write outcome is unknown', response.retryAfterMs);
    return undefined;
  }

  protected succeeded(call: Call, branch: string, output: Output, resourceID: string): MutationAttempt<Output> {
    return newMutationBranch(branch, output, receipt(call, resourceID));
  }
}

/** Correlate a provider result with its Dex call and saved resource identity. */
export function receipt(call: Call, resourceID: string) {
  return {
    callId: call.id, idempotencyKey: call.idempotencyKey,
    provider: 'freshsales', ...(resourceID ? { providerObjectId: resourceID } : {}), observedAt: new Date().toISOString(),
  };
}

interface UpdateConfirmation<Output> {
  matches: (updated: Output, confirmed: Output) => boolean;
  checkRequestedID?: boolean;
  skipReadBack?: boolean;
  notFoundKind?: Failure['kind'];
  oversizedKind?: Failure['kind'];
}

abstract class UpdateOperation<Input, Output extends { id: number }> extends FreshsalesMutation<Input, Output> {
  protected async update(call: Call, path: string, recordID: string, envelope: string, changes: Record<string, string>,
    decode: (raw: unknown) => Output, confirmation: UpdateConfirmation<Output>,
  ): Promise<MutationAttempt<Output>> {
    const { checkRequestedID, skipReadBack, notFoundKind = 'NOT_FOUND', oversizedKind = 'TRANSPORT' } = confirmation;
    let response = await this.client.request(call, 'PUT', path, { [envelope]: changes });
    let decision = this.classifyUpdate(response, notFoundKind, oversizedKind);
    if (decision) return decision;
    let updated: Output;
    try {
      updated = decode(object(parseJSON(response.body))[envelope]);
      if (checkRequestedID && String(updated.id) !== recordID) throw new TypeError('Freshsales acknowledged a different record');
    } catch { return this.retry('PROTOCOL', 'Freshsales update acknowledgement is invalid'); }

    if (!skipReadBack) {
      response = await this.client.request(call, 'GET', path);
      decision = this.classifyUpdate(response, notFoundKind, oversizedKind);
      if (decision) return decision;
    }
    try {
      const confirmed = skipReadBack ? updated : decode(object(parseJSON(response.body))[envelope]);
      if (confirmation.matches(updated, confirmed))
        return this.succeeded(call, 'updated', confirmed, checkRequestedID ? recordID : String(confirmed.id));
    } catch { /* A malformed lookup cannot verify the update. */ }
    return this.retry('PROTOCOL', 'Freshsales update has not been confirmed');
  }

  private classifyUpdate(response: ProviderResponse, notFoundKind: Failure['kind'], oversizedKind: Failure['kind']): MutationAttempt<Output> | undefined {
    const decision = this.classifyTemporary(response);
    if (decision) return decision;
    if (response.status !== 200) {
      if (!isDefiniteRefusal(response)) return this.retry('AVAILABILITY', 'Freshsales update response does not prove refusal', response.retryAfterMs);
      if (response.status === 404) return this.terminal('notFound', notFoundKind, 'Freshsales did not find the record');
      return this.terminal('providerRejected', 'PROVIDER_REJECTION', 'Freshsales rejected the update');
    }
    if (response.error) return this.retry(response.error === 'oversized' ? oversizedKind : 'TRANSPORT', 'Freshsales update response could not be read');
    return undefined;
  }
}

abstract class DeleteOperation<Input, Output> extends FreshsalesMutation<Input, Output> {
  protected async delete(call: Call, path: string, recordID: string, confirms: (resourceID: string) => Output): Promise<MutationAttempt<Output>> {
    const response = await this.client.request(call, 'DELETE', path);
    const decision = this.classifyTemporary(response);
    if (decision) return decision;
    if (response.status === 204 || (response.status === 404 && isDefiniteRefusal(response)))
      return this.succeeded(call, 'deleted', confirms(recordID), recordID);
    if (response.status !== 200) {
      if (!isDefiniteRefusal(response)) return this.retry('AVAILABILITY', 'Freshsales deletion is unconfirmed', response.retryAfterMs);
      return this.terminal('providerRejected', 'PROVIDER_REJECTION', 'Freshsales rejected deletion');
    }
    if (response.error) return this.retry('TRANSPORT', 'Freshsales deletion response could not be read');
    if (parseJSON(response.body) === true) return this.succeeded(call, 'deleted', confirms(recordID), recordID);
    return this.retry('PROTOCOL', 'Freshsales deletion is unconfirmed');
  }
}

/** Identify a structured refusal without a top-level accepted resource ID. */
export function isDefiniteRefusal(response: ProviderResponse): boolean {
  if (response.error || !refusalStatuses.has(response.status)) return false;
  try {
    const answer = Object.fromEntries(Object.entries(object(parseJSON(response.body))).map(([key, value]) => [key.toLowerCase(), value]));
    const error = Object.fromEntries(Object.entries(object(answer.errors)).map(([key, value]) => [key.toLowerCase(), value]));
    return answer.id == null && Boolean(wireText(error, 'code', true) && wireText(error, 'message', true));
  } catch { return false; }
}

export function isValidText(value: string, maxBytes = 255): boolean {
  return Boolean(value.trim()) && Buffer.byteLength(value) <= maxBytes;
}

export function note(raw: unknown): models.NoteMetadata {
  const record = object(raw);
  return { id: positiveID(record), description: wireText(record, 'description') };
}


/** Replace one contact's first and last names. */
export class UpdateContactOperation extends UpdateOperation<models.UpdateContactInput, models.ContactMetadata> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.UpdateContactDefinition, () => ({ id: 0, firstName: '', lastName: '', emailAddress: '' })); }

  /** Validate input and send the Freshsales write. */
  async invoke(call: Call, input: models.UpdateContactInput): Promise<MutationAttempt<models.ContactMetadata>> {
    const recordID = input.contactId;
    if (!isValidDecimalID(recordID) || !isValidText(input.lastName) || Buffer.byteLength(input.firstName) > 255) return this.invalid();
    return this.update(call, `/contacts/${recordID}`, recordID, 'contact', { first_name: input.firstName, last_name: input.lastName }, contactRecord,
      { matches: (_, confirmed) => confirmed.firstName === input.firstName && confirmed.lastName === input.lastName, checkRequestedID: true, oversizedKind: 'RESPONSE_TOO_LARGE' },
    );
  }
}


/** Delete a contact by ID; a missing contact is already deleted. */
export class DeleteContactOperation extends DeleteOperation<models.DeleteContactInput, models.DeletedContact> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.DeleteContactDefinition, () => ({ contactId: '', deleted: false })); }

  /** Validate input and send the Freshsales write. */
  async invoke(call: Call, input: models.DeleteContactInput): Promise<MutationAttempt<models.DeletedContact>> {
    const recordID = input.contactId;
    if (!isValidDecimalID(recordID)) return this.invalid();
    return this.delete(call, `/contacts/${recordID}`, recordID, identity => ({ contactId: identity, deleted: true }));
  }
}


/** Replace one sales account name. */
export class UpdateAccountOperation extends UpdateOperation<models.UpdateAccountInput, models.CRMRecordMetadata> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.UpdateAccountDefinition, () => ({ id: 0, name: '' })); }

  /** Validate input and send the Freshsales write. */
  async invoke(call: Call, input: models.UpdateAccountInput): Promise<MutationAttempt<models.CRMRecordMetadata>> {
    const recordID = input.accountId;
    if (!isValidDecimalID(recordID) || !isValidText(input.name)) return this.invalid();
    return this.update(call, `/sales_accounts/${recordID}`, recordID, 'sales_account', { name: input.name }, crmRecord,
      { matches: (updated, confirmed) => confirmed.id === updated.id && confirmed.name === input.name },
    );
  }
}


/** Delete one sales account without deleting associated contacts or deals. */
export class DeleteAccountOperation extends DeleteOperation<models.DeleteAccountInput, models.DeletedCRMRecord> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.DeleteAccountDefinition, () => ({ id: 0, deleted: false })); }

  /** Validate input and send the Freshsales write. */
  async invoke(call: Call, input: models.DeleteAccountInput): Promise<MutationAttempt<models.DeletedCRMRecord>> {
    const recordID = input.accountId;
    if (!isValidDecimalID(recordID) || !Number.isSafeInteger(Number(recordID))) return this.invalid();
    return this.delete(call, `/sales_accounts/${recordID}`, recordID, identity => ({ id: Number(identity), deleted: true }));
  }
}


/** Replace one deal name. */
export class UpdateDealOperation extends UpdateOperation<models.UpdateDealInput, models.CRMRecordMetadata> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.UpdateDealDefinition, () => ({ id: 0, name: '' })); }

  /** Validate input and send the Freshsales write. */
  async invoke(call: Call, input: models.UpdateDealInput): Promise<MutationAttempt<models.CRMRecordMetadata>> {
    const recordID = input.dealId;
    if (!isValidDecimalID(recordID) || !isValidText(input.name)) return this.invalid();
    return this.update(call, `/deals/${recordID}`, recordID, 'deal', { name: input.name }, crmRecord,
      { matches: (updated, confirmed) => confirmed.id === updated.id && confirmed.name === input.name },
    );
  }
}


/** Delete one deal by ID. */
export class DeleteDealOperation extends DeleteOperation<models.DeleteDealInput, models.DeletedCRMRecord> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.DeleteDealDefinition, () => ({ id: 0, deleted: false })); }

  /** Validate input and send the Freshsales write. */
  async invoke(call: Call, input: models.DeleteDealInput): Promise<MutationAttempt<models.DeletedCRMRecord>> {
    const recordID = input.dealId;
    if (!isValidDecimalID(recordID) || !Number.isSafeInteger(Number(recordID))) return this.invalid();
    return this.delete(call, `/deals/${recordID}`, recordID, identity => ({ id: Number(identity), deleted: true }));
  }
}


/** Replace the text of an existing note. */
export class UpdateNoteOperation extends UpdateOperation<models.UpdateNoteInput, models.NoteMetadata> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.UpdateNoteDefinition, () => ({ id: 0, description: '' })); }

  /** Validate input and send the Freshsales write. */
  async invoke(call: Call, input: models.UpdateNoteInput): Promise<MutationAttempt<models.NoteMetadata>> {
    const recordID = input.noteId;
    if (!isValidDecimalID(recordID) || !isValidText(input.description, 10_000)) return this.invalid();
    return this.update(call, `/notes/${recordID}`, recordID, 'note', { description: input.description }, note,
      { matches: (updated, confirmed) => confirmed.id === updated.id && confirmed.description === input.description, checkRequestedID: true, notFoundKind: 'PROVIDER_REJECTION', skipReadBack: true },
    );
  }
}


/** Delete one note by ID. */
export class DeleteNoteOperation extends DeleteOperation<models.DeleteNoteInput, models.DeletedCRMRecord> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.DeleteNoteDefinition, () => ({ id: 0, deleted: false })); }

  /** Validate input and send the Freshsales write. */
  async invoke(call: Call, input: models.DeleteNoteInput): Promise<MutationAttempt<models.DeletedCRMRecord>> {
    const recordID = input.noteId;
    if (!isValidDecimalID(recordID) || !Number.isSafeInteger(Number(recordID))) return this.invalid();
    return this.delete(call, `/notes/${recordID}`, recordID, identity => ({ id: Number(identity), deleted: true }));
  }
}


/** Replace an appointment title. */
export class UpdateAppointmentOperation extends UpdateOperation<models.UpdateAppointmentInput, models.AppointmentMetadata> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.UpdateAppointmentDefinition, () => ({ id: 0, title: '', fromDate: '', endDate: '' })); }

  /** Validate input and send the Freshsales write. */
  async invoke(call: Call, input: models.UpdateAppointmentInput): Promise<MutationAttempt<models.AppointmentMetadata>> {
    const recordID = input.appointmentId;
    if (!isValidDecimalID(recordID) || !isValidText(input.title)) return this.invalid();
    return this.update(call, `/appointments/${recordID}`, recordID, 'appointment', { title: input.title }, appointment,
      { matches: (updated, confirmed) => confirmed.id === updated.id && confirmed.title === input.title, checkRequestedID: true, notFoundKind: 'PROVIDER_REJECTION' },
    );
  }
}


/** Delete an appointment by ID. */
export class DeleteAppointmentOperation extends DeleteOperation<models.DeleteAppointmentInput, models.DeletedCRMRecord> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.DeleteAppointmentDefinition, () => ({ id: 0, deleted: false })); }

  /** Validate input and send the Freshsales write. */
  async invoke(call: Call, input: models.DeleteAppointmentInput): Promise<MutationAttempt<models.DeletedCRMRecord>> {
    const recordID = input.appointmentId;
    if (!isValidDecimalID(recordID) || !Number.isSafeInteger(Number(recordID))) return this.invalid();
    return this.delete(call, `/appointments/${recordID}`, recordID, identity => ({ id: Number(identity), deleted: true }));
  }
}


/** Replace a sales activity title. */
export class UpdateSalesActivityOperation extends UpdateOperation<models.UpdateSalesActivityInput, models.SalesActivityMetadata> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.UpdateSalesActivityDefinition, () => ({ id: 0, title: '', startDate: '', endDate: '' })); }

  /** Validate input and send the Freshsales write. */
  async invoke(call: Call, input: models.UpdateSalesActivityInput): Promise<MutationAttempt<models.SalesActivityMetadata>> {
    const recordID = input.salesActivityId;
    if (!isValidDecimalID(recordID) || !isValidText(input.title)) return this.invalid();
    return this.update(call, `/sales_activities/${recordID}`, recordID, 'sales_activity', { title: input.title }, salesActivity,
      { matches: (updated, confirmed) => confirmed.id === updated.id && confirmed.title === input.title, checkRequestedID: true, notFoundKind: 'PROVIDER_REJECTION' },
    );
  }
}


/** Delete a sales activity by ID. */
export class DeleteSalesActivityOperation extends DeleteOperation<models.DeleteSalesActivityInput, models.DeletedCRMRecord> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) { super(client, definitions.DeleteSalesActivityDefinition, () => ({ id: 0, deleted: false })); }

  /** Validate input and send the Freshsales write. */
  async invoke(call: Call, input: models.DeleteSalesActivityInput): Promise<MutationAttempt<models.DeletedCRMRecord>> {
    const recordID = input.salesActivityId;
    if (!isValidDecimalID(recordID) || !Number.isSafeInteger(Number(recordID))) return this.invalid();
    return this.delete(call, `/sales_activities/${recordID}`, recordID, identity => ({ id: Number(identity), deleted: true }));
  }
}
