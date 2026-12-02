// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type CallID, type Failure, type IdempotencyKey, type MutationAttempt,
  type MutationDefinition, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { Fence } from '@superdurable/connectors-sdk/singledispatch';
import type { Exchange, OdooClient } from './client.js';
import { callModel, prepareModelCall } from './transport.js';
import * as contracts from './generated/definitions.js';
import * as models from './generated/models.js';

type Kind = Failure['kind'];
type Document = Record<string, unknown>;
type ID = models.SignedInteger;

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const contactFields = ['id', 'name', 'email', 'phone'];
const opportunityFields = ['id', 'name', 'email_from', 'phone'];
const sensitiveFields = ['password', 'secret', 'token', 'api_key', 'private_key', 'credential'];
const decoder = new TextDecoder('utf-8', { fatal: true });
const nativeJSON = JSON as typeof JSON & { isRawJSON(value: unknown): value is { rawJSON: string } };

abstract class Operation {
  protected abstract readonly operation: string;

  constructor(protected readonly client: OdooClient) {
    if (!client) throw new TypeError('Odoo client is required');
  }

  protected failure(kind: Kind, message: string): Failure {
    return { kind, provider: 'odoo', operation: this.operation, message };
  }
}

abstract class QueryOperation<Output> extends Operation {
  protected abstract readonly contract: QueryDefinition;

  /** Return the generated Query contract. */
  definition(): QueryDefinition { return this.contract; }

  protected defect(empty: Output): QueryAttempt<Output> {
    return newQueryBranch('defect', empty, {}, this.failure('VALIDATION', 'Odoo query input is invalid'));
  }

  protected async query(
    call: Call, model: string, method: string, payload: Document, empty: Output,
    decode: (body: Uint8Array) => Output | undefined, branch: string,
  ): Promise<QueryAttempt<Output>> {
    const exchange = await this.client[callModel](call, model, method, encode(payload));
    if (exchange.error === 'credential')
      return newQueryBranch('defect', empty, {}, this.failure('AUTHENTICATION', 'Odoo credentials are unavailable'));
    const retry = transient(exchange);
    if (retry) return newQueryRetry(this.failure(retry[0], retry[1]), retry[2]);
    if (exchange.status !== 200)
      return newQueryBranch('providerRejected', empty, {},
        this.failure('PROVIDER_REJECTION', `Odoo rejected HTTP ${exchange.status}`));
    if (exchange.error === 'tooLarge')
      return newQueryBranch('invalidResponse', empty, {},
        this.failure('RESPONSE_TOO_LARGE', 'Odoo response exceeded the configured limit'));
    if (exchange.error) return newQueryRetry(this.failure('TRANSPORT', 'Odoo response was interrupted'));
    let output: Output | undefined;
    try { output = decode(exchange.body); }
    catch {
      return newQueryBranch('invalidResponse', empty, {}, this.failure('PROTOCOL', 'Odoo returned invalid data'));
    }
    if (output === undefined)
      return newQueryBranch('notFound', empty, {}, this.failure('NOT_FOUND', 'Odoo record was not found'));
    return newQueryBranch(branch, output);
  }
}

