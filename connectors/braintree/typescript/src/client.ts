// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Buffer } from 'node:buffer';
import { isAbsolute } from 'node:path';
import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { GetTransactionDefinition } from './generated/definitions.js';
import type { Config, Credentials, TransactionProfile, GetTransactionInput } from './generated/models.js';

import { GetDisputeOperation, SearchDisputesOperation, SearchTransactionsOperation, GetCustomerOperation, GetPaymentMethodOperation, GetRefundOperation } from './queries.js';

import { DeleteDisputeEvidenceOperation, ChargePaymentMethodOperation, CaptureTransactionOperation, VoidTransactionOperation, RefundTransactionOperation, DeletePaymentMethodFromVaultOperation, UpdateCustomerOperation, DeleteCustomerOperation } from './mutations.js';

import { AcceptDisputeOperation, CreateDisputeTextEvidenceOperation, CreateDisputeFileEvidenceOperation, FinalizeDisputeOperation, VaultPaymentMethodOperation, UpdateCreditCardCardholderNameOperation, UpdateCreditCardExpirationDateOperation, UpdateCreditCardBillingAddressOperation, CreateCustomerOperation } from './limited.js';

const emptyTransaction = (): TransactionProfile => ({ id: '', status: '' });
const getTransactionGraphQL = 'query GetTransaction($id: ID!) { node(id: $id) { __typename ... on Transaction { id status } } }';
/** Injectable provider sender for tests and local applications. */
export interface BraintreeClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

/** Bounded GraphQL response metadata. @internal */
export interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'tooLarge' | 'interrupted';
}

