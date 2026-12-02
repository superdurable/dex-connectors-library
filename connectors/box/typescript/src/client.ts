// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomBytes } from 'node:crypto';
import {
  ReauthorizationRequiredError, SecretString, resolveCredential,
  type Call, type CredentialProvider, type CredentialRefreshDriver,
} from '@superdurable/connectors-sdk';
import { ManifestCredentialRefreshDriver } from '@superdurable/connectors-sdk/oauthtoken';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import {
  BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter,
  sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import { isCredentialMaterialError } from './generated/models.js';
import { Authorization, CredentialFields } from './generated/refresh.js';
import type { Config, Credentials } from './models.js';
import { DownloadFileOperation, UploadFileOperation } from './operations.js';
import * as management from './management.js';

/** One bounded provider response or classified transport failure. */
export interface BoxExchange {
  /** HTTP status, or zero before response headers. */ status: number;
  /** Bounded provider body, never placed directly into Flow state. */ body: Uint8Array;
  /** Retry delay in milliseconds. */ retryAfterMs: number;
  /** Local failure reason. */ error?: 'credential' | 'refresh' | 'request' | 'read' | 'tooLarge' | 'invalidRedirect';
  /** Whether the request may have reached Box. */ requestSent: boolean;
  /** Redirect location, kept only in transport memory. */ location?: string;
}

/** Injectable HTTP and credential dependencies. */
export interface BoxClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** OAuth refresh driver; omitted uses the manifest declaration. */ refreshDriver?: CredentialRefreshDriver<Credentials>;
  /** Clock for Retry-After HTTP dates. */ now?: () => Date;
}

