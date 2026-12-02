// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { isIP } from 'node:net';
import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type CallID, type Failure, type IdempotencyKey, type Mutation, type MutationAttempt,
  type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition, type ReceiptDraft,
} from '@superdurable/connectors-sdk';
import { Fence } from '@superdurable/connectors-sdk/singledispatch';
import type { Exchange, MarketoClient } from './client.js';
import * as contracts from './generated/definitions.js';
import * as models from './generated/models.js';

type Kind = Failure['kind'];
type Document = Record<string, unknown>;
type Identifier = models.SignedInteger | string;

const transientRates = new Set(['602', '606', '607', '615']);
const transientAvailability = new Set(['604', '608', '611', '614', '500', '502']);
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const leadsPath = '/v1/leads.json';
const leadFields = 'id,firstName,lastName';

interface Resource {
  path: string;
  deletePath: string;
  externalField: string;
  identityField: 'id' | 'marketoGUID';
  nameField: string;
  externalLimit: number;
}

const company: Resource = {
  path: '/v1/companies.json', deletePath: '/v1/companies/delete.json',
  externalField: 'externalCompanyId', identityField: 'id', nameField: 'company', externalLimit: 255,
};
const opportunity: Resource = {
  path: '/v1/opportunities.json', deletePath: '/v1/opportunities/delete.json',
  externalField: 'externalOpportunityId', identityField: 'marketoGUID', nameField: 'name', externalLimit: 50,
};

interface Problem {
  kind: Kind;
  message: string;
  branch?: string;
  delay?: number;
}

abstract class Operation<Input, Output> {
  protected abstract readonly operation: string;

  /** Bind the provider client. */
  constructor(protected readonly client: MarketoClient) {}
  abstract invoke(call: Call, input: Input): Promise<QueryAttempt<Output> | MutationAttempt<Output>>;

  protected failure(issue: Problem): Failure {
    return { kind: issue.kind, provider: 'adobe-marketo', operation: this.operation, message: issue.message };
  }
}

interface Read<Output> {
  path: string;
  empty: Output;
  decode: (value: Document) => Output | undefined;
  resource?: boolean;
  authBranch?: 'providerRejected';
}

abstract class ReadOperation<Input, Output> extends Operation<Input, Output> implements Query<Input, Output> {
  protected abstract readonly contract: QueryDefinition;
  abstract override invoke(call: Call, input: Input): Promise<QueryAttempt<Output>>;

  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition { return this.contract; }

  protected defect(empty: Output, message: string): QueryAttempt<Output> {
    return newQueryBranch('defect', empty, {}, this.failure({ kind: 'VALIDATION', message }));
  }

  protected async read(call: Call, request: Read<Output>): Promise<QueryAttempt<Output>> {
    const exchange = await this.client.request(call, 'GET', request.path);
    let issue = exchangeProblem(exchange, request.resource ?? false, request.authBranch);
    if (!issue) {
      try {
        const envelope = readEnvelope(exchange.body);
        if (!envelope.success) issue = transientCode(
          errorCode(envelope, 'errors', request.resource), exchange.retryAfterMs) ?? rejected();
        else {
          const value = request.decode(envelope);
          return value === undefined ? newQueryBranch('notFound', request.empty) : newQueryBranch('found', value);
        }
      } catch { issue = invalid(); }
    }
    return issue.branch ? newQueryBranch(issue.branch, request.empty, {}, this.failure(issue))
      : newQueryRetry(this.failure(issue), issue.delay);
  }
}

interface WriteResult {
  identity: Identifier;
  status: string;
  code: string;
}

interface Write<Output> {
  path: string;
  payload: object;
  empty: Output;
  convert: (value: WriteResult) => Output;
  resource?: Resource;
}

interface SafeWrite<Output> extends Write<Output> {
  branch: 'synced' | 'updated' | 'deleted';
  updateId?: models.SignedInteger;
}

abstract class WriteOperation<Input, Output> extends Operation<Input, Output> implements Mutation<Input, Output> {
  protected abstract readonly contract: MutationDefinition;
  abstract override invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;

  /** Return the manifest-generated Mutation definition. */
  definition(): MutationDefinition { return this.contract; }

  /** Correlate attempts with the original Dex call. */
  idempotencyKey(callID: CallID): IdempotencyKey { return callID; }

