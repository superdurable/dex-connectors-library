// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { newFence } from '@superdurable/connectors-sdk/singledispatch';
import { isValidTransferID, type Exchange, type WiseClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';

type RecordValue = Record<string, unknown>;
type NumericToken = Readonly<{ rawJSON: string }>;
const nativeJSON = JSON as typeof JSON & { rawJSON(source: string): NumericToken; isRawJSON(value: unknown): value is NumericToken };
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const balanceTypes = ['STANDARD', 'SAVINGS'];
const quoteAmount = /^(?:[1-9][0-9]*(?:\.[0-9]{1,8})?|0\.[0-9]{0,7}[1-9])(?![\s\S])/;
const emptyBalance: models.BalanceSummary = { id: '', currency: '', type: '', availableAmount: 0 };
const emptyQuote: models.QuoteSummary = { id: '', sourceCurrency: '', targetCurrency: '' };
const emptyTransfer: models.TransferStatus = { id: '', status: '', sourceCurrency: '' };

abstract class WiseQuery {
  protected abstract readonly contract: QueryDefinition;
  /** Bind the authenticated Wise client. */
  constructor(protected readonly client: WiseClient) {}
  /** Return the generated operation contract. */
  definition(): QueryDefinition { return this.contract; }
}

abstract class WiseMutation {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the authenticated Wise client. */
  constructor(protected readonly client: WiseClient) {}
  /** Return the generated operation contract. */
  definition(): MutationDefinition { return this.contract; }
  /** Return the stable Call ID for one logical mutation. */
  idempotencyKey(callID: string): string { return callID; }
}

/** List accessible profile IDs and types without personal details. */
export class ListProfilesOperation extends WiseQuery implements Query<models.ListProfilesInput, models.ProfilesOutput> {
  protected readonly contract = definitions.ListProfilesDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.ListProfilesInput): Promise<QueryAttempt<models.ProfilesOutput>> {
    const path = isCount(input.maxProfiles) ? '/profiles' : undefined;
    return read(this.client, call, path, 'listed', { profiles: [] }, value => ({ profiles: array(value).map(profile).slice(0, input.maxProfiles) }));
  }
}

/** Get a profile ID and type without personal details. */
export class GetProfileOperation extends WiseQuery implements Query<models.GetProfileInput, models.ProfileSummary> {
  protected readonly contract = definitions.GetProfileDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.GetProfileInput): Promise<QueryAttempt<models.ProfileSummary>> {
    const path = isValidTransferID(input.profileId) ? `/profiles/${input.profileId}` : undefined;
    return read(this.client, call, path, 'found', { id: '', type: '' }, profile);
  }
}

/** Get one balance without bank account details. */
export class GetBalanceOperation extends WiseQuery implements Query<models.GetBalanceInput, models.BalanceSummary> {
  protected readonly contract = definitions.GetBalanceDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.GetBalanceInput): Promise<QueryAttempt<models.BalanceSummary>> {
    const path = isValidTransferID(input.profileId) && isValidTransferID(input.balanceId) ? `/profiles/${input.profileId}/balances/${input.balanceId}` : undefined;
    return read(this.client, call, path, 'found', emptyBalance, balance);
  }
}

/** Open a standard or savings balance with Wise idempotency. */
export class CreateBalanceOperation extends WiseMutation implements Mutation<models.CreateBalanceInput, models.BalanceSummary> {
  protected readonly contract = definitions.CreateBalanceDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.CreateBalanceInput): Promise<MutationAttempt<models.BalanceSummary>> {
    const key = call.idempotencyKey ?? '';
    const name = input.name ?? '';
    if (!isValidTransferID(input.profileId) || !isCurrency(input.currency) || !balanceTypes.includes(input.type) ||
        (input.type === 'SAVINGS' && !name.trim()) || (input.type === 'STANDARD' && name !== '') ||
        !byteLimit(name, 100) || !isUUID(key)) return invalidInput(call, emptyBalance);
    const payload = { currency: input.currency, type: input.type, ...(name ? { name } : {}) };
    const result = await this.client.request(call, 'POST', `/profiles/${input.profileId}/balances`,
      JSON.stringify(payload), { 'X-idempotence-uuid': key });
    return decodeWrite(call, result, emptyBalance, 'created', value => {
      const output = balance(value);
      return confirmed(output, output.currency === input.currency && output.type === input.type);
    });
  }
}

