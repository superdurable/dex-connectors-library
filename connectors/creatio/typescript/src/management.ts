// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { contactUUIDPattern, type CreatioClient, type Exchange } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';

type Document = Record<string, unknown>;
type Fields = Record<string, string>;
type Identified = { id: string };
interface Entity<Resource extends Identified> {
  name: string;
  select: string;
  decode: (value: unknown) => Resource;
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const emptyName = { id: '', name: '' };
const emptyContact = { id: '', name: '', email: '' };
const emptyActivity = { id: '', title: '' };
const emptyWrite = { id: '' };

abstract class Operation<Output> {
  protected abstract readonly operation: string;
  protected abstract readonly empty: Output;

  /** Bind the authenticated Creatio client. */
  constructor(protected readonly client: CreatioClient) {
    if (!client) throw new TypeError('Creatio client is required');
  }

  protected failure(kind: Failure['kind'], message: string): Failure {
    return { kind, provider: 'creatio', operation: this.operation, message };
  }
}

abstract class CreatioQuery<Input, Output> extends Operation<Output> implements Query<Input, Output> {
  protected abstract readonly contract: QueryDefinition;
  /** Return the generated Query contract. */
  definition(): QueryDefinition { return this.contract; }
  /** Execute one Query in a Dex Step. */
  abstract invoke(call: Call, input: Input): Promise<QueryAttempt<Output>>;

  protected defect(): QueryAttempt<Output> {
    return this.branch('defect', 'VALIDATION', 'Creatio lookup input invalid');
  }

  protected async read(call: Call, path: string, query: Fields, branch: string,
    decode: (value: unknown) => Output): Promise<QueryAttempt<Output>> {
    const token = await this.client.resolveAccessToken(call);
    if (typeof token !== 'string') {
      if (token.error === 'credential') return this.branch('defect', 'AUTHENTICATION', 'Creatio connection needs authorization');
      return newQueryRetry(this.failure('TRANSPORT', 'Creatio credential minting failed'));
    }
    const response = await this.client.sendOData(call, token, 'GET', path, undefined, query);
    const problem = retryStatus(response);
    if (problem) return newQueryRetry(this.failure(problem, 'Creatio lookup unavailable'), response.retryAfterMs);
    if (branch === 'found' && response.status === 404) return this.branch('notFound', 'NOT_FOUND', 'Creatio resource was not found');
    if (response.error === 'tooLarge') return this.branch('invalidResponse', 'RESPONSE_TOO_LARGE', 'Creatio response exceeded the limit');
    if (response.error) return newQueryRetry(this.failure('TRANSPORT', 'Creatio lookup response failed'));
    if (response.status !== 200) return this.branch('providerRejected', 'PROVIDER_REJECTION', `Creatio rejected HTTP ${response.status}`);
    try { return newQueryBranch(branch, decode(jsonValue(response.body))); }
    catch { return this.branch('invalidResponse', 'PROTOCOL', 'Creatio returned invalid OData JSON'); }
  }

  private branch(branch: string, kind: Failure['kind'], message: string): QueryAttempt<Output> {
    return newQueryBranch(branch, this.empty, {}, this.failure(kind, message));
  }
}

abstract class CreatioMutation<Input, Output> extends Operation<Output> implements Mutation<Input, Output> {
  protected abstract readonly contract: MutationDefinition;
  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return this.contract; }
  /** Correlate Dex attempts without a provider idempotency header. */
  idempotencyKey(callId: string): string { return callId; }
  /** Execute one Mutation in a Dex Step. */
  abstract invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;

  protected defect(): MutationAttempt<Output> {
    return this.branch('defect', 'VALIDATION', 'Creatio write input invalid');
  }

  protected branch(branch: string, kind: Failure['kind'], message: string): MutationAttempt<Output> {
    return newMutationBranch(branch, this.empty, {}, this.failure(kind, message));
  }