  protected outcome(empty: Output, issue: Problem): MutationAttempt<Output> {
    if (issue.branch && issue.branch !== 'invalidResponse')
      return newMutationBranch(issue.branch, empty, {}, this.failure(issue));
    return newMutationRetry(this.failure(issue), issue.delay);
  }

  protected defect(empty: Output, message: string): MutationAttempt<Output> {
    return this.outcome(empty, { kind: 'VALIDATION', message, branch: 'defect' });
  }

  protected async safeWrite(call: Call, request: SafeWrite<Output>): Promise<MutationAttempt<Output>> {
    const { empty, resource, updateId, branch } = request;
    const exchange = await this.client.request(call, 'POST', request.path, request.payload);
    const first = (call.context.attempt ?? 1) === 1;
    if ((exchange.error === 'credential' && !first) ||
      (![0, 200, 429, 503].includes(exchange.status) && (!first || !definiteRefusal(exchange))))
      return this.outcome(empty, transport(resource ? exchange.retryAfterMs : 0));
    const issue = exchangeProblem(exchange, Boolean(resource));
    if (issue) return this.outcome(empty, issue);
    let result: WriteResult;
    try { result = readWrite(exchange.body, resource, updateId !== undefined); }
    catch { return this.outcome(empty, invalid()); }
    const transient = transientCode(result.code, exchange.retryAfterMs);
    if (transient) return this.outcome(empty, transient);
    if (updateId !== undefined && result.code === '702') return this.outcome(empty, first
      ? { branch: 'notFound', kind: 'NOT_FOUND', message: 'Marketo lead was not found' }
      : { kind: 'NOT_FOUND', message: 'Marketo lead update is inconclusive' });
    let valid: boolean;
    if (branch === 'deleted') valid = result.code === '1013' || (!result.code && result.status === 'deleted');
    else if (branch === 'updated') valid = !result.code && idText(result.identity) === idText(updateId!) && result.status === 'updated';
    else {
      if (!resource && ['1005', '1007'].includes(result.code) || resource && first && result.code === '1005')
        return this.outcome(empty, rejected());
      valid = !result.code && hasIdentity(result.identity) && ['created', 'updated'].includes(result.status);
    }
    if (!valid) return this.outcome(empty, invalid());
    return newMutationBranch(branch, request.convert(result), receipt(call, idText(result.identity)));
  }

  protected async limited(call: Call, request: Write<Output>): Promise<MutationAttempt<Output>> {
    const { empty, resource } = request;
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = new Fence(call, this.contract.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
    catch { return this.outcome(empty, { branch: 'defect', kind: 'LOCAL_DEFECT', message: 'dispatch fence is unavailable' }); }
    const decision = fence.decide();
    const checkpoint = { kind: 'AVAILABILITY', message: 'Marketo creation checkpoint is unavailable' } as const;
    if (decision.kind === 'failClosed') return this.outcome(empty, checkpoint);
    if (decision.kind === 'readBackRequired') return this.uncertain(call, empty, 'TRANSPORT');
    const prior = decision.priorSendUpperBound ?? 0;
    const unknown = (kind: Kind): MutationAttempt<Output> => prior + 1 >= maxSends
      ? this.uncertain(call, empty, kind) : this.outcome(empty, { kind, message: 'Marketo create outcome is unknown' });
    let exchange: Exchange;
    try { exchange = await fence.dispatch(signal => this.client.request(call, 'POST', request.path, request.payload, signal)); }
    catch { return this.outcome(empty, checkpoint); }
    const protocol = resource ? 'TRANSPORT' : 'PROTOCOL';
    if (exchange.error === 'credential' || exchange.error === 'refresh') {
      if (prior || decision.marker?.providerId) return unknown(resource ? 'TRANSPORT' : 'AUTHENTICATION');
      if (!await recordRefusal(fence)) return this.outcome(empty, checkpoint);
      return this.outcome(empty, exchange.error === 'credential' ? authorization() : transport());
    }
    if (exchange.error === 'request') return unknown('TRANSPORT');
    if (exchange.status === 429 || exchange.status === 503) {
      if (!await recordRefusal(fence)) return this.outcome(empty, checkpoint);
      return this.outcome(empty, temporary(exchange.status, exchange.retryAfterMs));
    }
    if (exchange.status !== 200) {
      if (!prior && definiteRefusal(exchange)) {
        if (!await recordRefusal(fence)) return this.outcome(empty, checkpoint);
        return this.outcome(empty, rejected());
      }
      return unknown(resource ? 'TRANSPORT' : 'AVAILABILITY');
    }
    if (exchange.error) return unknown(protocol);
    let result: WriteResult;
    try { result = readWrite(exchange.body, resource); } catch { return unknown(protocol); }
    const transient = transientCode(result.code, exchange.retryAfterMs);
    if (transient) return this.outcome(empty, transient);
    if (result.code === '1005') {
      if (prior) return unknown('TRANSPORT');
      if (!await recordRefusal(fence)) return this.outcome(empty, checkpoint);
      return this.outcome(empty, { branch: 'alreadyExists', kind: 'PROVIDER_REJECTION', message: 'Marketo already has this record' });
    }
    if (result.code || !hasIdentity(result.identity) || result.status !== 'created') return unknown(protocol);
    const id = idText(result.identity);
    try { await fence.recordProviderId(id); }
    catch { /* The successful provider response already confirms creation. */ }
    return newMutationBranch('created', request.convert(result), receipt(call, id));
  }

  private uncertain(call: Call, empty: Output, kind: Kind): MutationAttempt<Output> {
    return newMutationUncertain(empty, this.failure({ kind, message: 'Marketo create reached the send cap without confirmation' }),
      receipt(call, this.operation === 'createOpportunity' ? '' : '0'));
  }
}

/** Read one opportunity GUID and name by its external ID. */
export class GetOpportunityByExternalIDOperation extends ReadOperation<models.GetOpportunityByExternalIDInput, models.OpportunityProfile> {
  protected readonly operation = 'getOpportunityByExternalID';
  protected readonly contract = contracts.GetOpportunityByExternalIDDefinition;

