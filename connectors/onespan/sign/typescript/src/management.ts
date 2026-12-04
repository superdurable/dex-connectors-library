// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { newFence } from '@superdurable/connectors-sdk/singledispatch';
import { isValidPackageID, type Exchange, type OneSpanSignClient } from './client.js';
import * as definitions from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';
import type * as models from './generated/models.js';

type Document = Record<string, unknown>;
type SafeOutput = models.UpdatedPackage | models.TrashedPackage | models.DeletedPackage | models.SignerRoleID;
const packageStatuses = new Set(['DRAFT', 'SENT', 'COMPLETED', 'DECLINED', 'EXPIRED', 'ARCHIVED']);
const emptyRole: models.SignerRoleID = { roleId: '' };
const emptyPackage = { id: '' };

abstract class OneSpanQuery {
  protected abstract readonly contract: QueryDefinition;
  /** Bind the authenticated OneSpan Sign client. */
  constructor(protected readonly client: OneSpanSignClient) {}
  /** Return the generated operation contract. */
  definition(): QueryDefinition { return this.contract; }
}

abstract class OneSpanMutation {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the authenticated OneSpan Sign client. */
  constructor(protected readonly client: OneSpanSignClient) {}
  /** Return the generated operation contract. */
  definition(): MutationDefinition { return this.contract; }
  /** Use the stable call ID as the logical write key. */
  idempotencyKey(callID: string): string { return callID; }
}

/** List packages for one status. */
export class ListPackagesOperation extends OneSpanQuery implements Query<models.ListPackagesInput, models.PackagesPage> {
  protected readonly contract = definitions.ListPackagesDefinition;
  /** Fetch one inclusive page without signer or document details. */
  async invoke(call: Call, input: models.ListPackagesInput): Promise<QueryAttempt<models.PackagesPage>> {
    const empty: models.PackagesPage = { packages: [], count: 0 };
    let from: bigint, to: bigint;
    try {
      from = integerValue(decodeSignedInteger(input.from));
      to = integerValue(decodeSignedInteger(input.to));
      if (from < 1n || to < from || to - from >= 100n || !packageStatuses.has(input.status))
        throw new RangeError('invalid package page or status');
    } catch { return queryBranch(call, 'defect', empty, 'VALIDATION'); }
    const query = new URLSearchParams({ from: String(from), query: input.status, to: String(to) });
    const exchange = await this.client.request(call, 'GET', '/packages?' + query.toString());
    return queryResult(call, exchange, empty, 'listed', body => packagePage(body, Number(to - from + 1n)));
  }
}

/** List the IDs of signer roles on one package. */
export class ListSignerRolesOperation extends OneSpanQuery implements Query<models.ListSignerRolesInput, models.SignerRoleIDsPage> {
  protected readonly contract = definitions.ListSignerRolesDefinition;
  /** Return only signer role IDs. */
  async invoke(call: Call, input: models.ListSignerRolesInput): Promise<QueryAttempt<models.SignerRoleIDsPage>> {
    const empty: models.SignerRoleIDsPage = { roleIds: [] };
    if (!isValidPackageID(input.packageId)) return queryBranch(call, 'defect', empty, 'VALIDATION');
    const exchange = await this.client.get(call, input.packageId);
    return queryResult(call, exchange, empty, 'listed', body => ({ roleIds: roleIDs(body) }));
  }
}

/** Check whether a signer role exists. */
export class GetSignerRoleOperation extends OneSpanQuery implements Query<models.GetSignerRoleInput, models.SignerRoleID> {
  protected readonly contract = definitions.GetSignerRoleDefinition;
  /** Return only the requested role ID. */
  async invoke(call: Call, input: models.GetSignerRoleInput): Promise<QueryAttempt<models.SignerRoleID>> {
    if (!isValidPackageID(input.packageId) || !isValidPackageID(input.roleId))
      return queryBranch(call, 'defect', emptyRole, 'VALIDATION');
    const exchange = await this.client.get(call, input.packageId);
    const failed = queryFailure(call, exchange, emptyRole, true);
    if (failed) return failed;
    let roles: string[];
    try { roles = roleIDs(exchange.body); }
    catch { return queryBranch(call, 'invalidResponse', emptyRole, 'PROTOCOL'); }
    if (!roles.includes(input.roleId)) return queryBranch(call, 'notFound', emptyRole, 'NOT_FOUND');
    return newQueryBranch('found', { roleId: input.roleId });
  }
}

