// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { ReauthorizationRequiredError, SecretString, newQueryBranch, newQueryRetry, resolveCredential, type Call, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { ManifestCredentialRefreshDriver } from '@superdurable/connectors-sdk/oauthtoken';
import { BodyTooLargeError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import {
  GetLinkedResourceDefinition, GetTaskDefinition, GetTaskListDefinition,
  ListLinkedResourcesDefinition, ListTaskListsDefinition, ListTasksDefinition,
} from './generated/definitions.js';
import { Authorization, CredentialFields } from './generated/refresh.js';
import type {
  Config, CredentialSource, Credentials, GetLinkedResourceInput, GetTaskInput, GetTaskListInput,
  LinkedResource, LinkedResourcesPage, ListLinkedResourcesInput, ListTaskListsInput, ListTasksInput,
  Task, TaskList, TaskListsPage, TasksPage,
} from './generated/models.js';

type GraphResource = Record<string, unknown>;

const graphRoot = 'https://graph.microsoft.com/v1.0';
const maxPages = 20;
const maxItems = 2000;

/** Replace the provider sender for tests. */
export interface MicrosoftTodoClientOptions {
  /** Sender used for Graph requests. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

class ReadFailure extends Error {
  constructor(readonly branch: string, readonly kind: Failure['kind'], message: string, readonly retryAfterMs = 0) { super(message); }
}

/** Microsoft Graph To Do client for lists, tasks, and linked resources. */
export class MicrosoftTodoClient {
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly refreshDriver = new ManifestCredentialRefreshDriver<Credentials>({ providerName: 'Microsoft', auth: Authorization, credentialFields: CredentialFields });

  /** Validate collection settings and bind the credential source. */
  constructor(config: Config, private readonly credentials: CredentialSource, options: MicrosoftTodoClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Microsoft To Do configuration and credentials are required');
    this.maxResponseBytes = config.maxResponseBytes ?? 1_048_576;
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Microsoft To Do max response bytes must be positive');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the listTaskLists Query. */ listTaskLists(): ListTaskListsOperation { return new ListTaskListsOperation(this); }
  /** Bind the listTasks Query. */ listTasks(): ListTasksOperation { return new ListTasksOperation(this); }

  /** Bind the getTaskList Query. */
  getTaskList(): GetTaskListOperation { return new GetTaskListOperation(this); }

  /** Bind the getTask Query. */
  getTask(): GetTaskOperation { return new GetTaskOperation(this); }

  /** Bind the listLinkedResources Query. */
  listLinkedResources(): ListLinkedResourcesOperation { return new ListLinkedResourcesOperation(this); }

  /** Bind the getLinkedResource Query. */
  getLinkedResource(): GetLinkedResourceOperation { return new GetLinkedResourceOperation(this); }

  private async resolve(call: Call): Promise<Credentials> {
    let credentials: Credentials;
    try {
      credentials = await resolveCredential(this.credentials, call, this.refreshDriver, call.context.cancellationSignal);
    } catch (error) {
      if (error instanceof ReauthorizationRequiredError) throw new ReadFailure('defect', 'AUTHENTICATION', 'To Do connection needs authorization');
      throw new ReadFailure('', 'TRANSPORT', 'To Do credential refresh failed');
    }
    const token = credentials.accessToken instanceof SecretString ? credentials.accessToken.reveal() : '';
    if (!isHeaderSafeCredential(token)) throw new ReadFailure('defect', 'AUTHENTICATION', 'To Do access token is unavailable');
    return credentials;
  }

  /** Read one Graph resource and validate its JSON object envelope. */
  async readOne(call: Call, path: string): Promise<GraphResource> {
    const credentials = await this.resolve(call);
    return this.readResource(call, graphRoot + path, credentials);
  }

  /** Read every Graph page within the connector's page and item limits. */
  async readCollection(call: Call, path: string): Promise<GraphResource[]> {
    const credentials = await this.resolve(call);
    let target = graphRoot + path;
    const seen = new Set<string>();
    const records: Array<Record<string, unknown>> = [];
    for (let page = 0; page < maxPages; page++) {
      if (seen.has(target)) throw new ReadFailure('invalidResponse', 'PROTOCOL', 'Graph repeated a page');
      seen.add(target);
      const raw = await this.readResource(call, target, credentials);
      const entries: unknown = raw.value;
      const nextLink: unknown = raw['@odata.nextLink'];
      if (!Array.isArray(entries) || !entries.every(isObject) || (nextLink != null && typeof nextLink !== 'string'))
        throw new ReadFailure('invalidResponse', 'PROTOCOL', 'Graph returned invalid collection JSON');
      if (records.length + entries.length > maxItems) throw new ReadFailure('invalidResponse', 'RESPONSE_TOO_LARGE', 'Graph collection exceeded the item limit');
      records.push(...entries);
      const next = nextLink;
      if (typeof next !== 'string' || !next) return records;
      let parsed: URL;
      try { parsed = new URL(next); } catch { throw new ReadFailure('invalidResponse', 'PROTOCOL', 'Graph returned an unsafe next page URL'); }
      if (!next.startsWith(graphRoot + '/') || parsed.host !== 'graph.microsoft.com' || next.includes('#') || parsed.pathname !== '/v1.0' + path)
        throw new ReadFailure('invalidResponse', 'PROTOCOL', 'Graph returned an unsafe next page URL');
      target = next;
    }
    throw new ReadFailure('invalidResponse', 'RESPONSE_TOO_LARGE', 'Graph collection exceeded the page limit');
  }
  private async readResource(call: Call, target: string, credentials: Credentials): Promise<GraphResource> {
    const token = credentials.accessToken.reveal();
    const request: ProviderRequest = {
      url: target, method: 'GET', headers: { Authorization: `Bearer ${token}`, Accept: 'application/json' },
      maxResponseBytes: this.maxResponseBytes, timeoutMs: 15_000, addressPolicy: 'publicHTTPS',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    let tooLarge = false;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        tooLarge = true;
      } else throw new ReadFailure('', 'TRANSPORT', 'Graph request failed');
    }
    if (response.status === 429 || response.status === 408 || response.status >= 500)
      throw new ReadFailure('', 'AVAILABILITY', 'Graph is temporarily unavailable', parseRetryAfter(header(response.headers, 'retry-after')));
    if (response.status === 404) throw new ReadFailure('notFound', 'NOT_FOUND', 'To Do list was not found');
    if (response.status !== 200) throw new ReadFailure('providerRejected', 'PROVIDER_REJECTION', 'Graph rejected the request');
    if (tooLarge || response.body.length > this.maxResponseBytes) throw new ReadFailure('invalidResponse', 'RESPONSE_TOO_LARGE', 'Graph response exceeded the limit');
    let raw: unknown;
    try { raw = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(response.body)) as unknown; }
    catch { throw new ReadFailure('invalidResponse', 'PROTOCOL', 'Graph returned invalid JSON'); }
    if (!isObject(raw))
      throw new ReadFailure('invalidResponse', 'PROTOCOL', 'Graph returned an invalid resource');
    if (reflectsCredential(raw, credentials))
      throw new ReadFailure('invalidResponse', 'PROTOCOL', 'Graph returned private credential material');
    return raw;
  }

}

/** List the signed-in person's To Do task lists. */
export class ListTaskListsOperation implements Query<ListTaskListsInput, TaskListsPage> {
  /** Bind a Microsoft To Do client. */ constructor(private readonly client: MicrosoftTodoClient) {}
  /** Return the manifest-generated Query contract. */ definition(): QueryDefinition { return ListTaskListsDefinition; }
  /** Classify Graph list responses using the Go branches. */
  async invoke(call: Call, _input: ListTaskListsInput): Promise<QueryAttempt<TaskListsPage>> {
    void _input;
    try {
      const records = await this.client.readCollection(call, '/me/todo/lists');
      const lists = records.map(decodeList);
      return newQueryBranch('listed', { lists });
    } catch (error) {
      if (!(error instanceof ReadFailure)) throw error;
      return failed('listTaskLists', error.branch === 'notFound' ? 'providerRejected' : error.branch, error, { lists: [] });
    }
  }
}

/** List tasks in a selected To Do list. */
export class ListTasksOperation implements Query<ListTasksInput, TasksPage> {
  /** Bind a Microsoft To Do client. */ constructor(private readonly client: MicrosoftTodoClient) {}
  /** Return the manifest-generated Query contract. */ definition(): QueryDefinition { return ListTasksDefinition; }
  /** Classify Graph task responses using the Go branches. */
  async invoke(call: Call, input: ListTasksInput): Promise<QueryAttempt<TasksPage>> {
    try {
      const records = await this.client.readCollection(call, listPath(input?.listId) + '/tasks');
      const tasks = records.map(decodeTask);
      return newQueryBranch('listed', { tasks });
    } catch (error) {
      if (!(error instanceof ReadFailure)) throw error;
      return failed('listTasks', error.branch, error, { tasks: [] });
    }
  }
}

function failed<T>(operation: string, branch: string, result: ReadFailure, empty: T): QueryAttempt<T> {
  const failure: Failure = { kind: result.kind, provider: 'microsoft-todo', operation, message: result.message };
  return branch ? newQueryBranch(branch, empty, {}, failure) : newQueryRetry(failure, result.retryAfterMs);
}
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name)?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }


