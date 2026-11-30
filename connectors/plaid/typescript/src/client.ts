// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { parseTree, type ParseError } from 'jsonc-parser';
import {
  SecretString,
  newMutationBranch,
  newMutationRetry,
  type Mutation,
  type MutationAttempt,
  type MutationDefinition,
  newQueryBranch,
  newQueryRetry,
  type Call,
  type CredentialProvider,
  type Failure,
  type Query,
  type QueryAttempt,
  type QueryDefinition,
} from '@superdurable/connectors-sdk';
import {
  BodyTooLargeError,
  ProviderTransportError,
  isHeaderSafeCredential,
  parseRetryAfter,
  sendProviderRequest,
  validateBaseURL,
  type ProviderRequest,
  type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import {
  GetAccountsDefinition,
  GetItemDefinition,
  RemoveItemDefinition,
} from './generated/definitions.js';
import type {
  AccountSummary,
  Config,
  Credentials,
  GetItemInput,
  ItemSummary,
  RemoveItemInput,
  ItemRemoval,
  AccountsSnapshot,
  GetAccountsInput,
} from './generated/models.js';

const defaultBaseURL = 'https://sandbox.plaid.com';
const emptyAccounts = (): AccountsSnapshot => ({ itemId: '', accounts: [] });

/** Injectable provider sender for tests and local applications. */
export interface PlaidClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (
    request: ProviderRequest,
  ) => Promise<ProviderResponse>;
}

interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'tooLarge' | 'interrupted';
}