  /** Read one opportunity GUID and name by its external ID. */
  override async invoke(call: Call, input: models.GetOpportunityByExternalIDInput): Promise<QueryAttempt<models.OpportunityProfile>> {
    const empty: models.OpportunityProfile = { marketoGUID: '', name: '' };
    if (!validExternalID(opportunity, input.externalOpportunityId)) return this.defect(empty, 'Marketo external ID is invalid');
    return this.read(call, { path: lookupPath(opportunity, input.externalOpportunityId), empty,
      decode: opportunityProfile, resource: true });
  }
}

/** Create one opportunity by external ID with bounded sends. */
export class CreateOpportunityOperation extends WriteOperation<models.CreateOpportunityInput, models.OpportunityWriteResult> {
  protected readonly operation = 'createOpportunity';
  protected readonly contract = contracts.CreateOpportunityDefinition;

  /** Create one opportunity by external ID with bounded sends. */
  override async invoke(call: Call, input: models.CreateOpportunityInput): Promise<MutationAttempt<models.OpportunityWriteResult>> {
    const empty: models.OpportunityWriteResult = { marketoGUID: '', status: '' };
    if (!validExternalID(opportunity, input.externalOpportunityId) || !validName(input.name))
      return this.defect(empty, 'Marketo external ID or name is invalid');
    return this.limited(call, { path: opportunity.path, payload: resourceBody(opportunity, 'createOnly', input.externalOpportunityId, input.name),
      empty, convert: result => ({ marketoGUID: idText(result.identity), status: result.status }), resource: opportunity,
    });
  }
}

/** Create or replace an opportunity name using its external ID. */
export class UpsertOpportunityOperation extends WriteOperation<models.UpsertOpportunityInput, models.OpportunityWriteResult> {
  protected readonly operation = 'upsertOpportunity';
  protected readonly contract = contracts.UpsertOpportunityDefinition;

  /** Create or replace an opportunity name using its external ID. */
  override async invoke(call: Call, input: models.UpsertOpportunityInput): Promise<MutationAttempt<models.OpportunityWriteResult>> {
    const empty: models.OpportunityWriteResult = { marketoGUID: '', status: '' };
    if (!validExternalID(opportunity, input.externalOpportunityId) || !validName(input.name))
      return this.defect(empty, 'Marketo external ID or name is invalid');
    return this.safeWrite(call, { path: opportunity.path, payload: resourceBody(opportunity, 'createOrUpdate', input.externalOpportunityId, input.name),
      empty, branch: 'synced', convert: result => ({ marketoGUID: idText(result.identity), status: result.status }), resource: opportunity,
    });
  }
}

/** Delete an opportunity by external ID. */
export class DeleteOpportunityOperation extends WriteOperation<models.DeleteOpportunityInput, models.DeletedOpportunity> {
  protected readonly operation = 'deleteOpportunity';
  protected readonly contract = contracts.DeleteOpportunityDefinition;

