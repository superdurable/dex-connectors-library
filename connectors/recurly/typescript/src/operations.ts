// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry,
  type Call, type CallID, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { isValidAccountID, type Exchange, type RecurlyClient } from './client.js';
import * as contract from './generated/definitions.js';
import { decodeSignedInteger } from './generated/models.js';
import type {
  AccountIdentity,
  AccountLifecycle,
  AccountPage,
  AccountTimeZone,
  CancelSubscriptionInput,
  CreateAccountInput,
  CreatePlanInput,
  DeletePlanInput,
  DeletedPlan,
  GetInvoiceInput,
  GetPlanInput,
  GetSubscriptionInput,
  InvoicePage,
  InvoiceSummary,
  ListAccountsInput,
  ListInvoicesInput,
  ListPlansInput,
  ListSubscriptionsInput,
  PlanPage,
  PlanSummary,
  ReactivateAccountInput,
  ReactivateSubscriptionInput,
  RenamePlanInput,
  SetAccountTimeZoneInput,
  SubscriptionPage,
  SubscriptionSummary,
} from './generated/models.js';

type JSONRecord = Record<string, unknown>;
const emptyInvoice: InvoiceSummary = { id: '', state: '' };
const emptyPlan: PlanSummary = { id: '', code: '', name: '' };
const emptySubscription: SubscriptionSummary = { id: '', state: '' };
const emptyAccount: AccountIdentity = { id: '', code: '' };
const emptyAccountTimeZone: AccountTimeZone = { id: '', code: '', timeZone: '' };
const emptyAccountLifecycle: AccountLifecycle = { id: '', code: '', state: '' };
const emptyInvoices: InvoicePage = { invoices: [], hasMore: false };
const emptyPlans: PlanPage = { plans: [], hasMore: false };
const emptySubscriptions: SubscriptionPage = { subscriptions: [], hasMore: false };
const emptyAccounts: AccountPage = { accounts: [], hasMore: false };

abstract class RecurlyQuery {
  protected abstract readonly contract: QueryDefinition;
  /** Bind the authenticated client. */
  constructor(protected readonly client: RecurlyClient) {}
  /** Return the manifest operation definition. */
  definition(): QueryDefinition { return this.contract; }
}

abstract class RecurlyMutation {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the authenticated client. */
  constructor(protected readonly client: RecurlyClient) {}
  /** Return the manifest operation definition. */
  definition(): MutationDefinition { return this.contract; }
  /** Use the same Dex call ID across attempts. */
  idempotencyKey(callID: CallID): string { return callID; }
}

/** List one bounded page of invoice states. */
export class ListInvoicesOperation extends RecurlyQuery implements Query<ListInvoicesInput, InvoicePage> {
  protected readonly contract = contract.ListInvoicesDefinition;
  /** List one bounded page of invoice states. */
  async invoke(call: Call, input: ListInvoicesInput): Promise<QueryAttempt<InvoicePage>> {
    return list(this.client, call, 'listInvoices', '/invoices', input.limit, emptyInvoices,
      value => ({ invoices: value.items, hasMore: value.hasMore }), invoice);
  }
}

/** Read one invoice state by ID. */
export class GetInvoiceOperation extends RecurlyQuery implements Query<GetInvoiceInput, InvoiceSummary> {
  protected readonly contract = contract.GetInvoiceDefinition;
  /** Read one invoice state by ID. */
  async invoke(call: Call, input: GetInvoiceInput): Promise<QueryAttempt<InvoiceSummary>> {
    return get(this.client, call, 'getInvoice', '/invoices', input.invoiceId,
      emptyInvoice, invoice, value => value.id === input.invoiceId);
  }
}

/** List one bounded page of plan identities. */
export class ListPlansOperation extends RecurlyQuery implements Query<ListPlansInput, PlanPage> {
  protected readonly contract = contract.ListPlansDefinition;
  /** List one bounded page of plan identities. */
  async invoke(call: Call, input: ListPlansInput): Promise<QueryAttempt<PlanPage>> {
    return list(this.client, call, 'listPlans', '/plans', input.limit, emptyPlans,
      value => ({ plans: value.items, hasMore: value.hasMore }), plan);
  }
}

/** Read one plan identity by ID or code. */
export class GetPlanOperation extends RecurlyQuery implements Query<GetPlanInput, PlanSummary> {
  protected readonly contract = contract.GetPlanDefinition;
  /** Read one plan identity by ID or code. */
  async invoke(call: Call, input: GetPlanInput): Promise<QueryAttempt<PlanSummary>> {
    return get(this.client, call, 'getPlan', '/plans', input.planId,
      emptyPlan, plan, value => planMatches(value, input.planId));
  }
}