/** Read the resource selected by getTaskList. */
export class GetTaskListOperation implements Query<GetTaskListInput, TaskList> {
  /** Bind a Microsoft To Do client. */
  constructor(private readonly client: MicrosoftTodoClient) {}

  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition { return GetTaskListDefinition; }

  /** Return the decoded Graph resource or the matching failure branch. */
  async invoke(call: Call, input: GetTaskListInput): Promise<QueryAttempt<TaskList>> {
    try {
      const path = listPath(input?.listId);
      const result = decodeList(await this.client.readOne(call, path));
      return newQueryBranch('retrieved', result);
    } catch (error) {
      if (!(error instanceof ReadFailure)) throw error;
      return failed('getTaskList', error.branch, error, { id: '', displayName: '' });
    }
  }
}


/** Read the resource selected by getTask. */
export class GetTaskOperation implements Query<GetTaskInput, Task> {
  /** Bind a Microsoft To Do client. */
  constructor(private readonly client: MicrosoftTodoClient) {}

  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition { return GetTaskDefinition; }

  /** Return the decoded Graph resource or the matching failure branch. */
  async invoke(call: Call, input: GetTaskInput): Promise<QueryAttempt<Task>> {
    try {
      const path = taskPath(input?.listId, input?.taskId);
      const result = decodeTask(await this.client.readOne(call, path));
      return newQueryBranch('retrieved', result);
    } catch (error) {
      if (!(error instanceof ReadFailure)) throw error;
      return failed('getTask', error.branch, error, { id: '', title: '', status: '' });
    }
  }
}


