// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, parseRetryAfter, sendProviderRequest, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { GetTradingDayDefinition } from './generated/definitions.js';
import type { Config, Credentials, GetTradingDayInput, GetTradingDayOutput } from './generated/models.js';

const fields = ['exchange', 'cal_date', 'is_open', 'pretrade_date'];
const emptyOutput: GetTradingDayOutput = { exchange: '', date: '', isOpen: false, previousTradingDate: '' };
/** Send one bounded provider request. */
export type TradingDayRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;
/** Optional caller-owned HTTP transport. */
export interface TushareClientOptions { send?: TradingDayRequestSender }
/** Resolve credentials for trading-calendar Queries. */
export class TushareClient {
  readonly timeoutMs: number;
  readonly maxResponseBytes: number;
  readonly credentials: CredentialProvider<Credentials>;
  readonly send: TradingDayRequestSender;
  /** Validate local settings without contacting Tushare. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: TushareClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Tushare configuration and credentials are required');
    this.timeoutMs = config.timeoutMs ?? 10_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 65_536;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0 || this.maxResponseBytes > 16 << 20) throw new TypeError('Tushare configuration is invalid');
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
  }
  /** Bind the trading-day Query. */ getTradingDay(): GetTradingDayOperation { return new GetTradingDayOperation(this); }
}
/** Read one securities exchange trading date. */
export class GetTradingDayOperation implements Query<GetTradingDayInput, GetTradingDayOutput> {
  /** Bind an authenticated client. */ constructor(private readonly client: TushareClient) {}
  /** Return the generated Query definition. */ definition(): QueryDefinition { return GetTradingDayDefinition; }
  /** Send and classify one provider request. */
  async invoke(call: Call, input: GetTradingDayInput): Promise<QueryAttempt<GetTradingDayOutput>> {
    if (!input || !['SSE', 'SZSE', 'BSE'].includes(input.exchange) || !isValidDate(input.date)) return branch('defect', 'VALIDATION');
    let credentials: Credentials;
    try { credentials = await this.client.credentials.resolve(call, call.context.cancellationSignal); }
    catch { return branch('defect', 'AUTHENTICATION'); }
    const token = credentials.token instanceof SecretString ? credentials.token.reveal() : '';
    if (!token || token.length > 1024 || /[^\x21-\x7e]/.test(token)) return branch('defect', 'AUTHENTICATION');
    const requestBody = JSON.stringify({ api_name: 'trade_cal', token, params: { exchange: input.exchange, start_date: input.date, end_date: input.date }, fields: fields.join(',') });
    let response: ProviderResponse;
    try { response = await this.client.send({ url: 'https://api.tushare.pro', method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: new TextEncoder().encode(requestBody), timeoutMs: this.client.timeoutMs, maxResponseBytes: this.client.maxResponseBytes, addressPolicy: 'publicHTTPS', signal: call.context.cancellationSignal }); }
    catch (error) { if (error instanceof BodyTooLargeError && error.status === 200) return branch('invalidResponse', 'RESPONSE_TOO_LARGE'); if (error instanceof BodyTooLargeError && error.status !== undefined) return classifyStatus(error.status, error.headers ?? {}); return retry('AVAILABILITY'); }
    if (response.status !== 200) return classifyStatus(response.status, response.headers);
    if (response.body.byteLength > this.client.maxResponseBytes) return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    let wire: unknown;
    try { wire = JSON.parse(new TextDecoder('utf-8', { ignoreBOM: true }).decode(response.body), decodeProviderField); }
    catch { return branch('invalidResponse', 'PROTOCOL'); }
    if (!isRecord(wire) || !isProviderInteger(wire.code)) return branch('invalidResponse', 'PROTOCOL');
    if (wire.data != null && !isRecord(wire.data)) return branch('invalidResponse', 'PROTOCOL');
    const columns = wire.data?.fields;
    const items = wire.data?.items;
    if (columns != null && (!Array.isArray(columns) || columns.some(name => name !== null && typeof name !== 'string'))) return branch('invalidResponse', 'PROTOCOL');
    if (items != null && (!Array.isArray(items) || items.some(row => row !== null && !Array.isArray(row)))) return branch('invalidResponse', 'PROTOCOL');
    if (wire.code === 2002n) return branch('providerRejected', 'AUTHORIZATION');
    if (wire.code === 429n) return retry('RATE_LIMIT', retryDelay(response.headers));
    if (wire.code >= 500n && wire.code <= 599n) return retry('AVAILABILITY', retryDelay(response.headers));
    if (wire.code !== 0n) return branch('providerRejected', 'PROVIDER_REJECTION');
    if (!Array.isArray(columns) || columns.length !== fields.length || fields.some((name, index) => columns[index] !== name)) return branch('invalidResponse', 'PROTOCOL');
    if (items == null || items.length === 0) return branch('noData', 'NOT_FOUND');
    if (items.length !== 1 || !Array.isArray(items[0]) || items[0].length !== 4) return branch('invalidResponse', 'PROTOCOL');
    const [exchange, date, openField, previousField] = items[0];
    const isOpen: unknown = openField ?? 0n;
    const previousTradingDate: unknown = previousField ?? '';
    if (exchange !== input.exchange || date !== input.date || (isOpen !== 0n && isOpen !== 1n) || typeof previousTradingDate !== 'string' || (previousTradingDate !== '' && Buffer.byteLength(previousTradingDate) !== 8)) return branch('invalidResponse', 'PROTOCOL');
    return newQueryBranch('found', { exchange: input.exchange, date: input.date, isOpen: isOpen === 1n, previousTradingDate });
  }
}
function isValidDate(value: unknown): value is string {
  if (typeof value !== 'string' || !/^[0-9]{8}$/.test(value)) return false;
  const iso = value.slice(0, 4) + '-' + value.slice(4, 6) + '-' + value.slice(6);
  const date = new Date(iso + 'T00:00:00Z');
  return Number.isFinite(date.valueOf()) && date.toISOString().slice(0, 10) === iso;
}

