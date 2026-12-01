// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash } from 'node:crypto';
import {
  newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type Query, type QueryAttempt,
} from '@superdurable/connectors-sdk';
import { readErrorTokens } from '@superdurable/connectors-sdk/providerhttp';
import {
  CreateAccountDefinition, DeleteAccountDefinition, GetAccountDefinition, ListAccountsDefinition, UpdateAccountDefinition,
} from './generated/definitions.js';
import type {
  Account, AccountDeletion, Accounts, CreateAccountInput, DeleteAccountInput, GetAccountInput, ListAccountsInput, UpdateAccountInput,
} from './generated/models.js';
import type { Exchange, MicrosoftDynamics365SalesClient } from './client.js';

const accountsPath = '/api/data/v9.2/accounts';
const selectAccount = '?$select=accountid,name';
const uuid = /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i;
const whitespace = /^\p{White_Space}+|\p{White_Space}+$/gu;
const emptyAccount = (): Account => ({ accountId: '', name: '' });

/** Read one bounded set of accounts ordered by ID. */
export class ListAccountsOperation implements Query<ListAccountsInput, Accounts> {
  /** Bind the Dataverse client. */ constructor(private readonly client: MicrosoftDynamics365SalesClient) { if (!client) throw new TypeError('Dataverse client is required'); }
  /** Return the generated list contract. */ definition() { return ListAccountsDefinition; }
  /** Validate the result count and returned account identities. */
  async invoke(call: Call, input: ListAccountsInput): Promise<QueryAttempt<Accounts>> {
    const operation = 'listAccounts';
    const empty = { accounts: [] };
    if (!Number.isInteger(input.top) || input.top < 1 || input.top > 100)
      return queryBranch(operation, 'defect', empty, 'VALIDATION', 'account result limit is invalid');
    const query = new URLSearchParams({ '$orderby': 'accountid asc', '$select': 'accountid,name', '$top': String(input.top) });
    const response = await this.client.requestDataverse(call, 'GET', accountsPath + '?' + query);
    const failed = queryFailure<Accounts>(operation, response, empty);
    if (failed) return failed;
    if (response.error) return queryBranch(operation, 'invalidResponse', empty, 'RESPONSE_TOO_LARGE', 'Microsoft account list was unreadable');
    try {
      const document: unknown = JSON.parse(Buffer.from(response.body).toString());
      const rows = isObject(document) ? document.value : undefined;
      if (!Array.isArray(rows) || rows.length > input.top) throw new TypeError('invalid account collection');
      return newQueryBranch('listed', { accounts: rows.map(decodeAccount) });
    } catch {
      return queryBranch(operation, 'invalidResponse', empty, 'PROTOCOL', 'Dataverse returned invalid accounts JSON');
    }
  }
}

/** Read one account by Dataverse UUID. */
export class GetAccountOperation implements Query<GetAccountInput, Account> {
  /** Bind the Dataverse client. */ constructor(private readonly client: MicrosoftDynamics365SalesClient) { if (!client) throw new TypeError('Dataverse client is required'); }
  /** Return the generated lookup contract. */ definition() { return GetAccountDefinition; }
  /** Verify the lookup returned the requested ID. */
  async invoke(call: Call, input: GetAccountInput): Promise<QueryAttempt<Account>> {
    const operation = 'getAccount';
    const empty = emptyAccount();
    if (!uuid.test(input.accountId)) return queryBranch(operation, 'defect', empty, 'VALIDATION', 'account ID is invalid');
    const response = await this.client.requestDataverse(call, 'GET', accountPath(input.accountId) + selectAccount);
    if (response.status === 404 && !response.isTokenResponse && !retryKind(response)) return newQueryBranch('missing', empty);
    const failed = queryFailure(operation, response, empty);
    if (failed) return failed;
    const account = matchingAccount(response, input.accountId);
    return account ? newQueryBranch('found', account) :
      queryBranch(operation, 'invalidResponse', empty, 'PROTOCOL', 'Dataverse returned invalid account JSON');
  }
}