/** List balance IDs, currencies, types, and available amounts. */
export class ListBalancesOperation extends WiseQuery implements Query<models.ListBalancesInput, models.BalancesOutput> {
  protected readonly contract = definitions.ListBalancesDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.ListBalancesInput): Promise<QueryAttempt<models.BalancesOutput>> {
    const path = isValidTransferID(input.profileId) && [...balanceTypes, "STANDARD,SAVINGS"].includes(input.types) ? `/profiles/${input.profileId}/balances?${new URLSearchParams({ types: input.types })}` : undefined;
    return read(this.client, call, path, 'listed', { balances: [] }, value => ({ balances: array(value).map(balance) }));
  }
}

/** List currencies available for Wise balance accounts. */
export class ListAvailableBalanceCurrenciesOperation extends WiseQuery implements Query<models.ListPayinCurrenciesInput, models.PayinCurrenciesOutput> {
  protected readonly contract = definitions.ListAvailableBalanceCurrenciesDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.ListPayinCurrenciesInput): Promise<QueryAttempt<models.PayinCurrenciesOutput>> {
    const path = isValidTransferID(input.profileId) ? `/borderless-accounts-configuration/profiles/${input.profileId}/available-currencies` : undefined;
    return read(this.client, call, path, 'listed', { currencies: [] }, currencies);
  }
}

/** List balance currencies with bank account details support. */
export class ListPayinCurrenciesOperation extends WiseQuery implements Query<models.ListPayinCurrenciesInput, models.PayinCurrenciesOutput> {
  protected readonly contract = definitions.ListPayinCurrenciesDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.ListPayinCurrenciesInput): Promise<QueryAttempt<models.PayinCurrenciesOutput>> {
    const path = isValidTransferID(input.profileId) ? `/borderless-accounts-configuration/profiles/${input.profileId}/payin-currencies` : undefined;
    return read(this.client, call, path, 'listed', { currencies: [] }, currencies);
  }
}

/** List recipient IDs and currencies without bank details. */
export class ListRecipientsOperation extends WiseQuery implements Query<models.ListRecipientsInput, models.RecipientsOutput> {
  protected readonly contract = definitions.ListRecipientsDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.ListRecipientsInput): Promise<QueryAttempt<models.RecipientsOutput>> {
    const path = isValidTransferID(input.profileId) && isCount(input.size) ? `/accounts?${new URLSearchParams({ profileId: input.profileId, size: String(input.size) })}` : undefined;
    return read(this.client, call, path, 'listed', { recipients: [] }, value => ({ recipients: array(value).map(recipient) }));
  }
}

/** Get the current rates for a currency pair. */
export class GetExchangeRatesOperation extends WiseQuery implements Query<models.GetExchangeRatesInput, models.ExchangeRatesOutput> {
  protected readonly contract = definitions.GetExchangeRatesDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.GetExchangeRatesInput): Promise<QueryAttempt<models.ExchangeRatesOutput>> {
    const path = validPair(input.source, input.target) ? `/rates?${new URLSearchParams({ source: input.source, target: input.target })}` : undefined;
    return read(this.client, call, path, 'listed', { rates: [] }, value => ({ rates: array(value).map(rate) }));
  }
}

/** Create a profile quote for one currency pair and amount. */
export class CreateQuoteOperation extends WiseMutation implements Mutation<models.CreateQuoteInput, models.QuoteSummary> {
  protected readonly contract = definitions.CreateQuoteDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.CreateQuoteInput): Promise<MutationAttempt<models.QuoteSummary>> {
    return createQuote(this.client, call, input);
  }
}

/** Get an authenticated quote without account details. */
export class GetQuoteOperation extends WiseQuery implements Query<models.GetQuoteInput, models.QuoteSummary> {
  protected readonly contract = definitions.GetQuoteDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.GetQuoteInput): Promise<QueryAttempt<models.QuoteSummary>> {
    const path = isValidTransferID(input.profileId) && isUUID(input.quoteId) ? `/profiles/${input.profileId}/quotes/${input.quoteId}` : undefined;
    return read(this.client, call, path, 'found', emptyQuote, quote);
  }
}

