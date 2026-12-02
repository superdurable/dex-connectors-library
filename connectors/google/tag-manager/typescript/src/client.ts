// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, ReauthorizationRequiredError, resolveCredential, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type CredentialRefreshDriver, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { ManifestCredentialRefreshDriver } from '@superdurable/connectors-sdk/oauthtoken';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ListAccountsDefinition, ListContainersDefinition, ListTagsDefinition, GetAccountDefinition, GetContainerDefinition, ListWorkspacesDefinition, GetWorkspaceDefinition, GetTagDefinition, ListTriggersDefinition, GetTriggerDefinition, ListVariablesDefinition, GetVariableDefinition, ListFoldersDefinition, GetFolderDefinition, ListTemplatesDefinition, GetTemplateDefinition, ListEnvironmentsDefinition, GetEnvironmentDefinition, GetVersionDefinition } from './generated/definitions.js';
import { Authorization, CredentialFields } from './generated/refresh.js';
import type { AccountsPage, Config, ContainersPage, Credentials, ListAccountsInput, ListContainersInput, ListTagsInput, TagManagerAccount, TagManagerContainer, TagManagerTag, TagsPage, ListChildResourcesInput, ResourcePathInput, TagManagerResource, TagManagerResourcesPage } from './generated/models.js';

/** Injectable provider transport and OAuth refresh dependencies. */
export interface TagManagerClientOptions {
  /** Provider sender; omitted uses the SDK HTTP transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Refresh driver; omitted uses the manifest declaration. */ refreshDriver?: CredentialRefreshDriver<Credentials>;
  /** Clock used to interpret HTTP Retry-After dates. */ now?: () => Date;
}

/** One bounded Tag Manager response. */
export interface TagManagerExchange {
  /** Provider status, or zero before response headers. */ status: number;
  /** Bounded response bytes retained only in process memory. */ body: Uint8Array;
  /** Retry-After delay in milliseconds. */ retryAfterMs: number;
  /** Safe local error class. */ error?: 'credential' | 'refresh' | 'request' | 'tooLarge';
}