/** Create one draft transaction package. */
export class CreateDraftPackageOperation extends OneSpanMutation implements Mutation<models.CreateDraftPackageInput, models.CreatedPackage> {
  protected readonly contract = definitions.CreateDraftPackageDefinition;
  /** Return the confirmed package ID or the bounded dispatch outcome. */
  invoke(call: Call, input: models.CreateDraftPackageInput): Promise<MutationAttempt<models.CreatedPackage>> {
    if (!validName(input.name)) return Promise.resolve(mutationBranch(call, 'defect', emptyPackage, 'VALIDATION'));
    const payload = { name: input.name, status: 'DRAFT', type: 'PACKAGE' };
    return limitedWrite(this.client, call, this.contract, '/packages', payload, 'created', emptyPackage, body => {
      const id = createdID(body);
      return isValidPackageID(id) ? { id } : undefined;
    });
  }
}

/** Send a prepared package for signing. */
export class SendPackageOperation extends OneSpanMutation implements Mutation<models.SendPackageInput, models.SentPackage> {
  protected readonly contract = definitions.SendPackageDefinition;
  /** Return a confirmed send or the outcome at the send cap. */
  invoke(call: Call, input: models.SendPackageInput): Promise<MutationAttempt<models.SentPackage>> {
    const empty: models.SentPackage = { id: '', status: '' };
    if (!isValidPackageID(input.packageId)) return Promise.resolve(mutationBranch(call, 'defect', empty, 'VALIDATION'));
    return limitedWrite(this.client, call, this.contract, packagePath(input.packageId) + '/status', { status: 'SENT' },
      'sent', empty, body => body.byteLength ? undefined : { id: input.packageId, status: 'SENT' }, true);
  }
}

/** Add one named signer role to a draft. */
export class AddSignerOperation extends OneSpanMutation implements Mutation<models.AddSignerInput, models.SignerRoleID> {
  protected readonly contract = definitions.AddSignerDefinition;
  /** Return the requested role ID when OneSpan confirms addition. */
  invoke(call: Call, input: models.AddSignerInput): Promise<MutationAttempt<models.SignerRoleID>> {
    if (!validSigner(input)) return Promise.resolve(mutationBranch(call, 'defect', emptyRole, 'VALIDATION'));
    return limitedWrite(this.client, call, this.contract, packagePath(input.packageId) + '/roles', signerBody(input),
      'added', emptyRole, body => createdID(body) === input.roleId ? { roleId: input.roleId } : undefined);
  }
}

/** Set a draft package's title. */
export class UpdatePackageNameOperation extends OneSpanMutation implements Mutation<models.UpdatePackageNameInput, models.UpdatedPackage> {
  protected readonly contract = definitions.UpdatePackageNameDefinition;
  /** Return the package identity and the confirmed new title. */
  async invoke(call: Call, input: models.UpdatePackageNameInput): Promise<MutationAttempt<models.UpdatedPackage>> {
    const empty = { id: '', name: '' };
    if (!isValidPackageID(input.packageId) || !validName(input.name)) return mutationBranch(call, 'defect', empty, 'VALIDATION');
    const exchange = await this.client.request(call, 'PUT', packagePath(input.packageId), { name: input.name });
    return safeResult(call, exchange, 'updated', empty, { id: input.packageId, name: input.name });
  }
}

/** Move a package to Trash. */
export class TrashPackageOperation extends OneSpanMutation implements Mutation<models.TrashPackageInput, models.TrashedPackage> {
  protected readonly contract = definitions.TrashPackageDefinition;
  /** Return the package ID after confirmation. */
  async invoke(call: Call, input: models.TrashPackageInput): Promise<MutationAttempt<models.TrashedPackage>> {
    if (!isValidPackageID(input.packageId)) return mutationBranch(call, 'defect', emptyPackage, 'VALIDATION');
    const exchange = await this.client.request(call, 'PUT', packagePath(input.packageId), { trashed: true });
    return safeResult(call, exchange, 'trashed', emptyPackage, { id: input.packageId });
  }
}