  /** Delete an opportunity by external ID. */
  override async invoke(call: Call, input: models.DeleteOpportunityInput): Promise<MutationAttempt<models.DeletedOpportunity>> {
    const empty = { deleted: false };
    if (!validExternalID(opportunity, input.externalOpportunityId)) return this.defect(empty, 'Marketo external ID is invalid');
    return this.safeWrite(call, { path: opportunity.deletePath, payload: resourceDelete(opportunity, input.externalOpportunityId),
      empty, branch: 'deleted', convert: () => ({ deleted: true }), resource: opportunity,
    });
  }
}

/** Read one company ID and name by its external company ID. */
export class GetCompanyByExternalIDOperation extends ReadOperation<models.GetCompanyByExternalIDInput, models.CompanyProfile> {
  protected readonly operation = 'getCompanyByExternalID';
  protected readonly contract = contracts.GetCompanyByExternalIDDefinition;

  /** Read one company ID and name by its external company ID. */
  override async invoke(call: Call, input: models.GetCompanyByExternalIDInput): Promise<QueryAttempt<models.CompanyProfile>> {
    const empty: models.CompanyProfile = { id: 0, company: '' };
    if (!validExternalID(company, input.externalCompanyId)) return this.defect(empty, 'Marketo external ID is invalid');
    return this.read(call, { path: lookupPath(company, input.externalCompanyId), empty,
      decode: companyProfile, resource: true });
  }
}

/** Create one company by external ID with bounded sends. */
export class CreateCompanyOperation extends WriteOperation<models.CreateCompanyInput, models.CompanyWriteResult> {
  protected readonly operation = 'createCompany';
  protected readonly contract = contracts.CreateCompanyDefinition;

  /** Create one company by external ID with bounded sends. */
  override async invoke(call: Call, input: models.CreateCompanyInput): Promise<MutationAttempt<models.CompanyWriteResult>> {
    const empty: models.CompanyWriteResult = { id: 0, status: '' };
    if (!validExternalID(company, input.externalCompanyId) || !validName(input.company))
      return this.defect(empty, 'Marketo external ID or name is invalid');
    return this.limited(call, { path: company.path, payload: resourceBody(company, 'createOnly', input.externalCompanyId, input.company),
      empty, convert: result => ({ id: models.decodeSignedInteger(result.identity), status: result.status }), resource: company,
    });
  }
}

/** Create or replace a company's name using its external ID. */
export class UpsertCompanyOperation extends WriteOperation<models.UpsertCompanyInput, models.CompanyWriteResult> {
  protected readonly operation = 'upsertCompany';
  protected readonly contract = contracts.UpsertCompanyDefinition;

  /** Create or replace a company's name using its external ID. */
  override async invoke(call: Call, input: models.UpsertCompanyInput): Promise<MutationAttempt<models.CompanyWriteResult>> {
    const empty: models.CompanyWriteResult = { id: 0, status: '' };
    if (!validExternalID(company, input.externalCompanyId) || !validName(input.company))
      return this.defect(empty, 'Marketo external ID or name is invalid');
    return this.safeWrite(call, { path: company.path, payload: resourceBody(company, 'createOrUpdate', input.externalCompanyId, input.company),
      empty, branch: 'synced', convert: result => ({ id: models.decodeSignedInteger(result.identity), status: result.status }), resource: company,
    });
  }
}

/** Delete a company by external ID. */
export class DeleteCompanyOperation extends WriteOperation<models.DeleteCompanyInput, models.DeletedCompany> {
  protected readonly operation = 'deleteCompany';
  protected readonly contract = contracts.DeleteCompanyDefinition;

  /** Delete a company by external ID. */
  override async invoke(call: Call, input: models.DeleteCompanyInput): Promise<MutationAttempt<models.DeletedCompany>> {
    const empty = { deleted: false };
    if (!validExternalID(company, input.externalCompanyId)) return this.defect(empty, 'Marketo external ID is invalid');
    return this.safeWrite(call, { path: company.deletePath, payload: resourceDelete(company, input.externalCompanyId),
      empty, branch: 'deleted', convert: () => ({ deleted: true }), resource: company,
    });
  }
}

/** Get an activity cursor for an ISO 8601 date and time. */
export class GetActivityPagingTokenOperation extends ReadOperation<models.GetActivityPagingTokenInput, models.ActivityPagingToken> {
  protected readonly operation = 'getActivityPagingToken';
  protected readonly contract = contracts.GetActivityPagingTokenDefinition;