  protected retry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }

  protected async write(call: Call, path: string, branch: string, result: Output, fields?: Fields): Promise<MutationAttempt<Output>> {
    const token = await this.client.resolveAccessToken(call);
    if (typeof token !== 'string') {
      if (token.error === 'credential') return this.branch('defect', 'AUTHENTICATION', 'Creatio connection needs authorization');
      return this.retry('TRANSPORT', 'Creatio credential minting failed');
    }
    const response = await this.client.sendOData(call, token, fields ? 'PATCH' : 'DELETE', path, fields);
    const problem = retryStatus(response);
    if (problem) return this.retry(problem, 'Creatio write unavailable', response.retryAfterMs);
    if (response.error) return this.retry('TRANSPORT', 'Creatio write response failed');
    if (response.status === 204) return newMutationBranch(branch, result);
    if (definiteRefusal(response)) {
      if (response.status === 404) return this.branch('notFound', 'NOT_FOUND', 'Creatio resource was not found');
      return this.branch('providerRejected', 'PROVIDER_REJECTION', `Creatio rejected HTTP ${response.status}`);
    }
    return this.retry('AVAILABILITY', 'Creatio write outcome unknown', response.retryAfterMs);
  }
}

abstract class CreatioCreate<Input, Output extends Identified> extends CreatioMutation<Input, Output> {
  protected async create(call: Call, entity: Entity<Output>, fields: Fields, lookup?: Fields): Promise<MutationAttempt<Output>> {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
    catch { return this.branch('defect', 'LOCAL_DEFECT', 'dispatch fence unavailable'); }
    const decision = await fence.decide();
    if (decision.kind === 'failClosed') return this.retry('AVAILABILITY', 'Creatio checkpoint is unreadable');
    const prior = decision.priorSendUpperBound ?? 0;
    const token = await this.client.resolveAccessToken(call);
    if (typeof token !== 'string') {
      if (token.error === 'credential') {
        if (prior) return this.retry('AVAILABILITY', 'earlier creation may have succeeded');
        return this.branch('defect', 'AUTHENTICATION', 'Creatio connection needs authorization');
      }
      return this.retry('TRANSPORT', 'Creatio credential minting failed');
    }
    if (prior || decision.kind !== 'sendAllowed') {
      if (decision.marker?.providerId) return this.confirmSaved(call, token, entity, decision.marker.providerId);
      if (lookup && !await this.scanLookup(call, token, entity, lookup)) return this.retry('AVAILABILITY', 'Creatio read-back unavailable');
      if (decision.kind === 'readBackRequired') return this.uncertain('previous creation cannot be confirmed');
    }
    let response: Exchange;
    try {
      response = await fence.dispatch(signal => this.client.sendOData(call, token, 'POST', entityPath(entity), fields, undefined, signal));
    } catch (error) {
      if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError
        || error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError)) {
        return this.retry('AVAILABILITY', 'dispatch did not start');
      }
      return this.retry('TRANSPORT', 'Creatio creation outcome unknown');
    }
    if (response.status === 429 || response.status === 503) {
      if (!await recordResend(fence)) return this.retry('AVAILABILITY', 'retry checkpoint unavailable');
      return this.retry(response.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Creatio did not create the resource', response.retryAfterMs);
    }
    if (response.error || response.status === 408 || response.status >= 500) {
      return this.retry('TRANSPORT', 'Creatio creation outcome unknown');
    }
    if (response.status >= 400) {
      if (prior || !definiteRefusal(response)) {
        if (prior + 1 >= maxSends) return this.uncertain('Creatio creation cannot be confirmed');
        return this.retry('AVAILABILITY', 'Creatio creation outcome unknown');
      }
      if (!await recordResend(fence)) return this.retry('AVAILABILITY', 'refusal checkpoint unavailable');
      return this.branch('providerRejected', 'PROVIDER_REJECTION', `Creatio rejected HTTP ${response.status}`);
    }
    let result: Output;
    try {
      if (response.status !== 201) throw new Error('unexpected creation status');
      result = entity.decode(jsonValue(response.body));
    } catch { return this.retry('PROTOCOL', 'Creatio returned invalid creation JSON'); }
    try { await fence.recordProviderId(result.id); }
    catch { return this.retry('AVAILABILITY', 'provider ID checkpoint unavailable'); }
    return newMutationBranch('created', result);
  }

  private async confirmSaved(call: Call, token: string, entity: Entity<Output>, identity: string): Promise<MutationAttempt<Output>> {
    if (!uuid(identity)) return this.uncertain('saved Creatio ID is invalid');
    const response = await this.client.sendOData(call, token, 'GET', recordPath(entity, identity), undefined, { '$select': entity.select });
    if (response.error || response.status === 429 || response.status >= 500) {
      return this.retry('AVAILABILITY', 'Creatio read-back unavailable', response.retryAfterMs);
    }
    if (response.status !== 200) return this.uncertain('saved Creatio ID cannot be confirmed');
    try { return newMutationBranch('created', matchingRecord(entity, jsonValue(response.body), identity, true)); }
    catch { return this.uncertain('saved Creatio ID returned invalid data'); }
  }

  private async scanLookup(call: Call, token: string, entity: Entity<Output>, lookup: Fields): Promise<boolean> {
    const selectors = Object.entries(lookup);
    const filter = selectors.map(([property, value]) => `${property} eq '${value.replaceAll("'", "''")}'`).join(' and ');
    const query = { '$filter': filter, '$select': entity.select, '$top': '2' };
    const response = await this.client.sendOData(call, token, 'GET', entityPath(entity), undefined, query);
    if (response.error || response.status === 429 || response.status >= 500) return false;
    if (response.status !== 200) return true;
    try {
      for (const value of records(jsonValue(response.body))) {
        entity.decode(value);
        const row = object(value);
        if (selectors.every(([key, expected]) => lookupMatches(row, key, expected))) break;
      }
    } catch { return false; }
    return true;
  }

  private uncertain(message: string): MutationAttempt<Output> {
    return newMutationUncertain(this.empty, this.failure('TRANSPORT', message));
  }
}

