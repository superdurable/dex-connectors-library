// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { isIP } from 'node:net';
import { newMutationBranch, newMutationRetry, type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition } from '@superdurable/connectors-sdk';
import { isValidContactID, type KeapClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { company, contact, note, object, order, product } from './queries.js';

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const addressSpecials = '()<>[]:;@\\,"';

/** Shared Keap Mutation identity and outcomes. */
export abstract class KeapMutation<Input, Output> implements Mutation<Input, Output> {
  constructor(protected readonly client: KeapClient, protected readonly contract: MutationDefinition,
    protected readonly empty: () => Output, protected readonly branch: string) {}

  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return this.contract; }
  /** Use the same Dex call identity for every attempt. */
  idempotencyKey(callID: string, input: Input): string {
    void input;
    return callID;
  }

  abstract invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;

  protected async write(call: Call, method: string, path: string, decode: (raw: unknown) => Output,
    options: { payload?: Record<string, unknown>; statuses?: number[]; contactDeletion?: boolean } = {},
  ): Promise<MutationAttempt<Output>> {
    const response = await this.client.request(call, method, path, options.payload);
    const { status, error, body, retryAfterMs } = response;
    const refused = status >= 400 && !error && isDefiniteRefusal(status, body);
    if (status === 404 && (options.contactDeletion || refused) && this.contract.operation.operationId !== 'upsertContact')
      return this.terminal('notFound', 'NOT_FOUND', 'Keap did not find the resource');
    if (error === 'credential') return this.terminal('defect', 'AUTHENTICATION', 'Keap credentials are unavailable');
    if (error === 'request') return this.retry('TRANSPORT', 'Keap request failed');
    if (status === 408 || status === 429 || status >= 500)
      return this.retry('AVAILABILITY', 'Keap is temporarily unavailable', retryAfterMs);
    if (status >= 400 && status !== 404) {
      if (refused) return this.terminal('providerRejected', 'PROVIDER_REJECTION', 'Keap rejected the write');
      return this.retry('TRANSPORT', 'Keap write outcome is unknown', retryAfterMs);
    }
    if (error === 'tooLarge') return this.retry('RESPONSE_TOO_LARGE', 'Keap write response exceeded its limit');
    if (error) return this.retry('TRANSPORT', 'Keap response was interrupted');
    if (!(options.statuses ?? [200]).includes(status)) return this.retry('TRANSPORT', 'Keap write outcome is unknown', retryAfterMs);
    try {
      const raw: unknown = status !== 204 && body.length ? JSON.parse(Buffer.from(body).toString('utf8')) : null;
      return newMutationBranch(this.branch, decode(raw));
    } catch { return this.retry('PROTOCOL', 'Keap write confirmation is invalid'); }
  }

  protected invalid(): MutationAttempt<Output> {
    return this.terminal('defect', 'VALIDATION', 'Keap write input is invalid');
  }

  protected terminal(branch: string, kind: Failure['kind'], message: string): MutationAttempt<Output> {
    return newMutationBranch(branch, this.empty(), {}, this.failure(kind, message));
  }

  protected retry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }

  protected failure(kind: Failure['kind'], message: string): Failure {
    return { provider: 'keap', operation: this.contract.operation.operationId, kind, message };
  }
}

function isEmptyObject(value: unknown): boolean {
  return typeof value === 'object' && value !== null && !Array.isArray(value) && Object.keys(value).length === 0;
}

/** Recognize a refusal without a conflicting acceptance or result. */
export function isDefiniteRefusal(status: number, body: Uint8Array): boolean {
  if (!refusalStatuses.has(status)) return false;
  try {
    const record = object(JSON.parse(Buffer.from(body).toString('utf8')));
    return ['success', 'accepted'].every(key => record[key] !== true)
      && ['id', 'content', 'data'].every(key => record[key] == null || isEmptyObject(record[key]))
      && ['error', 'errors', 'message'].some(key => {
        const value = record[key];
        return value != null && value !== '' && !isEmptyObject(value) && !(Array.isArray(value) && value.length === 0);
      });
  } catch { return false; }
}

/** Validate each Keap resource ID. */
export function validIDs(...values: string[]): boolean { return values.every(isValidContactID); }
/** Check nonblank text against its UTF-8 byte limit. */
export function requiredText(text: string, maxBytes = 256): boolean { return Boolean(text.trim()) && Buffer.byteLength(text) <= maxBytes; }

