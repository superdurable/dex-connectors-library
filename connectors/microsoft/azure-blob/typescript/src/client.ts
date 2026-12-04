// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHmac } from 'node:crypto';
import { SaxesParser } from 'saxes';
import { SecretString, newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry, type Call, type CallID, type IdempotencyKey, type Mutation, type MutationAttempt, type MutationDefinition, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, encodeQueryValues, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ListContainersDefinition, GetContainerDefinition, CreateContainerDefinition, DeleteContainerDefinition, ListBlobsDefinition, PutBlobDefinition, DeleteBlobDefinition, GetBlobDefinition } from './generated/definitions.js';
import type { BlobDeleteResult, BlobDownload, BlobWriteResult, BlobsPage, Config, ContainerDeleteResult, ContainerProperties, ContainerWriteResult, ContainersPage, CreateContainerInput, Credentials, DeleteBlobInput, DeleteContainerInput, GetBlobInput, GetContainerInput, ListBlobsInput, ListContainersInput, PutBlobInput } from './generated/models.js';

const emptyDownload = (): BlobDownload => ({ dataBase64: '', contentType: '', etag: '' });
const accountPattern = /^[a-z0-9]{3,24}$/;
const containerPattern = /^[a-z0-9][a-z0-9-]{1,61}[a-z0-9]$/;
const requestStorage = Symbol("requestStorage");
const storageVersion = '2023-11-03';
/** Injectable transport and clock for tests and local applications. */
export interface MicrosoftAzureBlobClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Signing clock; omitted uses the current time. */ now?: () => Date;
}
interface Exchange {
  status: number;
  body: Uint8Array;
  contentType: string;
  etag: string;
  retryAfterMs: number;
  errorCode?: string;
  createCallId?: string;
  lastModified?: string;
  error?: 'credential' | 'request' | 'tooLarge' | 'interrupted';
}