/** Create a fixed-price plan with a call-derived unique code. */
export class CreatePlanOperation extends RecurlyMutation implements Mutation<CreatePlanInput, PlanSummary> {
  protected readonly contract = contract.CreatePlanDefinition;
  /** Create a fixed-price plan with a call-derived unique code. */
  async invoke(call: Call, input: CreatePlanInput): Promise<MutationAttempt<PlanSummary>> {
    const operation = 'createPlan';
    if (!/^[a-z0-9_-]{1,12}$/.test(input.codePrefix) || !validName(input.name)
        || !/^[A-Z]{3}$/.test(input.currencyCode) || !Number.isFinite(input.unitAmount)
        || input.unitAmount < 0 || input.unitAmount > 1_000_000
        || !['days', 'months'].includes(input.intervalUnit) || !positiveInterval(input.intervalLength)) {
      return writeBranch(operation, 'defect', emptyPlan, 'VALIDATION');
    }
    const code = derivedCode(input.codePrefix, call);
    if (!code) return writeBranch(operation, 'defect', emptyPlan, 'LOCAL_DEFECT');
    const payload = { code, name: input.name, pricing_model: 'fixed',
      currencies: [{ currency: input.currencyCode, unit_amount: input.unitAmount }],
      interval_unit: input.intervalUnit, interval_length: input.intervalLength };
    return write(this.client, call, operation, 'POST', '/plans', payload, emptyPlan, 'created',
      plan, value => value.code === code && value.name === input.name, { readBack: `/plans/code-${code}` });
  }
}

/** Replace a plan's displayed name. */
export class RenamePlanOperation extends RecurlyMutation implements Mutation<RenamePlanInput, PlanSummary> {
  protected readonly contract = contract.RenamePlanDefinition;
  /** Replace a plan's displayed name. */
  async invoke(call: Call, input: RenamePlanInput): Promise<MutationAttempt<PlanSummary>> {
    const operation = 'renamePlan';
    if (!isValidAccountID(input.planId) || !validName(input.name)) return writeBranch(operation, 'defect', emptyPlan, 'VALIDATION');
    return write(this.client, call, operation, 'PUT', `/plans/${input.planId}`, { name: input.name },
      emptyPlan, 'renamed', plan, value => planMatches(value, input.planId) && value.name === input.name);
  }
}

/** Remove a plan from future use. */
export class DeletePlanOperation extends RecurlyMutation implements Mutation<DeletePlanInput, DeletedPlan> {
  protected readonly contract = contract.DeletePlanDefinition;
  /** Remove a plan from future use. */
  async invoke(call: Call, input: DeletePlanInput): Promise<MutationAttempt<DeletedPlan>> {
    const operation = 'deletePlan';
    const empty: DeletedPlan = { id: '' };
    if (!isValidAccountID(input.planId)) return writeBranch(operation, 'defect', empty, 'VALIDATION');
    const response = await this.client.request(call, 'DELETE', `/plans/${input.planId}`);
    const failure = requestFailure(operation, response, empty);
    if (failure) return failure;
    const refused = definiteRefusal(response);
    if (response.status === 200 || response.status === 204 || response.status === 404 && refused) {
      return newMutationBranch('deleted', { id: input.planId });
    }
    if (refused) return writeBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION');
    return writeRetry(operation, 'TRANSPORT');
  }
}

/** List one bounded page of subscription states. */
export class ListSubscriptionsOperation extends RecurlyQuery implements Query<ListSubscriptionsInput, SubscriptionPage> {
  protected readonly contract = contract.ListSubscriptionsDefinition;
  /** List one bounded page of subscription states. */
  async invoke(call: Call, input: ListSubscriptionsInput): Promise<QueryAttempt<SubscriptionPage>> {
    return list(this.client, call, 'listSubscriptions', '/subscriptions', input.limit, emptySubscriptions,
      value => ({ subscriptions: value.items, hasMore: value.hasMore }), subscription);
  }
}

/** Read one subscription state by ID. */
export class GetSubscriptionOperation extends RecurlyQuery implements Query<GetSubscriptionInput, SubscriptionSummary> {
  protected readonly contract = contract.GetSubscriptionDefinition;
  /** Read one subscription state by ID. */
  async invoke(call: Call, input: GetSubscriptionInput): Promise<QueryAttempt<SubscriptionSummary>> {
    return get(this.client, call, 'getSubscription', '/subscriptions', input.subscriptionId,
      emptySubscription, subscription, value => value.id === input.subscriptionId);
  }
}