function validUpsertEmail(value: string): boolean {
  const at = value.indexOf('@');
  if (at < 1 || !dotAtom(value.slice(0, at))) return false;
  const domain = value.slice(at + 1);
  if (domain.startsWith('[') && domain.endsWith(']')) {
    const literal = domain.slice(1, -1);
    return !literal.includes('%') && isIP(literal) !== 0;
  }
  return dotAtom(domain);
}

function dotAtom(value: string): boolean {
  return value.split('.').every(part => part.length > 0 && Array.from(part).every(character =>
    character.charCodeAt(0) >= 128 || (character >= '!' && character <= '~' && !addressSpecials.includes(character))));
}

function confirmed<Output>(value: Output, matches: (value: Output) => boolean): Output {
  if (!matches(value)) throw new TypeError('Keap returned a different resource or state');
  return value;
}

function appliedTag(raw: unknown, contactId: string, tagId: string): models.ContactTagChange {
  const results = object(object(raw).results);
  if (Object.values(results).some(value => value != null && typeof value !== 'string'))
    throw new TypeError('Keap tag results are invalid');
  const status = results[tagId];
  if (typeof status !== 'string' || status.toLowerCase() !== 'successfully applied tag')
    throw new TypeError('Keap did not confirm the tag application');
  return { contactId, tagId, changed: true };
}


/** Create or update a contact by email using Keap duplicate matching. */
export class UpsertContactOperation extends KeapMutation<models.UpsertContactInput, models.ContactProfile> {
  /** Bind the provider client. */
  constructor(client: KeapClient) { super(client, definitions.UpsertContactDefinition, () => ({ id: '', givenName: '', familyName: '' }), 'upserted'); }

  /** Validate inputs and send the Keap write. */
  async invoke(call: Call, input: models.UpsertContactInput): Promise<MutationAttempt<models.ContactProfile>> {
    if (Buffer.byteLength(input.email) > 75 || !validUpsertEmail(input.email) || Buffer.byteLength(input.givenName) > 128 || Buffer.byteLength(input.familyName) > 128) return this.invalid();
    return this.write(call, 'POST', '/rest/v2/contacts?duplicate_option=Email&fields=id%2Cgiven_name%2Cfamily_name', contact, { payload: { email_addresses: [{ email: input.email, field: 'EMAIL1' }], given_name: input.givenName, family_name: input.familyName }, statuses: [200, 201] });
  }
}


/** Delete one Keap CRM v2 contact by ID. */
export class DeleteContactOperation extends KeapMutation<models.GetContactInput, models.ContactDeletion> {
  /** Bind the provider client. */
  constructor(client: KeapClient) { super(client, definitions.DeleteContactDefinition, () => ({ contactId: '', deleted: false }), 'deleted'); }

  /** Validate inputs and send the Keap write. */
  async invoke(call: Call, input: models.GetContactInput): Promise<MutationAttempt<models.ContactDeletion>> {
    if (!validIDs(input.contactId)) return this.invalid();
    return this.write(call, 'DELETE', '/rest/v2/contacts/' + input.contactId, () => ({ contactId: input.contactId, deleted: true }), { statuses: [200, 204], contactDeletion: true });
  }
}


/** Replace a Keap company's name by ID. */
export class UpdateCompanyOperation extends KeapMutation<models.UpdateCompanyInput, models.CompanyProfile> {
  /** Bind the provider client. */
  constructor(client: KeapClient) { super(client, definitions.UpdateCompanyDefinition, () => ({ id: '', name: '' }), 'updated'); }

  /** Validate inputs and send the Keap write. */
  async invoke(call: Call, input: models.UpdateCompanyInput): Promise<MutationAttempt<models.CompanyProfile>> {
    if (!validIDs(input.companyId) || !requiredText(input.name)) return this.invalid();
    return this.write(call, 'PATCH', '/rest/v2/companies/' + input.companyId, raw => confirmed(company(raw, input.companyId), value => value.name === input.name), { payload: { company_name: input.name } });
  }
}


/** Delete one Keap company by ID. */
export class DeleteCompanyOperation extends KeapMutation<models.CompanyIDInput, models.CompanyDeletion> {
  /** Bind the provider client. */
  constructor(client: KeapClient) { super(client, definitions.DeleteCompanyDefinition, () => ({ companyId: '', deleted: false }), 'deleted'); }