async function recordResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); return true; }
  catch { return false; }
}

function retryStatus(response: Exchange): Failure['kind'] | undefined {
  if (response.status === 429) return 'RATE_LIMIT';
  if (response.status === 408 || response.status >= 500) return 'AVAILABILITY';
  return undefined;
}

function definiteRefusal(response: Exchange): boolean {
  if (response.error || !refusalStatuses.has(response.status)) return false;
  try {
    const row = object(jsonValue(response.body));
    if (Object.keys(row).some(key => key.toLowerCase() === 'id')) return false;
    const detail = field(row, 'error');
    return detail != null && detail !== '' && (typeof detail !== 'object' || Object.keys(detail).length > 0);
  } catch { return false; }
}

function uuid(value: string): boolean {
  return value.length === 36 && contactUUIDPattern.test(value);
}

function entityPath(entity: { name: string }): string { return '/0/odata/' + entity.name; }
function recordPath(entity: { name: string }, identity: string): string { return entityPath(entity) + '(' + identity + ')'; }

function jsonValue(body: Uint8Array): unknown {
  return JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(body)) as unknown;
}

function object(value: unknown): Document {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error('Creatio object required');
  return value as Document;
}

function field(row: Document, name: string): unknown {
  return Object.entries(row).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
}

function text(value: unknown): string {
  if (value == null) return '';
  if (typeof value !== 'string') throw new Error('Creatio text invalid');
  return value;
}

function identityFields(value: unknown, nameField: string): { id: string; name: string } {
  const row = object(value);
  const id = text(field(row, 'Id')), name = text(field(row, nameField));
  if (!uuid(id) || !name.trim()) throw new Error('Creatio identity missing');
  return { id, name };
}

const contacts: Entity<models.ContactSummary> = {
  name: 'Contact', select: 'Id,Name,Email',
  decode: value => ({ ...identityFields(value, 'Name'), email: text(field(object(value), 'Email')) }),
};
const accounts: Entity<models.AccountSummary> = { name: 'Account', select: 'Id,Name', decode: value => identityFields(value, 'Name') };
const activities: Entity<models.ActivitySummary> = {
  name: 'Activity', select: 'Id,Title',
  decode(value) {
    const { id, name } = identityFields(value, 'Title');
    return { id, title: name };
  },
};
const leads: Entity<models.LeadSummary> = { name: 'Lead', select: 'Id,LeadName', decode: value => identityFields(value, 'LeadName') };
const opportunities: Entity<models.OpportunitySummary> = {
  name: 'Opportunity', select: 'Id,Name', decode: value => identityFields(value, 'Name'),
};

function matchingRecord<Resource extends Identified>(entity: Entity<Resource>, value: unknown, id: string, caseInsensitive: boolean): Resource {
  const record = entity.decode(value);
  const matches = caseInsensitive ? record.id.toLowerCase() === id.toLowerCase() : record.id === id;
  if (!matches) throw new Error('Creatio returned a different UUID');
  return record;
}