/** Authenticated Azure Storage client for bounded blob and container operations. */
export class MicrosoftAzureBlobClient {
  private readonly endpoint: string;
  private readonly accountName: string;
  private readonly timeoutMs: number;
  /** Maximum response or upload size in bytes. */
  readonly maxResponseBytes: number;
  /** Maximum number of names per list page. */
  readonly listPageSize: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate the account, endpoint, and limits without contacting Azure. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: MicrosoftAzureBlobClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Azure Blob configuration and credentials are required');
    if (!accountPattern.test(config.accountName)) throw new TypeError('Azure storage account name is invalid');
    this.accountName = config.accountName;
    this.endpoint = validateBaseURL(config.endpoint || `https://${config.accountName}.blob.core.windows.net`).replace(/\/+$/, '');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    this.listPageSize = config.listPageSize || 100;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0 || !Number.isSafeInteger(this.listPageSize) || this.listPageSize <= 0)
      throw new TypeError('Azure Blob request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the getBlob Query. */ getBlob(): GetBlobOperation { return new GetBlobOperation(this); }

  /** List one bounded page of Azure Blob containers. */
  listContainers(): ListContainersOperation { return new ListContainersOperation(this); }
  /** Read ETag and modification time for an Azure Blob container. */
  getContainer(): GetContainerOperation { return new GetContainerOperation(this); }
  /** Create a uniquely named Azure Blob container. */
  createContainer(): CreateContainerOperation { return new CreateContainerOperation(this); }
  /** Delete an Azure Blob container and its contents. */
  deleteContainer(): DeleteContainerOperation { return new DeleteContainerOperation(this); }
  /** List one bounded page of blobs in an Azure container. */
  listBlobs(): ListBlobsOperation { return new ListBlobsOperation(this); }
  /** Replace a block blob with the supplied base64 content. */
  putBlob(): PutBlobOperation { return new PutBlobOperation(this); }
  /** Delete an Azure blob and its snapshots. */
  deleteBlob(): DeleteBlobOperation { return new DeleteBlobOperation(this); }

  /** Sign and send one bounded Get Blob request. */
  async downloadBlob(call: Call, container: string, blobName: string): Promise<Exchange> {
    return this[requestStorage](call, 'GET', blobPath(container, blobName));
  }

  async [requestStorage](
    call: Call, method: string, path: string, body?: Uint8Array, contentType = '',
    extraHeaders: Record<string, string> = {},
  ): Promise<Exchange> {
    let accountKey: string;
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      accountKey = credentials.accountKey instanceof SecretString ? credentials.accountKey.reveal() : '';
    } catch { return emptyExchange('credential'); }
    if (!accountKey || !isHeaderSafeCredential(accountKey) || !/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(accountKey)) return emptyExchange('credential');
    const signingKey = Buffer.from(accountKey, 'base64');
    if (!signingKey.length) return emptyExchange('credential');
    const url = new URL(`${this.endpoint}${path}`);
    const timestamp = this.now().toUTCString();
    const headers: Record<string, string> = {
      'x-ms-date': timestamp, 'x-ms-version': storageVersion, ...extraHeaders,
    };
    if (contentType) headers['Content-Type'] = contentType;
    const signedHeaders = Object.entries(headers)
      .filter(([name]) => name.startsWith('x-ms-'))
      .map(([name, value]) => `${name}:${value}`).sort().join('\n');
    const query = new Map<string, string[]>();
    for (const [name, value] of url.searchParams) {
      const lowerName = name.toLowerCase();
      const values = query.get(lowerName) ?? [];
      values.push(value);
      query.set(lowerName, values);
    }
    const signedQuery = [...query.keys()].sort().map(name => `\n${name}:${query.get(name)!.sort().join(',')}`).join('');
    const canonicalResource = `/${this.accountName}${url.pathname}${signedQuery}`;
    const contentLength = body?.byteLength || '';
    const signedValue = `${method}\n\n\n${contentLength}\n\n${contentType}${'\n'.repeat(7)}${signedHeaders}\n${canonicalResource}`;
    const signature = createHmac('sha256', signingKey).update(signedValue).digest('base64');
    headers.Authorization = `SharedKey ${this.accountName}:${signature}`;
    const request: ProviderRequest = {
      url: url.href, method, headers, ...(body ? { body } : {}),
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.endpoint.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    try { response = await this.send(request); }
    catch (error) {
      if ((error instanceof BodyTooLargeError || error instanceof ProviderTransportError) && error.status !== undefined) {
        return {
          ...emptyExchange(error instanceof BodyTooLargeError ? 'tooLarge' : 'interrupted'),
          status: error.status, retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after'), this.now()),
        };
      }
      return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'), this.now());
    if (response.body.length > this.maxResponseBytes) return { ...emptyExchange('tooLarge'), status: response.status, retryAfterMs };
    if (Buffer.from(response.body).includes(accountKey)) return { ...emptyExchange('credential'), status: response.status, retryAfterMs };
    return {
      status: response.status, body: response.body,
      contentType: header(response.headers, 'content-type'), etag: header(response.headers, 'etag'),
      lastModified: header(response.headers, 'last-modified'), errorCode: header(response.headers, 'x-ms-error-code'),
      createCallId: header(response.headers, 'x-ms-meta-dex_create_call_id'), retryAfterMs,
    };
  }
}

/** Download one complete blob by container and path. */
export class GetBlobOperation implements Query<GetBlobInput, BlobDownload> {
  /** Bind the provider client. */ constructor(private readonly client: MicrosoftAzureBlobClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetBlobDefinition; }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(call: Call, input: GetBlobInput): Promise<QueryAttempt<BlobDownload>> {
    if (!input || !validContainer(input.container) || !validBlobName(input.blobName))
      return terminal('defect', 'VALIDATION', 'Azure Blob container or blob name is invalid');
    const exchange = await this.client.downloadBlob(call, input.container, input.blobName);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Azure Blob account key is unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'Azure Blob request failed');
    if (exchange.status === 429) return retry('RATE_LIMIT', 'Azure Blob rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'Azure Blob is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status === 404) return newQueryBranch('missing', emptyDownload());
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `Azure Blob rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Azure Blob body exceeded the configured limit');
    if (exchange.error === 'interrupted') return retry('TRANSPORT', 'Azure Blob response was interrupted');
    if (!safeHeader(exchange.contentType) || !safeHeader(exchange.etag)) return terminal('invalidResponse', 'PROTOCOL', 'Azure Blob returned invalid response headers');
    return newQueryBranch('downloaded', { dataBase64: Buffer.from(exchange.body).toString('base64'), contentType: exchange.contentType, etag: exchange.etag });
  }
}
function validBlobName(name: unknown): name is string {
  return typeof name === 'string' && name.length > 0 && boundedText(name, 1024) &&
    name.split('/').every(part => part !== '' && part !== '.' && part !== '..');
}
// Match Go url.PathEscape so every port sends and signs identical paths.
function escapeBlobPathSegment(segment: string): string {
  return encodeURIComponent(segment)
    .replace(/[!'()*]/g, character => `%${character.charCodeAt(0).toString(16).toUpperCase()}`)
    .replace(/%(24|26|2B|3A|3D|40)/g, (_, hex: string) => String.fromCharCode(parseInt(hex, 16)));
}
function safeHeader(value: string): boolean { return boundedText(value, 255); }
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), contentType: '', etag: '', retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'microsoft-azure-blob', operation: 'getBlob', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<BlobDownload> { return newQueryBranch(branch, emptyDownload(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<BlobDownload> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}


const emptyNames = (): ContainersPage => ({ names: [], nextMarker: '' });
const emptyProperties = (): ContainerProperties => ({ etag: '', lastModified: '' });

async function listContainers(client: MicrosoftAzureBlobClient, call: Call, input: ListContainersInput): Promise<QueryAttempt<ContainersPage>> {
  return listNames(client, call, '', input.prefix ?? '', input.marker ?? '', 'listContainers');
}

async function listBlobs(client: MicrosoftAzureBlobClient, call: Call, input: ListBlobsInput): Promise<QueryAttempt<BlobsPage>> {
  if (!validContainer(input.container)) return queryBranch('listBlobs', 'defect', emptyNames(), 'VALIDATION', 'container name is invalid');
  return listNames(client, call, input.container, input.prefix ?? '', input.marker ?? '', 'listBlobs');
}

async function listNames(
  client: MicrosoftAzureBlobClient, call: Call, container: string, prefix: string, marker: string, operation: string,
): Promise<QueryAttempt<ContainersPage>> {
  if (!boundedText(prefix, container ? 1024 : 63) || !boundedText(marker, 4096)) {
    return queryBranch(operation, 'defect', emptyNames(), 'VALIDATION', 'list prefix or marker is invalid');
  }
  const query: Record<string, string[]> = { comp: ['list'], maxresults: [String(client.listPageSize)] };
  if (container) query.restype = ['container'];
  if (prefix) query.prefix = [prefix];
  if (marker) query.marker = [marker];
  const response = await client[requestStorage](call, 'GET', `/${container}?${encodeQueryValues(query)}`);
  if (response.error === 'credential') return queryBranch(operation, 'defect', emptyNames(), 'AUTHENTICATION', 'Azure Blob account key is unavailable');
  if (shouldRetry(response)) return newQueryRetry(storageFailure(operation, retryKind(response), 'Azure Blob list is temporarily unavailable'), response.retryAfterMs);
  if (container && response.status === 404) return newQueryBranch('missing', emptyNames());
  if (response.status !== 200) return queryBranch(operation, 'providerRejected', emptyNames(), 'PROVIDER_REJECTION', `Azure Blob rejected HTTP ${response.status}`);
  if (response.error) return queryBranch(operation, 'invalidResponse', emptyNames(), 'RESPONSE_TOO_LARGE', 'Azure Blob listing exceeded the configured limit');
  const page = decodeNames(response.body, client.listPageSize, container !== '');
  return page ? newQueryBranch('listed', page)
    : queryBranch(operation, 'invalidResponse', emptyNames(), 'PROTOCOL', 'Azure Blob returned an invalid listing');
}

async function getContainer(client: MicrosoftAzureBlobClient, call: Call, input: GetContainerInput): Promise<QueryAttempt<ContainerProperties>> {
  const operation = 'getContainer';
  if (!validContainer(input.container)) return queryBranch(operation, 'defect', emptyProperties(), 'VALIDATION', 'container name is invalid');
  const response = await client[requestStorage](call, 'HEAD', containerPath(input.container));
  if (response.error === 'credential') return queryBranch(operation, 'defect', emptyProperties(), 'AUTHENTICATION', 'Azure Blob account key is unavailable');
  if (shouldRetry(response)) return newQueryRetry(storageFailure(operation, retryKind(response), 'Azure container lookup is temporarily unavailable'), response.retryAfterMs);
  if (response.status === 404) return newQueryBranch('missing', emptyProperties());
  if (response.status !== 200) return queryBranch(operation, 'providerRejected', emptyProperties(), 'PROVIDER_REJECTION', `Azure Blob rejected HTTP ${response.status}`);
  const { etag, lastModified } = response;
  if (response.error || !etag || !safeHeader(etag) || !isHTTPDate(lastModified)) {
    return queryBranch(operation, 'invalidResponse', emptyProperties(), 'PROTOCOL', 'Azure Blob returned invalid container metadata');
  }
  return newQueryBranch('found', { etag, lastModified });
}

async function createContainer(client: MicrosoftAzureBlobClient, call: Call, input: CreateContainerInput): Promise<MutationAttempt<ContainerWriteResult>> {
  const operation = 'createContainer';
  const empty = { container: '' };
  if (!validContainer(input.container)) return writeBranch(operation, 'defect', empty, 'VALIDATION', 'container name is invalid');
  const path = containerPath(input.container);
  const response = await client[requestStorage](call, 'PUT', path, undefined, '', { 'x-ms-meta-dex_create_call_id': call.id });
  const failure = writeFailure(response, operation, empty);
  if (failure) return failure;
  if (response.status === 409 && response.errorCode === 'ContainerAlreadyExists' && !response.error) {
    const properties = await client[requestStorage](call, 'HEAD', path);
    if (properties.status === 200 && !properties.error && properties.createCallId === call.id) {
      return newMutationBranch('created', { container: input.container });
    }
    if (properties.status !== 200 || properties.error || !safeHeader(properties.createCallId ?? '')) {
      return writeRetry(operation, retryKind(properties), 'Azure container ownership could not be confirmed', properties.retryAfterMs);
    }
    return writeBranch(operation, 'alreadyExists', empty, 'CONFLICT', 'Azure Blob container already exists');
  }
  if (response.status !== 201) return writeRefusal(response, operation, empty);
  if (response.error) return writeRetry(operation, 'PROTOCOL', 'Azure Blob container response is unreadable');
  return newMutationBranch('created', { container: input.container });
}

async function deleteContainer(client: MicrosoftAzureBlobClient, call: Call, input: DeleteContainerInput): Promise<MutationAttempt<ContainerDeleteResult>> {
  const operation = 'deleteContainer';
  if (!validContainer(input.container)) return writeBranch(operation, 'defect', { deleted: false }, 'VALIDATION', 'container name is invalid');
  const response = await client[requestStorage](call, 'DELETE', containerPath(input.container));
  return deleteResult(response, operation);
}

async function putBlob(client: MicrosoftAzureBlobClient, call: Call, input: PutBlobInput): Promise<MutationAttempt<BlobWriteResult>> {
  const operation = 'putBlob';
  const empty = { etag: '' };
  if (!validContainer(input.container) || !validBlobName(input.blobName) || !input.dataBase64
      || !safeHeader(input.contentType) || !input.contentType.includes('/')) {
    return writeBranch(operation, 'defect', empty, 'VALIDATION', 'blob write input is invalid');
  }
  const body = decodeBase64(input.dataBase64, client.maxResponseBytes);
  if (!body) return writeBranch(operation, 'defect', empty, 'VALIDATION', 'blob body is invalid or too large');
  const response = await client[requestStorage](call, 'PUT', blobPath(input.container, input.blobName), body, input.contentType, { 'x-ms-blob-type': 'BlockBlob' });
  const failure = writeFailure(response, operation, empty);
  if (failure) return failure;
  if (response.status !== 201) return writeRefusal(response, operation, empty);
  if (response.error || !response.etag || !safeHeader(response.etag)) return writeRetry(operation, 'PROTOCOL', 'Azure Blob returned invalid write metadata');
  return newMutationBranch('stored', { etag: response.etag });
}

async function deleteBlob(client: MicrosoftAzureBlobClient, call: Call, input: DeleteBlobInput): Promise<MutationAttempt<BlobDeleteResult>> {
  const operation = 'deleteBlob';
  if (!validContainer(input.container) || !validBlobName(input.blobName)) {
    return writeBranch(operation, 'defect', { deleted: false }, 'VALIDATION', 'blob identity is invalid');
  }
  const response = await client[requestStorage](call, 'DELETE', blobPath(input.container, input.blobName), undefined, '', { 'x-ms-delete-snapshots': 'include' });
  return deleteResult(response, operation);
}

function deleteResult(response: Exchange, operation: string): MutationAttempt<BlobDeleteResult> {
  const empty = { deleted: false };
  const failure = writeFailure(response, operation, empty);
  if (failure) return failure;
  if (response.status === 202 || response.status === 404) return newMutationBranch('deleted', { deleted: true });
  return writeRefusal(response, operation, empty);
}

function writeFailure<Output>(response: Exchange, operation: string, empty: Output): MutationAttempt<Output> | undefined {
  if (response.error === 'credential') return writeBranch(operation, 'defect', empty, 'AUTHENTICATION', 'Azure Blob account key is unavailable');
  if (shouldRetry(response)) return writeRetry(operation, retryKind(response), 'Azure Blob write is temporarily unavailable', response.retryAfterMs);
  return undefined;
}

function writeRefusal<Output>(response: Exchange, operation: string, empty: Output): MutationAttempt<Output> {
  if (response.error || !response.errorCode || ![400, 401, 403, 404, 411, 413, 414, 415, 422].includes(response.status)) {
    return writeRetry(operation, retryKind(response), 'Azure Blob write outcome is unknown');
  }
  return writeBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', `Azure Blob rejected HTTP ${response.status}`);
}

function shouldRetry(response: Exchange): boolean {
  return response.error === 'request' || response.status === 408 || response.status === 429 || response.status >= 500;
}

function retryKind(response: Exchange): Failure['kind'] {
  if (response.status === 429) return 'RATE_LIMIT';
  return response.status >= 500 ? 'AVAILABILITY' : 'TRANSPORT';
}

function storageFailure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { provider: 'microsoft-azure-blob', operation, kind, message };
}

function queryBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind'], message: string): QueryAttempt<Output> {
  return newQueryBranch(branch, empty, {}, storageFailure(operation, kind, message));
}

function writeBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind'], message: string): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, storageFailure(operation, kind, message));
}

function writeRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
  return newMutationRetry(storageFailure(operation, kind, message), delay);
}

function decodeNames(body: Uint8Array, pageSize: number, isBlobList: boolean): ContainersPage | undefined {
  const group = isBlobList ? 'Blobs' : 'Containers';
  const item = isBlobList ? 'Blob' : 'Container';
  const names: string[] = [];
  const parser = new SaxesParser({ xmlns: true });
  const path: string[] = [];
  let nextMarker = '';
  let name = '';
  let text = '';
  let captureDepth = 0;

  parser.on('doctype', () => { throw new TypeError('Azure listing must not declare a DTD'); });
  parser.on('opentag', tag => {
    path.push(tag.local);
    const [rootName, groupName, itemName, fieldName] = path;
    if (path.length === 1 && rootName !== 'EnumerationResults') throw new TypeError('invalid Azure listing root');
    if (path.length === 3 && groupName === group && itemName === item) name = '';
    if (path.length === 2 && groupName === 'NextMarker' ||
        path.length === 4 && groupName === group && itemName === item && fieldName === 'Name') {
      captureDepth = path.length;
      text = '';
    }
  });
  const appendText = (chunk: string): void => { if (captureDepth === path.length) text += chunk; };
  parser.on('text', appendText);
  parser.on('cdata', appendText);
  parser.on('closetag', () => {
    const [, groupName, itemName] = path;
    if (path.length === captureDepth) {
      if (captureDepth === 2) nextMarker = text;
      else name = text;
      captureDepth = 0;
    }
    if (path.length === 3 && groupName === group && itemName === item) {
      if (names.length >= pageSize || !(isBlobList ? validBlobName(name) : validContainer(name))) {
        throw new TypeError('invalid Azure listing name');
      }
      names.push(name);
    }
    path.pop();
  });
  try {
    const source = new TextDecoder('utf-8', { fatal: true }).decode(body);
    parser.write(source).close();
  } catch { return undefined; }
  return Buffer.byteLength(nextMarker) <= 4096 ? { names, nextMarker } : undefined;
}

function validContainer(container: unknown): container is string {
  return typeof container === 'string' && containerPattern.test(container) && !container.includes('--') && boundedText(container, 63);
}

function boundedText(value: string, limit: number): boolean {
  if (typeof value !== 'string' || value.includes('\0') || /[\r\n]/u.test(value)) return false;
  const utf8 = Buffer.from(value);
  return utf8.length <= limit && utf8.toString() === value;
}

function containerPath(container: string): string { return `/${container}?restype=container`; }

function blobPath(container: string, blobName: string): string {
  return `/${container}/${blobName.split('/').map(escapeBlobPathSegment).join('/')}`;
}

function isHTTPDate(value: string | undefined): value is string {
  if (!value || !/^(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun), [0-9]{2} [A-Z][a-z]{2} [0-9]{4} [0-9]{2}:[0-9]{2}:[0-9]{2} GMT$/.test(value)) return false;
  const date = new Date(value);
  return Number.isFinite(date.getTime()) && date.toUTCString().slice(5) === value.slice(5);
}

function decodeBase64(value: string, limit: number): Uint8Array | undefined {
  const encoded = value.replace(/[\r\n]/g, '');
  if (encoded.length > Math.ceil(limit / 3) * 4) return undefined;
  const bytes = Buffer.from(encoded, 'base64');
  return bytes.length <= limit && bytes.toString('base64') === encoded ? bytes : undefined;
}


/** List one bounded page of Azure Blob containers. */
export class ListContainersOperation implements Query<ListContainersInput, ContainersPage> {
  /** Bind the provider client. */
  constructor(private readonly client: MicrosoftAzureBlobClient) {}

  /** Return the manifest-generated operation definition. */
  definition(): QueryDefinition { return ListContainersDefinition; }

  /** List one bounded page of Azure Blob containers. */
  async invoke(call: Call, input: ListContainersInput): Promise<QueryAttempt<ContainersPage>> {
    return listContainers(this.client, call, input);
  }
}


/** Read ETag and modification time for an Azure Blob container. */
export class GetContainerOperation implements Query<GetContainerInput, ContainerProperties> {
  /** Bind the provider client. */
  constructor(private readonly client: MicrosoftAzureBlobClient) {}

  /** Return the manifest-generated operation definition. */
  definition(): QueryDefinition { return GetContainerDefinition; }

  /** Read ETag and modification time for an Azure Blob container. */
  async invoke(call: Call, input: GetContainerInput): Promise<QueryAttempt<ContainerProperties>> {
    return getContainer(this.client, call, input);
  }
}


/** Create a uniquely named Azure Blob container. */
export class CreateContainerOperation implements Mutation<CreateContainerInput, ContainerWriteResult> {
  /** Bind the provider client. */
  constructor(private readonly client: MicrosoftAzureBlobClient) {}

  /** Return the manifest-generated operation definition. */
  definition(): MutationDefinition { return CreateContainerDefinition; }

  /** Return the stable Dex call ID used to correlate retries. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Create a uniquely named Azure Blob container. */
  async invoke(call: Call, input: CreateContainerInput): Promise<MutationAttempt<ContainerWriteResult>> {
    return createContainer(this.client, call, input);
  }
}


/** Delete an Azure Blob container and its contents. */
export class DeleteContainerOperation implements Mutation<DeleteContainerInput, ContainerDeleteResult> {
  /** Bind the provider client. */
  constructor(private readonly client: MicrosoftAzureBlobClient) {}

  /** Return the manifest-generated operation definition. */
  definition(): MutationDefinition { return DeleteContainerDefinition; }

  /** Return the stable Dex call ID used to correlate retries. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Delete an Azure Blob container and its contents. */
  async invoke(call: Call, input: DeleteContainerInput): Promise<MutationAttempt<ContainerDeleteResult>> {
    return deleteContainer(this.client, call, input);
  }
}


/** List one bounded page of blobs in an Azure container. */
export class ListBlobsOperation implements Query<ListBlobsInput, BlobsPage> {
  /** Bind the provider client. */
  constructor(private readonly client: MicrosoftAzureBlobClient) {}

  /** Return the manifest-generated operation definition. */
  definition(): QueryDefinition { return ListBlobsDefinition; }

  /** List one bounded page of blobs in an Azure container. */
  async invoke(call: Call, input: ListBlobsInput): Promise<QueryAttempt<BlobsPage>> {
    return listBlobs(this.client, call, input);
  }
}


/** Replace a block blob with the supplied base64 content. */
export class PutBlobOperation implements Mutation<PutBlobInput, BlobWriteResult> {
  /** Bind the provider client. */
  constructor(private readonly client: MicrosoftAzureBlobClient) {}

  /** Return the manifest-generated operation definition. */
  definition(): MutationDefinition { return PutBlobDefinition; }

  /** Return the stable Dex call ID used to correlate retries. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Replace a block blob with the supplied base64 content. */
  async invoke(call: Call, input: PutBlobInput): Promise<MutationAttempt<BlobWriteResult>> {
    return putBlob(this.client, call, input);
  }
}


/** Delete an Azure blob and its snapshots. */
export class DeleteBlobOperation implements Mutation<DeleteBlobInput, BlobDeleteResult> {
  /** Bind the provider client. */
  constructor(private readonly client: MicrosoftAzureBlobClient) {}

  /** Return the manifest-generated operation definition. */
  definition(): MutationDefinition { return DeleteBlobDefinition; }

  /** Return the stable Dex call ID used to correlate retries. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Delete an Azure blob and its snapshots. */
  async invoke(call: Call, input: DeleteBlobInput): Promise<MutationAttempt<BlobDeleteResult>> {
    return deleteBlob(this.client, call, input);
  }
}