/** Permanently delete a transaction package. */
export class DeletePackageOperation extends OneSpanMutation implements Mutation<models.DeletePackageInput, models.DeletedPackage> {
  protected readonly contract = definitions.DeletePackageDefinition;
  /** Return the ID of the deleted package. */
  async invoke(call: Call, input: models.DeletePackageInput): Promise<MutationAttempt<models.DeletedPackage>> {
    if (!isValidPackageID(input.packageId)) return mutationBranch(call, 'defect', emptyPackage, 'VALIDATION');
    const exchange = await this.client.request(call, 'DELETE', packagePath(input.packageId));
    return safeResult(call, exchange, 'deleted', emptyPackage, { id: input.packageId });
  }
}

/** Replace the signer identity on one draft role. */
export class UpdateSignerOperation extends OneSpanMutation implements Mutation<models.UpdateSignerInput, models.SignerRoleID> {
  protected readonly contract = definitions.UpdateSignerDefinition;
  /** Return only the confirmed role ID. */
  async invoke(call: Call, input: models.UpdateSignerInput): Promise<MutationAttempt<models.SignerRoleID>> {
    if (!validSigner(input)) return mutationBranch(call, 'defect', emptyRole, 'VALIDATION');
    const exchange = await this.client.request(call, 'PUT', rolePath(input.packageId, input.roleId), signerBody(input));
    return safeResult(call, exchange, 'updated', emptyRole, { roleId: input.roleId });
  }
}

/** Remove one role from a draft. */
export class RemoveSignerOperation extends OneSpanMutation implements Mutation<models.RemoveSignerInput, models.SignerRoleID> {
  protected readonly contract = definitions.RemoveSignerDefinition;
  /** Return the confirmed removed role ID. */
  async invoke(call: Call, input: models.RemoveSignerInput): Promise<MutationAttempt<models.SignerRoleID>> {
    if (!isValidPackageID(input.packageId) || !isValidPackageID(input.roleId))
      return mutationBranch(call, 'defect', emptyRole, 'VALIDATION');
    const exchange = await this.client.request(call, 'DELETE', rolePath(input.packageId, input.roleId));
    return safeResult(call, exchange, 'removed', emptyRole, { roleId: input.roleId });
  }
}

async function limitedWrite<Output>(
  client: OneSpanSignClient, call: Call, contract: MutationDefinition, path: string, payload: Document, branch: string,
  empty: Output, decode: (body: Uint8Array) => Output | undefined, isDelivery = false,
): Promise<MutationAttempt<Output>> {
  const defaultMaxSends = definitionMaxSends(contract);
  const maxSends = call.maxSendsOverride ?? defaultMaxSends;
  let fence: ReturnType<typeof newFence>;
  try { fence = newFence(call, contract.stepDefaults.executeMethodTimeoutMs!, { maxSends: defaultMaxSends }); }
  catch { return mutationBranch(call, 'defect', empty, 'LOCAL_DEFECT'); }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return mutationRetry(call, 'AVAILABILITY');
  if (decision.kind === 'readBackRequired') return newMutationUncertain(empty, failure(call, 'TRANSPORT'));
  try {
    const exchange = await fence.dispatch(signal => client.request(call, 'POST', path, payload, signal));
    return await limitedResult(call, fence, exchange, decision.priorSendUpperBound ?? 0, maxSends,
      branch, empty, decode, isDelivery);
  } catch { return mutationRetry(call, 'AVAILABILITY'); }
}