/** Create an unfunded transfer using a stable customer transaction ID. */
export class CreateTransferOperation extends WiseMutation implements Mutation<models.CreateTransferInput, models.TransferStatus> {
  protected readonly contract = definitions.CreateTransferDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.CreateTransferInput): Promise<MutationAttempt<models.TransferStatus>> {
    const key = call.idempotencyKey ?? '';
    const reference = input.reference ?? '';
    const transferPurpose = input.transferPurpose ?? '';
    if (!isUUID(input.quoteId) || !isValidTransferID(input.recipientId) || !isUUID(key) ||
        !byteLimit(reference, 200) || !byteLimit(transferPurpose, 100)) return invalidInput(call, emptyTransfer);
    const details = { ...(reference ? { reference } : {}), ...(transferPurpose ? { transferPurpose } : {}) };
    const payload = { quoteUuid: input.quoteId, targetAccount: Number(input.recipientId), customerTransactionId: key,
      ...(reference || transferPurpose ? { details } : {}) };
    const result = await this.client.request(call, 'POST', '/transfers', JSON.stringify(payload));
    return decodeWrite(call, result, emptyTransfer, 'created', transfer);
  }
}

/** Cancel an unfunded transfer when Wise permits cancellation. */
export class CancelTransferOperation extends WiseMutation implements Mutation<models.CancelTransferInput, models.TransferStatus> {
  protected readonly contract = definitions.CancelTransferDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.CancelTransferInput): Promise<MutationAttempt<models.TransferStatus>> {
    if (!isValidTransferID(input.transferId)) return invalidInput(call, emptyTransfer);
    const path = `/transfers/${input.transferId}`;
    const result = await this.client.request(call, 'PUT', path + '/cancel');
    const parse = (value: unknown) => transfer(value, input.transferId, true);
    if (result.status === 409 && (!result.error || result.error === 'tooLarge')) {
      const readback = await this.client.request(call, 'GET', path);
      if (!readback.error && readback.status === 200) {
        try { return newMutationBranch('cancelled', parse(providerJSON(readback.body))); }
        catch { return mutationRetry(call, 'CONFLICT', 'Wise cancellation could not be confirmed'); }
      }
      return mutationRetry(call, 'CONFLICT', 'Wise cancellation could not be confirmed');
    }
    return decodeWrite(call, result, emptyTransfer, 'cancelled', parse);
  }
}

function providerJSON(body: Uint8Array): unknown {
  return JSON.parse(new TextDecoder().decode(body), (_key, value: unknown, context?: { source?: string }) =>
    typeof value === 'number' && context?.source !== undefined ? nativeJSON.rawJSON(context.source) : value) as unknown;
}

function object(value: unknown): RecordValue {
  if (typeof value !== 'object' || value === null || Array.isArray(value) || nativeJSON.isRawJSON(value))
    throw new TypeError('Wise object is missing');
  return value as RecordValue;
}

function array(value: unknown): unknown[] {
  if (!Array.isArray(value)) throw new TypeError('Wise list is missing');
  return value as unknown[];
}

function text(value: unknown): string {
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('Wise text field is invalid');
  return value;
}

function numericID(value: unknown): string {
  if (!nativeJSON.isRawJSON(value) || !/^[1-9][0-9]{0,18}$/.test(value.rawJSON) || BigInt(value.rawJSON) >= 1n << 63n)
    throw new TypeError('Wise numeric ID is invalid');
  return value.rawJSON;
}

function number(value: unknown): number {
  if (value == null) return 0;
  if (!nativeJSON.isRawJSON(value)) throw new TypeError('Wise numeric field is invalid');
  const numeric = Number(value.rawJSON);
  if (!Number.isFinite(numeric)) throw new TypeError('Wise numeric field is out of range');
  return numeric;
}

function isCurrency(value: string): boolean {
  return value.length === 3 && /^[A-Z]{3}$/.test(value);
}

function validPair(source: string, target: string): boolean {
  return source !== target && isCurrency(source) && isCurrency(target);
}

function isUUID(value: string): boolean {
  return value.length === 36 && /^[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}$/.test(value);
}

function isCount(value: number): boolean {
  return Number.isInteger(value) && value >= 1 && value <= 100;
}

function byteLimit(value: string, maxBytes: number): boolean {
  return new TextEncoder().encode(value).length <= maxBytes;
}

function currency(value: unknown): string {
  const code = text(value);
  if (!isCurrency(code)) throw new TypeError('Wise currency is invalid');
  return code;
}

function currencies(value: unknown): models.PayinCurrenciesOutput {
  return { currencies: array(value).map(currency) };
}

function profile(value: unknown): models.ProfileSummary {
  const record = object(value);
  const type = text(record.type);
  if (!type.trim()) throw new TypeError('Wise profile type is missing');
  return { id: numericID(record.id), type };
}

function balance(value: unknown): models.BalanceSummary {
  const record = object(value);
  const type = text(record.type);
  const availableAmount = record.amount == null ? 0 : number(object(record.amount).value);
  if (!balanceTypes.includes(type) || availableAmount < 0) throw new TypeError('Wise balance fields are invalid');
  return { id: numericID(record.id), currency: currency(record.currency), type, availableAmount };
}

