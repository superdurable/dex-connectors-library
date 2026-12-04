// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { newFence } from '@superdurable/connectors-sdk/singledispatch';
import type { OracleNetSuiteClient, OracleNetSuiteExchange } from './client.js';
import * as definitions from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';
import type * as models from './generated/models.js';

type Summary = models.CustomerSummary | models.VendorSummary;
type Page = models.CustomerList | models.VendorList;
type Resource = 'customer' | 'vendor';
const recordPath = '/services/rest/record/v1/';
const emptySummary: Summary = { id: '', entityId: '' };
const emptyPage: Page = { items: [], totalResults: 0, hasMore: false };

abstract class NetSuiteQuery {
  protected abstract readonly contract: QueryDefinition;
  /** Bind the authenticated NetSuite client. */
  constructor(protected readonly client: OracleNetSuiteClient) {}
  /** Return the generated operation contract. */
  definition(): QueryDefinition { return this.contract; }
}

abstract class NetSuiteMutation {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the authenticated NetSuite client. */
  constructor(protected readonly client: OracleNetSuiteClient) {}
  /** Return the generated operation contract. */
  definition(): MutationDefinition { return this.contract; }
  /** Use the stable Call ID for the logical record write. */
  idempotencyKey(callID: string): string { return callID; }
}

/** Read one page of customer IDs with pagination metadata. */
export class ListCustomersOperation extends NetSuiteQuery implements Query<models.ListCustomersInput, models.CustomerList> {
  protected readonly contract = definitions.ListCustomersDefinition;
  /** Fetch customer IDs and provider pagination metadata. */
  invoke(call: Call, input: models.ListCustomersInput): Promise<QueryAttempt<models.CustomerList>> {
    return listRecords(this.client, call, 'customer', input);
  }
}

/** Read one page of vendor IDs with pagination metadata. */
export class ListVendorsOperation extends NetSuiteQuery implements Query<models.ListVendorsInput, models.VendorList> {
  protected readonly contract = definitions.ListVendorsDefinition;
  /** Fetch vendor IDs and provider pagination metadata. */
  invoke(call: Call, input: models.ListVendorsInput): Promise<QueryAttempt<models.VendorList>> {
    return listRecords(this.client, call, 'vendor', input);
  }
}

/** Read one vendor by internal NetSuite ID. */
export class GetVendorOperation extends NetSuiteQuery implements Query<models.GetVendorInput, models.VendorSummary> {
  protected readonly contract = definitions.GetVendorDefinition;
  /** Return the stable internal ID and displayed entity ID. */
  async invoke(call: Call, input: models.GetVendorInput): Promise<QueryAttempt<models.VendorSummary>> {
    const operation = 'getVendor';
    if (!validID(input.vendorId)) return queryBranch(operation, 'defect', emptySummary, 'VALIDATION');
    const result = await this.client.get(call, recordPath + 'vendor/' + input.vendorId);
    if (result.error === 'credential') return queryBranch(operation, 'defect', emptySummary, 'AUTHENTICATION');
    if (result.error && !result.status) return newQueryRetry(failure(operation, 'TRANSPORT'), 0);
    if (result.status === 429) return newQueryRetry(failure(operation, 'RATE_LIMIT'), result.retryAfterMs);
    if (result.status === 408 || result.status >= 500) return newQueryRetry(failure(operation, 'AVAILABILITY'), result.retryAfterMs);
    if (result.status === 404) return queryBranch(operation, 'notFound', emptySummary, 'NOT_FOUND');
    if (result.status !== 200) return queryBranch(operation, 'providerRejected', emptySummary, 'PROVIDER_REJECTION');
    if (result.error === 'tooLarge') return queryBranch(operation, 'invalidResponse', emptySummary, 'RESPONSE_TOO_LARGE');
    if (result.error) return newQueryRetry(failure(operation, 'TRANSPORT'), 0);
    const document = parseDocument(result.body);
    if (!document || document.id !== input.vendorId || typeof document.entityId !== 'string' || !document.entityId)
      return queryBranch(operation, 'invalidResponse', emptySummary, 'PROTOCOL');
    return newQueryBranch('found', { id: input.vendorId, entityId: document.entityId });
  }
}