/** Authenticated Plaid REST API client for accounts metadata. */
export class PlaidClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (
    request: ProviderRequest,
  ) => Promise<ProviderResponse>;

  /** Validate provider configuration without contacting Plaid. */
  constructor(
    config: Config,
    private readonly credentials: CredentialProvider<Credentials>,
    options: PlaidClientOptions = {},
  ) {
    if (!config || !credentials)
      throw new TypeError('Plaid configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (
      !Number.isSafeInteger(this.timeoutMs) ||
      this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) ||
      this.maxResponseBytes <= 0
    )
      throw new TypeError('Plaid request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the getAccounts Query. */ getAccounts(): GetAccountsOperation {
    return new GetAccountsOperation(this);
  }

  /** Read metadata for the connected Item. */
  getItem(): GetItemOperation {
    return new GetItemOperation(this);
  }

  /** Disconnect the Item bound to this connection. */
  removeItem(): RemoveItemOperation {
    return new RemoveItemOperation(this);
  }

  /** Resolve Item credentials and send one bounded account lookup. */
  sendAccountsRequest(call: Call): Promise<Exchange> {
    return this.postItem(call, '/accounts/get');
  }

  /** POST the Item token to one declared Plaid operation and bound the response body. */
  async postItem(
    call: Call,
    path: '/accounts/get' | '/item/get' | '/item/remove',
  ): Promise<Exchange> {
    let clientID: string;
    let secret: string;
    let accessToken: string;
    try {
      const credentials = await this.credentials.resolve(
        call,
        call.context.cancellationSignal,
      );
      clientID =
        credentials.clientId instanceof SecretString
          ? credentials.clientId.reveal()
          : '';
      secret =
        credentials.secret instanceof SecretString
          ? credentials.secret.reveal()
          : '';
      accessToken =
        credentials.accessToken instanceof SecretString
          ? credentials.accessToken.reveal()
          : '';
    } catch {
      return emptyExchange('credential');
    }
    if (
      !isHeaderSafeCredential(clientID) ||
      !isHeaderSafeCredential(secret) ||
      !accessToken
    )
      return emptyExchange('credential');
    const request: ProviderRequest = {
      url: `${this.baseURL}${path}`,
      method: 'POST',
      headers: {
        Accept: 'application/json',
        'Content-Type': 'application/json',
        'PLAID-CLIENT-ID': clientID,
        'PLAID-SECRET': secret,
      },
      body: Buffer.from(JSON.stringify({ access_token: accessToken })),
      maxResponseBytes: this.maxResponseBytes,
      timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://')
        ? 'publicHTTPS'
        : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    let bodyError: Exchange['error'];
    try {
      response = await this.send(request);
    } catch (error) {
      if (
        (error instanceof BodyTooLargeError ||
          error instanceof ProviderTransportError) &&
        error.status !== undefined
      ) {
        response = {
          status: error.status,
          headers: error.headers ?? {},
          body: new Uint8Array(),
        };
        bodyError =
          error instanceof BodyTooLargeError ? 'tooLarge' : 'interrupted';
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(
      header(response.headers, 'retry-after'),
    );
    if (bodyError)
      return {
        status: response.status,
        body: new Uint8Array(),
        retryAfterMs,
        error: bodyError,
      };
    if (response.body.length > this.maxResponseBytes)
      return {
        status: response.status,
        body: new Uint8Array(),
        retryAfterMs,
        error: 'tooLarge',
      };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Read account IDs, types, and subtypes for one linked Item. */
export class GetAccountsOperation implements Query<
  GetAccountsInput,
  AccountsSnapshot
> {
  /** Bind the provider client. */ constructor(
    private readonly client: PlaidClient,
  ) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition {
    return GetAccountsDefinition;
  }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(
    call: Call,
    input: GetAccountsInput,
  ): Promise<QueryAttempt<AccountsSnapshot>> {
    if (!isValidItemID(input?.itemId))
      return newQueryBranch(
        'defect',
        emptyAccounts(),
        {},
        itemFailure(
          'getAccounts',
          'VALIDATION',
          'Item ID must be 1–128 URL-safe characters',
        ),
      );
    const exchange = await this.client.sendAccountsRequest(call);
    const outcome = queryFailure(exchange, 'getAccounts', emptyAccounts());
    if (outcome) return outcome;
    const accountsStatus = decodeAccounts(exchange.body, input.itemId);
    if (!accountsStatus)
      return newQueryBranch(
        'invalidResponse',
        emptyAccounts(),
        {},
        itemFailure(
          'getAccounts',
          'PROTOCOL',
          'Plaid returned invalid accounts JSON',
        ),
      );
    return newQueryBranch('found', accountsStatus);
  }
}

/** Read the linked Item's identity, institution and enabled products. */
export class GetItemOperation implements Query<GetItemInput, ItemSummary> {
  /** Bind this Query to a credential-resolving client. */
  constructor(private readonly client: PlaidClient) {}

  /** Return the generated Item Query contract. */
  definition(): QueryDefinition {
    return GetItemDefinition;
  }

  /** Return only the Item metadata declared by the connector. */
  async invoke(
    call: Call,
    input: GetItemInput,
  ): Promise<QueryAttempt<ItemSummary>> {
    void input;
    const response = await this.client.postItem(call, '/item/get');
    const empty = { itemId: '', products: [] };
    const outcome = queryFailure(response, 'getItem', empty);
    if (outcome) return outcome;
    const item = responseFields(response.body).item;
    if (
      isObject(item) &&
      isValidItemID(item.item_id) &&
      (item.institution_id == null ||
        typeof item.institution_id === 'string') &&
      Array.isArray(item.products) &&
      item.products.every(
        (product: unknown) => typeof product === 'string' && product.length > 0,
      )
    ) {
      return newQueryBranch('found', {
        itemId: item.item_id,
        ...(item.institution_id ? { institutionId: item.institution_id } : {}),
        products: item.products,
      });
    }
    return newQueryBranch(
      'invalidResponse',
      empty,
      {},
      itemFailure('getItem', 'PROTOCOL', 'Plaid returned invalid Item JSON'),
    );
  }
}

/** Disconnect the Item bound to this connection. */
export class RemoveItemOperation implements Mutation<
  RemoveItemInput,
  ItemRemoval
> {
  /** Bind this Mutation to a credential-resolving client. */
  constructor(private readonly client: PlaidClient) {}

  /** Return the generated Item removal contract. */
  definition(): MutationDefinition {
    return RemoveItemDefinition;
  }

  /** Correlate repeated removals with one Dex call. */
  idempotencyKey(callId: string): string {
    return callId;
  }

  /** Accept a confirmed removal or an already absent Item. Retry incomplete confirmations. */
  async invoke(
    call: Call,
    input: RemoveItemInput,
  ): Promise<MutationAttempt<ItemRemoval>> {
    void input;
    const response = await this.client.postItem(call, '/item/remove');
    const failed = (kind: Failure['kind'], message: string) =>
      itemFailure('removeItem', kind, message);
    const retry = retryableFailure(response, 'removeItem');
    if (retry) return newMutationRetry(retry, response.retryAfterMs);
    if (response.error === 'credential')
      return newMutationBranch(
        'defect',
        { removed: false },
        {},
        failed(
          'AUTHENTICATION',
          'Plaid credentials are unavailable or invalid',
        ),
      );
    const fields = outcomeFields(response.body);
    if (!response.error && isItemNotFound(fields))
      return newMutationBranch('removed', { removed: true });
    if (response.status !== 200) {
      if (
        [400, 401, 403, 404, 411, 413, 414, 415, 422].includes(
          response.status,
        ) &&
        typeof fields.error_type === 'string' &&
        fields.error_type &&
        typeof fields.error_code === 'string' &&
        fields.error_code
      )
        return newMutationBranch(
          'providerRejected',
          { removed: false },
          {},
          failed(
            'PROVIDER_REJECTION',
            `Plaid rejected HTTP ${response.status}`,
          ),
        );
      return newMutationRetry(
        failed('TRANSPORT', 'Plaid Item removal outcome is unknown'),
      );
    }
    if (response.error)
      return newMutationRetry(
        failed('TRANSPORT', 'Plaid response was interrupted'),
      );
    if (fields.removed !== true)
      return newMutationRetry(
        failed('PROTOCOL', 'Plaid Item removal confirmation is incomplete'),
      );
    return newMutationBranch('removed', { removed: true });
  }
}

type OperationName = 'getItem' | 'getAccounts' | 'removeItem';

function itemFailure(
  operation: OperationName,
  kind: Failure['kind'],
  message: string,
): Failure {
  return { provider: 'plaid', operation, kind, message };
}

function retryableFailure(
  response: Exchange,
  operation: OperationName,
): Failure | undefined {
  if (response.error === 'request')
    return itemFailure(operation, 'TRANSPORT', 'Plaid request failed');
  if (response.status === 429)
    return itemFailure(
      operation,
      'RATE_LIMIT',
      'Plaid rate limited the request',
    );
  if (response.status === 408 || response.status >= 500)
    return itemFailure(
      operation,
      'AVAILABILITY',
      'Plaid is temporarily unavailable',
    );
}

function queryFailure<T>(
  response: Exchange,
  operation: 'getAccounts' | 'getItem',
  empty: T,
): QueryAttempt<T> | undefined {
  const branch = (id: string, kind: Failure['kind'], message: string) =>
    newQueryBranch(id, empty, {}, itemFailure(operation, kind, message));
  const retry = retryableFailure(response, operation);
  if (retry) return newQueryRetry(retry, response.retryAfterMs);
  if (response.error === 'credential')
    return branch(
      'defect',
      'AUTHENTICATION',
      'Plaid credentials are unavailable or invalid',
    );
  if (
    response.status === 404 ||
    (!response.error && isItemNotFound(outcomeFields(response.body)))
  )
    return branch('notFound', 'NOT_FOUND', 'Plaid did not expose the Item');
  if (response.status !== 200)
    return branch(
      'providerRejected',
      'PROVIDER_REJECTION',
      `Plaid rejected HTTP ${response.status}`,
    );
  if (response.error === 'tooLarge')
    return branch(
      'invalidResponse',
      'RESPONSE_TOO_LARGE',
      'Plaid response exceeded the configured limit',
    );
  if (response.error === 'interrupted')
    return newQueryRetry(
      itemFailure(operation, 'TRANSPORT', 'Plaid response was interrupted'),
    );
}

function isValidItemID(value: unknown): value is string {
  return typeof value === 'string' && /^[a-zA-Z0-9_-]{1,128}$/.test(value);
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange {
  return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error };
}
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(
    ([key]) => key.toLowerCase() === name.toLowerCase(),
  )?.[1];
  return Array.isArray(entry) ? (entry[0] ?? '') : (entry ?? '');
}
function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}
function responseFields(body: Uint8Array): Record<string, unknown> {
  try {
    const value: unknown = JSON.parse(
      Buffer.from(body).toString('utf8'),
      (_key: string, field: unknown) =>
        isObject(field)
          ? Object.fromEntries(
              Object.entries(field).map(([key, value]) => [
                key.toLowerCase(),
                value,
              ]),
            )
          : field,
    );
    return isObject(value) ? value : {};
  } catch {
    return {};
  }
}

function outcomeFields(body: Uint8Array): Record<string, unknown> {
  const errors: ParseError[] = [];
  const root = parseTree(Buffer.from(body).toString('utf8'), errors, {
    disallowComments: true,
  });
  const fields: Record<string, unknown> = {};
  if (errors.length || root?.type !== 'object') return fields;
  const invalid = new Set<string>();
  // Go rejects a typed field if any occurrence has the wrong type.
  for (const member of root.children ?? []) {
    const [key, value] = member.children ?? [];
    const name = typeof key?.value === 'string' ? key.value.toLowerCase() : '';
    if (name === 'removed') {
      if (value?.type !== 'boolean' && value?.type !== 'null')
        invalid.add(name);
    } else if (name === 'error_type' || name === 'error_code') {
      if (value?.type === 'null') continue;
      if (value?.type !== 'string') invalid.add(name);
    } else continue;
    fields[name] = value?.value;
  }
  for (const name of invalid) delete fields[name];
  return fields;
}

function isItemNotFound(fields: Record<string, unknown>): boolean {
  return (
    fields.error_type === 'ITEM_ERROR' && fields.error_code === 'ITEM_NOT_FOUND'
  );
}
function decodeAccounts(
  body: Uint8Array,
  itemID: string,
): AccountsSnapshot | undefined {
  let raw: unknown;
  try {
    raw = JSON.parse(Buffer.from(body).toString('utf8')) as unknown;
  } catch {
    return undefined;
  }
  if (
    !isObject(raw) ||
    !isObject(raw.item) ||
    raw.item.item_id !== itemID ||
    !Array.isArray(raw.accounts)
  )
    return undefined;
  const accounts: AccountSummary[] = [];
  for (const account of raw.accounts) {
    if (
      !isObject(account) ||
      typeof account.account_id !== 'string' ||
      !account.account_id.trim() ||
      typeof account.type !== 'string' ||
      !account.type.trim() ||
      (account.subtype != null && typeof account.subtype !== 'string')
    )
      return undefined;
    accounts.push({
      id: account.account_id,
      type: account.type,
      subtype: account.subtype ?? '',
    });
  }
  return { itemId: itemID, accounts };
}