function recipient(value: unknown): models.RecipientSummary {
  const record = object(value);
  if (record.active != null && typeof record.active !== 'boolean') throw new TypeError('Wise recipient active flag is invalid');
  return { id: numericID(record.id), currency: currency(record.currency), active: record.active === true };
}

function rate(value: unknown): models.ExchangeRate {
  const record = object(value);
  const rate = number(record.rate), time = text(record.time);
  if (rate <= 0 || !time.trim()) throw new TypeError('Wise rate or timestamp is invalid');
  return { source: currency(record.source), target: currency(record.target), rate, time };
}

function quote(value: unknown): models.QuoteSummary {
  const record = object(value);
  const id = text(record.id);
  if (!isUUID(id)) throw new TypeError('Wise quote ID is invalid');
  return { id, sourceCurrency: currency(record.sourceCurrency), targetCurrency: currency(record.targetCurrency) };
}

function transfer(value: unknown, expectedID?: string, cancelled = false): models.TransferStatus {
  const record = object(value);
  const id = numericID(record.id), sourceCurrency = text(record.sourceCurrency), status = text(record.status);
  if ((expectedID !== undefined && id !== expectedID) || new TextEncoder().encode(sourceCurrency).length !== 3 ||
      !status.trim() || (cancelled && status !== 'cancelled')) throw new TypeError('Wise transfer fields are invalid');
  return { id, sourceCurrency, status };
}

function failure(call: Call, kind: Failure['kind'], message: string): Failure {
  return { kind, provider: 'wise', operation: call.operation.operationId, message };
}