/** Create an account at a deterministic ID with conditional PATCH. */
export class CreateAccountOperation implements Mutation<CreateAccountInput, Account> {
  /** Bind the Dataverse client. */ constructor(private readonly client: MicrosoftDynamics365SalesClient) { if (!client) throw new TypeError('Dataverse client is required'); }
  /** Return the generated create contract. */ definition() { return CreateAccountDefinition; }
  /** Derive the stable identity from the call ID. */ idempotencyKey(callId: string): string { return callId; }
  /** Confirm an existing account if a conditional create reports a conflict. */
  async invoke(call: Call, input: CreateAccountInput): Promise<MutationAttempt<Account>> {
    const operation = 'createAccount';
    const empty = emptyAccount();
    if (!isValidName(input.name)) return mutationBranch(operation, 'defect', empty, 'VALIDATION', 'account name is invalid');
    const account = { accountId: idForCall(call.id), name: trimmedName(input.name) };
    const path = accountPath(account.accountId);
    const response = await this.client.requestDataverse(call, 'PATCH', path, nameBody(account.name),
      { 'Content-Type': 'application/json', 'If-None-Match': '*' });
    const failed = mutationFailure(operation, response, empty);
    if (failed) return failed;
    if (response.error === 'invalidToken') return mutationBranch(operation, 'invalidResponse', empty, 'PROTOCOL', 'Microsoft token was invalid');
    if (response.error) return mutationRetry(operation, 'PROTOCOL', 'Microsoft account response is unreadable');
    if (response.status === 412 && !response.isTokenResponse) {
      const read = await this.client.requestDataverse(call, 'GET', path + selectAccount);
      const kind = retryKind(read);
      if (kind) return mutationRetry(operation, kind, 'Microsoft account confirmation is temporarily unavailable', read.retryAfterMs);
      const existing = matchingAccount(read, account.accountId);
      return existing?.name === account.name ? newMutationBranch('created', account) :
        mutationRetry(operation, 'CONFLICT', 'Dataverse account creation remains unconfirmed');
    }
    if (!response.isTokenResponse && (response.status === 201 || response.status === 204))
      return newMutationBranch('created', account);
    return refusal(operation, response, empty);
  }
}

/** Replace an existing account's name without upserting it. */
export class UpdateAccountOperation implements Mutation<UpdateAccountInput, Account> {
  /** Bind the Dataverse client. */ constructor(private readonly client: MicrosoftDynamics365SalesClient) { if (!client) throw new TypeError('Dataverse client is required'); }
  /** Return the generated update contract. */ definition() { return UpdateAccountDefinition; }
  /** Use the stable call identity for the receipt. */ idempotencyKey(callId: string): string { return callId; }
  /** Replace the name on the specified account. */
  async invoke(call: Call, input: UpdateAccountInput): Promise<MutationAttempt<Account>> {
    const operation = 'updateAccount';
    const empty = emptyAccount();
    if (!uuid.test(input.accountId) || !isValidName(input.name))
      return mutationBranch(operation, 'defect', empty, 'VALIDATION', 'account ID or name is invalid');
    const account = { accountId: input.accountId, name: trimmedName(input.name) };
    const response = await this.client.requestDataverse(call, 'PATCH', accountPath(account.accountId), nameBody(account.name),
      { 'Content-Type': 'application/json', 'If-Match': '*' });
    const failed = mutationFailure(operation, response, empty);
    if (failed) return failed;
    if (response.status === 404 && isDefiniteRefusal(response)) return newMutationBranch('missing', empty);
    if (response.isTokenResponse || response.status !== 204) return refusal(operation, response, empty);
    if (response.error) return mutationRetry(operation, 'PROTOCOL', 'Microsoft account update response is unreadable');
    return newMutationBranch('updated', account);
  }
}

/** Delete an account by UUID and accept a Dataverse-confirmed absence. */
export class DeleteAccountOperation implements Mutation<DeleteAccountInput, AccountDeletion> {
  /** Bind the Dataverse client. */ constructor(private readonly client: MicrosoftDynamics365SalesClient) { if (!client) throw new TypeError('Dataverse client is required'); }
  /** Return the generated delete contract. */ definition() { return DeleteAccountDefinition; }
  /** Use the stable call identity for the receipt. */ idempotencyKey(callId: string): string { return callId; }
  /** Delete the account or confirm it is already absent. */
  async invoke(call: Call, input: DeleteAccountInput): Promise<MutationAttempt<AccountDeletion>> {
    const operation = 'deleteAccount';
    const empty = { deleted: false };
    if (!uuid.test(input.accountId)) return mutationBranch(operation, 'defect', empty, 'VALIDATION', 'account ID is invalid');
    const response = await this.client.requestDataverse(call, 'DELETE', accountPath(input.accountId));
    const failed = mutationFailure<AccountDeletion>(operation, response, empty);
    if (failed) return failed;
    if (response.error) return mutationRetry(operation, 'PROTOCOL', 'Microsoft account deletion response is unreadable');
    if (!response.isTokenResponse && (response.status === 204 || response.status === 404))
      return newMutationBranch('deleted', { deleted: true });
    return refusal(operation, response, empty);
  }
}