/** Read the resource selected by listLinkedResources. */
export class ListLinkedResourcesOperation implements Query<ListLinkedResourcesInput, LinkedResourcesPage> {
  /** Bind a Microsoft To Do client. */
  constructor(private readonly client: MicrosoftTodoClient) {}

  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition { return ListLinkedResourcesDefinition; }

  /** Return the decoded Graph resource or the matching failure branch. */
  async invoke(call: Call, input: ListLinkedResourcesInput): Promise<QueryAttempt<LinkedResourcesPage>> {
    try {
      const path = taskPath(input?.listId, input?.taskId) + '/linkedResources';
      const result = { resources: (await this.client.readCollection(call, path)).map(decodeLinkedResource) };
      return newQueryBranch('listed', result);
    } catch (error) {
      if (!(error instanceof ReadFailure)) throw error;
      return failed('listLinkedResources', error.branch, error, { resources: [] });
    }
  }
}


/** Read the resource selected by getLinkedResource. */
export class GetLinkedResourceOperation implements Query<GetLinkedResourceInput, LinkedResource> {
  /** Bind a Microsoft To Do client. */
  constructor(private readonly client: MicrosoftTodoClient) {}

  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition { return GetLinkedResourceDefinition; }

  /** Return the decoded Graph resource or the matching failure branch. */
  async invoke(call: Call, input: GetLinkedResourceInput): Promise<QueryAttempt<LinkedResource>> {
    try {
      const path = taskPath(input?.listId, input?.taskId) + '/linkedResources/' + segment(input?.resourceId);
      const result = decodeLinkedResource(await this.client.readOne(call, path));
      return newQueryBranch('retrieved', result);
    } catch (error) {
      if (!(error instanceof ReadFailure)) throw error;
      return failed('getLinkedResource', error.branch, error, { id: '', displayName: '', applicationName: '', externalId: '', webUrl: '' });
    }
  }
}

function segment(identifier: unknown): string {
  if (typeof identifier !== 'string' || !identifier.trim() || /[\r\n]/.test(identifier))
    throw new ReadFailure('defect', 'VALIDATION', 'A To Do resource ID is required');
  try {
    return encodeURIComponent(identifier)
      .replace(/[!'()*]/g, character => '%' + character.charCodeAt(0).toString(16).toUpperCase())
      .replace(/%(24|26|2B|3A|3D|40)/g, (_, hex: string) => String.fromCharCode(Number.parseInt(hex, 16)));
  } catch {
    throw new ReadFailure('defect', 'VALIDATION', 'A To Do resource ID has invalid Unicode');
  }
}

function listPath(listId: unknown): string {
  return '/me/todo/lists/' + segment(listId);
}

function taskPath(listId: unknown, taskId: unknown): string {
  return listPath(listId) + '/tasks/' + segment(taskId);
}

function resourceText(record: GraphResource, field: string, required = false): string {
  const value = record[field];
  if (value == null && !required) return '';
  if (typeof value !== 'string' || (required && !value))
    throw new ReadFailure('invalidResponse', 'PROTOCOL', 'Graph returned an invalid resource field');
  return value;
}

function decodeList(record: GraphResource): TaskList {
  return { id: resourceText(record, 'id', true), displayName: resourceText(record, 'displayName', true) };
}

function decodeTask(record: GraphResource): Task {
  return { id: resourceText(record, 'id', true), title: resourceText(record, 'title', true), status: resourceText(record, 'status') };
}

function decodeLinkedResource(record: GraphResource): LinkedResource {
  return {
    id: resourceText(record, 'id', true), displayName: resourceText(record, 'displayName', true),
    applicationName: resourceText(record, 'applicationName'), externalId: resourceText(record, 'externalId'),
    webUrl: resourceText(record, 'webUrl'),
  };
}

function reflectsCredential(document: unknown, credentials: Credentials): boolean {
  const secrets = [credentials.accessToken, credentials.oauthClientSecret, credentials.refreshToken]
    .filter(value => value instanceof SecretString).map(value => value.reveal()).filter(Boolean);
  const pending: unknown[] = [document];
  while (pending.length) {
    const value = pending.pop();
    if (typeof value === 'string' && secrets.some(secret => value.includes(secret))) return true;
    if (Array.isArray(value)) {
      for (const item of value) pending.push(item);
    } else if (isObject(value)) {
      for (const [key, item] of Object.entries(value)) pending.push(key, item);
    }
  }
  return false;
}