  /** Validate inputs and send the Keap write. */
  async invoke(call: Call, input: models.CompanyIDInput): Promise<MutationAttempt<models.CompanyDeletion>> {
    if (!validIDs(input.companyId)) return this.invalid();
    return this.write(call, 'DELETE', '/rest/v2/companies/' + input.companyId, () => ({ companyId: input.companyId, deleted: true }), { statuses: [200, 204] });
  }
}


/** Replace a Keap contact note's title and text. */
export class UpdateContactNoteOperation extends KeapMutation<models.UpdateContactNoteInput, models.ContactNote> {
  /** Bind the provider client. */
  constructor(client: KeapClient) { super(client, definitions.UpdateContactNoteDefinition, () => ({ id: '', contactId: '', title: '', text: '' }), 'updated'); }

  /** Validate inputs and send the Keap write. */
  async invoke(call: Call, input: models.UpdateContactNoteInput): Promise<MutationAttempt<models.ContactNote>> {
    if (!validIDs(input.contactId, input.noteId) || !requiredText(input.title) || Buffer.byteLength(input.text) > 16_384) return this.invalid();
    return this.write(call, 'PATCH', '/rest/v2/contacts/' + input.contactId + '/notes/' + input.noteId + '?update_mask=title%2Ctext', raw => confirmed(note(raw, input.contactId, input.noteId), value => value.title === input.title && value.text === input.text), { payload: { title: input.title, text: input.text } });
  }
}


/** Delete a Keap contact note. */
export class DeleteContactNoteOperation extends KeapMutation<models.ContactNoteIDInput, models.ContactNoteDeletion> {
  /** Bind the provider client. */
  constructor(client: KeapClient) { super(client, definitions.DeleteContactNoteDefinition, () => ({ contactId: '', noteId: '', deleted: false }), 'deleted'); }

  /** Validate inputs and send the Keap write. */
  async invoke(call: Call, input: models.ContactNoteIDInput): Promise<MutationAttempt<models.ContactNoteDeletion>> {
    if (!validIDs(input.contactId, input.noteId)) return this.invalid();
    return this.write(call, 'DELETE', '/rest/v2/contacts/' + input.contactId + '/notes/' + input.noteId, () => ({ contactId: input.contactId, noteId: input.noteId, deleted: true }), { statuses: [200, 204] });
  }
}


/** Apply an existing Keap tag to one contact. */
export class ApplyContactTagOperation extends KeapMutation<models.ContactTagInput, models.ContactTagChange> {
  /** Bind the provider client. */
  constructor(client: KeapClient) { super(client, definitions.ApplyContactTagDefinition, () => ({ contactId: '', tagId: '', changed: false }), 'applied'); }

  /** Validate inputs and send the Keap write. */
  async invoke(call: Call, input: models.ContactTagInput): Promise<MutationAttempt<models.ContactTagChange>> {
    if (!validIDs(input.contactId, input.tagId)) return this.invalid();
    return this.write(call, 'POST', '/rest/v2/tags/' + input.tagId + '/contacts:applyTags', raw => appliedTag(raw, input.contactId, input.tagId), { payload: { contact_ids: [input.contactId] } });
  }
}


/** Remove an existing Keap tag from one contact. */
export class RemoveContactTagOperation extends KeapMutation<models.ContactTagInput, models.ContactTagChange> {
  /** Bind the provider client. */
  constructor(client: KeapClient) { super(client, definitions.RemoveContactTagDefinition, () => ({ contactId: '', tagId: '', changed: false }), 'removed'); }

  /** Validate inputs and send the Keap write. */
  async invoke(call: Call, input: models.ContactTagInput): Promise<MutationAttempt<models.ContactTagChange>> {
    if (!validIDs(input.contactId, input.tagId)) return this.invalid();
    return this.write(call, 'POST', '/rest/v2/tags/' + input.tagId + '/contacts:removeTags', () => ({ contactId: input.contactId, tagId: input.tagId, changed: true }), { payload: { contact_ids: [input.contactId] }, statuses: [200, 204] });
  }
}


/** Replace a Keap order's title by ID. */
export class UpdateOrderTitleOperation extends KeapMutation<models.UpdateOrderTitleInput, models.OrderProfile> {
  /** Bind the provider client. */
  constructor(client: KeapClient) { super(client, definitions.UpdateOrderTitleDefinition, () => ({ id: '', title: '', status: '' }), 'updated'); }