  /** Get an activity cursor for an ISO 8601 date and time. */
  override async invoke(call: Call, input: models.GetActivityPagingTokenInput): Promise<QueryAttempt<models.ActivityPagingToken>> {
    const empty = { nextPageToken: '' };
    if (!validDate(input.sinceDatetime)) return this.defect(empty, 'activity timestamp must use RFC 3339 with a timezone');
    return this.read(call, { path: withQuery('/v1/activities/pagingtoken.json', { sinceDatetime: input.sinceDatetime }),
      empty, decode: pagingToken, authBranch: 'providerRejected' });
  }
}

/** List activity type IDs and names without provider attributes. */
export class ListActivityTypesOperation extends ReadOperation<models.ListActivityTypesInput, models.ActivityTypes> {
  protected readonly operation = 'listActivityTypes';
  protected readonly contract = contracts.ListActivityTypesDefinition;

  /** List activity type IDs and names without provider attributes. */
  override async invoke(call: Call, _input: models.ListActivityTypesInput): Promise<QueryAttempt<models.ActivityTypes>> {
    void _input;
    return this.read(call, { path: '/v1/activities/types.json', empty: { types: [] }, decode: activityTypes });
  }
}

/** Read one page of activity IDs, lead IDs, types, and dates without activity attributes. */
export class ListActivitiesOperation extends ReadOperation<models.ListActivitiesInput, models.ActivityPage> {
  protected readonly operation = 'listActivities';
  protected readonly contract = contracts.ListActivitiesDefinition;

  /** Read one page of activity IDs, lead IDs, types, and dates without activity attributes. */
  override async invoke(call: Call, input: models.ListActivitiesInput): Promise<QueryAttempt<models.ActivityPage>> {
    const empty = { activities: [], nextPageToken: '', moreResult: false };
    const { nextPageToken, activityTypeIds: ids } = input;
    if (!validToken(nextPageToken) || !ids?.length || ids.length > 10 || !ids.every(positive))
      return this.defect(empty, 'activity cursor or type IDs are invalid');
    return this.read(call, { path: withQuery('/v1/activities.json', { nextPageToken, activityTypeIds: ids.map(idText).join(',') }),
      empty, decode: activityPage, authBranch: 'providerRejected' });
  }
}

/** Create one lead by email with createOnly and bounded sends. */
export class CreateLeadOperation extends WriteOperation<models.CreateLeadInput, models.CreatedLead> {
  protected readonly operation = 'createLead';
  protected readonly contract = contracts.CreateLeadDefinition;

  /** Create one lead by email with createOnly and bounded sends. */
  override async invoke(call: Call, input: models.CreateLeadInput): Promise<MutationAttempt<models.CreatedLead>> {
    const empty = { id: 0, status: '' };
    if (!ascii(input.email) || !validEmail(input.email)) return this.defect(empty, 'email must be a valid ASCII address');
    return this.limited(call, { path: leadsPath,
      payload: leadBody('createOnly', 'email', input.email, input.firstName, input.lastName), empty,
      convert: result => ({ id: models.decodeSignedInteger(result.identity), status: result.status }),
    });
  }
}

/** Create or replace selected names on the lead matching one email. */
export class UpsertLeadByEmailOperation extends WriteOperation<models.UpsertLeadByEmailInput, models.SyncedLead> {
  protected readonly operation = 'upsertLeadByEmail';
  protected readonly contract = contracts.UpsertLeadByEmailDefinition;

  /** Create or replace selected names on the lead matching one email. */
  override async invoke(call: Call, input: models.UpsertLeadByEmailInput): Promise<MutationAttempt<models.SyncedLead>> {
    const empty = { id: 0, status: '' };
    if (!ascii(input.email) || !validEmail(input.email) || (input.firstName == null && input.lastName == null))
      return this.defect(empty, 'email or name fields are invalid');
    return this.safeWrite(call, { path: leadsPath,
      payload: leadBody('createOrUpdate', 'email', input.email, input.firstName, input.lastName), empty, branch: 'synced',
      convert: result => ({ id: models.decodeSignedInteger(result.identity), status: result.status }),
    });
  }
}

/** Find a cursor page of leads by email, returning only IDs and names. */
export class FindLeadsByEmailOperation extends ReadOperation<models.FindLeadsByEmailInput, models.LeadProfilesPage> {
  protected readonly operation = 'findLeadsByEmail';
  protected readonly contract = contracts.FindLeadsByEmailDefinition;