function records(value: unknown): unknown[] {
  const rows = field(object(value), 'value');
  if (!Array.isArray(rows)) throw new Error('Creatio page missing');
  return rows;
}

function pageQuery(select: string, page = 0, size = 0): Fields | undefined {
  if (!Number.isInteger(page) || !Number.isInteger(size) || page < 0 || page > 5000 || size < 0 || size > 200) return undefined;
  const limit = size || 20;
  return { '$select': select, '$top': String(limit), '$skip': String(((page || 1) - 1) * limit), '$orderby': 'Id' };
}

function lookupMatches(row: Document, key: string, expected: string): boolean {
  const value = text(field(row, key));
  return key === 'Email' ? value.toLowerCase() === expected.toLowerCase() : value === expected;
}

function named(value: string): boolean { return !!value.trim() && Buffer.byteLength(value) <= 255; }

function replacement(values: Record<string, string | undefined>): Fields {
  return Object.fromEntries(Object.entries(values).filter((entry): entry is [string, string] => entry[1] !== undefined));
}

function instant(value: string): bigint {
  const match = /^(\d{4})-(\d{2})-(\d{2})T(\d{1,2}):(\d{2}):(\d{2})(?:[.,]([0-9]+))?(Z|[+-]\d{2}:\d{2})$/u.exec(value);
  if (!match || match[0] !== value) throw new Error('Creatio activity requires RFC3339 time');
  const [, year, month, day, hour, minute, second, fraction, zone] = match;
  const date = new Date(0);
  date.setUTCFullYear(Number(year), Number(month) - 1, Number(day));
  date.setUTCHours(Number(hour), Number(minute), Number(second));
  if (date.getUTCMonth() !== Number(month) - 1 || date.getUTCDate() !== Number(day)
    || date.getUTCHours() !== Number(hour) || date.getUTCMinutes() !== Number(minute)
    || date.getUTCSeconds() !== Number(second)) throw new Error('Creatio activity time invalid');
  let offset = 0;
  if (zone !== 'Z' && zone) {
    const hours = Number(zone.slice(1, 3)), minutes = Number(zone.slice(4));
    if (hours > 24 || minutes > 60) throw new Error('Creatio activity offset invalid');
    offset = (zone.startsWith('+') ? 1 : -1) * (hours * 60 + minutes) * 60;
  }
  return BigInt(date.getTime() / 1000 - offset) * 1_000_000_000n + BigInt((fraction ?? '').padEnd(9, '0').slice(0, 9));
}

function validActivityTimes(start: string | undefined, due: string | undefined, ordered = false): boolean {
  try {
    const starts = start === undefined ? undefined : instant(start);
    const ends = due === undefined ? undefined : instant(due);
    return !ordered || (starts !== undefined && ends !== undefined && starts < ends);
  } catch { return false; }
}


/** Read one lead's UUID and name through OData 4. */
export class GetLeadOperation extends CreatioQuery<models.GetLeadInput, models.LeadSummary> {
  protected readonly operation = 'getLead';
  protected readonly contract = definitions.GetLeadDefinition;
  protected readonly empty: models.LeadSummary = emptyName;

  /** Execute the get lead operation inside a Dex Step. */
  async invoke(call: Call, input: models.GetLeadInput): Promise<QueryAttempt<models.LeadSummary>> {
    const id = input.leadId;
    if (!uuid(id)) return this.defect();
    return this.read(call, recordPath(leads, id), { '$select': leads.select }, 'found',
      value => matchingRecord(leads, value, id, false));
  }
}


/** Read one bounded page of lead IDs and names. */
export class ListLeadsOperation extends CreatioQuery<models.ListLeadsInput, models.LeadsPage> {
  protected readonly operation = 'listLeads';
  protected readonly contract = definitions.ListLeadsDefinition;
  protected readonly empty: models.LeadsPage = { leads: [] };

  /** Execute the list leads operation inside a Dex Step. */
  async invoke(call: Call, input: models.ListLeadsInput): Promise<QueryAttempt<models.LeadsPage>> {
    const query = pageQuery(leads.select, input.pageNumber, input.pageSize);
    if (!query) return this.defect();
    return this.read(call, entityPath(leads), query, 'listed',
      value => ({ leads: records(value).map(leads.decode) }));
  }
}