abstract class MutationOperation<Input, Output> extends Operation {
  protected abstract readonly contract: MutationDefinition;

  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return this.contract; }

  /** Keep the call identity stable across retries. */
  idempotencyKey(callId: CallID, input: Input): IdempotencyKey {
    void input;
    return callId as unknown as IdempotencyKey;
  }

  protected branch(branch: string, empty: Output, kind: Kind, message: string): MutationAttempt<Output> {
    return newMutationBranch(branch, empty, {}, this.failure(kind, message));
  }

  protected retry(kind: Kind, message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }

  protected defect(empty: Output): MutationAttempt<Output> {
    return this.branch('defect', empty, 'VALIDATION', 'Odoo write input is invalid');
  }

  protected async write(
    call: Call, model: string, method: string, payload: Document, empty: Output, output: Output, branch: string,
  ): Promise<MutationAttempt<Output>> {
    const exchange = await this.client[callModel](call, model, method, encode(payload));
    if (exchange.error === 'credential')
      return this.branch('defect', empty, 'AUTHENTICATION', 'Odoo credentials are unavailable');
    const retry = transient(exchange);
    if (retry) return this.retry(...retry);
    if (exchange.status !== 200) {
      if (definiteRefusal(exchange)) {
        if (exchange.status === 404) return this.branch('notFound', empty, 'NOT_FOUND', 'Odoo record was not found');
        return this.branch('providerRejected', empty, 'PROVIDER_REJECTION', `Odoo rejected HTTP ${exchange.status}`);
      }
      return this.retry('TRANSPORT', 'Odoo write outcome is unknown', exchange.retryAfterMs);
    }
    if (exchange.error === 'tooLarge')
      return this.retry('RESPONSE_TOO_LARGE', 'Odoo response exceeded the configured limit');
    if (exchange.error) return this.retry('TRANSPORT', 'Odoo response was interrupted');
    try {
      if (JSON.parse(decoder.decode(exchange.body)) === true) return newMutationBranch(branch, output);
    } catch {
      return this.retry('PROTOCOL', 'Odoo returned an invalid write result');
    }
    return this.retry('PROTOCOL', 'Odoo did not confirm the write');
  }

  protected async create(
    call: Call, model: string, values: Document, empty: Output, output: (id: ID) => Output,
  ): Promise<MutationAttempt<Output>> {
    const body = encode({ vals_list: [values] });
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = new Fence(call, this.contract.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
    catch { return this.branch('defect', empty, 'LOCAL_DEFECT', 'Dispatch checkpoint is unavailable'); }
    const decision = fence.decide();
    const checkpoint = this.failure('AVAILABILITY', 'Dispatch checkpoint is unavailable');
    if (decision.kind === 'failClosed') return newMutationRetry(checkpoint);
    if (decision.kind === 'readBackRequired') return this.unknown(empty, false, 'TRANSPORT');
    const prior = decision.priorSendUpperBound ?? 0;
    const send = await this.client[prepareModelCall](call, model, 'create', body);
    if (!send && !prior) {
      try { await fence.recordNotSent(); }
      catch { return newMutationRetry(checkpoint); }
      return this.branch('defect', empty, 'AUTHENTICATION', 'Odoo credentials are unavailable');
    }
    let exchange: Exchange;
    try {
      exchange = await fence.dispatch(send ?? (() => Promise.resolve({ status: 0, body: new Uint8Array(), retryAfterMs: 0, error: 'credential' })));
    } catch { return newMutationRetry(checkpoint); }
    const canResend = prior + 1 < maxSends;
    if (exchange.error === 'credential')
      return this.retry('AUTHENTICATION', 'Odoo credentials are unavailable for resend');
    if (exchange.status === 429 || exchange.status === 503) {
      if (!await recordRefusal(fence)) return newMutationRetry(checkpoint);
      return this.retry(exchange.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY',
        'Odoo temporarily rejected the create', exchange.retryAfterMs);
    }
    if (exchange.error || exchange.status >= 500)
      return this.unknown(empty, canResend, 'AVAILABILITY', exchange.retryAfterMs);
    if (exchange.status !== 200) {
      if (!definiteRefusal(exchange)) return this.unknown(empty, canResend, 'TRANSPORT', exchange.retryAfterMs);
      if (prior) return this.unknown(empty, canResend, 'TRANSPORT');
      if (!await recordRefusal(fence)) return newMutationRetry(checkpoint);
      return this.branch('providerRejected', empty, 'PROVIDER_REJECTION', 'Odoo rejected creation');
    }
    try {
      const ids = models.parseJSONNumberTokens(decoder.decode(exchange.body));
      if (!Array.isArray(ids) || ids.length !== 1) throw new TypeError('Invalid Odoo creation result');
      return newMutationBranch('created', output(requireID(ids[0])));
    } catch { return this.unknown(empty, canResend, 'PROTOCOL'); }
  }

  private unknown(empty: Output, canResend: boolean, kind: Kind, delay = 0): MutationAttempt<Output> {
    const failure = this.failure(kind, 'Odoo creation may have succeeded');
    return canResend ? newMutationRetry(failure, delay) : newMutationUncertain(empty, failure, {});
  }
}

async function recordRefusal(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); return true; }
  catch { return false; }
}

function transient(exchange: Exchange): [Kind, string, number] | undefined {
  if (exchange.error === 'request') return ['TRANSPORT', 'Odoo request failed', 0];
  if (exchange.status === 429) return ['RATE_LIMIT', 'Odoo rate limited the request', exchange.retryAfterMs];
  if (exchange.status === 408 || exchange.status >= 500)
    return ['AVAILABILITY', 'Odoo is unavailable', exchange.retryAfterMs];
}