  /** Find a cursor page of leads by email, returning only IDs and names. */
  override async invoke(call: Call, input: models.FindLeadsByEmailInput): Promise<QueryAttempt<models.LeadProfilesPage>> {
    const empty = { leads: [], nextPageToken: '' };
    const nextPageToken = input.nextPageToken ?? '';
    if (!validEmail(input.email) || !validToken(nextPageToken, true)) return this.defect(empty, 'email or page token is invalid');
    const query = { filterType: 'email', filterValues: input.email, fields: leadFields, ...(nextPageToken ? { nextPageToken } : {}) };
    return this.read(call, { path: withQuery(leadsPath, query), empty, decode: leadPage });
  }
}

/** Set one lead's selected names by ID using Marketo updateOnly. */
export class UpdateLeadOperation extends WriteOperation<models.UpdateLeadInput, models.UpdatedLead> {
  protected readonly operation = 'updateLead';
  protected readonly contract = contracts.UpdateLeadDefinition;

  /** Set one lead's selected names by ID using Marketo updateOnly. */
  override async invoke(call: Call, input: models.UpdateLeadInput): Promise<MutationAttempt<models.UpdatedLead>> {
    const empty = { id: 0, status: '' };
    if (!positive(input.leadId) || (input.firstName == null && input.lastName == null))
      return this.defect(empty, 'lead ID or names are invalid');
    return this.safeWrite(call, { path: leadsPath,
      payload: leadBody('updateOnly', 'id', input.leadId, input.firstName, input.lastName),
      empty, branch: 'updated', updateId: input.leadId,
      convert: result => ({ id: models.decodeSignedInteger(result.identity), status: result.status }),
    });
  }
}

function receipt(call: Call, id: string): ReceiptDraft {
  return { callId: call.id, provider: 'adobe-marketo', observedAt: new Date().toISOString(),
    ...(id ? { providerObjectId: id } : {}), ...(call.idempotencyKey ? { idempotencyKey: call.idempotencyKey } : {}) };
}

function invalid(): Problem { return { branch: 'invalidResponse', kind: 'PROTOCOL', message: 'Marketo returned incomplete or invalid data' }; }
function rejected(): Problem { return { branch: 'providerRejected', kind: 'PROVIDER_REJECTION', message: 'Marketo rejected the request' }; }

function authorization(branch = 'defect'): Problem {
  return { branch, kind: 'AUTHENTICATION', message: 'Marketo connection needs authorization' };
}

function transport(delay = 0): Problem {
  return { kind: 'TRANSPORT', message: 'Marketo request or credential refresh failed', delay };
}

function temporary(status: number, delay: number): Problem {
  return { kind: status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', message: 'Marketo is temporarily unavailable', delay };
}

function exchangeProblem(exchange: Exchange, resource: boolean, authBranch = 'defect'): Problem | undefined {
  if (exchange.error === 'credential') return authorization(authBranch);
  if (exchange.error === 'refresh' || exchange.error === 'request') return transport(resource ? exchange.retryAfterMs : 0);
  if (exchange.status === 408 || exchange.status === 429 || exchange.status >= 500)
    return temporary(exchange.status, exchange.retryAfterMs);
  if (exchange.status !== 200) return rejected();
  if (exchange.error && resource) return invalid();
  if (exchange.error === 'tooLarge')
    return { branch: 'invalidResponse', kind: 'RESPONSE_TOO_LARGE', message: 'Marketo response exceeded the configured limit' };
  if (exchange.error) return transport();
  return undefined;
}

function transientCode(code: string, delay: number): Problem | undefined {
  if (transientRates.has(code)) return temporary(429, delay);
  if (transientAvailability.has(code)) return temporary(503, delay);
  return undefined;
}

function definiteRefusal(exchange: Exchange): boolean {
  if (exchange.error || !refusalStatuses.has(exchange.status)) return false;
  try {
    const envelope = readEnvelope(exchange.body);
    return envelope.success === false && Boolean(errorCode(envelope, 'errors'));
  } catch { return false; }
}

async function recordRefusal(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); return true; } catch { return false; }
}