/** Create a company customer, confirming ambiguous outcomes by external ID. */
export class CreateCustomerOperation extends NetSuiteMutation implements Mutation<models.CreateCustomerInput, models.CustomerSummary> {
  protected readonly contract = definitions.CreateCustomerDefinition;
  /** Return the created customer or the fenced outcome. */
  invoke(call: Call, input: models.CreateCustomerInput): Promise<MutationAttempt<models.CustomerSummary>> {
    return createRecord(this.client, call, this.contract, 'customer', input);
  }
}

/** Create a company vendor, confirming ambiguous outcomes by external ID. */
export class CreateVendorOperation extends NetSuiteMutation implements Mutation<models.CreateVendorInput, models.VendorSummary> {
  protected readonly contract = definitions.CreateVendorDefinition;
  /** Return the created vendor or the fenced outcome. */
  invoke(call: Call, input: models.CreateVendorInput): Promise<MutationAttempt<models.VendorSummary>> {
    return createRecord(this.client, call, this.contract, 'vendor', input);
  }
}

/** Replace a customer's displayed entity ID. */
export class UpdateCustomerOperation extends NetSuiteMutation implements Mutation<models.UpdateCustomerInput, models.CustomerSummary> {
  protected readonly contract = definitions.UpdateCustomerDefinition;
  /** Return the customer identity after a confirmed replacement. */
  invoke(call: Call, input: models.UpdateCustomerInput): Promise<MutationAttempt<models.CustomerSummary>> {
    return writeRecord(this.client, call, 'customer', input.customerId, input.entityId);
  }
}

/** Replace a vendor's displayed entity ID. */
export class UpdateVendorOperation extends NetSuiteMutation implements Mutation<models.UpdateVendorInput, models.VendorSummary> {
  protected readonly contract = definitions.UpdateVendorDefinition;
  /** Return the vendor identity after a confirmed replacement. */
  invoke(call: Call, input: models.UpdateVendorInput): Promise<MutationAttempt<models.VendorSummary>> {
    return writeRecord(this.client, call, 'vendor', input.vendorId, input.entityId);
  }
}

/** Delete a customer by its internal ID. */
export class DeleteCustomerOperation extends NetSuiteMutation implements Mutation<models.GetCustomerInput, models.CustomerSummary> {
  protected readonly contract = definitions.DeleteCustomerDefinition;
  /** Return the deleted customer's internal ID. */
  invoke(call: Call, input: models.GetCustomerInput): Promise<MutationAttempt<models.CustomerSummary>> {
    return writeRecord(this.client, call, 'customer', input.customerId);
  }
}

/** Delete a vendor by its internal ID. */
export class DeleteVendorOperation extends NetSuiteMutation implements Mutation<models.GetVendorInput, models.VendorSummary> {
  protected readonly contract = definitions.DeleteVendorDefinition;
  /** Return the deleted vendor's internal ID. */
  invoke(call: Call, input: models.GetVendorInput): Promise<MutationAttempt<models.VendorSummary>> {
    return writeRecord(this.client, call, 'vendor', input.vendorId);
  }
}

async function listRecords(
  client: OracleNetSuiteClient, call: Call, resource: Resource, input: models.ListCustomersInput | models.ListVendorsInput,
): Promise<QueryAttempt<Page>> {
  const operation = call.operation.operationId;
  let limit: bigint, offset: bigint;
  try {
    limit = integerValue(decodeSignedInteger(input.limit));
    offset = integerValue(decodeSignedInteger(input.offset));
    if (limit < 1n || limit > 1000n || offset < 0n || offset % limit) throw new RangeError('invalid pagination');
  } catch { return queryBranch(operation, 'defect', emptyPage, 'VALIDATION'); }
  const result = await client.get(call, `${recordPath}${resource}?limit=${limit}&offset=${offset}`);
  if (result.error === 'credential') return queryBranch(operation, 'defect', emptyPage, 'AUTHENTICATION');
  if (unavailable(result)) return newQueryRetry(failure(operation, 'AVAILABILITY'), result.retryAfterMs);
  if (result.status !== 200) return queryBranch(operation, 'providerRejected', emptyPage, 'PROVIDER_REJECTION');
  try {
    const document = parseJSONNumberTokens(Buffer.from(result.body).toString());
    if (!isObject(document) || !Array.isArray(document.items)) throw new TypeError('invalid record page');
    const totalResults = decodeSignedInteger(document.totalResults ?? 0);
    const hasMore = document.hasMore ?? false;
    if (integerValue(totalResults) < 0n || typeof hasMore !== 'boolean') throw new TypeError('invalid pagination');
    const items = document.items.map((entry: unknown) => {
      if (!isObject(entry) || !validID(entry.id)) throw new TypeError('invalid record ID');
      return { id: entry.id };
    });
    return newQueryBranch('listed', { items, totalResults, hasMore });
  } catch { return queryBranch(operation, 'invalidResponse', emptyPage, 'PROTOCOL'); }
}

