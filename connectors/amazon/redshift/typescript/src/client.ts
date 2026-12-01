// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash, createHmac } from 'node:crypto';
import { SecretString, newMutationBranch, newMutationRetry, type Mutation, type MutationAttempt, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { CancelStatementDefinition, DescribeStatementDefinition, ExecuteStatementDefinition, GetStatementResultDefinition, ListStatementsDefinition } from './generated/definitions.js';
import type { CancelStatementInput, Config, Credentials, DescribeStatementInput, ExecuteStatementInput, GetStatementResultInput, ListStatementsInput, StatementCancellation, StatementIdentity, StatementPage, StatementResultPage, StatementStatus } from './generated/models.js';

const emptyPage = (): StatementResultPage => ({ records: [], nextToken: '', totalNumRows: 0 });
const regionPattern = /^[a-z]{2}(?:-gov)?-[a-z]+-[0-9]+$/;
const statementIDPattern = /^[a-z0-9]{8}(?:-[a-z0-9]{4}){3}-[a-z0-9]{12}(?::[0-9]{1,2})?$/;
/** Injectable transport and clock for tests and local applications. */
export interface AmazonRedshiftClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Signing clock; omitted uses the current time. */ now?: () => Date;
}
interface Exchange { status: number; body: Uint8Array; retryAfterMs: number; error?: 'credential' | 'request' | 'tooLarge' | 'interrupted' }

/** Authenticated Redshift client for signed Data API requests. */
export class AmazonRedshiftClient {
  private readonly endpoint: string;
  private readonly region: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate the Region, endpoint, and limits without contacting AWS. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: AmazonRedshiftClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Redshift configuration and credentials are required');
    this.region = config.region || 'us-east-1';
    if (!regionPattern.test(this.region)) throw new TypeError('Redshift Region is invalid');
    this.endpoint = validateBaseURL(config.endpoint || `https://redshift-data.${this.region}.amazonaws.com`).replace(/\/+$/, '');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Redshift request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the getStatementResult Query. */ getStatementResult(): GetStatementResultOperation { return new GetStatementResultOperation(this); }

  /** Bind the idempotent submission Mutation. */
  executeStatement(): ExecuteStatementOperation { return new ExecuteStatementOperation(this); }
  /** Bind the statement status Query. */
  describeStatement(): DescribeStatementOperation { return new DescribeStatementOperation(this); }
  /** Bind the bounded statement listing Query. */
  listStatements(): ListStatementsOperation { return new ListStatementsOperation(this); }
  /** Bind the repeat-safe cancellation Mutation. */
  cancelStatement(): CancelStatementOperation { return new CancelStatementOperation(this); }

  /** Sign and send one bounded GetStatementResult request. */
  async readStatementResult(call: Call, body: Buffer): Promise<Exchange> {
    return this.sendStatementRequest(call, 'GetStatementResult', body);
  }