function withQuery(path: string, values: Record<string, string>): string {
  const params = new URLSearchParams(values);
  params.sort();
  return path + '?' + params.toString().replaceAll('*', '%2A').replaceAll('%7E', '~');
}

function lookupPath(resource: Resource, id: string): string {
  return withQuery(resource.path, {
    filterType: resource.externalField, filterValues: id, fields: `${resource.identityField},${resource.nameField}`,
  });
}

function ascii(value: string): boolean {
  return [...value].every(character => character.charCodeAt(0) < 128);
}

function validExternalID(resource: Resource, id: string): boolean {
  return Boolean(id) && id.length <= resource.externalLimit && ascii(id) && id.trim() === id;
}

function validName(name: string): boolean {
  return Boolean(name) && Buffer.byteLength(name) <= 255 && name.trim() === name;
}

function validEmail(value: string): boolean {
  const separator = value.indexOf('@');
  if (separator < 1 || /[\uD800-\uDFFF]/u.test(value) || !emailAtom(value.slice(0, separator))) return false;
  const domain = value.slice(separator + 1);
  if (domain.startsWith('[') && domain.endsWith(']')) {
    const literal = domain.slice(1, -1);
    return !literal.includes('%') && isIP(literal) !== 0;
  }
  return emailAtom(domain);
}

function emailAtom(value: string): boolean {
  const excluded = '()<>[]:;@\\,"';
  return Boolean(value) && value.trim() === value && !value.startsWith('.') && !value.endsWith('.') &&
    !value.includes('..') && [...value].every(character => character.charCodeAt(0) >= 128 ||
      (character >= '!' && character <= '~' && !excluded.includes(character)));
}

function validDate(value: string): boolean {
  const match = /^(\d{4})-(\d{2})-(\d{2})T(\d{1,2}):(\d{2}):(\d{2})(?:[.,]\d+)?(?:Z|[+-](\d{2}):(\d{2}))(?![\s\S])/.exec(value);
  if (!match) return false;
  const year = Number(match[1]), month = Number(match[2]), day = Number(match[3]);
  const hour = Number(match[4]), minute = Number(match[5]), second = Number(match[6]);
  const offsetHour = Number(match[7] ?? '0'), offsetMinute = Number(match[8] ?? '0');
  const leap = year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0);
  const days = [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  return month >= 1 && month <= 12 && day >= 1 && day <= days[month - 1]! &&
    hour < 24 && minute < 60 && second < 60 && offsetHour <= 24 && offsetMinute <= 60;
}

function validToken(value: string, optional = false): boolean {
  return Boolean(value || optional) && Buffer.byteLength(value) <= 2048 && !/[\r\n]/.test(value);
}

function resourceBody(resource: Resource, action: string, id: string, name: string): Document {
  return { action, dedupeBy: 'dedupeFields', input: [{ [resource.externalField]: id, [resource.nameField]: name }] };
}

function resourceDelete(resource: Resource, id: string): Document {
  return { deleteBy: 'dedupeFields', input: [{ [resource.externalField]: id }] };
}

function leadBody(action: string, lookupField: string, id: Identifier, first?: string | null, last?: string | null): Document {
  const record: Document = { [lookupField]: id };
  if (first != null) record.firstName = first;
  if (last != null) record.lastName = last;
  return { action, lookupField, input: [record] };
}

function idText(id: Identifier): string {
  return typeof id === 'object' ? id.rawJSON : String(id);
}

function positive(value: unknown): boolean {
  try { return BigInt(idText(models.decodeSignedInteger(value))) > 0n; } catch { return false; }
}

function hasIdentity(id: Identifier): boolean {
  return typeof id === 'string' ? id !== '' : positive(id);
}

function document(value: unknown): Document {
  if (!value || typeof value !== 'object' || Array.isArray(value) ||
    (JSON as typeof JSON & { isRawJSON(value: unknown): boolean }).isRawJSON(value))
    throw new TypeError('expected Marketo object');
  return value as Document;
}

function readEnvelope(body: Uint8Array): Document {
  const envelope = document(models.parseJSONNumberTokens(new TextDecoder('utf-8', { fatal: true }).decode(body)));
  if (typeof envelope.success !== 'boolean') throw new TypeError('invalid Marketo success flag');
  return envelope;
}