/** Create one lead with a bounded send count. */
export class CreateLeadOperation extends CreatioCreate<models.CreateLeadInput, models.LeadSummary> {
  protected readonly operation = 'createLead';
  protected readonly contract = definitions.CreateLeadDefinition;
  protected readonly empty: models.LeadSummary = emptyName;

  /** Execute the create lead operation inside a Dex Step. */
  async invoke(call: Call, input: models.CreateLeadInput): Promise<MutationAttempt<models.LeadSummary>> {
    if (!(named(input.name))) return this.defect();
    return this.create(call, leads, { LeadName: input.name }, { LeadName: input.name });
  }
}


/** Patch selected Lead fields while preserving other fields. */
export class UpdateLeadOperation extends CreatioMutation<models.UpdateLeadInput, models.LeadWriteOutput> {
  protected readonly operation = 'updateLead';
  protected readonly contract = definitions.UpdateLeadDefinition;
  protected readonly empty: models.LeadWriteOutput = emptyWrite;

  /** Execute the update lead operation inside a Dex Step. */
  async invoke(call: Call, input: models.UpdateLeadInput): Promise<MutationAttempt<models.LeadWriteOutput>> {
    const id = input.leadId;
    const fields = replacement({ LeadName: input.name });
    if (!uuid(id) || !Object.keys(fields).length || !(input.name !== undefined && !!input.name.trim())) return this.defect();
    return this.write(call, recordPath(leads, id), 'updated', { id }, fields);
  }
}


/** Permanently delete one Lead by UUID. */
export class DeleteLeadOperation extends CreatioMutation<models.DeleteLeadInput, models.LeadWriteOutput> {
  protected readonly operation = 'deleteLead';
  protected readonly contract = definitions.DeleteLeadDefinition;
  protected readonly empty: models.LeadWriteOutput = emptyWrite;

  /** Execute the delete lead operation inside a Dex Step. */
  async invoke(call: Call, input: models.DeleteLeadInput): Promise<MutationAttempt<models.LeadWriteOutput>> {
    const id = input.leadId;
    if (!uuid(id)) return this.defect();
    return this.write(call, recordPath(leads, id), 'deleted', { id });
  }
}


/** Read one account's UUID and name through OData 4. */
export class GetAccountOperation extends CreatioQuery<models.GetAccountInput, models.AccountSummary> {
  protected readonly operation = 'getAccount';
  protected readonly contract = definitions.GetAccountDefinition;
  protected readonly empty: models.AccountSummary = emptyName;

  /** Execute the get account operation inside a Dex Step. */
  async invoke(call: Call, input: models.GetAccountInput): Promise<QueryAttempt<models.AccountSummary>> {
    const id = input.accountId;
    if (!uuid(id)) return this.defect();
    return this.read(call, recordPath(accounts, id), { '$select': accounts.select }, 'found',
      value => matchingRecord(accounts, value, id, false));
  }
}


/** Read one bounded page of account IDs and names. */
export class ListAccountsOperation extends CreatioQuery<models.ListAccountsInput, models.AccountsPage> {
  protected readonly operation = 'listAccounts';
  protected readonly contract = definitions.ListAccountsDefinition;
  protected readonly empty: models.AccountsPage = { accounts: [] };

  /** Execute the list accounts operation inside a Dex Step. */
  async invoke(call: Call, input: models.ListAccountsInput): Promise<QueryAttempt<models.AccountsPage>> {
    const query = pageQuery(accounts.select, input.pageNumber, input.pageSize);
    if (!query) return this.defect();
    return this.read(call, entityPath(accounts), query, 'listed',
      value => ({ accounts: records(value).map(accounts.decode) }));
  }
}


/** Create one account with a bounded send count. */
export class CreateAccountOperation extends CreatioCreate<models.CreateAccountInput, models.AccountSummary> {
  protected readonly operation = 'createAccount';
  protected readonly contract = definitions.CreateAccountDefinition;
  protected readonly empty: models.AccountSummary = emptyName;

  /** Execute the create account operation inside a Dex Step. */
  async invoke(call: Call, input: models.CreateAccountInput): Promise<MutationAttempt<models.AccountSummary>> {
    if (!(named(input.name))) return this.defect();
    return this.create(call, accounts, { Name: input.name }, { Name: input.name });
  }
}