async function createRecord(
  client: OracleNetSuiteClient, call: Call, contract: MutationDefinition, resource: Resource,
  input: models.CreateCustomerInput | models.CreateVendorInput,
): Promise<MutationAttempt<Summary>> {
  const operation = call.operation.operationId;
  if (!validEntity(input.entityId) || !validEntity(input.companyName) ||
      ((resource === 'customer' || input.subsidiaryId !== '') && !validID(input.subsidiaryId)))
    return mutationBranch(operation, 'defect', 'VALIDATION');
  const defaultMaxSends = definitionMaxSends(contract);
  const maxSends = call.maxSendsOverride ?? defaultMaxSends;
  let fence: ReturnType<typeof newFence>;
  try { fence = newFence(call, contract.stepDefaults.executeMethodTimeoutMs!, { maxSends: defaultMaxSends }); }
  catch { return mutationBranch(operation, 'defect', 'LOCAL_DEFECT'); }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return mutationRetry(operation, 'AVAILABILITY');
  const priorSends = decision.priorSendUpperBound ?? 0;
  const path = recordPath + resource, externalId = 'dex-' + call.id;
  if (decision.kind !== 'sendAllowed') {
    const result = await client.get(call, path + '/eid:' + encodeURIComponent(externalId));
    const recovered = resolveCreation(result, operation, input.entityId, decision.kind === 'readBackRequired' || priorSends >= maxSends);
    if (recovered) return recovered;
  }
  const payload = {
    entityId: input.entityId, companyName: input.companyName, externalId,
    ...(input.subsidiaryId ? { subsidiary: { id: input.subsidiaryId } } : {}),
  };
  let result: OracleNetSuiteExchange;
  try { result = await fence.dispatch(signal => client.request(call, 'POST', path, payload, signal)); }
  catch { return mutationRetry(operation, 'TRANSPORT'); }
  return createdRecord(result, fence, priorSends, operation, path, input.entityId);
}

function resolveCreation(
  result: OracleNetSuiteExchange, operation: string, entityId: string, atCap: boolean,
): MutationAttempt<Summary> | undefined {
  if (result.status === 200) {
    const document = parseDocument(result.body);
    if (document && validID(document.id) && document.entityId === entityId)
      return confirmed('created', { id: document.id, entityId });
    if (atCap) return newMutationUncertain(emptySummary, failure(operation, 'PROTOCOL'));
    return mutationRetry(operation, 'PROTOCOL');
  }
  if (unavailable(result)) return mutationRetry(operation, 'AVAILABILITY', result.retryAfterMs);
  if (atCap) return newMutationUncertain(emptySummary, failure(operation, 'TRANSPORT'));
  if (result.status !== 404) return mutationRetry(operation, 'TRANSPORT', result.retryAfterMs);
  return undefined;
}

async function createdRecord(
  result: OracleNetSuiteExchange, fence: ReturnType<typeof newFence>, priorSends: number,
  operation: string, path: string, entityId: string,
): Promise<MutationAttempt<Summary>> {
  try {
    if (result.error === 'credential') {
      if (priorSends || result.status) return mutationRetry(operation, 'AUTHENTICATION');
      await fence.recordNotSent();
      return mutationBranch(operation, 'defect', 'AUTHENTICATION');
    }
    if (result.status === 429 || result.status === 503) {
      await fence.recordCanResend();
      return mutationRetry(operation, 'AVAILABILITY', result.retryAfterMs);
    }
    if (unavailable(result)) return mutationRetry(operation, 'AVAILABILITY', result.retryAfterMs);
    if (result.status !== 204) {
      if (!definiteRefusal(result)) return mutationRetry(operation, 'TRANSPORT', result.retryAfterMs);
      if (priorSends) return mutationRetry(operation, 'TRANSPORT');
      await fence.recordCanResend();
      return mutationBranch(operation, 'providerRejected', 'PROVIDER_REJECTION');
    }
  } catch { return mutationRetry(operation, 'AVAILABILITY'); }
  const id = locationID(result.location ?? '', path);
  if (result.body.byteLength || !id) return mutationRetry(operation, 'PROTOCOL');
  try { await fence.recordProviderId(id); }
  catch { /* The validated Location already confirms creation. */ }
  return confirmed('created', { id, entityId });
}

