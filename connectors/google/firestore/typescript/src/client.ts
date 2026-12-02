// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, ReauthorizationRequiredError, resolveCredential, type Call, type CredentialProvider, type CredentialRefreshDriver } from '@superdurable/connectors-sdk';
import { ManifestCredentialRefreshDriver } from '@superdurable/connectors-sdk/oauthtoken';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { Authorization, CredentialFields } from './generated/refresh.js';
import type { Config, Credentials } from './generated/models.js';
import { ListDocumentsOperation } from './operations.js';
import { GetDocumentOperation, ListDocumentDetailsOperation, CreateDocumentOperation, PutDocumentOperation, DeleteDocumentOperation, RunDocumentQueryOperation, ListRootCollectionsOperation } from './documents.js';

/** Injectable Firestore transport and OAuth refresh dependencies. */
export interface FirestoreClientOptions {
  /** Provider sender; omitted uses the SDK HTTP transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Refresh driver; omitted uses the manifest declaration. */ refreshDriver?: CredentialRefreshDriver<Credentials>;
  /** Clock used for Retry-After dates. */ now?: () => Date;
}

/** One bounded provider response or a classified local failure. */
export interface FirestoreExchange {
  /** HTTP status, or zero before response headers. */ status: number;
  /** Response bytes retained only during this call. */ body: Uint8Array;
  /** Retry-After delay in milliseconds. */ retryAfterMs: number;
  /** Safe local failure class. */ error?: 'credential' | 'refresh' | 'request' | 'tooLarge';
}

/** Firestore client resolving renewable OAuth credentials for each call. */
export class FirestoreClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly refreshDriver: CredentialRefreshDriver<Credentials>;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate settings without contacting Firestore. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: FirestoreClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Firestore configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || 'https://firestore.googleapis.com');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Firestore request limits are invalid');
    this.refreshDriver = options.refreshDriver ?? new ManifestCredentialRefreshDriver<Credentials>({
      providerName: 'Firestore', auth: Authorization, credentialFields: CredentialFields,
    });
    this.sendRequest = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the document page Query. */ listDocuments(): ListDocumentsOperation { return new ListDocumentsOperation(this); }

  /** Read one document and its Firestore fields. */
  getDocument(): GetDocumentOperation { return new GetDocumentOperation(this); }

  /** Read one page of full documents. */
  listDocumentDetails(): ListDocumentDetailsOperation { return new ListDocumentDetailsOperation(this); }

  /** Create a document at a new ID. */
  createDocument(): CreateDocumentOperation { return new CreateDocumentOperation(this); }

  /** Replace the fields at a document ID. */
  putDocument(): PutDocumentOperation { return new PutDocumentOperation(this); }

  /** Delete a document at a known ID. */
  deleteDocument(): DeleteDocumentOperation { return new DeleteDocumentOperation(this); }

  /** Run a structured query with a bounded result limit. */
  runDocumentQuery(): RunDocumentQueryOperation { return new RunDocumentQueryOperation(this); }

  /** List a page of top-level collection IDs. */
  listRootCollections(): ListRootCollectionsOperation { return new ListRootCollectionsOperation(this); }

  /** Send one bounded GET with a bearer token held outside Flow state. */
  async get(call: Call, path: string): Promise<FirestoreExchange> {
    return this.request(call, 'GET', path);
  }

  /** Send one bounded request with the named connector credential. */
  async request(
    call: Call, method: string, path: string, payload?: string, signal = call.context.cancellationSignal,
  ): Promise<FirestoreExchange> {
    let token: string;
    try {
      const resolved = await resolveCredential(this.credentials, call, this.refreshDriver, call.context.cancellationSignal);
      token = resolved.accessToken instanceof SecretString ? resolved.accessToken.reveal() : '';
      if (!token || !isHeaderSafeCredential(token)) return failedExchange('credential');
    } catch (error) {
      return failedExchange(error instanceof ReauthorizationRequiredError ? 'credential' : 'refresh');
    }
    const request: ProviderRequest = {
      url: this.baseURL + path, method, headers: {
        Accept: 'application/json', Authorization: `Bearer ${token}`,
        ...(payload === undefined ? {} : { 'Content-Type': 'application/json' }),
      },
      ...(payload === undefined ? {} : { body: Buffer.from(payload) }),
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal,
    };
    let response: ProviderResponse;
    try { response = await this.sendRequest(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined)
        return { ...failedExchange('tooLarge'), status: error.status, retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after'), this.now()) };
      if (error instanceof ProviderTransportError) return failedExchange('request');
      return failedExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'), this.now());
    if (response.body.byteLength > this.maxResponseBytes)
      return { ...failedExchange('tooLarge'), status: response.status, retryAfterMs };
    if (Buffer.from(response.body).includes(token)) return { ...failedExchange('credential'), status: response.status, retryAfterMs };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

function failedExchange(error: NonNullable<FirestoreExchange['error']>): FirestoreExchange {
  return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error };
}
function header(headers: ProviderResponse['headers'], name: string): string {
  const value = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(value) ? value[0] ?? '' : value ?? '';
}
