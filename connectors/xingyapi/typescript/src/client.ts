// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { parseTree, type Node, type ParseError } from 'jsonc-parser';
import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, parseRetryAfter, sendProviderRequest, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { GetInstanceOnlineStatusDefinition } from './generated/definitions.js';
import type { Config, Credentials, GetInstanceOnlineStatusInput, GetInstanceOnlineStatusOutput } from './generated/models.js';

const endpoint = 'https://api.xingyapi.com/api/personal/getInfo';
const emptyOutput: GetInstanceOnlineStatusOutput = { isOnline: false, accountID: '' };

/** Optional provider transport for deterministic tests. */
export interface XingyAPIClientOptions { send?: (request: ProviderRequest) => Promise<ProviderResponse>; }

/** Resolve the API Key for each instance status Query. */
export class XingyAPIClient {
  readonly timeoutMs: number;
  readonly maxResponseBytes: number;
  readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Validate request limits without contacting the provider. */
  constructor(config: Config, readonly credentials: CredentialProvider<Credentials>, options: XingyAPIClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('XingyAPI configuration and credentials are required');
    this.timeoutMs = config.timeoutMs ?? 10_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0 || this.maxResponseBytes > (16 << 20)) throw new TypeError('XingyAPI request limits are invalid');
    this.send = options.send ?? sendProviderRequest;
  }
  /** Bind the instance status Query. */
  getInstanceOnlineStatus(): GetInstanceOnlineStatusOperation { return new GetInstanceOnlineStatusOperation(this); }
}

/** Read one managed Enterprise WeChat instance's login status. */
export class GetInstanceOnlineStatusOperation implements Query<GetInstanceOnlineStatusInput, GetInstanceOnlineStatusOutput> {
  /** Bind a validated provider client. */ constructor(private readonly client: XingyAPIClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetInstanceOnlineStatusDefinition; }
  /** Classify one provider attempt. */
  async invoke(call: Call, input: GetInstanceOnlineStatusInput): Promise<QueryAttempt<GetInstanceOnlineStatusOutput>> {
    if (!input || typeof input.instanceGUID !== 'string' || !/^inst_[A-Za-z0-9_-]{1,128}$/.test(input.instanceGUID)) return branch('defect', 'VALIDATION');
    let apiKey = '';
    try { const fields = await this.client.credentials.resolve(call, call.context.cancellationSignal); apiKey = fields.apiKey instanceof SecretString ? fields.apiKey.reveal() : ''; }
    catch { return branch('defect', 'AUTHENTICATION'); }
    if (!apiKey || apiKey.length > 1024 || !/^[!-~]+$/.test(apiKey)) return branch('defect', 'AUTHENTICATION');
    let response: ProviderResponse; let tooLarge = false;
    try {
      response = await this.client.send({ url: endpoint, method: 'POST', headers: { 'X-Nebula-Key': apiKey, 'Content-Type': 'application/json', Accept: 'application/json' }, body: new TextEncoder().encode(JSON.stringify({ instance_guid: input.instanceGUID })), timeoutMs: this.client.timeoutMs, maxResponseBytes: this.client.maxResponseBytes, addressPolicy: 'publicHTTPS', signal: call.context.cancellationSignal });
    } catch (error) {
      if (!(error instanceof BodyTooLargeError) || error.status === undefined) return retry('AVAILABILITY');
      response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() }; tooLarge = true;
    }
    const retryAfterValue = Object.entries(response.headers).find(([key]) => key.toLowerCase() === 'retry-after')?.[1];
    const retryAfterMs = parseRetryAfter(Array.isArray(retryAfterValue) ? retryAfterValue[0] ?? '' : retryAfterValue ?? '');
    if (response.status === 429) return retry('RATE_LIMIT', retryAfterMs);
    if (response.status === 408 || response.status >= 500) return retry('AVAILABILITY', retryAfterMs);
    if (response.status !== 200) return branch('providerRejected', response.status === 401 ? 'AUTHENTICATION' : response.status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION');
    if (tooLarge || response.body.length > this.client.maxResponseBytes) return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    try {
      return decodeStatus(response.body, retryAfterMs);
    } catch {
      return branch('invalidResponse', 'PROTOCOL');
    }
  }
}

function decodeStatus(body: Uint8Array, delay: number): QueryAttempt<GetInstanceOnlineStatusOutput> {
  const source = new TextDecoder('utf-8', { ignoreBOM: true }).decode(body);
  const errors: ParseError[] = [];
  const status = parseTree(source, errors, { disallowComments: true, allowTrailingComma: false });
  if (errors.length || status?.type !== 'object') throw new Error('Invalid instance response');
  let ok: boolean | undefined;
  let code: bigint | undefined;
  let message = '';
  let accountID = '';
  for (const property of status.children ?? []) {
    const [key, value] = property.children as [Node, Node];
    switch (fieldName(key)) {
      case 'ok':
        if (value.type === 'null') ok = undefined;
        else if (value.type === 'boolean') ok = value.value as boolean;
        else throw new Error('Invalid status flag');
        break;
      case 'code':
        if (value.type === 'null') code = undefined;
        else {
          const text = token(source, value);
          if (value.type !== 'number' || !/^-?[0-9]{1,19}$/.test(text)) throw new Error('Invalid status code');
          code = BigInt(text);
          if (code < -(1n << 63n) || code >= 1n << 63n) throw new Error('Invalid status code');
        }
        break;
      case 'message':
        if (value.type === 'string') message = value.value as string;
        else if (value.type !== 'null') throw new Error('Invalid status message');
        break;
      case 'data':
        if (value.type === 'null') accountID = '';
        else if (value.type === 'object') accountID = readAccountID(source, value, accountID);
        else throw new Error('Invalid status data');
    }
  }
  if (ok === undefined || code === undefined) throw new Error('Missing instance status');
  if (!ok && code === 50001n && message === 'no account is currently logged in on this device') return newQueryBranch('checked', emptyOutput);
  if (code === 50000n) return retry('AVAILABILITY', delay);
  if (code !== 0n) return branch('providerRejected', code === 401n ? 'AUTHENTICATION' : code === 40301n ? 'AUTHORIZATION' : 'PROVIDER_REJECTION');
  if (!ok || !/^[0-9]{1,20}$/.test(accountID)) throw new Error('Invalid account ID');
  return newQueryBranch('checked', { isOnline: accountID !== '0', accountID: accountID === '0' ? '' : accountID });
}

function fieldName(key: Node): string { return (key.value as string).toLowerCase().replace(/ſ/g, 's'); }
function token(source: string, node: Node): string { return source.slice(node.offset, node.offset + node.length); }

function readAccountID(source: string, data: Node, previous: string): string {
  let accountID = previous;
  for (const property of data.children ?? []) {
    const [key, value] = property.children as [Node, Node];
    if (fieldName(key) === 'uin') accountID = value.type === 'string' ? value.value as string : token(source, value);
  }
  return accountID;
}

function failure(kind: Failure['kind']): Failure { return { provider: 'xingyapi', operation: 'getInstanceOnlineStatus', kind, message: 'XingyAPI instance status failed' }; }
function branch(name: string, kind: Failure['kind']): QueryAttempt<GetInstanceOnlineStatusOutput> { return newQueryBranch(name, emptyOutput, {}, failure(kind)); }
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<GetInstanceOnlineStatusOutput> { return newQueryRetry(failure(kind), delay); }
