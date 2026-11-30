// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash, createHmac } from 'node:crypto';
import { SecretString, newMutationBranch, newMutationRetry, type Mutation, type MutationAttempt, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ListFunctionsDefinition, UpdateFunctionDescriptionDefinition, DeleteFunctionDefinition, GetFunctionDefinition } from './generated/definitions.js';
import type { Config, Credentials, FunctionDetails, GetFunctionInput, ListFunctionsInput, UpdateFunctionDescriptionInput, DeleteFunctionInput, FunctionPage, FunctionWriteResult } from './generated/models.js';

const sendFunctionRequest = Symbol("sendFunctionRequest");
const emptyDetails = (): FunctionDetails => ({ name: '', arn: '' });
const functionNamePattern = /^[A-Za-z0-9_-]{1,64}$/;
const regionPattern = /^[a-z]{2}(?:-gov)?-[a-z]+-[0-9]+$/;
/** Injectable transport and clock for tests and local applications. */
export interface AmazonLambdaClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Signing clock; omitted uses the current time. */ now?: () => Date;
}
interface Exchange { status: number; body: Uint8Array; retryAfterMs: number; error?: 'credential' | 'request' | 'tooLarge' }

/** Authenticated AWS Lambda client for signed GetFunction requests. */
export class AmazonLambdaClient {
  private readonly endpoint: string;
  private readonly region: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate the Region, endpoint, and limits without contacting AWS. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: AmazonLambdaClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Lambda configuration and credentials are required');
    this.region = config.region || 'us-east-1';
    if (!regionPattern.test(this.region)) throw new TypeError('Lambda Region is invalid');
    this.endpoint = validateBaseURL(config.endpoint || `https://lambda.${this.region}.amazonaws.com`).replace(/\/+$/, '');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Lambda request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the listFunctions operation. */ listFunctions(): ListFunctionsOperation {return new ListFunctionsOperation(this);}
  /** Bind the updateFunctionDescription operation. */ updateFunctionDescription(): UpdateFunctionDescriptionOperation {return new UpdateFunctionDescriptionOperation(this);}
  /** Bind the deleteFunction operation. */ deleteFunction(): DeleteFunctionOperation {return new DeleteFunctionOperation(this);}
  /** Bind the getFunction Query. */ getFunction(): GetFunctionOperation { return new GetFunctionOperation(this); }

  /** Sign and send one bounded GetFunction request. */
  async readFunction(call: Call, name: string): Promise<Exchange> {
    return this[sendFunctionRequest](call, 'GET', '/2015-03-31/functions/' + name);
  }