/** Authenticated Braintree GraphQL client. */
export class BraintreeClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly apiVersion: string;
  private readonly maxResponseBytes: number;
  /** Absolute worker directory for dispute evidence. @internal */
  readonly evidenceDirectory: string;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate provider configuration without contacting Braintree. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: BraintreeClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Braintree configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl ?? 'https://payments.sandbox.braintree-api.com').replace(/\/$/, '');
    this.apiVersion = config.apiVersion ?? '2019-01-01';
    if (!/^\d{4}-\d{2}-\d{2}$/.test(this.apiVersion) || !Number.isFinite(Date.parse(this.apiVersion)) || new Date(this.apiVersion).toISOString().slice(0, 10) !== this.apiVersion) throw new TypeError('Braintree API version must be YYYY-MM-DD');
    this.timeoutMs = config.timeoutMs ?? 15_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Braintree request limits must be positive integers');
    this.evidenceDirectory = config.evidenceDirectory ?? '';
    if (this.evidenceDirectory && !isAbsolute(this.evidenceDirectory)) throw new TypeError('Braintree evidence directory must be absolute');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the getTransaction Query. */ getTransaction(): GetTransactionOperation { return new GetTransactionOperation(this); }

  /** Bind the getDispute Query. */ getDispute(): GetDisputeOperation { return new GetDisputeOperation(this); }
  /** Bind the searchDisputes Query. */ searchDisputes(): SearchDisputesOperation { return new SearchDisputesOperation(this); }
  /** Bind the searchTransactions Query. */ searchTransactions(): SearchTransactionsOperation { return new SearchTransactionsOperation(this); }
  /** Bind the getCustomer Query. */ getCustomer(): GetCustomerOperation { return new GetCustomerOperation(this); }
  /** Bind the getPaymentMethod Query. */ getPaymentMethod(): GetPaymentMethodOperation { return new GetPaymentMethodOperation(this); }
  /** Bind the getRefund Query. */ getRefund(): GetRefundOperation { return new GetRefundOperation(this); }

  /** Bind the deleteDisputeEvidence Mutation. */ deleteDisputeEvidence(): DeleteDisputeEvidenceOperation { return new DeleteDisputeEvidenceOperation(this); }
  /** Bind the chargePaymentMethod Mutation. */ chargePaymentMethod(): ChargePaymentMethodOperation { return new ChargePaymentMethodOperation(this); }
  /** Bind the captureTransaction Mutation. */ captureTransaction(): CaptureTransactionOperation { return new CaptureTransactionOperation(this); }
  /** Bind the voidTransaction Mutation. */ voidTransaction(): VoidTransactionOperation { return new VoidTransactionOperation(this); }
  /** Bind the refundTransaction Mutation. */ refundTransaction(): RefundTransactionOperation { return new RefundTransactionOperation(this); }
  /** Bind the deletePaymentMethodFromVault Mutation. */ deletePaymentMethodFromVault(): DeletePaymentMethodFromVaultOperation { return new DeletePaymentMethodFromVaultOperation(this); }
  /** Bind the updateCustomer Mutation. */ updateCustomer(): UpdateCustomerOperation { return new UpdateCustomerOperation(this); }
  /** Bind the deleteCustomer Mutation. */ deleteCustomer(): DeleteCustomerOperation { return new DeleteCustomerOperation(this); }

  /** Bind the acceptDispute Mutation. */ acceptDispute(): AcceptDisputeOperation { return new AcceptDisputeOperation(this); }
  /** Bind the createDisputeTextEvidence Mutation. */ createDisputeTextEvidence(): CreateDisputeTextEvidenceOperation { return new CreateDisputeTextEvidenceOperation(this); }
  /** Bind the createDisputeFileEvidence Mutation. */ createDisputeFileEvidence(): CreateDisputeFileEvidenceOperation { return new CreateDisputeFileEvidenceOperation(this); }
  /** Bind the finalizeDispute Mutation. */ finalizeDispute(): FinalizeDisputeOperation { return new FinalizeDisputeOperation(this); }
  /** Bind the vaultPaymentMethod Mutation. */ vaultPaymentMethod(): VaultPaymentMethodOperation { return new VaultPaymentMethodOperation(this); }
  /** Bind the updateCreditCardCardholderName Mutation. */ updateCreditCardCardholderName(): UpdateCreditCardCardholderNameOperation { return new UpdateCreditCardCardholderNameOperation(this); }
  /** Bind the updateCreditCardExpirationDate Mutation. */ updateCreditCardExpirationDate(): UpdateCreditCardExpirationDateOperation { return new UpdateCreditCardExpirationDateOperation(this); }
  /** Bind the updateCreditCardBillingAddress Mutation. */ updateCreditCardBillingAddress(): UpdateCreditCardBillingAddressOperation { return new UpdateCreditCardBillingAddressOperation(this); }
  /** Bind the createCustomer Mutation. */ createCustomer(): CreateCustomerOperation { return new CreateCustomerOperation(this); }

  /** Resolve credentials and send one bounded transaction lookup. */
  async get(call: Call, input: GetTransactionInput): Promise<Exchange> {
    return this.graphQL(call, getTransactionGraphQL, { id: input.transactionId });
  }

  /** Resolve credentials and send one bounded GraphQL request. @internal */
  async graphQL(call: Call, query: string, variables: Record<string, unknown>, signal = call.context.cancellationSignal): Promise<Exchange> {
    return this.postGraphQL(call, Buffer.from(JSON.stringify({ query, variables })), 'application/json', signal);
  }

  /** Send one authenticated GraphQL body without processing redirects. @internal */
  async postGraphQL(call: Call, body: Uint8Array, contentType: string, signal = call.context.cancellationSignal): Promise<Exchange> {
    let publicKey: string;
    let privateKey: string;
    try {
      const credentials = await this.credentials.resolve(call, signal);
      publicKey = credentials.publicKey;
      privateKey = credentials.privateKey instanceof SecretString ? credentials.privateKey.reveal() : '';
    } catch { return emptyExchange('credential'); }
    if (!isHeaderSafeCredential(publicKey) || publicKey.includes(':') || !isHeaderSafeCredential(privateKey)) return emptyExchange('credential');
    const authorization = `Basic ${Buffer.from(`${publicKey}:${privateKey}`, 'utf8').toString('base64')}`;
    const url = new URL(`${this.baseURL}/graphql`);
    const request: ProviderRequest = {
      url: url.toString(), method: 'POST',
      headers: { Accept: 'application/json', 'Content-Type': contentType, 'Content-Length': String(body.byteLength), 'Braintree-Version': this.apiVersion, Authorization: authorization },
      body,
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal,
    };
    let response: ProviderResponse;
    let isTooLarge = false;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        isTooLarge = true;
      } else if (error instanceof ProviderTransportError && error.status !== undefined) {
        return { status: error.status, body: new Uint8Array(),
          retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after')), error: 'interrupted' };
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Read one transaction by its Braintree GraphQL ID. */
export class GetTransactionOperation implements Query<GetTransactionInput, TransactionProfile> {
  /** Bind the provider client. */ constructor(private readonly client: BraintreeClient) {}
  /** Return the generated Query definition. */ definition(): QueryDefinition { return GetTransactionDefinition; }
  /** Classify provider outcomes consistently with Go. */
  async invoke(call: Call, input: GetTransactionInput): Promise<QueryAttempt<TransactionProfile>> {
    if (!isValidGraphQLID(input?.transactionId))
      return terminal('defect', 'VALIDATION', 'transactionId must contain 1–128 printable characters');
    const exchange = await this.client.get(call, input);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Braintree credentials are unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'Braintree request failed');
    if (exchange.status === 429) return retry('RATE_LIMIT', 'Braintree rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'Braintree is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `Braintree rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Braintree response exceeded the configured limit');
    if (exchange.error === 'interrupted') return retry('TRANSPORT', 'Braintree response was interrupted');

    const transaction = decodeTransaction(exchange.body, input.transactionId);
    if (transaction === 'rejected') return terminal('providerRejected', 'PROVIDER_REJECTION', 'Braintree rejected the GraphQL query');
    if (transaction === 'unavailable') return retry('AVAILABILITY', 'Braintree reported a temporary GraphQL failure', exchange.retryAfterMs);
    if (transaction === 'rateLimited') return retry('RATE_LIMIT', 'Braintree reported a resource limit', exchange.retryAfterMs);
    if (transaction === 'graphQLNotFound') return terminal('notFound', 'NOT_FOUND', 'Braintree did not find the transaction');
    if (transaction === undefined) return terminal('invalidResponse', 'PROTOCOL', 'Braintree returned invalid transaction JSON');
    if (transaction === null) return terminal('notFound', 'NOT_FOUND', 'Braintree did not expose the transaction');
    return newQueryBranch('found', transaction);
  }
}

/** Validate a Braintree GraphQL ID without interpreting its contents. @internal */
export function isValidGraphQLID(value: unknown): value is string {
  return typeof value === 'string' && value.length > 0 && value.trim() === value &&
    new TextEncoder().encode(value).length <= 128 && ![...value].some(character => character.codePointAt(0)! < 0x20 || character.codePointAt(0)! === 0x7f) &&
    !/(?:[\uD800-\uDBFF](?![\uDC00-\uDFFF])|(?<![\uD800-\uDBFF])[\uDC00-\uDFFF])/.test(value);
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'braintree', operation: 'getTransaction', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<TransactionProfile> { return newQueryBranch(branch, emptyTransaction(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<TransactionProfile> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}
/** Recognize a GraphQL object. @internal */
export function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
type GraphQLErrorOutcome = 'graphQLNotFound' | 'rateLimited' | 'unavailable' | 'rejected';

/** Let any definite rejection win, then retryable classes, then NOT_FOUND. */
export function classifyGraphQLErrors(errors: unknown[]): GraphQLErrorOutcome {
  const precedence: GraphQLErrorOutcome[] = ['graphQLNotFound', 'rateLimited', 'unavailable'];
  let outcome = 0;
  for (const error of errors) {
    const extensions = isObject(error) ? error.extensions : undefined;
    if (extensions !== undefined && extensions !== null && !isObject(extensions)) return 'rejected';
    const errorClass = isObject(extensions) ? extensions.errorClass : undefined;
    if (errorClass === 'NOT_FOUND') continue;
    if (errorClass === 'RESOURCE_LIMIT') outcome = Math.max(outcome, 1);
    else if (errorClass === 'INTERNAL' || errorClass === 'SERVICE_AVAILABILITY') outcome = Math.max(outcome, 2);
    else return 'rejected';
  }
  return precedence[outcome]!;
}

function decodeTransaction(body: Uint8Array, transactionID: string): TransactionProfile | null | GraphQLErrorOutcome | undefined {
  let raw: unknown;
  try { raw = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(body)) as unknown; } catch { return undefined; }
  if (!isObject(raw)) return undefined;
  if (raw.errors !== undefined && raw.errors !== null && !Array.isArray(raw.errors)) return undefined;
  if (Array.isArray(raw.errors) && raw.errors.length > 0) return classifyGraphQLErrors(raw.errors as unknown[]);
  if (!isObject(raw.data)) return undefined;
  const node = raw.data.node;
  if (node === null) return null;
  if (!isObject(node)) return undefined;
  if (typeof node.__typename !== 'string' || !node.__typename) return undefined;
  if (node.__typename !== 'Transaction') return null;
  if (node.id !== transactionID || typeof node.status !== 'string' || !node.status) return undefined;
  return { id: node.id, status: node.status };
}