function retryDelay(headers: ProviderResponse['headers']): number {
  const value = Object.entries(headers).find(([name]) => name.toLowerCase() === 'retry-after')?.[1];
  return parseRetryAfter(Array.isArray(value) ? value[0] ?? '' : value ?? '');
}

function classifyStatus(status: number, headers: ProviderResponse['headers']): QueryAttempt<GetTradingDayOutput> {
  if (status === 429) return retry('RATE_LIMIT', retryDelay(headers));
  if (status === 408 || status >= 500) return retry('AVAILABILITY', retryDelay(headers));
  return branch('providerRejected', status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION');
}

function decodeProviderField(_key: string, value: unknown, context?: { source?: string }): unknown {
  if (isRecord(value)) {
    return Object.fromEntries(Object.entries(value).map(([key, field]) => [key.toLowerCase(), field]));
  }
  // Go integer fields reject decimals and exponents, including tokens that JavaScript rounds to an integer.
  const source = context?.source;
  return typeof value === 'number' && source && source.length <= 20 && /^-?[0-9]+$/.test(source)
    ? BigInt(source) : value;
}

function isProviderInteger(value: unknown): value is bigint {
  return typeof value === 'bigint' && value >= -(1n << 63n) && value < (1n << 63n);
}

function isRecord(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function failure(kind: Failure['kind']): Failure { return { provider: 'tushare', operation: 'getTradingDay', kind, message: 'Tushare trading-day query failed' }; }
function branch(id: string, kind: Failure['kind']): QueryAttempt<GetTradingDayOutput> { return newQueryBranch(id, emptyOutput, {}, failure(kind)); }
function retry(kind: Failure['kind'], delayMs = 0): QueryAttempt<GetTradingDayOutput> { return newQueryRetry(failure(kind), delayMs); }