function idForCall(callId: string): string {
  const bytes = createHash('sha1').update('microsoft-dynamics-365-sales/account/' + callId).digest();
  bytes[6] = (bytes[6]! & 0x0f) | 0x50;
  bytes[8] = (bytes[8]! & 0x3f) | 0x80;
  return [bytes.subarray(0, 4), bytes.subarray(4, 6), bytes.subarray(6, 8), bytes.subarray(8, 10), bytes.subarray(10, 16)]
    .map(part => part.toString('hex')).join('-');
}

function accountPath(id: string): string { return `${accountsPath}(${id})`; }
function nameBody(name: string): Uint8Array { return Buffer.from(JSON.stringify({ name })); }
function trimmedName(name: string): string { return name.replace(whitespace, ''); }
function isValidName(name: string): boolean {
  return !!trimmedName(name) && !['\0', '\r', '\n'].some(character => name.includes(character)) && Buffer.byteLength(name) <= 160 &&
    Buffer.from(name).toString('utf8') === name;
}
function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}
function decodeAccount(value: unknown): Account {
  if (!isObject(value) || typeof value.accountid !== 'string' || !uuid.test(value.accountid) ||
      typeof value.name !== 'string' || !isValidName(value.name)) throw new TypeError('invalid account identity');
  return { accountId: value.accountid, name: value.name };
}
function matchingAccount(response: Exchange, id: string): Account | undefined {
  if (response.status !== 200 || response.error) return undefined;
  try {
    const account = decodeAccount(JSON.parse(Buffer.from(response.body).toString()));
    return account.accountId.toLowerCase() === id.toLowerCase() ? account : undefined;
  } catch { return undefined; }
}
function retryKind({ status, error }: Exchange): Failure['kind'] | undefined {
  if (error === 'request') return 'TRANSPORT';
  if (status === 429) return 'RATE_LIMIT';
  if (status === 408 || status >= 500) return 'AVAILABILITY';
  if (error === 'interrupted') return 'TRANSPORT';
  return undefined;
}
function failure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { operation, provider: 'microsoft-dynamics-365-sales', kind, message };
}
function queryBranch<Output>(operation: string, branch: string, value: Output, kind: Failure['kind'], message: string): QueryAttempt<Output> {
  return newQueryBranch(branch, value, {}, failure(operation, kind, message));
}
function queryFailure<Output>(operation: string, response: Exchange, value: Output): QueryAttempt<Output> | undefined {
  const kind = retryKind(response);
  if (kind) return newQueryRetry(failure(operation, kind, 'Microsoft account read is temporarily unavailable'), response.retryAfterMs);
  if (response.error === 'credential') return queryBranch(operation, 'defect', value, 'AUTHENTICATION', 'client credentials are unavailable');
  if (response.status !== 200) return queryBranch(operation, 'providerRejected', value, 'PROVIDER_REJECTION', `Microsoft rejected HTTP ${response.status}`);
  return undefined;
}
function mutationBranch<Output>(operation: string, branch: string, value: Output, kind: Failure['kind'], message: string): MutationAttempt<Output> {
  return newMutationBranch(branch, value, {}, failure(operation, kind, message));
}
function mutationRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind, message), delay);
}
function mutationFailure<Output>(operation: string, response: Exchange, value: Output): MutationAttempt<Output> | undefined {
  const kind = retryKind(response);
  if (kind) return mutationRetry(operation, kind, 'Microsoft account write is temporarily unavailable', response.retryAfterMs);
  if (response.error === 'credential') return mutationBranch(operation, 'defect', value, 'AUTHENTICATION', 'client credentials are unavailable');
  return undefined;
}
function isDefiniteRefusal(response: Exchange): boolean {
  return !response.error && !response.isTokenResponse &&
    [400, 401, 403, 404, 411, 413, 414, 415, 422].includes(response.status) &&
    readErrorTokens(response.body, ['/error/code']).length > 0;
}
function refusal<Output>(operation: string, response: Exchange, value: Output): MutationAttempt<Output> {
  return isDefiniteRefusal(response) ?
    mutationBranch(operation, 'providerRejected', value, 'PROVIDER_REJECTION', `Microsoft rejected HTTP ${response.status}`) :
    mutationRetry(operation, 'PROVIDER_REJECTION', 'Microsoft account write outcome is unknown');
}