  /** Sign and send a bounded Lambda API request using the credentials for this attempt. */
  async [sendFunctionRequest](call: Call, method: 'GET' | 'PUT' | 'DELETE', path: string, body?: Uint8Array): Promise<Exchange> {
    let accessKey: string; let secretKey: string; let sessionToken: string;
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      accessKey = credentials.accessKeyId instanceof SecretString ? credentials.accessKeyId.reveal() : '';
      secretKey = credentials.secretAccessKey instanceof SecretString ? credentials.secretAccessKey.reveal() : '';
      sessionToken = credentials.sessionToken instanceof SecretString ? credentials.sessionToken.reveal() : '';
    } catch { return emptyExchange('credential'); }
    if (!accessKey || !secretKey || !isHeaderSafeCredential(accessKey) || !isHeaderSafeCredential(secretKey) ||
      (sessionToken && !isHeaderSafeCredential(sessionToken))) return emptyExchange('credential');
    const url = this.endpoint + path;
    const now = this.now();
    const timestamp = now.toISOString().replace(/[-:]|\.\d{3}/g, '');
    const day = timestamp.slice(0, 8);
    const target = new URL(url);
    const fields: Record<string,string> = {host:target.host,'x-amz-date':timestamp};
    if(body) {
      fields['content-type']='application/json';
      fields['content-length']=String(body.byteLength);
    }
    if(sessionToken)fields['x-amz-security-token']=sessionToken;
    const names=Object.keys(fields).sort();
    const signedHeaders=names.join(';');
    const canonicalHeaders=names.map(name=>name+':'+fields[name]!.trim().replace(/\s+/g,' ')+'\n').join('');
    const payloadHash=createHash('sha256').update(body ?? '').digest('hex');
    const canonicalPath=target.pathname.split('/').map(awsEscape).join('/');
    const canonicalRequest=[method,canonicalPath,target.search.slice(1),canonicalHeaders,signedHeaders,payloadHash].join('\n');
    const scope = `${day}/${this.region}/lambda/aws4_request`;
    const stringToSign = `AWS4-HMAC-SHA256\n${timestamp}\n${scope}\n${createHash('sha256').update(canonicalRequest).digest('hex')}`;
    const hmac = (key: Buffer | string, value: string) => createHmac('sha256', key).update(value).digest();
    const signingKey = hmac(hmac(hmac(hmac(`AWS4${secretKey}`, day), this.region), 'lambda'), 'aws4_request');
    const signature = createHmac('sha256', signingKey).update(stringToSign).digest('hex');
    const headers: Record<string, string> = {
      'X-Amz-Date': timestamp,
      Authorization: `AWS4-HMAC-SHA256 Credential=${accessKey}/${scope}, SignedHeaders=${signedHeaders}, Signature=${signature}`,
    };
    if(body)headers['Content-Type']='application/json';
    if (sessionToken) headers['X-Amz-Security-Token'] = sessionToken;
    const request: ProviderRequest = {
      url, method, headers, ...(body ? {body} : {}), maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.endpoint.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    let isTooLarge = false;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        isTooLarge = true;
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

/** Read the stable name and ARN of one Lambda function. */
export class GetFunctionOperation implements Query<GetFunctionInput, FunctionDetails> {
  /** Bind the provider client. */ constructor(private readonly client: AmazonLambdaClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetFunctionDefinition; }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(call: Call, input: GetFunctionInput): Promise<QueryAttempt<FunctionDetails>> {
    if (!input || typeof input.functionName !== 'string' || !functionNamePattern.test(input.functionName))
      return terminal('defect', 'VALIDATION', 'Lambda function name is invalid');
    const exchange = await this.client.readFunction(call, input.functionName);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Lambda credentials are unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'Lambda request failed');
    if (exchange.status === 429) return retry('RATE_LIMIT', 'Lambda rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'Lambda is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status === 404) return newQueryBranch('missing', emptyDetails());
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `Lambda rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Lambda response exceeded the configured limit');
    let document: unknown;
    try { document = JSON.parse(Buffer.from(exchange.body).toString('utf8')) as unknown; }
    catch { return terminal('invalidResponse', 'PROTOCOL', 'Lambda returned invalid function JSON'); }
    if (!isObject(document) || !isObject(document.Configuration) || document.Configuration.FunctionName !== input.functionName ||
      typeof document.Configuration.FunctionArn !== 'string' || !document.Configuration.FunctionArn)
      return terminal('invalidResponse', 'PROTOCOL', 'Lambda returned invalid function JSON');
    return newQueryBranch('found', { name: input.functionName, arn: document.Configuration.FunctionArn });
  }
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'amazon-lambda', operation: 'getFunction', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<FunctionDetails> { return newQueryBranch(branch, emptyDetails(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<FunctionDetails> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}

function awsEscape(value: string): string {
  return encodeURIComponent(value).replace(
    /[!'()*]/g,
    (character) => '%' + character.charCodeAt(0).toString(16).toUpperCase(),
  );
}
function responseFields(body: Uint8Array): Record<string, unknown> {
  return lowerCaseFields(JSON.parse(Buffer.from(body).toString('utf8')));
}
function lowerCaseFields(value: unknown): Record<string, unknown> {
  if (!isObject(value)) throw new TypeError('invalid Lambda response');
  return Object.fromEntries(Object.entries(value).map(([key, field]) => [key.toLowerCase(), field]));
}
function identity(value: unknown): FunctionDetails {
  const fields = lowerCaseFields(value);
  if (
    typeof fields.functionname !== 'string' ||
    !fields.functionname ||
    typeof fields.functionarn !== 'string' ||
    !fields.functionarn
  )
    throw new TypeError('invalid Lambda identity');
  return { name: fields.functionname, arn: fields.functionarn };
}
function operationFailure(operation: string, kind: Failure['kind']): Failure {
  return {
    operation,
    kind,
    provider: 'amazon-lambda',
    message: 'Lambda function operation could not be confirmed',
  };
}

/** Read one bounded page of Lambda functions in the configured Region. */
export class ListFunctionsOperation implements Query<ListFunctionsInput, FunctionPage> {
  /** Bind the signed provider client. */ constructor(private readonly client: AmazonLambdaClient) {}
  /** Return the manifest Query definition. */ definition() {
    return ListFunctionsDefinition;
  }
  /** Return function names, ARNs, and the next marker. */
  async invoke(call: Call, input: ListFunctionsInput): Promise<QueryAttempt<FunctionPage>> {
    const marker = input.marker ?? '',
      maxItems = input.maxItems ?? 0;
    const failed = (kind: Failure['kind']) => operationFailure('listFunctions', kind);
    const empty: FunctionPage = { functions: [], nextMarker: '' };
    if (
      typeof marker !== 'string' ||
      Buffer.byteLength(marker) > 2048 ||
      /[\r\n]/.test(marker) ||
      !Number.isInteger(maxItems) ||
      maxItems < 0 ||
      maxItems > 50
    )
      return newQueryBranch('defect', empty, {}, failed('VALIDATION'));
    const parameters = [];
    if (marker) parameters.push('Marker=' + awsEscape(marker));
    if (maxItems) parameters.push('MaxItems=' + maxItems);
    const path = '/2015-03-31/functions' + (parameters.length ? '?' + parameters.join('&') : '');
    const exchange = await this.client[sendFunctionRequest](call, 'GET', path);
    if (exchange.error === 'credential') return newQueryBranch('defect', empty, {}, failed('AUTHENTICATION'));
    if (exchange.error === 'request') return newQueryRetry(failed('TRANSPORT'));
    if (exchange.status === 429) return newQueryRetry(failed('RATE_LIMIT'), exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500)
      return newQueryRetry(failed('AVAILABILITY'), exchange.retryAfterMs);
    if (exchange.status !== 200)
      return newQueryBranch('providerRejected', empty, {}, failed('PROVIDER_REJECTION'));
    if (exchange.error === 'tooLarge')
      return newQueryBranch('invalidResponse', empty, {}, failed('RESPONSE_TOO_LARGE'));
    try {
      const fields = responseFields(exchange.body),
        nextMarker = fields.nextmarker ?? '';
      if (
        !Array.isArray(fields.functions) ||
        fields.functions.length > 50 ||
        typeof nextMarker !== 'string' ||
        Buffer.byteLength(nextMarker) > 2048
      )
        throw new TypeError('invalid Lambda page');
      return newQueryBranch('listed', { functions: fields.functions.map(identity), nextMarker });
    } catch {
      return newQueryBranch('invalidResponse', empty, {}, failed('PROTOCOL'));
    }
  }
}

function definiteRefusal(call: Call, exchange: Exchange): boolean {
  if (call.context.attempt > 1 || ![400, 401, 403, 404, 411, 413, 414, 415, 422].includes(exchange.status))
    return false;
  try {
    const fields = responseFields(exchange.body);
    return (
      typeof fields.message === 'string' &&
      fields.message.length > 0 &&
      (fields.functionarn == null || fields.functionarn === '')
    );
  } catch {
    return false;
  }
}
function writeFailure<Output>(
  operation: string,
  call: Call,
  exchange: Exchange,
  empty: Output,
): MutationAttempt<Output> | undefined {
  const failed = (kind: Failure['kind']) => operationFailure(operation, kind);
  if (exchange.error === 'credential')
    return call.context.attempt > 1
      ? newMutationRetry(failed('AUTHENTICATION'))
      : newMutationBranch('defect', empty, {}, failed('AUTHENTICATION'));
  if (exchange.error === 'request') return newMutationRetry(failed('TRANSPORT'));
  if (exchange.status === 429 || (operation === 'updateFunctionDescription' && exchange.status === 409))
    return newMutationRetry(failed('RATE_LIMIT'), exchange.retryAfterMs);
  if (exchange.status === 408 || exchange.status >= 500)
    return newMutationRetry(failed('AVAILABILITY'), exchange.retryAfterMs);
  return undefined;
}

/** Replace the complete unpublished function description. */
export class UpdateFunctionDescriptionOperation implements Mutation<
  UpdateFunctionDescriptionInput,
  FunctionDetails
> {
  /** Bind the signed provider client. */ constructor(private readonly client: AmazonLambdaClient) {}
  /** Return the generated Mutation definition. */ definition() {
    return UpdateFunctionDescriptionDefinition;
  }
  /** Use the Dex Call ID for the idempotent mutation. */ idempotencyKey(callId: string): string {
    return callId;
  }
  /** Classify one signed provider write. */
  async invoke(call: Call, input: UpdateFunctionDescriptionInput): Promise<MutationAttempt<FunctionDetails>> {
    const operation = 'updateFunctionDescription',
      empty = emptyDetails();
    const failed = (kind: Failure['kind']) => operationFailure(operation, kind);
    if (
      typeof input.functionName !== 'string' ||
      !functionNamePattern.test(input.functionName) ||
      typeof input.description !== 'string' ||
      Buffer.byteLength(input.description) > 256
    )
      return newMutationBranch('defect', empty, {}, failed('VALIDATION'));
    const payload = JSON.stringify({ Description: input.description }).replace(
      /[<>&\u2028\u2029]/g,
      (ch) => '\\u' + ch.charCodeAt(0).toString(16).padStart(4, '0'),
    );
    const exchange = await this.client[sendFunctionRequest](
      call,
      'PUT',
      '/2015-03-31/functions/' + input.functionName + '/configuration',
      Buffer.from(payload),
    );
    const failure = writeFailure(operation, call, exchange, empty);
    if (failure) return failure;
    if (exchange.status === 200) {
      if (exchange.error === 'tooLarge') return newMutationRetry(failed('RESPONSE_TOO_LARGE'));
      try {
        const result = identity(responseFields(exchange.body));
        if (result.name !== input.functionName) throw new TypeError('unexpected function');
        return newMutationBranch('updated', result);
      } catch {
        return newMutationRetry(failed('PROTOCOL'));
      }
    }
    if (definiteRefusal(call, exchange)) {
      if (exchange.status === 404) return newMutationBranch('missing', empty);
      return newMutationBranch('providerRejected', empty, {}, failed('PROVIDER_REJECTION'));
    }
    return newMutationRetry(failed('TRANSPORT'));
  }
}

/** Delete a named function and its versions and aliases. */
export class DeleteFunctionOperation implements Mutation<DeleteFunctionInput, FunctionWriteResult> {
  /** Bind the signed provider client. */ constructor(private readonly client: AmazonLambdaClient) {}
  /** Return the generated Mutation definition. */ definition() {
    return DeleteFunctionDefinition;
  }
  /** Use the Dex Call ID for the idempotent mutation. */ idempotencyKey(callId: string): string {
    return callId;
  }
  /** Classify one signed provider write. */
  async invoke(call: Call, input: DeleteFunctionInput): Promise<MutationAttempt<FunctionWriteResult>> {
    const operation = 'deleteFunction',
      empty = { applied: false };
    const failed = (kind: Failure['kind']) => operationFailure(operation, kind);
    if (typeof input.functionName !== 'string' || !functionNamePattern.test(input.functionName))
      return newMutationBranch('defect', empty, {}, failed('VALIDATION'));
    const exchange = await this.client[sendFunctionRequest](
      call,
      'DELETE',
      '/2015-03-31/functions/' + input.functionName,
    );
    const failure = writeFailure(operation, call, exchange, empty);
    if (failure) return failure;
    if (exchange.status === 204) return newMutationBranch('deleted', { applied: true });
    if (definiteRefusal(call, exchange)) {
      if (exchange.status === 404) return newMutationBranch('deleted', { applied: true });
      return newMutationBranch('providerRejected', empty, {}, failed('PROVIDER_REJECTION'));
    }
    return newMutationRetry(failed('TRANSPORT'));
  }
}
