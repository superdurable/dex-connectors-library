// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash, createHmac } from 'node:crypto';
import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { GetEmailIdentityDefinition } from './generated/definitions.js';
import type { Config, Credentials, EmailIdentityDetails, GetEmailIdentityInput } from './generated/models.js';
import { CreateEmailIdentityOperation, ListEmailIdentitiesOperation, DeleteEmailIdentityOperation, SendEmailOperation, CreateEmailTemplateOperation, GetEmailTemplateOperation, ListEmailTemplatesOperation, UpdateEmailTemplateOperation, DeleteEmailTemplateOperation, SendTemplatedEmailOperation, CreateCustomVerificationEmailTemplateOperation, GetCustomVerificationEmailTemplateOperation, ListCustomVerificationEmailTemplatesOperation, UpdateCustomVerificationEmailTemplateOperation, DeleteCustomVerificationEmailTemplateOperation, SendCustomVerificationEmailOperation } from './management.js';

const emptyDetails = (): EmailIdentityDetails => ({ name: '', verificationStatus: '' });
const emailIdentityPattern = /^[A-Za-z0-9._+@-]{1,254}$/;
const regionPattern = /^[a-z]{2}(?:-gov)?-[a-z]+-[0-9]+$/;
/** Injectable transport and clock for tests and local applications. */
export interface AmazonSESClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Signing clock; omitted uses the current time. */ now?: () => Date;
}
/** Bounded result of one SES HTTP request. */
export interface Exchange {
  /** HTTP status, or zero if no headers arrived. */ status: number;
  /** Bounded response after credential checks. */ body: Uint8Array;
  /** Parsed Retry-After delay. */ retryAfterMs: number;
  /** Sanitized exchange failure. */ error?: 'credential' | 'request' | 'tooLarge' | 'interrupted';
}