async function writeRecord(
  client: OracleNetSuiteClient, call: Call, resource: Resource, id: string, entityId?: string,
): Promise<MutationAttempt<Summary>> {
  const operation = call.operation.operationId;
  if (!validID(id) || (entityId !== undefined && !validEntity(entityId))) return mutationBranch(operation, 'defect', 'VALIDATION');
  const path = recordPath + resource + '/' + id;
  const result = entityId === undefined ? await client.request(call, 'DELETE', path) :
    await client.request(call, 'PATCH', path, { entityId });
  if (result.error === 'credential') {
    if (result.status) return mutationRetry(operation, 'AUTHENTICATION');
    return mutationBranch(operation, 'defect', 'AUTHENTICATION');
  }
  if (unavailable(result)) return mutationRetry(operation, 'AVAILABILITY', result.retryAfterMs);
  if (result.status !== 204) {
    if (!definiteRefusal(result)) return mutationRetry(operation, 'TRANSPORT', result.retryAfterMs);
    if (result.status === 404) return mutationBranch(operation, 'notFound', 'NOT_FOUND');
    return mutationBranch(operation, 'providerRejected', 'PROVIDER_REJECTION');
  }
  if (result.body.byteLength) return mutationRetry(operation, 'PROTOCOL');
  return confirmed(entityId === undefined ? 'deleted' : 'updated', { id, entityId: entityId ?? '' });
}

function unavailable(result: OracleNetSuiteExchange): boolean {
  return (!!result.error && result.error !== 'credential') || result.status === 408 || result.status === 429 || result.status >= 500;
}

function definiteRefusal(result: OracleNetSuiteExchange): boolean {
  if (![400, 401, 403, 404, 411, 413, 414, 415, 422].includes(result.status)) return false;
  const fields = parseDocument(result.body);
  return !!fields && (fields.id == null || fields.id === '') && (fields.externalId == null || fields.externalId === '') &&
    typeof fields.detail === 'string' && fields.detail.trim().length > 0;
}

function validID(value: unknown): value is string {
  return typeof value === 'string' && /^[1-9][0-9]*$/.test(value) && !/[\r\n]/.test(value);
}

function validEntity(value: unknown): value is string {
  return typeof value === 'string' && !!value.trim() && Buffer.byteLength(value) <= 256;
}

function locationID(location: string, path: string): string {
  try {
    const relative = location.split(/[?#]/, 1)[0]!;
    const encoded = /^(?:[a-z][a-z0-9+.-]*:|\/\/)/i.test(relative)
      ? new URL(location, 'https://location.invalid').pathname : relative;
    const decoded = decodeURIComponent(encoded);
    const id = decoded.startsWith(path + '/') ? decoded.slice(path.length + 1) : decoded;
    return validID(id) ? id : '';
  } catch { return ''; }
}

function parseDocument(body: Uint8Array): Record<string, unknown> | undefined {
  try {
    const value: unknown = JSON.parse(Buffer.from(body).toString());
    return isObject(value) ? value : undefined;
  } catch { return undefined; }
}

function isObject(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function integerValue(value: models.SignedInteger): bigint {
  return BigInt(typeof value === 'number' ? value : value.rawJSON);
}

function failure(operation: string, kind: Failure['kind']): Failure {
  return { kind, provider: 'oracle-netsuite', operation, message: 'Oracle NetSuite record request failed: ' + kind };
}

function queryBranch<Output>(operation: string, branch: string, value: Output, kind: Failure['kind']): QueryAttempt<Output> {
  return newQueryBranch(branch, value, {}, failure(operation, kind));
}

function mutationBranch(operation: string, branch: string, kind: Failure['kind']): MutationAttempt<Summary> {
  return newMutationBranch(branch, emptySummary, {}, failure(operation, kind));
}

function mutationRetry(operation: string, kind: Failure['kind'], delay = 0): MutationAttempt<Summary> {
  return newMutationRetry(failure(operation, kind), delay);
}

function confirmed(branch: string, output: Summary): MutationAttempt<Summary> {
  return newMutationBranch(branch, output, { providerObjectId: output.id });
}