/** Patch selected Account fields while preserving other fields. */
export class UpdateAccountOperation extends CreatioMutation<models.UpdateAccountInput, models.AccountWriteOutput> {
  protected readonly operation = 'updateAccount';
  protected readonly contract = definitions.UpdateAccountDefinition;
  protected readonly empty: models.AccountWriteOutput = emptyWrite;

  /** Execute the update account operation inside a Dex Step. */
  async invoke(call: Call, input: models.UpdateAccountInput): Promise<MutationAttempt<models.AccountWriteOutput>> {
    const id = input.accountId;
    const fields = replacement({ Name: input.name });
    if (!uuid(id) || !Object.keys(fields).length || !(input.name !== undefined && !!input.name.trim())) return this.defect();
    return this.write(call, recordPath(accounts, id), 'updated', { id }, fields);
  }
}


/** Permanently delete one Account by UUID. */
export class DeleteAccountOperation extends CreatioMutation<models.DeleteAccountInput, models.AccountWriteOutput> {
  protected readonly operation = 'deleteAccount';
  protected readonly contract = definitions.DeleteAccountDefinition;
  protected readonly empty: models.AccountWriteOutput = emptyWrite;

  /** Execute the delete account operation inside a Dex Step. */
  async invoke(call: Call, input: models.DeleteAccountInput): Promise<MutationAttempt<models.AccountWriteOutput>> {
    const id = input.accountId;
    if (!uuid(id)) return this.defect();
    return this.write(call, recordPath(accounts, id), 'deleted', { id });
  }
}


/** Read one opportunity's UUID and name through OData 4. */
export class GetOpportunityOperation extends CreatioQuery<models.GetOpportunityInput, models.OpportunitySummary> {
  protected readonly operation = 'getOpportunity';
  protected readonly contract = definitions.GetOpportunityDefinition;
  protected readonly empty: models.OpportunitySummary = emptyName;

  /** Execute the get opportunity operation inside a Dex Step. */
  async invoke(call: Call, input: models.GetOpportunityInput): Promise<QueryAttempt<models.OpportunitySummary>> {
    const id = input.opportunityId;
    if (!uuid(id)) return this.defect();
    return this.read(call, recordPath(opportunities, id), { '$select': opportunities.select }, 'found',
      value => matchingRecord(opportunities, value, id, true));
  }
}


/** Read one bounded page of opportunity IDs and names. */
export class ListOpportunitiesOperation extends CreatioQuery<models.ListOpportunitiesInput, models.OpportunitiesPage> {
  protected readonly operation = 'listOpportunities';
  protected readonly contract = definitions.ListOpportunitiesDefinition;
  protected readonly empty: models.OpportunitiesPage = { opportunities: [] };

  /** Execute the list opportunities operation inside a Dex Step. */
  async invoke(call: Call, input: models.ListOpportunitiesInput): Promise<QueryAttempt<models.OpportunitiesPage>> {
    const query = pageQuery(opportunities.select, input.pageNumber, input.pageSize);
    if (!query) return this.defect();
    return this.read(call, entityPath(opportunities), query, 'listed',
      value => ({ opportunities: records(value).map(opportunities.decode) }));
  }
}


/** Create one opportunity with a bounded send count. */
export class CreateOpportunityOperation extends CreatioCreate<models.CreateOpportunityInput, models.OpportunitySummary> {
  protected readonly operation = 'createOpportunity';
  protected readonly contract = definitions.CreateOpportunityDefinition;
  protected readonly empty: models.OpportunitySummary = emptyName;

  /** Execute the create opportunity operation inside a Dex Step. */
  async invoke(call: Call, input: models.CreateOpportunityInput): Promise<MutationAttempt<models.OpportunitySummary>> {
    if (!(named(input.name) && [input.contactId, input.accountId, input.ownerId].every(uuid))) return this.defect();
    return this.create(call, opportunities, { Name: input.name, ContactId: input.contactId, AccountId: input.accountId, OwnerId: input.ownerId }, { Name: input.name });
  }
}


/** Patch selected Opportunity fields while preserving other fields. */
export class UpdateOpportunityOperation extends CreatioMutation<models.UpdateOpportunityInput, models.OpportunityWriteOutput> {
  protected readonly operation = 'updateOpportunity';
  protected readonly contract = definitions.UpdateOpportunityDefinition;
  protected readonly empty: models.OpportunityWriteOutput = emptyWrite;