/** Box HTTP transport bound to a renewable credential source. */
export class BoxClient {
  /** Validated API endpoint. */ readonly baseURL: string;
  /** Validated upload endpoint. */ readonly uploadBaseURL: string;
  /** Timeout for one request. */ readonly timeoutMs: number;
  /** Error and metadata response limit. */ readonly maxResponseBytes: number;
  /** Download content limit. */ readonly maxDownloadBytes: number;
  /** Replacement content limit. */ readonly maxUploadBytes: number;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly refreshDriver: CredentialRefreshDriver<Credentials>;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate configuration and inject dependencies without network access. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: BoxClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Box configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || 'https://api.box.com');
    this.uploadBaseURL = validateBaseURL(config.uploadBaseUrl || 'https://upload.box.com/api');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    this.maxDownloadBytes = config.maxDownloadBytes || 1_048_576;
    this.maxUploadBytes = config.maxUploadBytes || 1_048_576;
    if (![this.timeoutMs, this.maxResponseBytes, this.maxDownloadBytes, this.maxUploadBytes].every(value =>
      Number.isSafeInteger(value) && value > 0)) throw new TypeError('Box request limits must be positive integers');
    if (this.maxUploadBytes > 50 * 1024 * 1024) throw new TypeError('Box direct upload limit exceeds 50 MiB');
    this.credentials = credentials;
    this.refreshDriver = options.refreshDriver ?? new ManifestCredentialRefreshDriver<Credentials>({
      providerName: 'Box', auth: Authorization, credentialFields: CredentialFields,
    });
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the bounded download Query. */ downloadFile(): DownloadFileOperation { return new DownloadFileOperation(this); }
  /** Bind the bounded replacement Mutation. */ uploadFile(): UploadFileOperation { return new UploadFileOperation(this); }

  /** Bind the createFolder operation. */
  createFolder(): management.CreateFolderOperation { return new management.CreateFolderOperation(this); }

  /** Bind the copyFile operation. */
  copyFile(): management.CopyFileOperation { return new management.CopyFileOperation(this); }

  /** Bind the copyFolder operation. */
  copyFolder(): management.CopyFolderOperation { return new management.CopyFolderOperation(this); }

  /** Bind the updateFile operation. */
  updateFile(): management.UpdateFileOperation { return new management.UpdateFileOperation(this); }

  /** Bind the updateFolder operation. */
  updateFolder(): management.UpdateFolderOperation { return new management.UpdateFolderOperation(this); }

  /** Bind the shareFile operation. */
  shareFile(): management.ShareFileOperation { return new management.ShareFileOperation(this); }

  /** Bind the shareFolder operation. */
  shareFolder(): management.ShareFolderOperation { return new management.ShareFolderOperation(this); }

  /** Bind the createFile operation. */
  createFile(): management.CreateFileOperation { return new management.CreateFileOperation(this); }

  /** Bind the getFile operation. */
  getFile(): management.GetFileOperation { return new management.GetFileOperation(this); }

  /** Bind the getFolder operation. */
  getFolder(): management.GetFolderOperation { return new management.GetFolderOperation(this); }

  /** Bind the listFolderItems operation. */
  listFolderItems(): management.ListFolderItemsOperation { return new management.ListFolderItemsOperation(this); }

  /** Bind the searchFiles operation. */
  searchFiles(): management.SearchFilesOperation { return new management.SearchFilesOperation(this); }

  /** Bind the searchFolders operation. */
  searchFolders(): management.SearchFoldersOperation { return new management.SearchFoldersOperation(this); }

  /** Bind the deleteFile operation. */
  deleteFile(): management.DeleteFileOperation { return new management.DeleteFileOperation(this); }

  /** Bind the deleteFolder operation. */
  deleteFolder(): management.DeleteFolderOperation { return new management.DeleteFolderOperation(this); }

  /** Download one file, following only Box's signed HTTPS content URL. */
  async download(call: Call, fileID: string): Promise<BoxExchange> {
    const token = await this.resolveToken(call);
    if (typeof token !== 'string') return token;
    const first = await this.request(call, 'GET', this.baseURL + `/2.0/files/${fileID}/content`,
      { Authorization: 'Bearer ' + token }, this.maxDownloadBytes, token);
    if (first.status !== 302 || first.error) return first;
    const location = first.location ?? '';
    if (!isBoxDownloadURL(location)) return { ...first, body: new Uint8Array(), error: 'invalidRedirect' };
    // The signed URL authorizes itself; the OAuth token must not leave the Box API host.
    const second = await this.request(call, 'GET', location, {}, this.maxDownloadBytes, token);
    if (second.status === 302 && !second.error) return { ...second, body: new Uint8Array(), error: 'invalidRedirect' };
    return second;
  }

  /** Read one file's current identity and digest. */
  async getFileMetadata(call: Call, fileID: string): Promise<BoxExchange> {
    const token = await this.resolveToken(call);
    if (typeof token !== 'string') return token;
    return this.request(call, 'GET', this.baseURL + `/2.0/files/${fileID}?fields=id,type,name,sha1,size`,
      { Authorization: 'Bearer ' + token, Accept: 'application/json' }, this.maxResponseBytes, token);
  }

  /** Replace current content with Box's attributes-first multipart request. */
  async upload(call: Call, fileID: string, name: string, content: Uint8Array): Promise<BoxExchange> {
    const token = await this.resolveToken(call);
    if (typeof token !== 'string') return token;
    const { body, contentType } = encodeBoxMultipart({ name }, name, content);
    return this.request(call, 'POST', this.uploadBaseURL + `/2.0/files/${fileID}/content`, {
      Authorization: 'Bearer ' + token, Accept: 'application/json', 'Content-Type': contentType,
    }, this.maxResponseBytes, token, body);
  }

  /** Send a bounded request against the configured Box API. */
  async itemRequest(call: Call, method: string, path: string, payload?: object): Promise<BoxExchange> {
    const send = await this.prepareItemRequest(call, method, path, payload);
    return typeof send === 'function' ? send(call.context.cancellationSignal) : send;
  }

  /** Resolve credentials outside the fence and bind them to one metadata request. */
  async prepareItemRequest(call: Call, method: string, path: string, payload?: object,
    file?: { name: string; content: Uint8Array }): Promise<BoxExchange | ((signal: AbortSignal) => Promise<BoxExchange>)> {
    if (!path.startsWith('/2.0/')) return emptyExchange('request');
    const token = await this.resolveToken(call);
    if (typeof token !== 'string') return token;
    const headers: Record<string, string> = { Authorization: 'Bearer ' + token, Accept: 'application/json' };
    let body: Uint8Array | undefined;
    if (file) {
      const multipart = encodeBoxMultipart(payload ?? {}, file.name, file.content);
      body = multipart.body;
      headers['Content-Type'] = multipart.contentType;
    } else if (payload !== undefined) {
      body = Buffer.from(JSON.stringify(payload));
      headers['Content-Type'] = 'application/json';
    }
    const url = (file ? this.uploadBaseURL : this.baseURL) + path;
    return signal => this.request(call, method, url, headers, this.maxResponseBytes, token, body, signal, false);
  }

  private async resolveToken(call: Call): Promise<string | BoxExchange> {
    let credentials: Credentials;
    try {
      credentials = await resolveCredential(this.credentials, call, this.refreshDriver, call.context.cancellationSignal);
    } catch (error) {
      const isTerminal = error instanceof ReauthorizationRequiredError || error instanceof ObjectNotFoundError
        || error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError
        || isCredentialMaterialError(error);
      return emptyExchange(isTerminal ? 'credential' : 'refresh');
    }
    const token = credentials.accessToken instanceof SecretString ? credentials.accessToken.reveal() : '';
    return token && isHeaderSafeCredential(token) ? token : emptyExchange('credential');
  }

  private async request(call: Call, method: string, url: string, headers: Record<string, string>,
    successLimit: number, token: string, body?: Uint8Array, signal = call.context.cancellationSignal,
    captureRedirect = true): Promise<BoxExchange> {
    const request: ProviderRequest = {
      url, method, headers: { ...headers, 'User-Agent': 'Dex Connector (https://superdurable.io)' },
      maxResponseBytes: Math.max(successLimit, this.maxResponseBytes),
      addressPolicy: new URL(url).protocol === 'http:' ? 'privateNetworkHTTP' : 'publicHTTPS',
      timeoutMs: this.timeoutMs, signal,
      ...(body === undefined ? {} : { body }),
    };
    let response: ProviderResponse;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError) return {
        ...emptyExchange('tooLarge'), status: error.status ?? 0, requestSent: true,
        retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after'), this.now()),
      };
      if (error instanceof ProviderTransportError && !captureRedirect && error.status !== undefined) return {
        ...emptyExchange('read'), status: error.status, requestSent: true,
        retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after'), this.now()),
      };
      if (error instanceof ProviderTransportError) return {
        ...emptyExchange('request'), requestSent: !error.isProvablyNotSent,
      };
      return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'), this.now());
    const location = captureRedirect && response.status === 302 ? header(response.headers, 'location') : '';
    if (location.includes(token) || Buffer.from(response.body).includes(token))
      return { status: response.status, body: new Uint8Array(), retryAfterMs, requestSent: true, error: 'credential' };
    const limit = response.status === 200 ? successLimit : this.maxResponseBytes;
    if (response.body.length > limit) return { status: response.status, body: new Uint8Array(), retryAfterMs, requestSent: true, error: 'tooLarge' };
    return { status: response.status, body: response.body, retryAfterMs, requestSent: true, ...(location ? { location } : {}) };
  }
}