/** Tag Manager client that resolves credentials for each call. */
export class TagManagerClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly refreshDriver: CredentialRefreshDriver<Credentials>;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate configuration without contacting Google. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: TagManagerClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Google Tag Manager configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || 'https://tagmanager.googleapis.com');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Google Tag Manager request limits are invalid');
    this.refreshDriver = options.refreshDriver ?? new ManifestCredentialRefreshDriver<Credentials>({
      providerName: 'Google Tag Manager', auth: Authorization, credentialFields: CredentialFields,
    });
    this.sendRequest = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the account Query. */ listAccounts(): ListAccountsOperation { return new ListAccountsOperation(this); }
  /** Bind the container Query. */ listContainers(): ListContainersOperation { return new ListContainersOperation(this); }
  /** Bind the tag Query. */ listTags(): ListTagsOperation { return new ListTagsOperation(this); }

  /** Read one account. */
  getAccount(): Query<ResourcePathInput, TagManagerResource> {
    return new GetResourceOperation(this, GetAccountDefinition, 'accounts');
  }

  /** Read one container. */
  getContainer(): Query<ResourcePathInput, TagManagerResource> {
    return new GetResourceOperation(this, GetContainerDefinition, 'accounts/*/containers');
  }

  /** List the workspaces under the given parent. */
  listWorkspaces(): Query<ListChildResourcesInput, TagManagerResourcesPage> {
    return new ListResourcesOperation(this, ListWorkspacesDefinition, 'accounts/*/containers', 'workspaces', 'workspace');
  }

  /** Read one workspace. */
  getWorkspace(): Query<ResourcePathInput, TagManagerResource> {
    return new GetResourceOperation(this, GetWorkspaceDefinition, 'accounts/*/containers/*/workspaces');
  }

  /** Read one tag. */
  getTag(): Query<ResourcePathInput, TagManagerResource> {
    return new GetResourceOperation(this, GetTagDefinition, 'accounts/*/containers/*/workspaces/*/tags');
  }

  /** List the triggers under the given parent. */
  listTriggers(): Query<ListChildResourcesInput, TagManagerResourcesPage> {
    return new ListResourcesOperation(this, ListTriggersDefinition, 'accounts/*/containers/*/workspaces', 'triggers', 'trigger');
  }

  /** Read one trigger. */
  getTrigger(): Query<ResourcePathInput, TagManagerResource> {
    return new GetResourceOperation(this, GetTriggerDefinition, 'accounts/*/containers/*/workspaces/*/triggers');
  }

  /** List the variables under the given parent. */
  listVariables(): Query<ListChildResourcesInput, TagManagerResourcesPage> {
    return new ListResourcesOperation(this, ListVariablesDefinition, 'accounts/*/containers/*/workspaces', 'variables', 'variable');
  }

  /** Read one variable. */
  getVariable(): Query<ResourcePathInput, TagManagerResource> {
    return new GetResourceOperation(this, GetVariableDefinition, 'accounts/*/containers/*/workspaces/*/variables');
  }

  /** List the folders under the given parent. */
  listFolders(): Query<ListChildResourcesInput, TagManagerResourcesPage> {
    return new ListResourcesOperation(this, ListFoldersDefinition, 'accounts/*/containers/*/workspaces', 'folders', 'folder');
  }

  /** Read one folder. */
  getFolder(): Query<ResourcePathInput, TagManagerResource> {
    return new GetResourceOperation(this, GetFolderDefinition, 'accounts/*/containers/*/workspaces/*/folders');
  }

  /** List the templates under the given parent. */
  listTemplates(): Query<ListChildResourcesInput, TagManagerResourcesPage> {
    return new ListResourcesOperation(this, ListTemplatesDefinition, 'accounts/*/containers/*/workspaces', 'templates', 'template');
  }

  /** Read one template. */
  getTemplate(): Query<ResourcePathInput, TagManagerResource> {
    return new GetResourceOperation(this, GetTemplateDefinition, 'accounts/*/containers/*/workspaces/*/templates');
  }

  /** List the environments under the given parent. */
  listEnvironments(): Query<ListChildResourcesInput, TagManagerResourcesPage> {
    return new ListResourcesOperation(this, ListEnvironmentsDefinition, 'accounts/*/containers', 'environments', 'environment');
  }

  /** Read one environment. */
  getEnvironment(): Query<ResourcePathInput, TagManagerResource> {
    return new GetResourceOperation(this, GetEnvironmentDefinition, 'accounts/*/containers/*/environments');
  }

  /** Read one version. */
  getVersion(): Query<ResourcePathInput, TagManagerResource> {
    return new GetResourceOperation(this, GetVersionDefinition, 'accounts/*/containers/*/versions');
  }

  /** Send one bounded provider GET for a Query. */
  async request(call: Call, path: string): Promise<TagManagerExchange> {
    let token: string;
    try {
      const resolved = await resolveCredential(this.credentials, call, this.refreshDriver, call.context.cancellationSignal);
      token = resolved.accessToken instanceof SecretString ? resolved.accessToken.reveal() : '';
      if (!token || !isHeaderSafeCredential(token)) return failedExchange('credential');
    } catch (error) {
      return failedExchange(error instanceof ReauthorizationRequiredError ? 'credential' : 'refresh');
    }
    const request: ProviderRequest = {
      url: this.baseURL + path, method: 'GET',
      headers: { Accept: 'application/json', Authorization: `Bearer ${token}`, 'User-Agent': 'Dex Connector (https://superdurable.io)' },
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    try { response = await this.sendRequest(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) return { ...failedExchange('tooLarge'), status: error.status, retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after'), this.now()) };
      if (error instanceof ProviderTransportError) return failedExchange('request');
      return failedExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'), this.now());
    if (Buffer.from(response.body).includes(token)) return { ...failedExchange('credential'), status: response.status, retryAfterMs };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** List accounts visible to the connected Google user. */
export class ListAccountsOperation implements Query<ListAccountsInput, AccountsPage> {
  /** Bind the provider client. */ constructor(private readonly client: TagManagerClient) {}
  /** Return the generated account Query definition. */ definition(): QueryDefinition { return ListAccountsDefinition; }
  /** Project one bounded account page. */
  async invoke(call: Call, input: ListAccountsInput): Promise<QueryAttempt<AccountsPage>> {
    const operation = 'listAccounts'; const empty: AccountsPage = { accounts: [], nextPageToken: '' };
    const pageToken = input?.pageToken ?? '';
    if (!input || !validPageToken(pageToken)) return queryBranch(operation, 'defect', empty, 'VALIDATION', 'account page token is invalid');
    const result = await readPage(this.client, call, operation, pagePath('/tagmanager/v2/accounts', pageToken), 'account', 'accounts', empty);
    if ('attempt' in result) return result.attempt;
    const accounts: TagManagerAccount[] = [];
    for (const entry of result.entries) {
      if (!isObject(entry) || !validResource(entry.path, 'accounts') || typeof entry.name !== 'string' || !entry.name)
        return queryBranch(operation, 'invalidResponse', empty, 'PROTOCOL', 'Google returned incomplete account metadata');
      accounts.push({ path: entry.path, name: entry.name });
    }
    return newQueryBranch('listed', { accounts, nextPageToken: result.nextPageToken });
  }
}

/** List containers in one Tag Manager account. */
export class ListContainersOperation implements Query<ListContainersInput, ContainersPage> {
  /** Bind the provider client. */ constructor(private readonly client: TagManagerClient) {}
  /** Return the generated container Query definition. */ definition(): QueryDefinition { return ListContainersDefinition; }
  /** Project one bounded container page. */
  async invoke(call: Call, input: ListContainersInput): Promise<QueryAttempt<ContainersPage>> {
    const operation = 'listContainers'; const empty: ContainersPage = { containers: [], nextPageToken: '' };
    const pageToken = input?.pageToken ?? '';
    if (!input || !validID(input.accountId) || !validPageToken(pageToken)) return queryBranch(operation, 'defect', empty, 'VALIDATION', 'container page input is invalid');
    const prefix = `accounts/${input.accountId}/containers`;
    const result = await readPage(this.client, call, operation, pagePath(`/tagmanager/v2/${prefix}`, pageToken), 'container', 'container', empty);
    if ('attempt' in result) return result.attempt;
    const containers: TagManagerContainer[] = [];
    for (const entry of result.entries) {
      if (!isObject(entry) || !validResource(entry.path, prefix) || typeof entry.name !== 'string' || !entry.name || typeof entry.publicId !== 'string' || !entry.publicId)
        return queryBranch(operation, 'invalidResponse', empty, 'PROTOCOL', 'Google returned incomplete container metadata');
      containers.push({ path: entry.path, name: entry.name, publicId: entry.publicId });
    }
    return newQueryBranch('listed', { containers, nextPageToken: result.nextPageToken });
  }
}

/** List tag identities in one Tag Manager workspace. */
export class ListTagsOperation implements Query<ListTagsInput, TagsPage> {
  /** Bind the provider client. */ constructor(private readonly client: TagManagerClient) {}
  /** Return the generated tag Query definition. */ definition(): QueryDefinition { return ListTagsDefinition; }
  /** Project one bounded tag page. */
  async invoke(call: Call, input: ListTagsInput): Promise<QueryAttempt<TagsPage>> {
    const operation = 'listTags'; const empty: TagsPage = { tags: [], nextPageToken: '' };
    const pageToken = input?.pageToken ?? '';
    if (!input || !validID(input.accountId) || !validID(input.containerId) || !validID(input.workspaceId) || !validPageToken(pageToken))
      return queryBranch(operation, 'defect', empty, 'VALIDATION', 'tag page input is invalid');
    const prefix = `accounts/${input.accountId}/containers/${input.containerId}/workspaces/${input.workspaceId}/tags`;
    const result = await readPage(this.client, call, operation, pagePath(`/tagmanager/v2/${prefix}`, pageToken), 'tag', 'tag', empty);
    if ('attempt' in result) return result.attempt;
    const tags: TagManagerTag[] = [];
    for (const entry of result.entries) {
      if (!isObject(entry) || !validResource(entry.path, prefix) || typeof entry.name !== 'string' || !entry.name || typeof entry.type !== 'string' || !entry.type)
        return queryBranch(operation, 'invalidResponse', empty, 'PROTOCOL', 'Google returned incomplete tag metadata');
      tags.push({ path: entry.path, name: entry.name, type: entry.type });
    }
    return newQueryBranch('listed', { tags, nextPageToken: result.nextPageToken });
  }
}

async function readPage<Output>(client: TagManagerClient, call: Call, operation: string, path: string, field: string, resource: string, empty: Output): Promise<{ entries: unknown[]; nextPageToken: string } | { attempt: QueryAttempt<Output> }> {
  const exchange = await client.request(call, path);
  const failure = classifyRead(operation, exchange, empty);
  if (failure) return { attempt: failure };
  const document = parseJSON(exchange.body);
  const entries = document === null ? [] : isObject(document) ? document[field] ?? [] : undefined;
  const nextPageToken = document === null ? '' : isObject(document) ? document.nextPageToken ?? '' : undefined;
  if (!Array.isArray(entries) || entries.length > 1000 || !validPageToken(nextPageToken))
    return { attempt: queryBranch(operation, 'invalidResponse', empty, 'PROTOCOL', `Google returned invalid ${resource} JSON`) };
  return { entries, nextPageToken };
}

function classifyRead<Output>(operation: string, exchange: TagManagerExchange, empty: Output): QueryAttempt<Output> | undefined {
  if (exchange.error === 'credential') return queryBranch(operation, 'defect', empty, 'AUTHENTICATION', 'connection credentials are unavailable or invalid');
  if (exchange.error === 'request' || exchange.error === 'refresh') return queryRetry(operation, 'TRANSPORT', 'Google Tag Manager request failed');
  if (exchange.status === 429) return queryRetry(operation, 'RATE_LIMIT', 'Google rate limited the request', exchange.retryAfterMs);
  if (exchange.status === 408 || exchange.status >= 500) return queryRetry(operation, 'AVAILABILITY', 'Google Tag Manager is temporarily unavailable', exchange.retryAfterMs);
  if (exchange.status !== 200) return queryBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', `Google rejected HTTP ${exchange.status}`);
  if (exchange.error === 'tooLarge') return queryBranch(operation, 'invalidResponse', empty, 'RESPONSE_TOO_LARGE', 'Google response exceeded the configured limit');
  return undefined;
}
function queryBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind'], message: string): QueryAttempt<Output> { return newQueryBranch(branch, empty, {}, { kind, provider: 'google-tag-manager', operation, message }); }
function queryRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): QueryAttempt<Output> { return newQueryRetry({ kind, provider: 'google-tag-manager', operation, message }, delay); }
function validID(value: unknown): value is string { return typeof value === 'string' && /^[0-9]{1,30}$/.test(value); }
function validPageToken(value: unknown): value is string { return typeof value === 'string' && Buffer.byteLength(value) <= 4096 && !/[\r\n]/.test(value); }
function validResource(value: unknown, prefix: string): value is string { return typeof value === 'string' && value.startsWith(`${prefix}/`) && validID(value.slice(prefix.length + 1)); }
function pagePath(path: string, token: string): string { return path + (token ? `?${new URLSearchParams({ pageToken: token })}` : ''); }
function failedExchange(error: NonNullable<TagManagerExchange['error']>): TagManagerExchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function parseJSON(body: Uint8Array): unknown { try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; } }
function header(headers: ProviderResponse['headers'], name: string): string { const value = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1]; return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }

class GetResourceOperation implements Query<ResourcePathInput, TagManagerResource> {
  constructor(
    private readonly client: TagManagerClient,
    private readonly queryDefinition: QueryDefinition,
    private readonly pathPattern: string,
  ) {}

  definition(): QueryDefinition { return this.queryDefinition; }

  async invoke(call: Call, input: ResourcePathInput): Promise<QueryAttempt<TagManagerResource>> {
    const { operationId } = this.queryDefinition.operation;
    const empty = { path: '', name: '' };
    if (!matchesResourcePath(input.path, this.pathPattern))
      return queryBranch(operationId, 'defect', empty, 'VALIDATION', 'Tag Manager resource path is invalid');
    const exchange = await this.client.request(call, '/tagmanager/v2/' + input.path);
    const failure = classifyRead(operationId, exchange, empty);
    if (failure) return failure;
    const resource = projectResource(parseJSON(exchange.body));
    if (!resource || resource.path !== input.path)
      return queryBranch(operationId, 'invalidResponse', empty, 'PROTOCOL', 'Google returned invalid resource JSON');
    return newQueryBranch('found', resource);
  }
}

class ListResourcesOperation implements Query<ListChildResourcesInput, TagManagerResourcesPage> {
  constructor(
    private readonly client: TagManagerClient,
    private readonly queryDefinition: QueryDefinition,
    private readonly parentPattern: string,
    private readonly childCollection: string,
    private readonly wireField: string,
  ) {}

  definition(): QueryDefinition { return this.queryDefinition; }

  async invoke(call: Call, input: ListChildResourcesInput): Promise<QueryAttempt<TagManagerResourcesPage>> {
    const { operationId } = this.queryDefinition.operation;
    const empty: TagManagerResourcesPage = { resources: [], nextPageToken: '' };
    const token = input.pageToken ?? '';
    if (!matchesResourcePath(input.parentPath, this.parentPattern) || !validPageToken(token))
      return queryBranch(operationId, 'defect', empty, 'VALIDATION', 'Tag Manager parent path or page token is invalid');
    const collectionPath = input.parentPath + '/' + this.childCollection;
    const page = await readPage(this.client, call, operationId,
      pagePath('/tagmanager/v2/' + collectionPath, token), this.wireField, 'resource page', empty);
    if ('attempt' in page) return page.attempt;
    const resources: TagManagerResource[] = [];
    for (const entry of page.entries) {
      const resource = projectResource(entry);
      if (!resource || !validResource(resource.path, collectionPath))
        return queryBranch(operationId, 'invalidResponse', empty, 'PROTOCOL', 'Google returned incomplete resource metadata');
      resources.push(resource);
    }
    return newQueryBranch('listed', { resources, nextPageToken: page.nextPageToken });
  }
}

function matchesResourcePath(path: string, pattern: string): boolean {
  const segments = path.split('/');
  const parts = pattern.split('/');
  return segments.length === parts.length + 1 && validID(segments[parts.length]) &&
    parts.every((part, index) => part === '*' ? validID(segments[index]) : segments[index] === part);
}

function projectResource(value: unknown): TagManagerResource | undefined {
  if (!isObject(value) || typeof value.path !== 'string' || (value.name != null && typeof value.name !== 'string'))
    return undefined;
  return { path: value.path, name: value.name ?? '' };
}