  /** Execute the update opportunity operation inside a Dex Step. */
  async invoke(call: Call, input: models.UpdateOpportunityInput): Promise<MutationAttempt<models.OpportunityWriteOutput>> {
    const id = input.opportunityId;
    const fields = replacement({ Name: input.name, ContactId: input.contactId, AccountId: input.accountId, OwnerId: input.ownerId });
    if (!uuid(id) || !Object.keys(fields).length || !((input.name === undefined || !!input.name.trim()) && [input.contactId, input.accountId, input.ownerId].every(id => id === undefined || uuid(id)))) return this.defect();
    return this.write(call, recordPath(opportunities, id), 'updated', { id }, fields);
  }
}


/** Permanently delete one Opportunity by UUID. */
export class DeleteOpportunityOperation extends CreatioMutation<models.DeleteOpportunityInput, models.OpportunityWriteOutput> {
  protected readonly operation = 'deleteOpportunity';
  protected readonly contract = definitions.DeleteOpportunityDefinition;
  protected readonly empty: models.OpportunityWriteOutput = emptyWrite;

  /** Execute the delete opportunity operation inside a Dex Step. */
  async invoke(call: Call, input: models.DeleteOpportunityInput): Promise<MutationAttempt<models.OpportunityWriteOutput>> {
    const id = input.opportunityId;
    if (!uuid(id)) return this.defect();
    return this.write(call, recordPath(opportunities, id), 'deleted', { id });
  }
}


/** Read one activity's UUID and title through OData 4. */
export class GetActivityOperation extends CreatioQuery<models.GetActivityInput, models.ActivitySummary> {
  protected readonly operation = 'getActivity';
  protected readonly contract = definitions.GetActivityDefinition;
  protected readonly empty: models.ActivitySummary = emptyActivity;

  /** Execute the get activity operation inside a Dex Step. */
  async invoke(call: Call, input: models.GetActivityInput): Promise<QueryAttempt<models.ActivitySummary>> {
    const id = input.activityId;
    if (!uuid(id)) return this.defect();
    return this.read(call, recordPath(activities, id), { '$select': activities.select }, 'found',
      value => matchingRecord(activities, value, id, true));
  }
}


/** Read one bounded page of activity IDs and titles. */
export class ListActivitiesOperation extends CreatioQuery<models.ListActivitiesInput, models.ActivitiesPage> {
  protected readonly operation = 'listActivities';
  protected readonly contract = definitions.ListActivitiesDefinition;
  protected readonly empty: models.ActivitiesPage = { activities: [] };

  /** Execute the list activities operation inside a Dex Step. */
  async invoke(call: Call, input: models.ListActivitiesInput): Promise<QueryAttempt<models.ActivitiesPage>> {
    const query = pageQuery(activities.select, input.pageNumber, input.pageSize);
    if (!query) return this.defect();
    return this.read(call, entityPath(activities), query, 'listed',
      value => ({ activities: records(value).map(activities.decode) }));
  }
}


/** Create one activity with a bounded send count. */
export class CreateActivityOperation extends CreatioCreate<models.CreateActivityInput, models.ActivitySummary> {
  protected readonly operation = 'createActivity';
  protected readonly contract = definitions.CreateActivityDefinition;
  protected readonly empty: models.ActivitySummary = emptyActivity;

  /** Execute the create activity operation inside a Dex Step. */
  async invoke(call: Call, input: models.CreateActivityInput): Promise<MutationAttempt<models.ActivitySummary>> {
    if (!(named(input.title) && validActivityTimes(input.start, input.due, true))) return this.defect();
    return this.create(call, activities, { Title: input.title, Start: input.start, Due: input.due }, { Title: input.title });
  }
}


/** Patch selected Activity fields while preserving other fields. */
export class UpdateActivityOperation extends CreatioMutation<models.UpdateActivityInput, models.ActivityWriteOutput> {
  protected readonly operation = 'updateActivity';
  protected readonly contract = definitions.UpdateActivityDefinition;
  protected readonly empty: models.ActivityWriteOutput = emptyWrite;