/** Cancel a subscription at its term end. */
export class CancelSubscriptionOperation extends RecurlyMutation implements Mutation<CancelSubscriptionInput, SubscriptionSummary> {
  protected readonly contract = contract.CancelSubscriptionDefinition;
  /** Cancel a subscription at its term end. */
  async invoke(call: Call, input: CancelSubscriptionInput): Promise<MutationAttempt<SubscriptionSummary>> {
    return changeSubscription(this.client, call, 'cancelSubscription', input.subscriptionId,
      'cancel', 'cancelled', ['canceled', 'failed']);
  }
}

/** Reactivate a cancelled subscription before expiration. */
export class ReactivateSubscriptionOperation extends RecurlyMutation implements Mutation<ReactivateSubscriptionInput, SubscriptionSummary> {
  protected readonly contract = contract.ReactivateSubscriptionDefinition;
  /** Reactivate a cancelled subscription before expiration. */
  async invoke(call: Call, input: ReactivateSubscriptionInput): Promise<MutationAttempt<SubscriptionSummary>> {
    return changeSubscription(this.client, call, 'reactivateSubscription', input.subscriptionId,
      'reactivate', 'reactivated', ['active']);
  }
}

/** List one bounded page of account identities. */
export class ListAccountsOperation extends RecurlyQuery implements Query<ListAccountsInput, AccountPage> {
  protected readonly contract = contract.ListAccountsDefinition;
  /** List one bounded page of account identities. */
  async invoke(call: Call, input: ListAccountsInput): Promise<QueryAttempt<AccountPage>> {
    return list(this.client, call, 'listAccounts', '/accounts', input.limit, emptyAccounts,
      value => ({ accounts: value.items, hasMore: value.hasMore }), account);
  }
}

/** Replace an account's preferred IANA time zone. */
export class SetAccountTimeZoneOperation extends RecurlyMutation implements Mutation<SetAccountTimeZoneInput, AccountTimeZone> {
  protected readonly contract = contract.SetAccountTimeZoneDefinition;
  /** Replace an account's preferred IANA time zone. */
  async invoke(call: Call, input: SetAccountTimeZoneInput): Promise<MutationAttempt<AccountTimeZone>> {
    const operation = 'setAccountTimeZone';
    if (!isValidAccountID(input.accountId) || !validTimeZone(input.timeZone)) {
      return writeBranch(operation, 'defect', emptyAccountTimeZone, 'VALIDATION');
    }
    return write(this.client, call, operation, 'PUT', `/accounts/${input.accountId}`, { preferred_time_zone: input.timeZone },
      emptyAccountTimeZone, 'updated', value => accountTimeZone(value, input.accountId),
      value => value.timeZone === input.timeZone);
  }
}

/** Reactivate an inactive account without restoring deleted billing details. */
export class ReactivateAccountOperation extends RecurlyMutation implements Mutation<ReactivateAccountInput, AccountLifecycle> {
  protected readonly contract = contract.ReactivateAccountDefinition;
  /** Reactivate an inactive account without restoring deleted billing details. */
  async invoke(call: Call, input: ReactivateAccountInput): Promise<MutationAttempt<AccountLifecycle>> {
    const operation = 'reactivateAccount';
    if (!isValidAccountID(input.accountId)) return writeBranch(operation, 'defect', emptyAccountLifecycle, 'VALIDATION');
    const path = `/accounts/${input.accountId}`;
    return write(this.client, call, operation, 'PUT', `${path}/reactivate`, undefined, emptyAccountLifecycle,
      'reactivated', value => accountLifecycle(value, input.accountId), value => value.state === 'active',
      { readBack: path, rejectOtherState: true });
  }
}

/** Create an account with a call-derived unique code. */
export class CreateAccountOperation extends RecurlyMutation implements Mutation<CreateAccountInput, AccountIdentity> {
  protected readonly contract = contract.CreateAccountDefinition;
  /** Create an account with a call-derived unique code. */
  async invoke(call: Call, input: CreateAccountInput): Promise<MutationAttempt<AccountIdentity>> {
    const operation = 'createAccount';
    if (!/^[A-Za-z0-9_-]{1,12}$/.test(input.codePrefix)) return writeBranch(operation, 'defect', emptyAccount, 'VALIDATION');
    const code = derivedCode(input.codePrefix, call);
    if (!code) return writeBranch(operation, 'defect', emptyAccount, 'LOCAL_DEFECT');
    return write(this.client, call, operation, 'POST', '/accounts', { code }, emptyAccount,
      'created', account, value => value.code === code, { readBack: `/accounts/code-${code}` });
  }
}