function text(row: Document, key: string): string {
  const value = row[key];
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError(`invalid Marketo text ${key}`);
  return value;
}

function integer(row: Document, key: string): models.SignedInteger {
  return models.decodeSignedInteger(row[key] ?? 0);
}

function rows(envelope: Document, key = 'result'): Document[] {
  const values = envelope[key];
  if (!Array.isArray(values)) throw new TypeError(`missing Marketo ${key}`);
  return values.map(value => value === null ? {} : document(value));
}

function errorCode(envelope: Document, key: string, allowEmpty = false): string {
  if (allowEmpty && envelope[key] == null) return '';
  const values = rows(envelope, key);
  if (values.length) return text(values[0]!, 'code');
  if (allowEmpty) return '';
  throw new TypeError('missing Marketo error code');
}

function readWrite(body: Uint8Array, resource?: Resource, updateOnly = false): WriteResult {
  const envelope = readEnvelope(body);
  const zero = resource?.identityField === 'marketoGUID' ? '' : 0;
  if (!envelope.success) return { identity: zero, status: '', code: errorCode(envelope, 'errors') || 'unknown' };
  const values = rows(envelope);
  if (values.length !== 1) throw new TypeError('unexpected Marketo write result count');
  const row = values[0]!;
  const identity = resource?.identityField === 'marketoGUID' ? text(row, 'marketoGUID') : integer(row, 'id');
  const status = text(row, 'status');
  const code = status === 'skipped' && !updateOnly ? (errorCode(row, 'reasons') || 'unknown') : '';
  return { identity, status, code };
}

function resourceRow(envelope: Document): Document | undefined {
  const values = rows(envelope);
  if (values.length > 1) throw new TypeError('Marketo returned multiple matches');
  return values[0];
}

function companyProfile(envelope: Document): models.CompanyProfile | undefined {
  const row = resourceRow(envelope);
  if (!row) return undefined;
  const id = integer(row, 'id');
  if (!positive(id)) throw new TypeError('Marketo company ID is missing');
  return { id, company: text(row, 'company') };
}

function opportunityProfile(envelope: Document): models.OpportunityProfile | undefined {
  const row = resourceRow(envelope);
  if (!row) return undefined;
  const marketoGUID = text(row, 'marketoGUID');
  if (!marketoGUID) throw new TypeError('Marketo opportunity GUID is missing');
  return { marketoGUID, name: text(row, 'name') };
}

function pagingToken(envelope: Document): models.ActivityPagingToken {
  const nextPageToken = text(envelope, 'nextPageToken');
  if (!validToken(nextPageToken)) throw new TypeError('invalid Marketo activity cursor');
  return { nextPageToken };
}

function activityTypes(envelope: Document): models.ActivityTypes {
  return { types: rows(envelope).map(row => {
    const id = integer(row, 'id'), name = text(row, 'name');
    if (!positive(id) || !name) throw new TypeError('invalid Marketo activity type');
    return { id, name };
  }) };
}

function activityPage(envelope: Document): models.ActivityPage {
  const moreResult = envelope.moreResult;
  if (typeof moreResult !== 'boolean') throw new TypeError('invalid Marketo activity pagination');
  const { nextPageToken } = pagingToken(envelope);
  const activities = rows(envelope).map(row => {
    const id = integer(row, 'id');
    const marketoGUID = text(row, 'marketoGUID') || (positive(id) ? idText(id) : '');
    const leadId = integer(row, 'leadId'), activityTypeId = integer(row, 'activityTypeId');
    const activityDate = text(row, 'activityDate');
    if (!marketoGUID || !positive(leadId) || !positive(activityTypeId) || !activityDate)
      throw new TypeError('invalid Marketo activity');
    return { marketoGUID, leadId, activityTypeId, activityDate };
  });
  return { activities, nextPageToken, moreResult };
}

function leadPage(envelope: Document): models.LeadProfilesPage {
  return { nextPageToken: text(envelope, 'nextPageToken'), leads: rows(envelope).map(row => {
    const id = integer(row, 'id');
    if (!positive(id)) throw new TypeError('Marketo lead ID is missing');
    return { id, firstName: text(row, 'firstName'), lastName: text(row, 'lastName') };
  }) };
}
