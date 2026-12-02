// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import {
  decodePaymentLink, isObject, isValidPaymentLinkID,
  type AdyenClient, type Exchange,
} from './client.js';
import {
  LookupCardBrandsByBINDefinition,
  CapturePaymentDefinition,
  CancelPaymentDefinition,
  RefundPaymentDefinition,
  ReversePaymentDefinition,
  UpdateAuthorisedAmountDefinition,
  ListPaymentMethodsDefinition,
  CreatePaymentLinkDefinition,
  ExpirePaymentLinkDefinition,
} from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens, type SignedInteger } from './generated/models.js';
import type {
  CardBrands,
  CreatePaymentLinkInput,
  CreatedPaymentLink,
  ExpirePaymentLinkInput,
  ListPaymentMethodsInput,
  LookupCardBrandsByBINInput,
  PaymentLinkStatus,
  PaymentMethodPage,
  PaymentModificationInput,
  PaymentModificationReceipt,
  PaymentReferenceModificationInput,
} from './generated/models.js';


/** Look up the supported schemes for a six-digit issuer BIN. */
export class LookupCardBrandsByBINOperation implements Query<LookupCardBrandsByBINInput, CardBrands> {
  /** Bind the authenticated client. */
  constructor(private readonly client: AdyenClient) {}

  /** Return the generated operation contract. */
  definition(): QueryDefinition { return LookupCardBrandsByBINDefinition; }
  /** Look up the supported schemes for a six-digit issuer BIN. */
  invoke(call: Call, input: LookupCardBrandsByBINInput): Promise<QueryAttempt<CardBrands>> {
    return lookupCardBrandsByBIN(this.client, call, input);
  }
}

/** Request capture of an authorized payment. */
export class CapturePaymentOperation implements Mutation<PaymentModificationInput, PaymentModificationReceipt> {
  /** Bind the authenticated client. */
  constructor(private readonly client: AdyenClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return CapturePaymentDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Request capture of an authorized payment. */
  invoke(call: Call, input: PaymentModificationInput): Promise<MutationAttempt<PaymentModificationReceipt>> {
    return capturePayment(this.client, call, input);
  }
}

/** Request cancellation of an authorized payment. */
export class CancelPaymentOperation implements Mutation<PaymentReferenceModificationInput, PaymentModificationReceipt> {
  /** Bind the authenticated client. */
  constructor(private readonly client: AdyenClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return CancelPaymentDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Request cancellation of an authorized payment. */
  invoke(call: Call, input: PaymentReferenceModificationInput): Promise<MutationAttempt<PaymentModificationReceipt>> {
    return cancelPayment(this.client, call, input);
  }
}

/** Request a refund for a captured payment. */
export class RefundPaymentOperation implements Mutation<PaymentModificationInput, PaymentModificationReceipt> {
  /** Bind the authenticated client. */
  constructor(private readonly client: AdyenClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return RefundPaymentDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Request a refund for a captured payment. */
  invoke(call: Call, input: PaymentModificationInput): Promise<MutationAttempt<PaymentModificationReceipt>> {
    return refundPayment(this.client, call, input);
  }
}

/** Request reversal of a payment. */
export class ReversePaymentOperation implements Mutation<PaymentReferenceModificationInput, PaymentModificationReceipt> {
  /** Bind the authenticated client. */
  constructor(private readonly client: AdyenClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return ReversePaymentDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Request reversal of a payment. */
  invoke(call: Call, input: PaymentReferenceModificationInput): Promise<MutationAttempt<PaymentModificationReceipt>> {
    return reversePayment(this.client, call, input);
  }
}

/** Set the new amount of an authorized payment. */
export class UpdateAuthorisedAmountOperation implements Mutation<PaymentModificationInput, PaymentModificationReceipt> {
  /** Bind the authenticated client. */
  constructor(private readonly client: AdyenClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return UpdateAuthorisedAmountDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Set the new amount of an authorized payment. */
  invoke(call: Call, input: PaymentModificationInput): Promise<MutationAttempt<PaymentModificationReceipt>> {
    return updateAuthorisedAmount(this.client, call, input);
  }
}

/** List the methods available for a proposed payment. */
export class ListPaymentMethodsOperation implements Query<ListPaymentMethodsInput, PaymentMethodPage> {
  /** Bind the authenticated client. */
  constructor(private readonly client: AdyenClient) {}

