// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { BodyTooLargeError, ProviderTransportError, ProviderStalledError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ReauthorizationRequiredError, SecretString, type Call, type CredentialProvider, type Failure } from '@superdurable/connectors-sdk';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import emailAddresses from 'email-addresses';
import { z } from 'zod';
import { isCredentialMaterialError, type Config, type Credentials } from './generated/models.js';
import { CreateContactOperation, ListContactsOperation, UpdateContactOperation, DeleteContactOperation, ListAttributesOperation, CreateAttributeOperation, UpdateAttributeOperation, DeleteAttributeOperation, ListSendersOperation, CreateSenderOperation, UpdateSenderOperation, DeleteSenderOperation, SendEmailOperation, SendTemplateEmailOperation } from './management.js';
import { CreateOrUpdateContactOperation, GetContactOperation } from './operations.js';

const publicEndpoint = 'https://api.brevo.com/v3';
const defaultTimeoutMs = 15_000;
const defaultMaxResponseBytes = 2_097_152;

/** Provider sender injected for deterministic tests. */
export type BrevoRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;

/** Optional transport and clock dependencies. */
export interface BrevoClientOptions {
  /** Bounded provider sender; the SDK transport is used by default. */
  send?: BrevoRequestSender;
  /** Clock for Retry-After HTTP dates. */
  now?: () => Date;
}

/** One bounded provider exchange or a classified local or transport error. */
export type BrevoExchange =
  | { response: BrevoResponse }
  | { failure: Failure; classification: 'defect' | 'invalidResponse' | 'retry'; retryAfterMs: number };

/** A bounded response, retaining headers when the response body could not be read. */
export interface BrevoResponse extends ProviderResponse {
  /** Failure that prevented reading the full body. */ bodyError?: 'tooLarge' | 'interrupted';
}

/** A credential or request construction failure before dispatch. */
export interface BrevoRequestFailure {
  /** Secret-safe failure for the requested operation. */ failure: Failure;
  /** Legacy outcome category used by contact operations. */ classification: 'defect' | 'retry';
  /** Local retry delay in milliseconds. */ retryAfterMs: number;
}