function encodeBoxMultipart(attributes: object, name: string, content: Uint8Array): { body: Uint8Array; contentType: string } {
  const boundary = 'dexbox' + randomBytes(12).toString('hex');
  const escapedName = name.replace(/\\/g, '\\\\').replace(/"/g, '\\"').replace(/[\r\n]/g, '_');
  const body = Buffer.concat([
    Buffer.from(`--${boundary}\r\nContent-Disposition: form-data; name="attributes"\r\n\r\n${JSON.stringify(attributes)}\r\n`),
    Buffer.from(`--${boundary}\r\nContent-Disposition: form-data; name="file"; filename="${escapedName}"\r\nContent-Type: application/octet-stream\r\n\r\n`),
    Buffer.from(content), Buffer.from(`\r\n--${boundary}--\r\n`),
  ]);
  return { body, contentType: `multipart/form-data; boundary=${boundary}` };
}

function emptyExchange(error: NonNullable<BoxExchange['error']>): BoxExchange {
  return { status: 0, body: new Uint8Array(), retryAfterMs: 0, requestSent: false, error };
}

function isBoxDownloadURL(value: string): boolean {
  if (!value || value.length > 8192) return false;
  try {
    const url = new URL(value);
    return url.protocol === 'https:' && url.hostname.endsWith('.boxcloud.com')
      && !url.username && !url.password && !url.port && !url.hash && !!url.pathname;
  } catch { return false; }
}

/** Read one response header without depending on provider casing. */
export function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}