  /** Return the generated operation contract. */
  definition(): QueryDefinition { return ListPaymentMethodsDefinition; }
  /** List the methods available for a proposed payment. */
  invoke(call: Call, input: ListPaymentMethodsInput): Promise<QueryAttempt<PaymentMethodPage>> {
    return listPaymentMethods(this.client, call, input);
  }
}

/** Create a hosted Adyen payment link. */
export class CreatePaymentLinkOperation implements Mutation<CreatePaymentLinkInput, CreatedPaymentLink> {
  /** Bind the authenticated client. */
  constructor(private readonly client: AdyenClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return CreatePaymentLinkDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Create a hosted Adyen payment link. */
  invoke(call: Call, input: CreatePaymentLinkInput): Promise<MutationAttempt<CreatedPaymentLink>> {
    return createPaymentLink(this.client, call, input);
  }
}

/** Set an existing payment link to expired. */
export class ExpirePaymentLinkOperation implements Mutation<ExpirePaymentLinkInput, PaymentLinkStatus> {
  /** Bind the authenticated client. */
  constructor(private readonly client: AdyenClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return ExpirePaymentLinkDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Set an existing payment link to expired. */
  invoke(call: Call, input: ExpirePaymentLinkInput): Promise<MutationAttempt<PaymentLinkStatus>> {
    return expirePaymentLink(this.client, call, input);
  }
}

const pspReference = /^[A-Za-z0-9]{16,64}$/;
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const emptyLink = (): PaymentLinkStatus => ({ id: '', status: '', currencyCode: '' });
const emptyModification = (): PaymentModificationReceipt => ({
  paymentPspReference: '', modificationPspReference: '', status: '',
});

async function lookupCardBrandsByBIN(
  client: AdyenClient, call: Call, input: LookupCardBrandsByBINInput,
): Promise<QueryAttempt<CardBrands>> {
  const operation = 'lookupCardBrandsByBIN';
  const empty: CardBrands = { brands: [] };
  if (!merchant(input.merchantAccount) || !/^[0-9]{6}$/.test(input.issuerBin) || !country(input.countryCode)) {
    return queryBranch(operation, 'defect', empty, 'VALIDATION');
  }
  return query(client, call, operation, '/cardDetails', {
    merchantAccount: input.merchantAccount, cardNumber: input.issuerBin,
    ...(input.countryCode ? { countryCode: input.countryCode } : {}),
  }, 'found', empty, cardBrands);
}

async function listPaymentMethods(
  client: AdyenClient, call: Call, input: ListPaymentMethodsInput,
): Promise<QueryAttempt<PaymentMethodPage>> {
  const operation = 'listPaymentMethods';
  const empty: PaymentMethodPage = { methods: [] };
  const amount = money(input.currencyCode, input.amountMinorUnits);
  if (!merchant(input.merchantAccount) || !amount || !country(input.countryCode)) {
    return queryBranch(operation, 'defect', empty, 'VALIDATION');
  }
  return query(client, call, operation, '/paymentMethods',
    checkoutPayload(input.merchantAccount, amount, input.countryCode), 'listed', empty, paymentMethods);
}

async function query<Output>(
  client: AdyenClient, call: Call, operation: string, path: string, payload: object,
  branch: string, empty: Output, decode: (body: Uint8Array) => Output | undefined,
): Promise<QueryAttempt<Output>> {
  const response = await client.exchange(call, 'POST', path, payload);
  if (response.error === 'credential') return queryBranch(operation, 'defect', empty, 'AUTHENTICATION');
  const kind = temporaryFailure(response);
  if (kind) return newQueryRetry(failure(operation, kind), response.retryAfterMs);
  if (response.status !== 200) return queryBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION');
  if (response.error === 'tooLarge') return queryBranch(operation, 'invalidResponse', empty, 'RESPONSE_TOO_LARGE');
  if (response.error) return newQueryRetry(failure(operation, 'TRANSPORT'));
  const output = decode(response.body);
  return output ? newQueryBranch(branch, output) : queryBranch(operation, 'invalidResponse', empty, 'PROTOCOL');
}

async function createPaymentLink(
  client: AdyenClient, call: Call, input: CreatePaymentLinkInput,
): Promise<MutationAttempt<CreatedPaymentLink>> {
  const operation = 'createPaymentLink';
  const empty: CreatedPaymentLink = { ...emptyLink(), amountMinorUnits: 0, url: '' };
  const amount = money(input.currencyCode, input.amountMinorUnits);
  if (!merchant(input.merchantAccount) || !input.reference || !boundedText(input.reference, 80) ||
      !amount || !country(input.countryCode) || !validIdempotencyKey(call)) {
    return mutationBranch(operation, 'defect', empty, 'VALIDATION');
  }
  const response = await client.exchange(call, 'POST', '/paymentLinks', {
    ...checkoutPayload(input.merchantAccount, amount, input.countryCode), reference: input.reference,
  }, true);
  return write(call, operation, response, 201, 'created', empty, body => {
    const document = preciseDocument(body);
    if (!document || !isObject(document.amount) || !isValidPaymentLinkID(document.id) ||
        document.status !== 'active' || document.amount.currency !== amount.currency || !hostedURL(document.url)) return undefined;
    const confirmedAmount = money(document.amount.currency, document.amount.value);
    if (!confirmedAmount || integerValue(confirmedAmount.value) !== integerValue(amount.value)) return undefined;
    return {
      value: {
        id: document.id, status: 'active', currencyCode: amount.currency,
        amountMinorUnits: confirmedAmount.value, url: document.url,
      },
      providerId: document.id,
    };
  }, { classifiesSize: true });
}

async function expirePaymentLink(
  client: AdyenClient, call: Call, input: ExpirePaymentLinkInput,
): Promise<MutationAttempt<PaymentLinkStatus>> {
  const operation = 'expirePaymentLink';
  const id = input.paymentLinkId;
  if (!isValidPaymentLinkID(id)) return mutationBranch(operation, 'defect', emptyLink(), 'VALIDATION');
  const response = await client.exchange(call, 'PATCH', '/paymentLinks/' + id, { status: 'expired' });
  return write(call, operation, response, 200, 'expired', emptyLink(), body => {
    const value = decodePaymentLink(body, id);
    return value?.status === 'expired' ? { value, providerId: id } : undefined;
  }, { handlesNotFound: true, classifiesSize: true });
}

async function capturePayment(client: AdyenClient, call: Call, input: PaymentModificationInput) {
  return modify(client, call, 'capturePayment', 'captures', input, true);
}

async function cancelPayment(client: AdyenClient, call: Call, input: PaymentReferenceModificationInput) {
  return modify(client, call, 'cancelPayment', 'cancels', input, false);
}

async function refundPayment(client: AdyenClient, call: Call, input: PaymentModificationInput) {
  return modify(client, call, 'refundPayment', 'refunds', input, true);
}

async function reversePayment(client: AdyenClient, call: Call, input: PaymentReferenceModificationInput) {
  return modify(client, call, 'reversePayment', 'reversals', input, false);
}

async function updateAuthorisedAmount(client: AdyenClient, call: Call, input: PaymentModificationInput) {
  return modify(client, call, 'updateAuthorisedAmount', 'amountUpdates', input, true);
}

async function modify(
  client: AdyenClient, call: Call, operation: string, route: string,
  input: PaymentModificationInput | PaymentReferenceModificationInput, requiresAmount: boolean,
): Promise<MutationAttempt<PaymentModificationReceipt>> {
  const empty = emptyModification();
  const amount = 'currencyCode' in input && 'amountMinorUnits' in input
    ? money(input.currencyCode, input.amountMinorUnits) : undefined;
  if (!merchant(input.merchantAccount) || !pspReference.test(input.paymentPspReference) ||
      !boundedText(input.reference ?? '', 80) || !validIdempotencyKey(call) || (requiresAmount && !amount)) {
    return mutationBranch(operation, 'defect', empty, 'VALIDATION');
  }
  const response = await client.exchange(call, 'POST', `/payments/${input.paymentPspReference}/${route}`, {
    merchantAccount: input.merchantAccount, ...(input.reference ? { reference: input.reference } : {}),
    ...(requiresAmount ? { amount } : {}),
  }, true);
  return write(call, operation, response, 201, 'received', empty, body => {
    const result = parseJSON(body);
    if (!isObject(result) || result.merchantAccount !== input.merchantAccount ||
        result.paymentPspReference !== input.paymentPspReference || typeof result.pspReference !== 'string' ||
        !pspReference.test(result.pspReference) || result.status !== 'received') return undefined;
    return {
      value: {
        paymentPspReference: result.paymentPspReference, modificationPspReference: result.pspReference, status: 'received',
      },
      providerId: result.pspReference,
    };
  });
}

function write<Output>(
  call: Call, operation: string, response: Exchange, successStatus: number, branch: string, empty: Output,
  decode: (body: Uint8Array) => { value: Output; providerId: string } | undefined,
  policy: { handlesNotFound?: boolean; classifiesSize?: boolean } = {},
): MutationAttempt<Output> {
  const isFirstAttempt = (call.context?.attempt ?? 1) === 1;
  if (response.error === 'credential') {
    return isFirstAttempt ? mutationBranch(operation, 'defect', empty, 'AUTHENTICATION') : retry(operation, 'AUTHENTICATION');
  }
  const kind = temporaryFailure(response);
  if (kind) return retry(operation, kind, response.retryAfterMs);
  if (response.status !== successStatus) {
    if (isFirstAttempt && definiteRefusal(response)) {
      return response.status === 404 && policy.handlesNotFound
        ? mutationBranch(operation, 'notFound', empty, 'NOT_FOUND')
        : mutationBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION');
    }
    return retry(operation, 'TRANSPORT');
  }
  if (response.error === 'tooLarge' && policy.classifiesSize) return retry(operation, 'RESPONSE_TOO_LARGE');
  if (response.error) return retry(operation, 'TRANSPORT');
  const result = decode(response.body);
  if (!result) return retry(operation, 'PROTOCOL');
  return newMutationBranch(branch, result.value, {
    callId: call.id, provider: 'adyen', providerObjectId: result.providerId, observedAt: new Date().toISOString(),
    ...(call.idempotencyKey ? { idempotencyKey: call.idempotencyKey } : {}),
  });
}

function definiteRefusal(response: Exchange): boolean {
  if (response.error || !refusalStatuses.has(response.status)) return false;
  const doc = parseJSON(response.body);
  return isObject(doc) && doc.status === response.status && typeof doc.errorCode === 'string' && Boolean(doc.errorCode) &&
    (doc.id == null || doc.id === '') && (doc.pspReference == null || doc.pspReference === '');
}

function cardBrands(body: Uint8Array): CardBrands | undefined {
  const doc = parseJSON(body);
  if (!isObject(doc) || !Array.isArray(doc.brands)) return undefined;
  const brands: NonNullable<CardBrands['brands']> = [];
  for (const entry of doc.brands as unknown[]) {
    if (!isObject(entry) || typeof entry.type !== 'string' || !entry.type ||
        Buffer.byteLength(entry.type) > 64 || /[\r\n]/.test(entry.type)) return undefined;
    const supported = entry.supported ?? false;
    if (typeof supported !== 'boolean') return undefined;
    brands.push({ type: entry.type, supported });
  }
  return { brands };
}

function paymentMethods(body: Uint8Array): PaymentMethodPage | undefined {
  const doc = parseJSON(body);
  if (!isObject(doc) || !Array.isArray(doc.paymentMethods) || doc.paymentMethods.length > 500) return undefined;
  const methods: NonNullable<PaymentMethodPage['methods']> = [];
  for (const entry of doc.paymentMethods as unknown[]) {
    if (!isObject(entry) || typeof entry.type !== 'string' || !entry.type ||
        typeof entry.name !== 'string' || !entry.name) return undefined;
    methods.push({ type: entry.type, name: entry.name });
  }
  return { methods };
}

function preciseDocument(body: Uint8Array): Record<string, unknown> | undefined {
  try {
    const document = parseJSONNumberTokens(Buffer.from(body).toString('utf8'));
    return isObject(document) ? document : undefined;
  } catch {
    return undefined;
  }
}

function parseJSON(body: Uint8Array): unknown {
  try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; }
}

interface Amount {
  currency: string;
  value: SignedInteger;
}

function money(currency: unknown, value: unknown): Amount | undefined {
  if (typeof currency !== 'string' || !/^[A-Z]{3}$/.test(currency)) return undefined;
  try {
    const amount = decodeSignedInteger(value);
    return integerValue(amount) > 0n ? { currency, value: amount } : undefined;
  } catch {
    return undefined;
  }
}

function integerValue(value: SignedInteger): bigint {
  return BigInt(typeof value === 'number' ? value : value.rawJSON);
}

function checkoutPayload(merchantAccount: string, amount: Amount, countryCode?: string | undefined) {
  return { merchantAccount, amount, ...(countryCode ? { countryCode } : {}) };
}

function hostedURL(value: unknown): value is string {
  if (typeof value !== 'string' || !/^https:\/\//i.test(value) || /[\p{Cc}\s]/u.test(value)) return false;
  try {
    const url = new URL(value);
    return url.protocol === 'https:' && Boolean(url.hostname) && !url.username && !url.password && !url.hash;
  } catch {
    return false;
  }
}

function merchant(value: string): boolean {
  return Boolean(value) && boundedText(value, 128);
}

function boundedText(value: string, limit: number): boolean {
  return value.trim() === value && Buffer.byteLength(value) <= limit && !/[\r\n\p{Surrogate}]/u.test(value);
}

function country(value: string | undefined): boolean {
  return !value || /^[A-Z]{2}$/.test(value);
}

function validIdempotencyKey(call: Call): boolean {
  return Boolean(call.idempotencyKey) && Buffer.byteLength(call.idempotencyKey ?? '') <= 64;
}

function temporaryFailure(response: Exchange): Failure['kind'] | undefined {
  if (response.error === 'request') return 'TRANSPORT';
  if (response.status === 429) return 'RATE_LIMIT';
  if (response.status === 408 || response.status >= 500) return 'AVAILABILITY';
  return undefined;
}

function failure(operation: string, kind: Failure['kind']): Failure {
  return { provider: 'adyen', operation, kind, message: `Adyen ${operation}: ${kind.toLowerCase().replaceAll('_', ' ')}` };
}

function queryBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind']): QueryAttempt<Output> {
  return newQueryBranch(branch, empty, {}, failure(operation, kind));
}

function mutationBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind']): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, failure(operation, kind));
}

function retry<Output>(operation: string, kind: Failure['kind'], delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind), delay);
}