  /** Validate inputs and send the Keap write. */
  async invoke(call: Call, input: models.UpdateOrderTitleInput): Promise<MutationAttempt<models.OrderProfile>> {
    if (!validIDs(input.orderId) || !requiredText(input.title)) return this.invalid();
    return this.write(call, 'PATCH', '/rest/v2/orders/' + input.orderId + '?update_mask=order_title', raw => confirmed(order(raw, input.orderId), value => value.title === input.title), { payload: { order_title: input.title } });
  }
}


/** Delete one Keap order by ID. */
export class DeleteOrderOperation extends KeapMutation<models.OrderIDInput, models.OrderDeletion> {
  /** Bind the provider client. */
  constructor(client: KeapClient) { super(client, definitions.DeleteOrderDefinition, () => ({ orderId: '', deleted: false }), 'deleted'); }

  /** Validate inputs and send the Keap write. */
  async invoke(call: Call, input: models.OrderIDInput): Promise<MutationAttempt<models.OrderDeletion>> {
    if (!validIDs(input.orderId)) return this.invalid();
    return this.write(call, 'DELETE', '/rest/v2/orders/' + input.orderId, () => ({ orderId: input.orderId, deleted: true }), { statuses: [200, 204] });
  }
}


/** Replace a Keap product's name and price. */
export class UpdateProductOperation extends KeapMutation<models.UpdateProductInput, models.ProductProfile> {
  /** Bind the provider client. */
  constructor(client: KeapClient) { super(client, definitions.UpdateProductDefinition, () => ({ id: '', name: '', sku: '', priceMinor: 0 }), 'updated'); }

  /** Validate inputs and send the Keap write. */
  async invoke(call: Call, input: models.UpdateProductInput): Promise<MutationAttempt<models.ProductProfile>> {
    if (!validIDs(input.productId) || !requiredText(input.name) || !Number.isSafeInteger(input.priceMinor) || input.priceMinor < 0) return this.invalid();
    return this.write(call, 'PATCH', '/rest/v2/products/' + input.productId + '?update_mask=name,price', raw => confirmed(product(raw, input.productId), value => value.name === input.name && value.priceMinor === input.priceMinor), { payload: { name: input.name, price: input.priceMinor } });
  }
}


/** Delete one Keap product by ID. */
export class DeleteProductOperation extends KeapMutation<models.ProductIDInput, models.ProductDeletion> {
  /** Bind the provider client. */
  constructor(client: KeapClient) { super(client, definitions.DeleteProductDefinition, () => ({ productId: '', deleted: false }), 'deleted'); }

  /** Validate inputs and send the Keap write. */
  async invoke(call: Call, input: models.ProductIDInput): Promise<MutationAttempt<models.ProductDeletion>> {
    if (!validIDs(input.productId)) return this.invalid();
    return this.write(call, 'DELETE', '/rest/v2/products/' + input.productId, () => ({ productId: input.productId, deleted: true }), { statuses: [200, 204] });
  }
}


/** Delete one Keap sent-email record. */
export class DeleteEmailRecordOperation extends KeapMutation<models.EmailRecordIDInput, models.EmailRecordDeletion> {
  /** Bind the provider client. */
  constructor(client: KeapClient) { super(client, definitions.DeleteEmailRecordDefinition, () => ({ emailId: '', deleted: false }), 'deleted'); }

  /** Validate inputs and send the Keap write. */
  async invoke(call: Call, input: models.EmailRecordIDInput): Promise<MutationAttempt<models.EmailRecordDeletion>> {
    if (!validIDs(input.emailId)) return this.invalid();
    return this.write(call, 'DELETE', '/rest/v2/emails/' + input.emailId, () => ({ emailId: input.emailId, deleted: true }), { statuses: [200, 204] });
  }
}


/** Delete one Keap file by ID. */
export class DeleteFileOperation extends KeapMutation<models.FileIDInput, models.FileDeletion> {
  /** Bind the provider client. */
  constructor(client: KeapClient) { super(client, definitions.DeleteFileDefinition, () => ({ fileId: '', deleted: false }), 'deleted'); }

  /** Validate inputs and send the Keap write. */
  async invoke(call: Call, input: models.FileIDInput): Promise<MutationAttempt<models.FileDeletion>> {
    if (!validIDs(input.fileId)) return this.invalid();
    return this.write(call, 'DELETE', '/rest/v2/files/' + input.fileId, () => ({ fileId: input.fileId, deleted: true }), { statuses: [200, 204] });
  }
}