async function list<Item, Output>(client: RecurlyClient, call: Call, operation: string, path: string, limit: number,
  empty: Output, wrap: (page: { items: Item[]; hasMore: boolean }) => Output,
  decode: (value: unknown) => Item): Promise<QueryAttempt<Output>> {
  if (!Number.isSafeInteger(limit) || limit < 1 || limit > 200) return queryBranch(operation, 'defect', empty, 'VALIDATION');
  return query(client, call, operation, `${path}?limit=${limit}`, empty, 'listed', value => wrap(decodePage(value, decode)));
}

async function get<Output>(client: RecurlyClient, call: Call, operation: string, collection: string, identifier: string,
  empty: Output, decode: (value: unknown) => Output, matches: (value: Output) => boolean): Promise<QueryAttempt<Output>> {
  if (!isValidAccountID(identifier)) return queryBranch(operation, 'defect', empty, 'VALIDATION');
  return query(client, call, operation, `${collection}/${identifier}`, empty, 'found', value => {
    const result = decode(value);
    if (!matches(result)) throw new TypeError('unexpected resource identity');
    return result;
  }, true);
}

async function query<Output>(client: RecurlyClient, call: Call, operation: string, path: string,
  empty: Output, success: string, decode: (value: unknown) => Output, hasNotFound = false): Promise<QueryAttempt<Output>> {
  const response = await client.request(call, 'GET', path);
  const { status, error, retryAfterMs } = response;
  if (error === 'credential') return queryBranch(operation, 'defect', empty, 'AUTHENTICATION');
  if (error === 'request') return newQueryRetry(failure(operation, 'TRANSPORT'));
  if (status === 429) return newQueryRetry(failure(operation, 'RATE_LIMIT'), retryAfterMs);
  if (status === 408 || status >= 500) return newQueryRetry(failure(operation, 'AVAILABILITY'), retryAfterMs);
  if (status === 404 && hasNotFound) return queryBranch(operation, 'notFound', empty, 'NOT_FOUND');
  if (status !== 200) return queryBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION');
  if (error === 'tooLarge') return queryBranch(operation, 'invalidResponse', empty, 'RESPONSE_TOO_LARGE');
  if (error) return newQueryRetry(failure(operation, 'TRANSPORT'));
  try { return newQueryBranch(success, decode(parseBody(response.body))); }
  catch { return queryBranch(operation, 'invalidResponse', empty, 'PROTOCOL'); }
}

async function changeSubscription(client: RecurlyClient, call: Call, operation: string, identifier: string,
  action: string, success: string, states: string[]): Promise<MutationAttempt<SubscriptionSummary>> {
  if (!isValidAccountID(identifier)) return writeBranch(operation, 'defect', emptySubscription, 'VALIDATION');
  const path = `/subscriptions/${identifier}`;
  return write(client, call, operation, 'PUT', `${path}/${action}`, {}, emptySubscription, success, subscription,
    value => value.id === identifier && states.includes(value.state), { readBack: path, rejectOtherState: true });
}

async function write<Output>(client: RecurlyClient, call: Call, operation: string, method: string, path: string,
  payload: JSONRecord | undefined, empty: Output, success: string, decode: (value: unknown) => Output,
  matches: (value: Output) => boolean, confirmation?: { readBack: string; rejectOtherState?: boolean }): Promise<MutationAttempt<Output>> {
  let response = await client.request(call, method, path, payload);
  const requestError = requestFailure(operation, response, empty);
  if (requestError) return requestError;
  const refused = definiteRefusal(response);
  const isConfirmation = confirmation !== undefined && response.status === 422 && refused;
  if (isConfirmation) {
    response = await client.request(call, 'GET', confirmation.readBack);
    if (response.error || response.status === 408 || response.status === 429 || response.status >= 500) {
      return writeRetry(operation, 'AVAILABILITY', response.retryAfterMs);
    }
    if (response.status !== 200) return writeRetry(operation, 'AVAILABILITY');
  } else {
    if (response.status !== 200 && !(method === 'POST' && response.status === 201)) {
      return refused ? writeBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION')
        : writeRetry(operation, 'TRANSPORT');
    }
    if (response.error) return writeRetry(operation, 'TRANSPORT');
  }
  let result: Output;
  try { result = decode(parseBody(response.body)); }
  catch { return writeRetry(operation, 'PROTOCOL'); }
  if (matches(result)) return newMutationBranch(success, result);
  if (isConfirmation && confirmation.rejectOtherState) {
    return writeBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION');
  }
  return writeRetry(operation, 'PROTOCOL');
}