async function read<T>(client: WiseClient, call: Call, path: string | undefined,
  branch: string, empty: T, parse: (value: unknown) => T): Promise<QueryAttempt<T>> {
  const terminal = (name: string, kind: Failure['kind'], message: string) => newQueryBranch(name, empty, {}, failure(call, kind, message));
  if (path === undefined) return terminal('defect', 'VALIDATION', 'Wise input is invalid');
  const result = await client.request(call, 'GET', path);
  if (result.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Wise credentials are unavailable or invalid');
  if (result.error === 'request') return newQueryRetry(failure(call, 'TRANSPORT', 'Wise request failed'), 0);
  if (result.status === 429) return newQueryRetry(failure(call, 'RATE_LIMIT', 'Wise rate limited the request'), result.retryAfterMs);
  if (result.status === 408 || result.status >= 500)
    return newQueryRetry(failure(call, 'AVAILABILITY', 'Wise is temporarily unavailable'), result.retryAfterMs);
  if (result.status === 404 && branch === 'found') return terminal('notFound', 'NOT_FOUND', 'Wise did not expose the resource');
  if (result.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', 'Wise rejected the request');
  if (result.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Wise response exceeded the limit');
  if (result.error) return newQueryRetry(failure(call, 'TRANSPORT', 'Wise response was interrupted'), 0);
  try { return newQueryBranch(branch, parse(providerJSON(result.body))); }
  catch { return terminal('invalidResponse', 'PROTOCOL', 'Wise returned an invalid resource'); }
}

function definiteRefusal(result: Exchange): boolean {
  if (result.error || !refusalStatuses.has(result.status)) return false;
  try {
    const document = object(providerJSON(result.body));
    if (['id', 'quote', 'balance', 'transfer'].some(field => Object.hasOwn(document, field)) || document.data != null)
      return false;
    const errors = array(document.errors).map(error => {
      const detail = error == null ? {} : object(error);
      return [text(detail.code), text(detail.message)];
    });
    return Boolean(errors[0]?.some(Boolean));
  } catch { return false; }
}

function mutationBranch<T>(call: Call, branch: string, value: T, kind: Failure['kind'], message: string): MutationAttempt<T> {
  return newMutationBranch(branch, value, {}, failure(call, kind, message));
}

function invalidInput<T>(call: Call, empty: T): MutationAttempt<T> {
  return mutationBranch(call, 'defect', empty, 'VALIDATION', 'Wise mutation input is invalid');
}

function mutationRetry<T>(call: Call, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<T> {
  return newMutationRetry(failure(call, kind, message), delay);
}

function mutationFailure<T>(call: Call, result: Exchange, empty: T): MutationAttempt<T> | undefined {
  if (result.error === 'credential')
    return mutationBranch(call, 'defect', empty, 'AUTHENTICATION', 'Wise credentials are unavailable or invalid');
  if (result.error === 'request') return mutationRetry(call, 'TRANSPORT', 'Wise request failed');
  if (result.status === 408 || result.status === 429 || result.status >= 500)
    return mutationRetry(call, result.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Wise is temporarily unavailable', result.retryAfterMs);
  if (result.error && result.error !== 'tooLarge') return mutationRetry(call, 'TRANSPORT', 'Wise response was interrupted');
  return undefined;
}

function decodeWrite<T>(call: Call, result: Exchange, empty: T, branch: 'created' | 'cancelled',
  parse: (value: unknown) => T): MutationAttempt<T> {
  const negativeOutcome = mutationFailure(call, result, empty);
  if (negativeOutcome) return negativeOutcome;
  if (result.status !== 200 && (branch === 'cancelled' || result.status !== 201)) {
    if (!definiteRefusal(result)) return mutationRetry(call, 'AVAILABILITY', 'Wise mutation outcome is unconfirmed');
    if (result.status === 404 && branch === 'cancelled')
      return mutationBranch(call, 'notFound', empty, 'NOT_FOUND', 'Wise did not expose the transfer');
    return mutationBranch(call, 'providerRejected', empty, 'PROVIDER_REJECTION', 'Wise rejected the mutation');
  }
  if (result.error === 'tooLarge') return mutationRetry(call, 'RESPONSE_TOO_LARGE', 'Wise response exceeded the limit');
  try { return newMutationBranch(branch, parse(providerJSON(result.body))); }
  catch { return mutationRetry(call, 'PROTOCOL', 'Wise returned an invalid mutation result'); }
}

function confirmed<T>(value: T, matches: boolean): T {
  if (!matches) throw new TypeError('Wise mutation result does not match its request');
  return value;
}

async function createQuote(client: WiseClient, call: Call, input: models.CreateQuoteInput): Promise<MutationAttempt<models.QuoteSummary>> {
  if (!isValidTransferID(input.profileId) || !validPair(input.sourceCurrency, input.targetCurrency) ||
      (input.amountSide !== 'source' && input.amountSide !== 'target') || !quoteAmount.test(input.amount))
    return invalidInput(call, emptyQuote);

  const retry = (kind: Failure['kind'], delay = 0) => mutationRetry<models.QuoteSummary>(call, kind, 'Wise quote request may be retried', delay);
  const definition = definitions.CreateQuoteDefinition;
  let fence: ReturnType<typeof newFence>;
  try { fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs!, { maxSends: definitionMaxSends(definition) }); }
  catch { return mutationBranch(call, 'defect', emptyQuote, 'LOCAL_DEFECT', 'Wise quote dispatch is invalid'); }
  const decision = await fence.decide();
  if (decision.kind === 'failClosed') return retry('AVAILABILITY');
  if (decision.kind === 'readBackRequired')
    return newMutationUncertain(emptyQuote, failure(call, 'TRANSPORT', 'Wise quote may have been created'));
  const priorSends = decision.priorSendUpperBound ?? 0;
  // Keep the validated decimal token exact on the wire.
  const payload = JSON.stringify({ sourceCurrency: input.sourceCurrency, targetCurrency: input.targetCurrency,
    [input.amountSide + 'Amount']: nativeJSON.rawJSON(input.amount) });
  let result: Exchange;
  try {
    result = await fence.dispatch(signal => client.request(call, 'POST', `/profiles/${input.profileId}/quotes`, payload, undefined, signal));
    if (result.error === 'credential') {
      if (priorSends === 0) await fence.recordNotSent();
      return retry('AUTHENTICATION');
    }
    if (result.status === 429 || result.status === 503) {
      await fence.recordCanResend();
      return retry('AVAILABILITY', result.retryAfterMs);
    }
    if (result.error === 'request' || result.status === 408 || result.status >= 500 || (result.error && !result.status))
      return retry('AVAILABILITY', result.retryAfterMs);
    if (result.status !== 200 && result.status !== 201) {
      if (priorSends || !definiteRefusal(result)) return retry('AVAILABILITY', result.retryAfterMs);
      await fence.recordCanResend();
      return mutationBranch(call, 'providerRejected', emptyQuote, 'PROVIDER_REJECTION', 'Wise rejected quote creation');
    }
  } catch { return retry('AVAILABILITY'); }
  try {
    const output = quote(providerJSON(result.body));
    if (output.sourceCurrency === input.sourceCurrency && output.targetCurrency === input.targetCurrency)
      return newMutationBranch('created', output);
  } catch { return retry('PROTOCOL'); }
  return retry('PROTOCOL');
}