/** Authenticated AWS SES client for signed SES requests. */
export class AmazonSESClient {
  private readonly endpoint: string;
  private readonly region: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate the Region, endpoint, and limits without contacting AWS. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: AmazonSESClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('SES configuration and credentials are required');
    this.region = config.region || 'us-east-1';
    if (!regionPattern.test(this.region)) throw new TypeError('SES Region is invalid');
    this.endpoint = validateBaseURL(config.endpoint || `https://email.${this.region}.amazonaws.com`).replace(/\/+$/, '');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('SES request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the getEmailIdentity Query. */ getEmailIdentity(): GetEmailIdentityOperation { return new GetEmailIdentityOperation(this); }

  /** Bind the create email identity operation. */
  createEmailIdentity(): CreateEmailIdentityOperation { return new CreateEmailIdentityOperation(this); }

  /** Bind the list email identities operation. */
  listEmailIdentities(): ListEmailIdentitiesOperation { return new ListEmailIdentitiesOperation(this); }

  /** Bind the delete email identity operation. */
  deleteEmailIdentity(): DeleteEmailIdentityOperation { return new DeleteEmailIdentityOperation(this); }

  /** Bind the send email operation. */
  sendEmail(): SendEmailOperation { return new SendEmailOperation(this); }

  /** Bind the create email template operation. */
  createEmailTemplate(): CreateEmailTemplateOperation { return new CreateEmailTemplateOperation(this); }

  /** Bind the get email template operation. */
  getEmailTemplate(): GetEmailTemplateOperation { return new GetEmailTemplateOperation(this); }

  /** Bind the list email templates operation. */
  listEmailTemplates(): ListEmailTemplatesOperation { return new ListEmailTemplatesOperation(this); }

  /** Bind the update email template operation. */
  updateEmailTemplate(): UpdateEmailTemplateOperation { return new UpdateEmailTemplateOperation(this); }

  /** Bind the delete email template operation. */
  deleteEmailTemplate(): DeleteEmailTemplateOperation { return new DeleteEmailTemplateOperation(this); }

  /** Bind the send templated email operation. */
  sendTemplatedEmail(): SendTemplatedEmailOperation { return new SendTemplatedEmailOperation(this); }

  /** Bind the create custom verification email template operation. */
  createCustomVerificationEmailTemplate(): CreateCustomVerificationEmailTemplateOperation { return new CreateCustomVerificationEmailTemplateOperation(this); }

  /** Bind the get custom verification email template operation. */
  getCustomVerificationEmailTemplate(): GetCustomVerificationEmailTemplateOperation { return new GetCustomVerificationEmailTemplateOperation(this); }

  /** Bind the list custom verification email templates operation. */
  listCustomVerificationEmailTemplates(): ListCustomVerificationEmailTemplatesOperation { return new ListCustomVerificationEmailTemplatesOperation(this); }

  /** Bind the update custom verification email template operation. */
  updateCustomVerificationEmailTemplate(): UpdateCustomVerificationEmailTemplateOperation { return new UpdateCustomVerificationEmailTemplateOperation(this); }

  /** Bind the delete custom verification email template operation. */
  deleteCustomVerificationEmailTemplate(): DeleteCustomVerificationEmailTemplateOperation { return new DeleteCustomVerificationEmailTemplateOperation(this); }

  /** Bind the send custom verification email operation. */
  sendCustomVerificationEmail(): SendCustomVerificationEmailOperation { return new SendCustomVerificationEmailOperation(this); }

  /** Sign and send one bounded GetEmailIdentity request. */
  async readIdentity(call: Call, name: string): Promise<Exchange> {
    return this.request(call, 'GET', '/v2/email/identities/' + identityPathSegment(name));
  }

  /** Check regional signing material before a fenced dispatch. */
  async signingCredentials(call: Call, signal = call.context.cancellationSignal): Promise<readonly [string, string, string] | undefined> {
    let accessKey: string; let secretKey: string; let sessionToken: string;
    try {
      const credentials = await this.credentials.resolve(call, signal);
      accessKey = credentials.accessKeyId instanceof SecretString ? credentials.accessKeyId.reveal() : '';
      secretKey = credentials.secretAccessKey instanceof SecretString ? credentials.secretAccessKey.reveal() : '';
      sessionToken = credentials.sessionToken instanceof SecretString ? credentials.sessionToken.reveal() : '';
    } catch { return undefined; }
    if (!accessKey || !secretKey || !isHeaderSafeCredential(accessKey) || !isHeaderSafeCredential(secretKey) ||
      (sessionToken && !isHeaderSafeCredential(sessionToken))) return undefined;
    return [accessKey, secretKey, sessionToken];
  }

  /** Sign and send one bounded regional request. */
  async request(call: Call, method: string, path: string, payload?: string,
    signal = call.context.cancellationSignal, credentials?: readonly [string, string, string]): Promise<Exchange> {
    const signingCredentials = credentials ?? await this.signingCredentials(call, signal);
    if (!signingCredentials) return emptyExchange('credential');
    const [accessKey, secretKey, sessionToken] = signingCredentials;
    const url = this.endpoint + path;
    const parsed = new URL(url);
    const now = this.now();
    const timestamp = now.toISOString().replace(/[-:]|\.\d{3}/g, '');
    const day = timestamp.slice(0, 8);
    const body = payload === undefined ? undefined : Buffer.from(payload);
    const canonical: Record<string, string> = { host: parsed.host, 'x-amz-date': timestamp };
    if (body) {
      canonical['content-type'] = 'application/json';
      canonical['content-length'] = String(body.length);
    }
    if (sessionToken) canonical['x-amz-security-token'] = sessionToken;
    const names = Object.keys(canonical).sort();
    const signedHeaders = names.join(';');
    const canonicalHeaders = names.map(name => `${name}:${canonical[name]}\n`).join('');
    const canonicalQuery = parsed.search.slice(1).replace(/\+/g, '%20');
    const canonicalPath = parsed.pathname.split('/').map(awsEscape).join('/');
    const payloadHash = createHash('sha256').update(body ?? '').digest('hex');
    const canonicalRequest = [method, canonicalPath, canonicalQuery, canonicalHeaders, signedHeaders, payloadHash].join('\n');
    const scope = `${day}/${this.region}/ses/aws4_request`;
    const stringToSign = `AWS4-HMAC-SHA256\n${timestamp}\n${scope}\n${createHash('sha256').update(canonicalRequest).digest('hex')}`;
    const hmac = (key: Buffer | string, value: string) => createHmac('sha256', key).update(value).digest();
    const signingKey = hmac(hmac(hmac(hmac(`AWS4${secretKey}`, day), this.region), 'ses'), 'aws4_request');
    const signature = createHmac('sha256', signingKey).update(stringToSign).digest('hex');
    const headers: Record<string, string> = {
      'X-Amz-Date': timestamp,
      Authorization: `AWS4-HMAC-SHA256 Credential=${accessKey}/${scope}, SignedHeaders=${signedHeaders}, Signature=${signature}`,
    };
    if (body) {
      headers['Content-Type'] = 'application/json';
      headers['Content-Length'] = String(body.length);
    }
    if (sessionToken) headers['X-Amz-Security-Token'] = sessionToken;
    const request: ProviderRequest = {
      url, method, headers, ...(body ? { body } : {}), maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.endpoint.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal,
    };
    let response: ProviderResponse;
    let isTooLarge = false;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        isTooLarge = true;
      } else if ((error instanceof ProviderTransportError || error instanceof ProviderStalledError) && error.status !== undefined) {
        return { status: error.status, body: new Uint8Array(),
          retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after'), now), error: 'interrupted' };
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'), now);
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    if ([accessKey, secretKey, sessionToken].some(secret => secret && Buffer.from(response.body).includes(secret)))
      return { ...emptyExchange('credential'), status: response.status, retryAfterMs };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Read the name and verification status of one SES identity. */
export class GetEmailIdentityOperation implements Query<GetEmailIdentityInput, EmailIdentityDetails> {
  /** Bind the provider client. */ constructor(private readonly client: AmazonSESClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetEmailIdentityDefinition; }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(call: Call, input: GetEmailIdentityInput): Promise<QueryAttempt<EmailIdentityDetails>> {
    if (!input || typeof input.emailIdentity !== 'string' || !emailIdentityPattern.test(input.emailIdentity))
      return terminal('defect', 'VALIDATION', 'SES email identity is invalid');
    const exchange = await this.client.readIdentity(call, input.emailIdentity);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'SES credentials are unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'SES request failed');
    if (exchange.status === 429) return retry('RATE_LIMIT', 'SES rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'SES is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status === 404) return newQueryBranch('missing', emptyDetails());
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `SES rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'SES response exceeded the configured limit');
    if (exchange.error === 'interrupted') return retry('TRANSPORT', 'SES response was interrupted');
    let document: unknown;
    try { document = JSON.parse(Buffer.from(exchange.body).toString('utf8')) as unknown; }
    catch { return terminal('invalidResponse', 'PROTOCOL', 'SES returned invalid identity JSON'); }
    if (!isObject(document) || typeof document.VerificationStatus !== 'string' ||
      !['PENDING', 'SUCCESS', 'FAILED', 'TEMPORARY_FAILURE', 'NOT_STARTED'].includes(document.VerificationStatus))
      return terminal('invalidResponse', 'PROTOCOL', 'SES returned invalid identity JSON');
    return newQueryBranch('found', { name: input.emailIdentity, verificationStatus: document.VerificationStatus });
  }
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'amazon-ses', operation: 'getEmailIdentity', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<EmailIdentityDetails> { return newQueryBranch(branch, emptyDetails(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<EmailIdentityDetails> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}

/** Encode an SES identity using the same escaping as Go's URL path segment. */
export function identityPathSegment(name: string): string {
  return awsEscape(name).replaceAll('%40', '@').replaceAll('%2B', '+');
}

function awsEscape(value: string): string {
  return encodeURIComponent(value).replace(/[!'()*]/g, character =>
    '%' + character.charCodeAt(0).toString(16).toUpperCase());
}