function requestFailure<Output>(operation: string, response: Exchange, empty: Output): MutationAttempt<Output> | undefined {
  if (response.error === 'credential') return writeBranch(operation, 'defect', empty, 'AUTHENTICATION');
  if (response.error === 'request') return writeRetry(operation, 'TRANSPORT');
  if (response.status === 429) return writeRetry(operation, 'RATE_LIMIT', response.retryAfterMs);
  if (response.status === 408 || response.status >= 500) return writeRetry(operation, 'AVAILABILITY', response.retryAfterMs);
  return undefined;
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function definiteRefusal(response: Exchange): boolean {
  if (!refusalStatuses.has(response.status)) return false;
  try {
    const error = record(record(parseBody(response.body)).error);
    return !!(text(error, 'type').trim() && text(error, 'message').trim());
  } catch {
    return false;
  }
}

function decodePage<Item>(value: unknown, decode: (value: unknown) => Item): { items: Item[]; hasMore: boolean } {
  const page = record(value);
  const hasMore = page.has_more ?? false;
  if (page.object !== 'list' || !Array.isArray(page.data) || typeof hasMore !== 'boolean') {
    throw new TypeError('invalid Recurly list');
  }
  return { items: page.data.map(decode), hasMore };
}

function invoice(value: unknown): InvoiceSummary {
  const item = record(value);
  return { id: identifier(item), state: requiredText(item, 'state') };
}

function subscription(value: unknown): SubscriptionSummary {
  const item = record(value);
  return { id: identifier(item), state: requiredText(item, 'state') };
}

function plan(value: unknown): PlanSummary {
  const item = record(value);
  return { id: identifier(item), code: requiredText(item, 'code'), name: requiredText(item, 'name') };
}

function planMatches(plan: PlanSummary, requested: string): boolean {
  return requested.startsWith('code-') ? plan.code === requested.slice(5) : plan.id === requested;
}

function account(value: unknown): AccountIdentity {
  const item = record(value);
  return { id: identifier(item), code: identifier(item, 'code') };
}

function accountMatching(value: unknown, requested: string): AccountIdentity {
  const result = account(value);
  const matches = requested.startsWith('code-') ? result.code === requested.slice(5) : result.id === requested;
  if (!matches) throw new TypeError('account identity does not match request');
  return result;
}

function accountTimeZone(value: unknown, requested: string): AccountTimeZone {
  return { ...accountMatching(value, requested), timeZone: requiredText(record(value), 'preferred_time_zone') };
}

function accountLifecycle(value: unknown, requested: string): AccountLifecycle {
  return { ...accountMatching(value, requested), state: requiredText(record(value), 'state') };
}

function parseBody(body: Uint8Array): unknown {
  return JSON.parse(Buffer.from(body).toString('utf8'));
}

function record(value: unknown): JSONRecord {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) throw new TypeError('expected a Recurly object');
  return value as JSONRecord;
}

function identifier(value: JSONRecord, field = 'id'): string {
  const item = value[field];
  if (!isValidAccountID(item)) throw new TypeError('invalid resource ID');
  return item;
}

function requiredText(value: JSONRecord, field: string): string {
  const item = text(value, field);
  if (!item) throw new TypeError('required text missing');
  return item;
}

function text(value: JSONRecord, field: string): string {
  const item = value[field] ?? '';
  if (typeof item !== 'string') throw new TypeError('invalid text');
  return item;
}

function derivedCode(prefix: string, call: Call): string | undefined {
  const code = prefix + '_' + (call.idempotencyKey ?? '').replaceAll('-', '');
  return Buffer.byteLength(code) >= 34 && Buffer.byteLength(code) <= 50 ? code : undefined;
}

function validName(value: string): boolean { return !!value.trim() && Buffer.byteLength(value) <= 255; }

function positiveInterval(value: CreatePlanInput['intervalLength']): boolean {
  try {
    const interval = decodeSignedInteger(value);
    return BigInt(typeof interval === 'number' ? interval : interval.rawJSON) >= 1n;
  } catch { return false; }
}

function validTimeZone(value: string): boolean {
  if (!value || value.includes('..') || /^[+-]/.test(value)) return false;
  if (value === 'Local') return true;
  try { new Intl.DateTimeFormat('en-US', { timeZone: value }); return true; }
  catch { return false; }
}

function failure(operation: string, kind: Failure['kind']): Failure {
  return { provider: 'recurly', operation, kind, message: `Recurly ${operation} failed with ${kind}` };
}
function queryBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind']): QueryAttempt<Output> {
  return newQueryBranch(branch, empty, {}, failure(operation, kind));
}
function writeBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind']): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, failure(operation, kind));
}
function writeRetry<Output>(operation: string, kind: Failure['kind'], delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind), delay);
}