  /** Sign and send one bounded Redshift Data API request. */
  async sendStatementRequest(call: Call, target: RedshiftAction, body: Buffer): Promise<Exchange> {
    let accessKey: string; let secretKey: string; let sessionToken: string;
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      accessKey = credentials.accessKeyId instanceof SecretString ? credentials.accessKeyId.reveal() : '';
      secretKey = credentials.secretAccessKey instanceof SecretString ? credentials.secretAccessKey.reveal() : '';
      sessionToken = credentials.sessionToken instanceof SecretString ? credentials.sessionToken.reveal() : '';
    } catch { return emptyExchange('credential'); }
    if (!accessKey || !secretKey || !isHeaderSafeCredential(accessKey) || !isHeaderSafeCredential(secretKey) ||
      (sessionToken && !isHeaderSafeCredential(sessionToken))) return emptyExchange('credential');
    const url = `${this.endpoint}/`;
    const timestamp = this.now().toISOString().replace(/[-:]|\.\d{3}/g, '');
    const day = timestamp.slice(0, 8);
    const headersForSignature: Record<string, string> = {
      'content-length': String(body.length), 'content-type': 'application/x-amz-json-1.1', host: new URL(url).host,
      'x-amz-date': timestamp, 'x-amz-target': `RedshiftData.${target}`,
    };
    if (sessionToken) headersForSignature['x-amz-security-token'] = sessionToken;
    const signedHeaders = Object.keys(headersForSignature).sort().join(';');
    const canonicalHeaders = Object.entries(headersForSignature).sort(([left], [right]) => left.localeCompare(right)).map(([name, value]) => `${name}:${value.trim()}\n`).join('');
    const payloadHash = createHash('sha256').update(body).digest('hex');
    const canonicalRequest = `POST\n/\n\n${canonicalHeaders}\n${signedHeaders}\n${payloadHash}`;
    const scope = `${day}/${this.region}/redshift-data/aws4_request`;
    const stringToSign = `AWS4-HMAC-SHA256\n${timestamp}\n${scope}\n${createHash('sha256').update(canonicalRequest).digest('hex')}`;
    const hmac = (key: Buffer | string, value: string) => createHmac('sha256', key).update(value).digest();
    const signingKey = hmac(hmac(hmac(hmac(`AWS4${secretKey}`, day), this.region), 'redshift-data'), 'aws4_request');
    const signature = createHmac('sha256', signingKey).update(stringToSign).digest('hex');
    const headers: Record<string, string> = {
      'Content-Type': headersForSignature['content-type']!, 'X-Amz-Date': timestamp,
      'X-Amz-Target': headersForSignature['x-amz-target']!,
      Authorization: `AWS4-HMAC-SHA256 Credential=${accessKey}/${scope}, SignedHeaders=${signedHeaders}, Signature=${signature}`,
    };
    if (sessionToken) headers['X-Amz-Security-Token'] = sessionToken;
    const request: ProviderRequest = { url, method: 'POST', headers, body,
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.endpoint.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal };
    let response: ProviderResponse;
    let isTooLarge = false;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        isTooLarge = true;
      } else if ((error instanceof ProviderTransportError || error instanceof ProviderStalledError) &&
          error.status !== undefined) {
        return { status: error.status, body: new Uint8Array(),
          retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after')), error: 'interrupted' };
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    if ([accessKey, secretKey, sessionToken].some(secret => secret && Buffer.from(response.body).includes(secret)))
      return { ...emptyExchange('credential'), status: response.status, retryAfterMs };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Fetch one cached SQL result page by statement UUID. */
export class GetStatementResultOperation implements Query<GetStatementResultInput, StatementResultPage> {
  /** Bind the provider client. */ constructor(private readonly client: AmazonRedshiftClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetStatementResultDefinition; }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(call: Call, input: GetStatementResultInput): Promise<QueryAttempt<StatementResultPage>> {
    if (!input || typeof input.statementId !== 'string' || !statementIDPattern.test(input.statementId) ||
      typeof input.nextToken !== 'string' || input.nextToken.length > 4096 ||
      [...input.nextToken].some(character => character.charCodeAt(0) === 0 || character === '\r' || character === '\n'))
      return terminal('defect', 'VALIDATION', 'Redshift statement ID or page token is invalid');
    const body = Buffer.from(JSON.stringify({ Id: input.statementId, ...(input.nextToken ? { NextToken: input.nextToken } : {}) }));
    const exchange = await this.client.readStatementResult(call, body);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Redshift credentials are unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'Redshift request failed');
    if (exchange.status === 429 || (exchange.status !== 200 && isThrottled(exchange.body))) return retry('RATE_LIMIT', 'Redshift rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'Redshift is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status === 404 || (exchange.status === 400 && hasErrorCode(exchange.body, 'ResourceNotFoundException')))
      return newQueryBranch('missing', emptyPage());
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `Redshift rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Redshift response exceeded the configured limit');
    if (exchange.error === 'interrupted') return retry('TRANSPORT', 'Redshift response was interrupted');
    let document: unknown;
    try { document = JSON.parse(Buffer.from(exchange.body).toString('utf8')) as unknown; }
    catch { return terminal('invalidResponse', 'PROTOCOL', 'Redshift returned invalid result JSON'); }
    if (!isObject(document) || !Array.isArray(document.Records) ||
      (document.NextToken !== undefined && typeof document.NextToken !== 'string') ||
      (document.TotalNumRows !== undefined && (typeof document.TotalNumRows !== 'number' || !Number.isSafeInteger(document.TotalNumRows) || document.TotalNumRows < 0)) ||
      document.Records.some(row => !Array.isArray(row) || row.some((field: unknown) => !isObject(field) || Object.keys(field).length !== 1)))
      return terminal('invalidResponse', 'PROTOCOL', 'Redshift returned invalid result JSON');
    return newQueryBranch('fetched', { records: document.Records, nextToken: document.NextToken ?? '', totalNumRows: document.TotalNumRows ?? 0 });
  }
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function hasErrorCode(body: Uint8Array, expected: string): boolean {
  try { const document = JSON.parse(Buffer.from(body).toString('utf8')) as unknown;
    return isObject(document) && typeof document.__type === 'string' && document.__type.split('#').at(-1) === expected;
  } catch { return false; }
}
function isThrottled(body: Uint8Array): boolean {
  return ['ThrottlingException', 'ActiveStatementsExceededException', 'ActiveSessionsExceededException'].some(code => hasErrorCode(body, code));
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'amazon-redshift', operation: 'getStatementResult', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<StatementResultPage> { return newQueryBranch(branch, emptyPage(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<StatementResultPage> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}

type RedshiftAction = 'GetStatementResult' | 'ExecuteStatement' | 'DescribeStatement' | 'ListStatements' | 'CancelStatement';

/** Submit SQL to one serverless workgroup with a stable provider token. */
export class ExecuteStatementOperation implements Mutation<ExecuteStatementInput, StatementIdentity> {
  /** Bind the provider client. */
  constructor(private readonly client: AmazonRedshiftClient) {}
  /** Return the generated submission contract. */
  definition() { return ExecuteStatementDefinition; }
  /** Use the stable Dex call ID to deduplicate submissions. */
  idempotencyKey(callId: string): string { return callId; }
  /** Submit one statement and retry unknown outcomes with the same token. */
  async invoke(call: Call, input: ExecuteStatementInput): Promise<MutationAttempt<StatementIdentity>> {
    const operation = 'executeStatement';
    const empty = { id: '' };
    if (!workgroupNamePattern.test(input.workgroupName) || !input.database.trim() ||
        Buffer.byteLength(input.database) > 127 || !input.sql.trim() ||
        Buffer.byteLength(input.sql) > 200 * 1024 || !call.idempotencyKey)
      return classifiedMutation(defect(operation, 'Redshift execution input is invalid'), empty);
    const body = encodeRequest({
      ClientToken: call.idempotencyKey, WorkgroupName: input.workgroupName, Database: input.database,
      Sql: input.sql, ResultFormat: 'JSON',
    });
    const exchange = await this.client.sendStatementRequest(call, 'ExecuteStatement', body);
    const rejected = classifyResponse(exchange, operation, call);
    if (rejected) return classifiedMutation(rejected, empty);
    const result = decodeObject(exchange.body);
    if (!isStatementID(result?.Id)) return newMutationRetry(operationFailure(operation, 'PROTOCOL', 'Redshift returned invalid statement ID'));
    return newMutationBranch('submitted', { id: result.Id });
  }
}

/** Read one statement's status without returning its SQL. */
export class DescribeStatementOperation implements Query<DescribeStatementInput, StatementStatus> {
  /** Bind the provider client. */
  constructor(private readonly client: AmazonRedshiftClient) {}
  /** Return the generated status query contract. */
  definition() { return DescribeStatementDefinition; }
  /** Validate the returned ID and status before returning the result. */
  async invoke(call: Call, input: DescribeStatementInput): Promise<QueryAttempt<StatementStatus>> {
    const operation = 'describeStatement';
    const empty = { id: '', status: '', hasResultSet: false };
    if (!isStatementID(input.statementId))
      return classifiedQuery(defect(operation, 'Redshift statement ID is invalid'), empty);
    const exchange = await this.client.sendStatementRequest(call, 'DescribeStatement', encodeRequest({ Id: input.statementId }));
    const rejected = classifyResponse(exchange, operation);
    if (rejected) return classifiedQuery(rejected, empty);
    const result = decodeObject(exchange.body);
    const hasResultSet = result?.HasResultSet ?? false;
    if (result?.Id !== input.statementId || !isStatementStatus(result.Status) || typeof hasResultSet !== 'boolean')
      return classifiedQuery(invalidResponse(operation, 'Redshift returned invalid statement status'), empty);
    return newQueryBranch('described', { id: input.statementId, status: result.Status, hasResultSet });
  }
}

/** Read a bounded list of recent statement IDs and statuses. */
export class ListStatementsOperation implements Query<ListStatementsInput, StatementPage> {
  /** Bind the provider client. */
  constructor(private readonly client: AmazonRedshiftClient) {}
  /** Return the generated list query contract. */
  definition() { return ListStatementsDefinition; }
  /** List one page with the requested limit and continuation. */
  async invoke(call: Call, input: ListStatementsInput): Promise<QueryAttempt<StatementPage>> {
    const operation = 'listStatements';
    const empty = { statements: [], nextToken: '' };
    const { maxResults, nextToken } = input;
    if (!Number.isInteger(maxResults) || maxResults < 0 || maxResults > 100 || Buffer.byteLength(nextToken) > 4096 ||
        nextToken.includes('\x00') || nextToken.includes('\r') || nextToken.includes('\n'))
      return classifiedQuery(defect(operation, 'Redshift list input is invalid'), empty);
    const body = encodeRequest({ ...(maxResults ? { MaxResults: maxResults } : {}), ...(nextToken ? { NextToken: nextToken } : {}) });
    const exchange = await this.client.sendStatementRequest(call, 'ListStatements', body);
    const rejected = classifyResponse(exchange, operation);
    if (rejected) return classifiedQuery(rejected, empty);
    const result = decodeObject(exchange.body);
    const token = result?.NextToken ?? '';
    if (!Array.isArray(result?.Statements) || result.Statements.length > 100 ||
        typeof token !== 'string' || Buffer.byteLength(token) > 4096)
      return classifiedQuery(invalidResponse(operation, 'Redshift returned invalid statement page'), empty);
    const statements: StatementStatus[] = [];
    for (const statement of result.Statements) {
      if (!isObject(statement) || !isStatementID(statement.Id) || !isStatementStatus(statement.Status))
        return classifiedQuery(invalidResponse(operation, 'Redshift returned invalid statement identity'), empty);
      statements.push({ id: statement.Id, status: statement.Status, hasResultSet: false });
    }
    return newQueryBranch('listed', { statements, nextToken: token });
  }
}

/** Cancel one statement and confirm its status if cancellation was not acknowledged. */
export class CancelStatementOperation implements Mutation<CancelStatementInput, StatementCancellation> {
  /** Bind the provider client. */
  constructor(private readonly client: AmazonRedshiftClient) {}
  /** Return the generated cancellation contract. */
  definition() { return CancelStatementDefinition; }
  /** Identify one repeat-safe Dex cancellation call. */
  idempotencyKey(callId: string): string { return callId; }
  /** Confirm cancellation or classify a statement that already finished or failed. */
  async invoke(call: Call, input: CancelStatementInput): Promise<MutationAttempt<StatementCancellation>> {
    const operation = 'cancelStatement';
    const empty = { canceled: false };
    if (!isStatementID(input.statementId))
      return classifiedMutation(defect(operation, 'Redshift statement ID is invalid'), empty);
    const body = encodeRequest({ Id: input.statementId });
    const exchange = await this.client.sendStatementRequest(call, 'CancelStatement', body);
    const rejected = classifyResponse(exchange, operation, call);
    if (rejected) return classifiedMutation(rejected, empty);
    const canceled = decodeObject(exchange.body)?.Status;
    if (typeof canceled !== 'boolean')
      return newMutationRetry(operationFailure(operation, 'PROTOCOL', 'Redshift returned invalid cancellation status'));
    if (canceled) return newMutationBranch('canceled', { canceled: true });
    const confirmation = await this.client.sendStatementRequest(call, 'DescribeStatement', body);
    if (confirmation.error || confirmation.status !== 200)
      return newMutationRetry(operationFailure(operation, 'AVAILABILITY', 'Redshift cancellation could not be confirmed'), confirmation.retryAfterMs);
    const status = decodeObject(confirmation.body)?.Status;
    if (!isStatementStatus(status))
      return newMutationRetry(operationFailure(operation, 'PROTOCOL', 'Redshift cancellation status is unknown'));
    if (status === 'ABORTED') return newMutationBranch('canceled', { canceled: true });
    if (status === 'FINISHED' || status === 'FAILED') return newMutationBranch('notCanceled', empty);
    return newMutationRetry(operationFailure(operation, 'AVAILABILITY', 'Redshift statement is still running'));
  }
}

const workgroupNamePattern = /^[a-z0-9-]{3,63}$/;
const statementStatuses = new Set(['SUBMITTED', 'PICKED', 'STARTED', 'FINISHED', 'ABORTED', 'FAILED']);
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

type ClassifiedResponse = { branch: string; failure?: Failure } | { branch?: never; failure: Failure; delay?: number };

function classifyResponse(exchange: Exchange, operation: string, mutationCall?: Call): ClassifiedResponse | undefined {
  if (exchange.error === 'credential') return defect(operation, 'Redshift credentials are unavailable', 'AUTHENTICATION');
  if (exchange.error === 'request') return { failure: operationFailure(operation, 'TRANSPORT', 'Redshift request failed') };
  if (exchange.status === 429 || isThrottled(exchange.body))
    return { failure: operationFailure(operation, 'RATE_LIMIT', 'Redshift rate limited the request'), delay: exchange.retryAfterMs };
  if (exchange.status === 408 || exchange.status >= 500)
    return { failure: operationFailure(operation, 'AVAILABILITY', 'Redshift is temporarily unavailable'), delay: exchange.retryAfterMs };
  if (exchange.status !== 200) {
    const definite = !mutationCall || isDefiniteRefusal(mutationCall, exchange);
    const missing = exchange.status === 404 || (exchange.status === 400 && hasErrorCode(exchange.body, 'ResourceNotFoundException'));
    if (definite && missing && (operation === 'describeStatement' || operation === 'cancelStatement'))
      return { branch: 'missing' };
    if (definite)
      return { branch: 'providerRejected', failure: operationFailure(operation, 'PROVIDER_REJECTION', `Redshift rejected HTTP ${exchange.status}`) };
    return { failure: operationFailure(operation, 'TRANSPORT', 'Redshift write outcome is unknown') };
  }
  if (exchange.error === 'tooLarge') {
    const failure = operationFailure(operation, 'RESPONSE_TOO_LARGE', 'Redshift response exceeded the configured limit');
    return mutationCall ? { failure } : { branch: 'invalidResponse', failure };
  }
  if (exchange.error) return { failure: operationFailure(operation, 'TRANSPORT', 'Redshift response was interrupted') };
  return undefined;
}

function isDefiniteRefusal(call: Call, exchange: Exchange): boolean {
  if (call.context.attempt > 1 || !refusalStatuses.has(exchange.status)) return false;
  const body = decodeObject(exchange.body);
  if (!body) return false;
  const fields = Object.fromEntries(Object.entries(body).map(([key, value]) => [key.toLowerCase(), value]));
  const { message, id, status } = fields;
  return typeof message === 'string' && message.length > 0 && (id == null || id === '') && status == null;
}

function isStatementID(value: unknown): value is string {
  return typeof value === 'string' && statementIDPattern.test(value);
}

function isStatementStatus(value: unknown): value is string {
  return typeof value === 'string' && statementStatuses.has(value);
}

function decodeObject(body: Uint8Array): Record<string, unknown> | undefined {
  try {
    const value: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
    return isObject(value) ? value : undefined;
  } catch { return undefined; }
}

function encodeRequest(fields: Record<string, string | number>): Buffer {
  return Buffer.from(JSON.stringify(fields).replace(/[<>&\u2028\u2029]/g, character =>
    '\\u' + character.charCodeAt(0).toString(16).padStart(4, '0')));
}

function classifiedQuery<Output>(response: ClassifiedResponse, empty: Output): QueryAttempt<Output> {
  if (response.branch !== undefined) return newQueryBranch(response.branch, empty, {}, response.failure);
  return newQueryRetry(response.failure, response.delay);
}

function classifiedMutation<Output>(response: ClassifiedResponse, empty: Output): MutationAttempt<Output> {
  if (response.branch !== undefined) return newMutationBranch(response.branch, empty, {}, response.failure);
  return newMutationRetry(response.failure, response.delay);
}

function operationFailure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { provider: 'amazon-redshift', operation, kind, message };
}

function defect(operation: string, message: string, kind: Failure['kind'] = 'VALIDATION'): ClassifiedResponse {
  return { branch: 'defect', failure: operationFailure(operation, kind, message) };
}

function invalidResponse(operation: string, message: string): ClassifiedResponse {
  return { branch: 'invalidResponse', failure: operationFailure(operation, 'PROTOCOL', message) };
}