  /** Execute the update activity operation inside a Dex Step. */
  async invoke(call: Call, input: models.UpdateActivityInput): Promise<MutationAttempt<models.ActivityWriteOutput>> {
    const id = input.activityId;
    const fields = replacement({ Title: input.title, Start: input.start, Due: input.due });
    if (!uuid(id) || !Object.keys(fields).length || !((input.title === undefined || !!input.title.trim()) && validActivityTimes(input.start, input.due))) return this.defect();
    return this.write(call, recordPath(activities, id), 'updated', { id }, fields);
  }
}


/** Permanently delete one Activity by UUID. */
export class DeleteActivityOperation extends CreatioMutation<models.DeleteActivityInput, models.ActivityWriteOutput> {
  protected readonly operation = 'deleteActivity';
  protected readonly contract = definitions.DeleteActivityDefinition;
  protected readonly empty: models.ActivityWriteOutput = emptyWrite;

  /** Execute the delete activity operation inside a Dex Step. */
  async invoke(call: Call, input: models.DeleteActivityInput): Promise<MutationAttempt<models.ActivityWriteOutput>> {
    const id = input.activityId;
    if (!uuid(id)) return this.defect();
    return this.write(call, recordPath(activities, id), 'deleted', { id });
  }
}


/** Read one bounded page of contact IDs, names, and emails. */
export class ListContactsOperation extends CreatioQuery<models.ListContactsInput, models.ContactsPage> {
  protected readonly operation = 'listContacts';
  protected readonly contract = definitions.ListContactsDefinition;
  protected readonly empty: models.ContactsPage = { contacts: [] };

  /** Execute the list contacts operation inside a Dex Step. */
  async invoke(call: Call, input: models.ListContactsInput): Promise<QueryAttempt<models.ContactsPage>> {
    const query = pageQuery(contacts.select, input.pageNumber, input.pageSize);
    if (!query) return this.defect();
    return this.read(call, entityPath(contacts), query, 'listed',
      value => ({ contacts: records(value).map(contacts.decode) }));
  }
}


/** Create one contact with a bounded send count. */
export class CreateContactOperation extends CreatioCreate<models.CreateContactInput, models.ContactSummary> {
  protected readonly operation = 'createContact';
  protected readonly contract = definitions.CreateContactDefinition;
  protected readonly empty: models.ContactSummary = emptyContact;

  /** Execute the create contact operation inside a Dex Step. */
  async invoke(call: Call, input: models.CreateContactInput): Promise<MutationAttempt<models.ContactSummary>> {
    const email = input.email ?? '';
    if (!(named(input.name) && Buffer.byteLength(email) <= 254 && !/[\r\n]/u.test(email))) return this.defect();
    return this.create(call, contacts, { Name: input.name, ...(email ? { Email: email } : {}) }, email ? { Name: input.name, Email: email } : undefined);
  }
}


/** Patch selected Contact fields while preserving other fields. */
export class UpdateContactOperation extends CreatioMutation<models.UpdateContactInput, models.ContactWriteOutput> {
  protected readonly operation = 'updateContact';
  protected readonly contract = definitions.UpdateContactDefinition;
  protected readonly empty: models.ContactWriteOutput = emptyWrite;

  /** Execute the update contact operation inside a Dex Step. */
  async invoke(call: Call, input: models.UpdateContactInput): Promise<MutationAttempt<models.ContactWriteOutput>> {
    const id = input.contactId;
    const fields = replacement({ Name: input.name, Email: input.email });
    if (!uuid(id) || !Object.keys(fields).length || !((input.name === undefined || !!input.name.trim()) && (input.email === undefined || !/[\r\n]/u.test(input.email)))) return this.defect();
    return this.write(call, recordPath(contacts, id), 'updated', { id }, fields);
  }
}


/** Permanently delete one Contact by UUID. */
export class DeleteContactOperation extends CreatioMutation<models.DeleteContactInput, models.ContactWriteOutput> {
  protected readonly operation = 'deleteContact';
  protected readonly contract = definitions.DeleteContactDefinition;
  protected readonly empty: models.ContactWriteOutput = emptyWrite;

  /** Execute the delete contact operation inside a Dex Step. */
  async invoke(call: Call, input: models.DeleteContactInput): Promise<MutationAttempt<models.ContactWriteOutput>> {
    const id = input.contactId;
    if (!uuid(id)) return this.defect();
    return this.write(call, recordPath(contacts, id), 'deleted', { id });
  }
}