async function limitedResult<Output>(
  call: Call, fence: ReturnType<typeof newFence>, exchange: Exchange, prior: number, maxSends: number,
  branch: string, empty: Output, decode: (body: Uint8Array) => Output | undefined, isDelivery: boolean,
): Promise<MutationAttempt<Output>> {
  const { status, retryAfterMs } = exchange;
  const canResend = prior + 1 < maxSends;
  if (exchange.error === 'credential') {
    if (prior) return mutationRetry(call, 'AUTHENTICATION');
    await fence.recordNotSent();
    return mutationBranch(call, 'defect', empty, 'AUTHENTICATION');
  }
  if (status === 429 || status === 503) {
    await fence.recordCanResend();
    return mutationRetry(call, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', retryAfterMs);
  }
  if (exchange.error || status >= 500) return unknownOutcome(call, empty, canResend, 'AVAILABILITY', retryAfterMs);
  if (isDelivery ? status !== 204 : status !== 200 && status !== 201) {
    if (!definiteRefusal(exchange)) return unknownOutcome(call, empty, canResend, 'TRANSPORT', retryAfterMs);
    if (prior) return unknownOutcome(call, empty, canResend, 'TRANSPORT');
    await fence.recordCanResend();
    if (isDelivery && status === 404) return mutationBranch(call, 'notFound', empty, 'NOT_FOUND');
    return mutationBranch(call, 'providerRejected', empty, 'PROVIDER_REJECTION');
  }
  const value = decode(exchange.body);
  if (value === undefined) return unknownOutcome(call, empty, canResend, 'PROTOCOL');
  return newMutationBranch(branch, value);
}

function safeResult<Output extends SafeOutput>(
  call: Call, exchange: Exchange, branch: string, empty: Output, output: Output,
): MutationAttempt<Output> {
  const { status, retryAfterMs } = exchange;
  if (exchange.error === 'credential') return mutationBranch(call, 'defect', empty, 'AUTHENTICATION');
  if (exchange.error === 'request') return mutationRetry(call, 'TRANSPORT');
  if (status === 429) return mutationRetry(call, 'RATE_LIMIT', retryAfterMs);
  if (status === 408 || status >= 500) return mutationRetry(call, 'AVAILABILITY', retryAfterMs);
  if (status === 200) {
    if (exchange.error || !confirmedReceipt(exchange.body, branch, output)) return mutationRetry(call, 'PROTOCOL');
  } else if (status !== 204) {
    if (!definiteRefusal(exchange)) return mutationRetry(call, 'TRANSPORT', retryAfterMs);
    if (status === 404) return mutationBranch(call, 'notFound', empty, 'NOT_FOUND');
    return mutationBranch(call, 'providerRejected', empty, 'PROVIDER_REJECTION');
  } else if (exchange.error === 'tooLarge') return mutationRetry(call, 'RESPONSE_TOO_LARGE');
  else if (exchange.error) return mutationRetry(call, 'TRANSPORT');
  else if (exchange.body.byteLength) return mutationRetry(call, 'PROTOCOL');
  return newMutationBranch(branch, output);
}

function queryResult<Output>(
  call: Call, exchange: Exchange, empty: Output, branch: string, decode: (body: Uint8Array) => Output,
): QueryAttempt<Output> {
  const failed = queryFailure(call, exchange, empty);
  if (failed) return failed;
  try { return newQueryBranch(branch, decode(exchange.body)); }
  catch { return queryBranch(call, 'invalidResponse', empty, 'PROTOCOL'); }
}

function queryFailure<Output>(
  call: Call, exchange: Exchange, empty: Output, allowNotFound = false,
): QueryAttempt<Output> | undefined {
  const { status, retryAfterMs } = exchange;
  if (exchange.error === 'credential') return queryBranch(call, 'defect', empty, 'AUTHENTICATION');
  if (exchange.error === 'request') return newQueryRetry(failure(call, 'TRANSPORT'), 0);
  if (status === 429) return newQueryRetry(failure(call, 'RATE_LIMIT'), retryAfterMs);
  if (status === 408 || status >= 500) return newQueryRetry(failure(call, 'AVAILABILITY'), retryAfterMs);
  if (allowNotFound && status === 404) return queryBranch(call, 'notFound', empty, 'NOT_FOUND');
  if (status !== 200) return queryBranch(call, 'providerRejected', empty, 'PROVIDER_REJECTION');
  if (exchange.error === 'tooLarge') return queryBranch(call, 'invalidResponse', empty, 'RESPONSE_TOO_LARGE');
  if (exchange.error) return newQueryRetry(failure(call, 'TRANSPORT'), 0);
  return undefined;
}

function packagePage(body: Uint8Array, maximum: number): models.PackagesPage {
  const value = parseJSONNumberTokens(Buffer.from(body).toString('utf8'));
  if (!isObject(value) || !Array.isArray(value.results) || value.results.length > maximum)
    throw new TypeError('invalid package page');
  const count = decodeSignedInteger(value.count ?? 0);
  if (integerValue(count) < 0n) throw new TypeError('invalid package count');
  const packages = value.results.map((item: unknown) => {
    if (!isObject(item) || !isValidPackageID(item.id) || !validName(item.name) ||
        typeof item.status !== 'string' || !packageStatuses.has(item.status))
      throw new TypeError('invalid package');
    return { id: item.id, name: item.name, status: item.status };
  });
  return { packages, count };
}

function roleIDs(body: Uint8Array): string[] {
  const roles = document(body)?.roles;
  if (!Array.isArray(roles)) throw new TypeError('invalid roles');
  const ids: string[] = [];
  for (const role of roles as unknown[]) {
    if (role === null) continue;
    if (!isObject(role) || !stringFields(role, ['id', 'type'])) throw new TypeError('invalid role');
    if (role.signers != null && (!Array.isArray(role.signers) ||
        role.signers.some(signer => signer !== null && (!isObject(signer) || !stringFields(signer, ['email'])))))
      throw new TypeError('invalid signer');
    if (role.type !== 'SIGNER') continue;
    if (!isValidPackageID(role.id)) throw new TypeError('invalid signer role ID');
    ids.push(role.id);
  }
  return ids;
}

function confirmedReceipt(body: Uint8Array, branch: string, expected: SafeOutput): boolean {
  const fields = document(body);
  if (!fields || fields.error != null || !stringFields(fields, ['id', 'name', 'status']) ||
      (fields.trashed != null && typeof fields.trashed !== 'boolean')) return false;
  if ('roleId' in expected) return fields.id === expected.roleId;
  if (fields.id !== expected.id) return false;
  if ('name' in expected) return fields.name === expected.name;
  if (branch === 'trashed') return fields.trashed === true || fields.status === 'TRASH';
  return true;
}

function createdID(body: Uint8Array): string | undefined {
  const fields = document(body);
  return fields && typeof fields.id === 'string' && fields.error == null ? fields.id : undefined;
}

function definiteRefusal(exchange: Exchange): boolean {
  if (![400, 401, 403, 404, 411, 413, 414, 415, 422].includes(exchange.status)) return false;
  const fields = document(exchange.body);
  if (!fields || Object.hasOwn(fields, 'id') || Object.hasOwn(fields, 'status')) return false;
  const nested = isObject(fields.error) ? fields.error.message : undefined;
  return [nested, fields.message].some(value => typeof value === 'string' && value.trim() !== '');
}

function document(body: Uint8Array): Document | undefined {
  try {
    const value: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
    return isObject(value) ? value : undefined;
  } catch { return undefined; }
}

function isObject(value: unknown): value is Document {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function stringFields(fields: Document, names: string[]): boolean {
  return names.every(name => fields[name] == null || typeof fields[name] === 'string');
}

function integerValue(value: models.SignedInteger): bigint {
  return BigInt(typeof value === 'number' ? value : value.rawJSON);
}

function validName(value: unknown): value is string {
  return typeof value === 'string' && value.length > 0 && Buffer.byteLength(value) <= 256 &&
    value.trim() === value && !/[\r\n\0]/.test(value);
}

function validSigner(input: models.AddSignerInput | models.UpdateSignerInput): boolean {
  return isValidPackageID(input.packageId) && isValidPackageID(input.roleId) &&
    typeof input.email === 'string' && Buffer.byteLength(input.email) <= 320 &&
    input.email.split('@').length === 2 && !/[\r\n\0]/.test(input.email) &&
    validName(input.firstName) && validName(input.lastName);
}

function signerBody(input: models.AddSignerInput | models.UpdateSignerInput): Document {
  return { id: input.roleId, name: input.roleId, type: 'SIGNER',
    signers: [{ email: input.email, firstName: input.firstName, lastName: input.lastName }] };
}

function packagePath(packageID: string): string {
  return '/packages/' + encodeURIComponent(packageID);
}

function rolePath(packageID: string, roleID: string): string {
  return packagePath(packageID) + '/roles/' + encodeURIComponent(roleID);
}

function failure(call: Call, kind: Failure['kind']): Failure {
  return { kind, provider: 'onespan-sign', operation: call.operation.operationId, message: 'OneSpan Sign request failed: ' + kind };
}

function queryBranch<Output>(call: Call, branch: string, empty: Output, kind: Failure['kind']): QueryAttempt<Output> {
  return newQueryBranch(branch, empty, {}, failure(call, kind));
}

function mutationBranch<Output>(call: Call, branch: string, empty: Output, kind: Failure['kind']): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, failure(call, kind));
}

function mutationRetry<Output>(call: Call, kind: Failure['kind'], delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(call, kind), delay);
}

function unknownOutcome<Output>(
  call: Call, empty: Output, canResend: boolean, kind: Failure['kind'], delay = 0,
): MutationAttempt<Output> {
  return canResend ? mutationRetry(call, kind, delay) : newMutationUncertain(empty, failure(call, kind));
}