function definiteRefusal(exchange: Exchange): boolean {
  if (!refusalStatuses.has(exchange.status)) return false;
  let body: unknown;
  try { body = JSON.parse(decoder.decode(exchange.body)); }
  catch { return false; }
  return isObject(body) && !Object.hasOwn(body, 'result') && isObject(body.error) &&
    typeof body.error.message === 'string' && !!body.error.message.trim();
}

function encode(body: Document): Uint8Array { return Buffer.from(JSON.stringify(body)); }
function isObject(value: unknown): value is Document {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function integerText(value: ID): string { return typeof value === 'number' ? String(value) : value.rawJSON; }
function validID(value: unknown): value is ID {
  try { return BigInt(integerText(models.decodeSignedInteger(value))) > 0n; }
  catch { return false; }
}
function requireID(value: unknown): ID {
  if (!validID(value)) throw new TypeError('Odoo record ID is invalid');
  return models.decodeSignedInteger(value);
}
function validPage(limit: ID, offset: ID): boolean {
  try {
    const count = BigInt(integerText(models.decodeSignedInteger(limit)));
    return count >= 1n && count <= 100n && BigInt(integerText(models.decodeSignedInteger(offset))) >= 0n;
  } catch { return false; }
}

function validText(value: unknown, length: number): value is string {
  return typeof value === 'string' && Buffer.byteLength(value) <= length && !['\0', '\r', '\n'].some(character => value.includes(character)) &&
    !/(?:[\uD800-\uDBFF](?![\uDC00-\uDFFF])|(?<![\uD800-\uDBFF])[\uDC00-\uDFFF])/.test(value);
}

function validWrite(name: string, email: string, phone: string): boolean {
  return validText(name, 256) && !!name && name.trim() === name && validText(email, 320) && validText(phone, 64);
}

function validModel(model: string): boolean {
  return typeof model === 'string' && /^[a-z][a-z0-9_.]{1,127}(?![\s\S])/u.test(model) && !model.includes('..') && !model.endsWith('.') &&
    (model === 'res.partner' || model === 'crm.lead' || model === 'mail.activity' || model.startsWith('x_'));
}

function validField(field: unknown): field is string {
  return typeof field === 'string' && /^[a-z][a-z0-9_]{0,127}(?![\s\S])/u.test(field) && field !== 'id' &&
    !sensitiveFields.some(sensitive => field.includes(sensitive));
}

function validFields(fields: string[] | null): fields is string[] {
  return Array.isArray(fields) && fields.length >= 1 && fields.length <= 20 &&
    fields.every(validField) && new Set(fields).size === fields.length;
}

function isJSONValue(value: unknown): boolean {
  if (value === null || typeof value === 'string' || typeof value === 'boolean') return true;
  if (typeof value === 'number') return Number.isFinite(value) && (!Number.isInteger(value) || Number.isSafeInteger(value));
  if (nativeJSON.isRawJSON(value)) return true;
  if (Array.isArray(value)) return [...value].every(isJSONValue);
  return isObject(value) && [Object.prototype, null].includes(Object.getPrototypeOf(value)) &&
    Object.values(value).every(isJSONValue);
}

function validValues(values: Document | null): values is Document {
  if (!isObject(values)) return false;
  const entries = Object.entries(values);
  if (entries.length < 1 || entries.length > 20) return false;
  try {
    return entries.every(([field, value]) => validField(field) && isJSONValue(value) &&
      Buffer.byteLength(JSON.stringify(value)) <= 65_536);
  } catch { return false; }
}

function optionalString(value: unknown): string {
  if (value === null || value === undefined || value === false) return '';
  if (typeof value !== 'string') throw new TypeError('Odoo communication field is invalid');
  return value;
}

function recordName(row: Document): string {
  if (typeof row.name !== 'string' || !row.name) throw new TypeError('Odoo record name is missing');
  return row.name;
}

function contact(row: Document, id: ID): models.Contact {
  return { id, name: recordName(row), email: optionalString(row.email), phone: optionalString(row.phone) };
}

function opportunity(row: Document, id: ID): models.Opportunity {
  return { id, name: recordName(row), emailFrom: optionalString(row.email_from), phone: optionalString(row.phone) };
}

function record(row: Document, id: ID, fields: string[]): models.Record {
  return { id, fields: Object.fromEntries(fields.map(field => {
    if (!Object.hasOwn(row, field)) throw new TypeError('Odoo omitted a selected field');
    return [field, models.parseExactIntegerJSON(JSON.stringify(row[field]))];
  })) };
}

function decodeRows<Row extends { id: ID }>(
  body: Uint8Array, limit: number, decode: (row: Document, id: ID) => Row,
): Row[] {
  const raw = models.parseJSONNumberTokens(decoder.decode(body));
  if (!Array.isArray(raw) || raw.length > limit) throw new TypeError('Odoo record page is invalid');
  return raw.map(row => {
    if (!isObject(row)) throw new TypeError('Odoo record is invalid');
    return decode(row, requireID(row.id));
  });
}

function decodeOne<Row extends { id: ID }>(
  body: Uint8Array, expected: ID, decode: (row: Document, id: ID) => Row,
): Row | undefined {
  const row = decodeRows(body, 1, decode)[0];
  if (row && integerText(row.id) !== integerText(expected)) throw new TypeError('Odoo returned an unexpected ID');
  return row;
}

/** List a bounded page of Odoo contacts. */
export class ListContactsOperation extends QueryOperation<models.ContactsPage> {
  protected readonly operation = 'listContacts';
  protected readonly contract = contracts.ListContactsDefinition;

  /** List a bounded page of Odoo contacts. */
  async invoke(call: Call, input: models.ListContactsInput): Promise<QueryAttempt<models.ContactsPage>> {
    const empty: models.ContactsPage = { contacts: [] };
    if (!(input && validPage(input.limit, input.offset))) return this.defect(empty);
    const limit = Number(integerText(input.limit));
    const payload = { domain: [], fields: contactFields, limit, offset: input.offset };
    return this.query(call, 'res.partner', 'search_read', payload, empty,
      body => ({ contacts: decodeRows(body, limit, contact) }), 'listed');
  }
}

/** Read one Odoo contact by numeric ID. */
export class GetContactOperation extends QueryOperation<models.Contact> {
  protected readonly operation = 'getContact';
  protected readonly contract = contracts.GetContactDefinition;

  /** Read one Odoo contact by numeric ID. */
  async invoke(call: Call, input: models.GetContactInput): Promise<QueryAttempt<models.Contact>> {
    const empty: models.Contact = { id: 0, name: '', email: '', phone: '' };
    if (!(input && validID(input.id))) return this.defect(empty);
    const payload = { ids: [input.id], fields: contactFields };
    return this.query(call, 'res.partner', 'read', payload, empty,
      body => decodeOne(body, input.id, contact), 'found');
  }
}

/** Create one Odoo contact. */
export class CreateContactOperation extends MutationOperation<models.CreateContactInput, models.CreatedContact> {
  protected readonly operation = 'createContact';
  protected readonly contract = contracts.CreateContactDefinition;

  /** Create one Odoo contact. */
  async invoke(call: Call, input: models.CreateContactInput): Promise<MutationAttempt<models.CreatedContact>> {
    const empty: models.CreatedContact = { id: 0 };
    if (!(input && validWrite(input.name, input.email, input.phone))) return this.defect(empty);
    const values = { name: input.name, email: input.email, phone: input.phone };
    return this.create(call, 'res.partner', values, empty, id => ({ id }));
  }
}

/** Set a contact's name, email, and phone. */
export class UpdateContactOperation extends MutationOperation<models.UpdateContactInput, models.UpdatedContact> {
  protected readonly operation = 'updateContact';
  protected readonly contract = contracts.UpdateContactDefinition;

  /** Set a contact's name, email, and phone. */
  async invoke(call: Call, input: models.UpdateContactInput): Promise<MutationAttempt<models.UpdatedContact>> {
    const empty: models.UpdatedContact = { id: 0 };
    if (!(input && validID(input.id) && validWrite(input.name, input.email, input.phone))) return this.defect(empty);
    const values = { name: input.name, email: input.email, phone: input.phone };
    return this.write(call, 'res.partner', 'write', { ids: [input.id], vals: values }, empty, { id: input.id }, 'updated');
  }
}

/** Delete one Odoo contact. */
export class DeleteContactOperation extends MutationOperation<models.DeleteContactInput, models.DeletedContact> {
  protected readonly operation = 'deleteContact';
  protected readonly contract = contracts.DeleteContactDefinition;

  /** Delete one Odoo contact. */
  async invoke(call: Call, input: models.DeleteContactInput): Promise<MutationAttempt<models.DeletedContact>> {
    const empty: models.DeletedContact = { id: 0 };
    if (!(input && validID(input.id))) return this.defect(empty);
    return this.write(call, 'res.partner', 'unlink', { ids: [input.id] }, empty, { id: input.id }, 'deleted');
  }
}

/** List a bounded page of CRM opportunities. */
export class ListOpportunitiesOperation extends QueryOperation<models.OpportunitiesPage> {
  protected readonly operation = 'listOpportunities';
  protected readonly contract = contracts.ListOpportunitiesDefinition;

  /** List a bounded page of CRM opportunities. */
  async invoke(call: Call, input: models.ListOpportunitiesInput): Promise<QueryAttempt<models.OpportunitiesPage>> {
    const empty: models.OpportunitiesPage = { opportunities: [] };
    if (!(input && validPage(input.limit, input.offset))) return this.defect(empty);
    const limit = Number(integerText(input.limit));
    const payload = { domain: [['type', '=', 'opportunity']], fields: opportunityFields, limit, offset: input.offset };
    return this.query(call, 'crm.lead', 'search_read', payload, empty,
      body => ({ opportunities: decodeRows(body, limit, opportunity) }), 'listed');
  }
}

/** Read one CRM opportunity. */
export class GetOpportunityOperation extends QueryOperation<models.Opportunity> {
  protected readonly operation = 'getOpportunity';
  protected readonly contract = contracts.GetOpportunityDefinition;

  /** Read one CRM opportunity. */
  async invoke(call: Call, input: models.GetOpportunityInput): Promise<QueryAttempt<models.Opportunity>> {
    const empty: models.Opportunity = { id: 0, name: '', emailFrom: '', phone: '' };
    if (!(input && validID(input.id))) return this.defect(empty);
    const payload = { ids: [input.id], fields: opportunityFields };
    return this.query(call, 'crm.lead', 'read', payload, empty,
      body => decodeOne(body, input.id, opportunity), 'found');
  }
}

/** Create one CRM opportunity. */
export class CreateOpportunityOperation extends MutationOperation<models.CreateOpportunityInput, models.CreatedOpportunity> {
  protected readonly operation = 'createOpportunity';
  protected readonly contract = contracts.CreateOpportunityDefinition;

  /** Create one CRM opportunity. */
  async invoke(call: Call, input: models.CreateOpportunityInput): Promise<MutationAttempt<models.CreatedOpportunity>> {
    const empty: models.CreatedOpportunity = { id: 0 };
    if (!(input && validWrite(input.name, input.emailFrom, input.phone))) return this.defect(empty);
    const values = { type: 'opportunity', name: input.name, email_from: input.emailFrom, phone: input.phone };
    return this.create(call, 'crm.lead', values, empty, id => ({ id }));
  }
}

/** Set an opportunity's title, email, and phone. */
export class UpdateOpportunityOperation extends MutationOperation<models.UpdateOpportunityInput, models.UpdatedOpportunity> {
  protected readonly operation = 'updateOpportunity';
  protected readonly contract = contracts.UpdateOpportunityDefinition;

  /** Set an opportunity's title, email, and phone. */
  async invoke(call: Call, input: models.UpdateOpportunityInput): Promise<MutationAttempt<models.UpdatedOpportunity>> {
    const empty: models.UpdatedOpportunity = { id: 0 };
    if (!(input && validID(input.id) && validWrite(input.name, input.emailFrom, input.phone))) return this.defect(empty);
    const values = { name: input.name, email_from: input.emailFrom, phone: input.phone };
    return this.write(call, 'crm.lead', 'write', { ids: [input.id], vals: values }, empty, { id: input.id }, 'updated');
  }
}

/** Delete one CRM opportunity. */
export class DeleteOpportunityOperation extends MutationOperation<models.DeleteOpportunityInput, models.DeletedOpportunity> {
  protected readonly operation = 'deleteOpportunity';
  protected readonly contract = contracts.DeleteOpportunityDefinition;

  /** Delete one CRM opportunity. */
  async invoke(call: Call, input: models.DeleteOpportunityInput): Promise<MutationAttempt<models.DeletedOpportunity>> {
    const empty: models.DeletedOpportunity = { id: 0 };
    if (!(input && validID(input.id))) return this.defect(empty);
    return this.write(call, 'crm.lead', 'unlink', { ids: [input.id] }, empty, { id: input.id }, 'deleted');
  }
}

/** List a bounded page of selected Odoo records. */
export class ListRecordsOperation extends QueryOperation<models.RecordsPage> {
  protected readonly operation = 'listRecords';
  protected readonly contract = contracts.ListRecordsDefinition;

  /** List a bounded page of selected Odoo records. */
  async invoke(call: Call, input: models.ListRecordsInput): Promise<QueryAttempt<models.RecordsPage>> {
    const empty: models.RecordsPage = { records: [] };
    if (!(input && validModel(input.model) && validPage(input.limit, input.offset) && validFields(input.fields))) return this.defect(empty);
    const { fields } = input;
    const limit = Number(integerText(input.limit));
    const payload = { domain: [], fields: ['id', ...fields], limit, offset: input.offset };
    return this.query(call, input.model, 'search_read', payload, empty,
      body => ({ records: decodeRows(body, limit, (row, id) => record(row, id, fields)) }), 'listed');
  }
}

/** Read selected fields from one Odoo record. */
export class GetRecordOperation extends QueryOperation<models.Record> {
  protected readonly operation = 'getRecord';
  protected readonly contract = contracts.GetRecordDefinition;

  /** Read selected fields from one Odoo record. */
  async invoke(call: Call, input: models.GetRecordInput): Promise<QueryAttempt<models.Record>> {
    const empty: models.Record = { id: 0, fields: {} };
    if (!(input && validModel(input.model) && validID(input.id) && validFields(input.fields))) return this.defect(empty);
    const { fields } = input;
    const payload = { ids: [input.id], fields: ['id', ...fields] };
    return this.query(call, input.model, 'read', payload, empty,
      body => decodeOne(body, input.id, (row, id) => record(row, id, fields)), 'found');
  }
}

/** Create one selected Odoo record. */
export class CreateRecordOperation extends MutationOperation<models.CreateRecordInput, models.CreatedRecord> {
  protected readonly operation = 'createRecord';
  protected readonly contract = contracts.CreateRecordDefinition;

  /** Create one selected Odoo record. */
  async invoke(call: Call, input: models.CreateRecordInput): Promise<MutationAttempt<models.CreatedRecord>> {
    const empty: models.CreatedRecord = { id: 0 };
    if (!(input && validModel(input.model) && validValues(input.values))) return this.defect(empty);
    const values = input.values;
    return this.create(call, input.model, values, empty, id => ({ id }));
  }
}

/** Set selected fields on one Odoo record. */
export class UpdateRecordOperation extends MutationOperation<models.UpdateRecordInput, models.UpdatedRecord> {
  protected readonly operation = 'updateRecord';
  protected readonly contract = contracts.UpdateRecordDefinition;

  /** Set selected fields on one Odoo record. */
  async invoke(call: Call, input: models.UpdateRecordInput): Promise<MutationAttempt<models.UpdatedRecord>> {
    const empty: models.UpdatedRecord = { id: 0 };
    if (!(input && validModel(input.model) && validID(input.id) && validValues(input.values))) return this.defect(empty);
    const values = input.values;
    return this.write(call, input.model, 'write', { ids: [input.id], vals: values }, empty, { id: input.id }, 'updated');
  }
}

/** Delete one selected Odoo record. */
export class DeleteRecordOperation extends MutationOperation<models.DeleteRecordInput, models.DeletedRecord> {
  protected readonly operation = 'deleteRecord';
  protected readonly contract = contracts.DeleteRecordDefinition;

  /** Delete one selected Odoo record. */
  async invoke(call: Call, input: models.DeleteRecordInput): Promise<MutationAttempt<models.DeletedRecord>> {
    const empty: models.DeletedRecord = { id: 0 };
    if (!(input && validModel(input.model) && validID(input.id))) return this.defect(empty);
    return this.write(call, input.model, 'unlink', { ids: [input.id] }, empty, { id: input.id }, 'deleted');
  }
}