/** Brevo HTTP client with immutable settings and per-call credential resolution. */
export class BrevoClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: BrevoRequestSender;
  private readonly now: () => Date;

  /** Validate connection settings before any provider call. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: BrevoClientOptions = {}) {
    if (!credentials) throw new TypeError('Brevo credential provider is required');
    this.baseUrl = validateBaseURL(config.baseUrl || publicEndpoint);
    this.timeoutMs = config.timeoutMs || defaultTimeoutMs;
    this.maxResponseBytes = config.maxResponseBytes || defaultMaxResponseBytes;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('Brevo timeout must be positive milliseconds');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Brevo maxResponseBytes must be positive');
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the repeat-safe contact upsert. */
  createOrUpdateContact(): CreateOrUpdateContactOperation { return new CreateOrUpdateContactOperation(this); }

  /** Bind the contact lookup. */
  getContact(): GetContactOperation { return new GetContactOperation(this); }

  /** Create a contact by email without updating an existing contact. */
  createContact(): CreateContactOperation { return new CreateContactOperation(this); }

  /** List one page of contact IDs and emails. */
  listContacts(): ListContactsOperation { return new ListContactsOperation(this); }

  /** Set absolute attributes on a contact identified by email. */
  updateContact(): UpdateContactOperation { return new UpdateContactOperation(this); }

  /** Delete a contact identified by email. */
  deleteContact(): DeleteContactOperation { return new DeleteContactOperation(this); }

  /** List contact attribute names, categories, and types. */
  listAttributes(): ListAttributesOperation { return new ListAttributesOperation(this); }

  /** Create a contact attribute with its type, options, or formula. */
  createAttribute(): CreateAttributeOperation { return new CreateAttributeOperation(this); }

  /** Replace a contact attribute's choices or formula. */
  updateAttribute(): UpdateAttributeOperation { return new UpdateAttributeOperation(this); }

  /** Delete a contact attribute by category and name. */
  deleteAttribute(): DeleteAttributeOperation { return new DeleteAttributeOperation(this); }

  /** List email sender IDs, names, addresses, and active status. */
  listSenders(): ListSendersOperation { return new ListSendersOperation(this); }

  /** Create an email sender. Brevo sends an address verification message. */
  createSender(): CreateSenderOperation { return new CreateSenderOperation(this); }

  /** Set an existing sender's display name. */
  updateSender(): UpdateSenderOperation { return new UpdateSenderOperation(this); }

  /** Delete an email sender by numeric ID. */
  deleteSender(): DeleteSenderOperation { return new DeleteSenderOperation(this); }

  /** Send one transactional email with inline text or HTML content. */
  sendEmail(): SendEmailOperation { return new SendEmailOperation(this); }

  /** Send one transactional email from a configured Brevo template. */
  sendTemplateEmail(): SendTemplateEmailOperation { return new SendTemplateEmailOperation(this); }

  /** Send one authenticated request and classify transport failures. */
  async exchange(call: Call, operation: string, method: string, path: string, body?: Uint8Array): Promise<BrevoExchange> {
    const request = await this.prepare(call, operation, method, path, body);
    if ('failure' in request) return request;
    let response: BrevoResponse;
    try { response = await this.sendPrepared(request); }
    catch { return { failure: brevoFailure(operation, 'TRANSPORT', 'Brevo contact response is unavailable'), classification: 'retry', retryAfterMs: 0 }; }
    if ((response.status === 200 || response.status === 201) && response.bodyError === 'tooLarge')
      return { failure: brevoFailure(operation, 'RESPONSE_TOO_LARGE', 'Brevo contact response exceeded the limit'), classification: 'invalidResponse', retryAfterMs: 0 };
    if ((response.status === 200 || response.status === 201) && response.bodyError === 'interrupted')
      return { failure: brevoFailure(operation, 'AVAILABILITY', 'Brevo contact response was interrupted'), classification: 'retry', retryAfterMs: 0 };
    return { response };
  }

  /** Resolve credentials and build one request before dispatch. */
  async prepare(call: Call, operation: string, method: string, path: string, body?: Uint8Array): Promise<ProviderRequest | BrevoRequestFailure> {
    const unusable: BrevoRequestFailure = { failure: brevoFailure(operation, 'AUTHENTICATION', 'Brevo connection credentials are unavailable or invalid'), classification: 'defect', retryAfterMs: 0 };
    let credentials: Credentials;
    try { credentials = await this.credentials.resolve(call, call.context.cancellationSignal); }
    catch (error) {
      if (isTerminalCredentialError(error)) return unusable;
      return { failure: brevoFailure(operation, 'AVAILABILITY', 'Brevo connection credentials are temporarily unavailable'), classification: 'retry', retryAfterMs: 0 };
    }
    if (!(credentials?.apiKey instanceof SecretString)) return unusable;
    const apiKey = credentials.apiKey.reveal();
    if (!isHeaderSafeCredential(apiKey)) return unusable;
    return {
      url: this.baseUrl + path, method,
      headers: { 'api-key': apiKey, Accept: 'application/json', 'Content-Type': 'application/json' },
      ...(body ? { body } : {}), maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseUrl === publicEndpoint ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
  }

  /** Send one prepared request with the caller's deadline and preserve response status. */
  async sendPrepared(request: ProviderRequest, signal = request.signal): Promise<BrevoResponse> {
    try {
      const response = await this.send(signal === undefined ? request : { ...request, signal });
      if (response.body.byteLength <= this.maxResponseBytes) return response;
      return { ...response, body: new Uint8Array(), bodyError: 'tooLarge' };
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined)
        return { status: error.status, headers: error.headers ?? {}, body: new Uint8Array(), bodyError: 'tooLarge' };
      if ((error instanceof ProviderTransportError || error instanceof ProviderStalledError) && error.status !== undefined)
        return { status: error.status, headers: error.headers ?? {}, body: new Uint8Array(), bodyError: 'interrupted' };
      throw error;
    }
  }

  /** Parse a provider-directed retry delay. */
  retryAfter(response: ProviderResponse): number {
    const value = Object.entries(response.headers).find(([name]) => name.toLowerCase() === 'retry-after')?.[1];
    return parseRetryAfter(Array.isArray(value) ? value[0] ?? '' : value ?? '', this.now());
  }
}

/** Report a resolve failure no later attempt clears; a ZodError is stored material the decoder rejected. */
function isTerminalCredentialError(error: unknown): boolean {
  return isCredentialMaterialError(error) || error instanceof ReauthorizationRequiredError || error instanceof ObjectNotFoundError
    || error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError || error instanceof z.ZodError;
}

/** Produce a secret-safe operation failure. */
export function brevoFailure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { kind, provider: 'brevo', operation, message };
}

/** Accept only a plain address, never a display name. */
export function isPlainEmail(value: string): boolean {
  const address = emailAddresses.parseOneAddress({ input: value, rfc6532: true });
  return address?.type === 'mailbox' && address.address === value && value.includes('@');
}

/** Statuses safe to retry for both reads and the repeat-safe upsert. */
export function isRetryableStatus(status: number): boolean {
  return status === 408 || status === 409 || status === 429 || status >= 500;
}

/** Map definitive provider rejection to the Go connector's failure kinds. */
export function rejectionFailureKind(status: number): Failure['kind'] {
  if (status === 401) return 'AUTHENTICATION';
  if (status === 403) return 'AUTHORIZATION';
  return 'PROVIDER_REJECTION';
}
