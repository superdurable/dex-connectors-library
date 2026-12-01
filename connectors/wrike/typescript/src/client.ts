// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, type Mutation, type MutationAttempt, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, encodeQueryValues, isHeaderSafeCredential, ProviderStalledError, ProviderTransportError, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import { CreateTaskDefinition, DeleteTaskDefinition, GetTaskDefinition, ListTasksDefinition, UpdateTaskDefinition } from './generated/definitions.js';
import type { Config, Credentials, TaskStatus, GetTaskInput, CreateTaskInput, DeleteTaskInput, ListTasksInput, TaskPage, UpdateTaskInput } from './generated/models.js';

const defaultBaseURL = 'https://www.wrike.com/api/v4';
const emptyTask = (): TaskStatus => ({ id: '', status: '', title: '' });

/** Injectable provider sender for tests and local applications. */
export interface WrikeClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'tooLarge' | 'interrupted';
}

/** Authenticated Wrike REST API client for task metadata. */
export class WrikeClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate provider configuration without contacting Wrike. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: WrikeClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Wrike configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Wrike request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the getTask Query. */ getTask(): GetTaskOperation { return new GetTaskOperation(this); }

  /** Bind a folder's task listing. */
  listTasks(): ListTasksOperation { return new ListTasksOperation(this); }
  /** Bind the fenced task creation. */
  createTask(): CreateTaskOperation { return new CreateTaskOperation(this); }
  /** Bind the absolute task update. */
  updateTask(): UpdateTaskOperation { return new UpdateTaskOperation(this); }
  /** Bind the task deletion. */
  deleteTask(): DeleteTaskOperation { return new DeleteTaskOperation(this); }

  /** Resolve the API token and send one bounded task lookup. */
  async get(call: Call, taskID: string): Promise<Exchange> {
    return this.request(call, 'GET', taskPath(taskID));
  }

  /** Resolve a header-safe token for this attempt. */
  async resolveAPIToken(call: Call): Promise<string> {
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      const apiToken = credentials.apiToken instanceof SecretString ? credentials.apiToken.reveal() : '';
      return isHeaderSafeCredential(apiToken) ? apiToken : '';
    } catch { return ''; }
  }

  /** Send one bounded request, using the fence signal when dispatching a create. */
  async request(call: Call, method: string, path: string,
    signal: AbortSignal = call.context.cancellationSignal, suppliedToken?: string): Promise<Exchange> {
    const apiToken = suppliedToken ?? await this.resolveAPIToken(call);
    if (!apiToken) return emptyExchange('credential');
    const request: ProviderRequest = {
      url: `${this.baseURL}${path}`, method,
      headers: { Accept: 'application/json', Authorization: `Bearer ${apiToken}` },
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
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
        return { status: error.status, body: new Uint8Array(), retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after')), error: 'interrupted' };
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Read one task's ID, title, and status. */
export class GetTaskOperation implements Query<GetTaskInput, TaskStatus> {
  /** Bind the provider client. */ constructor(private readonly client: WrikeClient) {}
  /** Return the generated Query task. */ definition(): QueryDefinition { return GetTaskDefinition; }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(call: Call, input: GetTaskInput): Promise<QueryAttempt<TaskStatus>> {
    if (!isValidTaskID(input?.taskId))
      return terminal('defect', 'VALIDATION', 'task ID must be 1–256 URL-safe characters');
    const exchange = await this.client.get(call, input.taskId);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Wrike credentials are unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'Wrike request failed');
    if (exchange.status === 429) return retry('RATE_LIMIT', 'Wrike rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'Wrike is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status === 404) return terminal('notFound', 'NOT_FOUND', 'Wrike did not expose the task');
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `Wrike rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Wrike response exceeded the configured limit');
    if (exchange.error) return retry('TRANSPORT', 'Wrike response was interrupted');
    const taskStatus = singleTask(exchange.body);
    if (!taskStatus || taskStatus.id !== input.taskId || !taskStatus.status.trim()) return terminal('invalidResponse', 'PROTOCOL', 'Wrike returned invalid task JSON');
    return newQueryBranch('found', taskStatus);
  }
}

function isValidTaskID(value: unknown): value is string {
  return typeof value === 'string' && value !== '.' && value !== '..' && /^[a-zA-Z0-9_:.=-]{1,256}$/.test(value);
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'wrike', operation: 'getTask', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<TaskStatus> { return newQueryBranch(branch, emptyTask(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<TaskStatus> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
/** Read a bounded page of task identities from a folder. */
export class ListTasksOperation implements Query<ListTasksInput, TaskPage> {
  /** Bind the provider client. */
  constructor(private readonly client: WrikeClient) {}
  /** Return the manifest Query contract. */
  definition() { return ListTasksDefinition; }
  /** Request one page and preserve its opaque continuation token. */
  async invoke(call: Call, input: ListTasksInput): Promise<QueryAttempt<TaskPage>> {
    const operation = 'listTasks';
    const empty: TaskPage = { data: [] };
    const fail = (branch: string, kind: Failure['kind'], message: string) =>
      newQueryBranch(branch, empty, {}, writeFailure(operation, kind, message));
    const pageSize = input.pageSize ?? 0;
    const cursor = input.nextPageToken ?? '';
    if (!isValidTaskID(input.folderId) || !Number.isSafeInteger(pageSize) || pageSize < 0 || pageSize > 1000 || Buffer.byteLength(cursor) > 2048) {
      return fail('defect', 'VALIDATION', 'folder ID or pagination is invalid');
    }
    const path = folderTasksPath(input.folderId, {
      title: input.title ? [input.title] : [],
      pageSize: pageSize ? [String(pageSize)] : [],
      nextPageToken: cursor ? [cursor] : [],
    });
    const exchange = await this.client.request(call, 'GET', path);
    if (exchange.error === 'credential') return fail('defect', 'AUTHENTICATION', 'Wrike credentials are unavailable');
    if (exchange.error === 'request') return newQueryRetry(writeFailure(operation, 'TRANSPORT', 'Wrike request failed'));
    if (exchange.status === 429 || exchange.status === 408 || exchange.status >= 500) {
      const kind = exchange.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY';
      return newQueryRetry(writeFailure(operation, kind, 'Wrike is temporarily unavailable'), exchange.retryAfterMs);
    }
    if (exchange.status !== 200) return fail('providerRejected', 'PROVIDER_REJECTION', `Wrike rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return fail('invalidResponse', 'RESPONSE_TOO_LARGE', 'Wrike response exceeded the configured limit');
    if (exchange.error) return newQueryRetry(writeFailure(operation, 'TRANSPORT', 'Wrike response was interrupted'));
    const page = taskEnvelope(exchange.body);
    if (!page || (page.nextPageToken != null && typeof page.nextPageToken !== 'string')) {
      return fail('invalidResponse', 'PROTOCOL', 'Wrike returned invalid task page JSON');
    }
    const data: TaskStatus[] = [];
    for (const entry of page.data) {
      const task = taskStatus(entry);
      if (!task) return fail('invalidResponse', 'PROTOCOL', 'Wrike returned an incomplete task');
      data.push(task);
    }
    return newQueryBranch('found', { data, ...(page.nextPageToken ? { nextPageToken: page.nextPageToken } : {}) });
  }
}

/** Create a task with a durable bound on possible sends. */
export class CreateTaskOperation implements Mutation<CreateTaskInput, TaskStatus> {
  /** Bind the provider client. */
  constructor(private readonly client: WrikeClient) {}
  /** Return the manifest Mutation contract. */
  definition() { return CreateTaskDefinition; }
  /** Use the Dex call ID to correlate durable dispatch attempts. */
  idempotencyKey(callId: string): string { return callId; }
  /** Create a task and read back any previously checkpointed provider ID. */
  async invoke(call: Call, input: CreateTaskInput): Promise<MutationAttempt<TaskStatus>> {
    if (!isValidTaskID(input.folderId) || !input.title.trim()) {
      return mutationFailure('createTask', 'defect', 'VALIDATION', 'folder ID and title are required');
    }
    const path = folderTasksPath(input.folderId, { title: [input.title], description: input.description ? [input.description] : [] });
    return writeTask(this.client, call, 'createTask', 'POST', path, 'created');
  }
}

/** Replace a task's title or status. */
export class UpdateTaskOperation implements Mutation<UpdateTaskInput, TaskStatus> {
  /** Bind the provider client. */
  constructor(private readonly client: WrikeClient) {}
  /** Return the manifest Mutation contract. */
  definition() { return UpdateTaskDefinition; }
  /** Use the Dex call ID for this repeat-safe update. */
  idempotencyKey(callId: string): string { return callId; }
  /** Send one absolute task update. */
  async invoke(call: Call, input: UpdateTaskInput): Promise<MutationAttempt<TaskStatus>> {
    const { taskId, title, status } = input;
    if (!isValidTaskID(taskId) || !(title || status) || (status && !taskStatuses.has(status))) {
      return mutationFailure('updateTask', 'defect', 'VALIDATION', 'task ID, title, or status is invalid');
    }
    const parameters = encodeQueryValues({ title: title ? [title] : [], status: status ? [status] : [] });
    return writeTask(this.client, call, 'updateTask', 'PUT', taskPath(taskId) + '?' + parameters, 'updated');
  }
}

/** Move a task to the Recycle Bin by stable ID. */
export class DeleteTaskOperation implements Mutation<DeleteTaskInput, TaskStatus> {
  /** Bind the provider client. */
  constructor(private readonly client: WrikeClient) {}
  /** Return the manifest Mutation contract. */
  definition() { return DeleteTaskDefinition; }
  /** Use the Dex call ID for this repeat-safe deletion. */
  idempotencyKey(callId: string): string { return callId; }
  /** Send one delete request and validate the returned task. */
  async invoke(call: Call, input: DeleteTaskInput): Promise<MutationAttempt<TaskStatus>> {
    if (!isValidTaskID(input.taskId)) return mutationFailure('deleteTask', 'defect', 'VALIDATION', 'task ID is invalid');
    return writeTask(this.client, call, 'deleteTask', 'DELETE', taskPath(input.taskId), 'deleted');
  }
}

const taskStatuses = new Set(['Active', 'Deferred', 'Completed', 'Cancelled']);
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

async function writeTask(client: WrikeClient, call: Call, operation: string, method: string, path: string, success: string): Promise<MutationAttempt<TaskStatus>> {
  let fence: ReturnType<typeof newFence> | undefined;
  let priorSends = 0;
  if (operation === 'createTask') {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(CreateTaskDefinition);
    try { fence = newFence(call, CreateTaskDefinition.stepDefaults?.executeMethodTimeoutMs ?? 0, { maxSends }); }
    catch { return mutationFailure(operation, 'defect', 'LOCAL_DEFECT', 'dispatch fence is unavailable'); }
    const decision = fence.decide();
    if (decision.marker?.providerId) return readBackTask(client, call, decision.marker.providerId);
    if (decision.kind === 'failClosed') return writeRetry(operation, 'AVAILABILITY', 'task dispatch checkpoint is unavailable');
    if (decision.kind === 'readBackRequired') return createUncertain('TRANSPORT', 'task create outcome cannot be confirmed after the send cap');
    priorSends = decision.priorSendUpperBound ?? 0;
  }
  const token = await client.resolveAPIToken(call);
  if (!token) {
    if (priorSends) return writeRetry(operation, 'AUTHENTICATION', 'Wrike credentials are unavailable');
    if (fence) {
      try { await fence.recordNotSent(); }
      catch { return writeRetry(operation, 'AVAILABILITY', 'credential checkpoint is unavailable'); }
    }
    return mutationFailure(operation, 'defect', 'AUTHENTICATION', 'Wrike credentials are unavailable');
  }
  const send = (signal: AbortSignal) => client.request(call, method, path, signal, token);
  let exchange: Exchange;
  try { exchange = await (fence ? fence.dispatch(send) : send(call.context.cancellationSignal)); }
  catch (error) {
    if (error instanceof CheckpointError || error instanceof InsufficientTimeError ||
      error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError)) {
      return writeRetry(operation, 'AVAILABILITY', 'provider request was not sent');
    }
    return writeRetry(operation, 'TRANSPORT', 'Wrike write failed');
  }
  if (exchange.error === 'request') return writeRetry(operation, 'TRANSPORT', 'Wrike write failed');
  if (exchange.status === 429 || exchange.status === 503) {
    if (fence && !await recordCanResend(fence)) return writeRetry(operation, 'AVAILABILITY', 'retry checkpoint is unavailable');
    const kind = exchange.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY';
    return writeRetry(operation, kind, 'Wrike asked to retry the write', exchange.retryAfterMs);
  }
  if (exchange.status < 200 || exchange.status >= 300) {
    if (priorSends || !isDefiniteRefusal(exchange)) return writeRetry(operation, 'AVAILABILITY', 'Wrike write outcome is unknown');
    if (fence && !await recordCanResend(fence)) return writeRetry(operation, 'AVAILABILITY', 'refusal checkpoint is unavailable');
    if (exchange.status === 404 && operation !== 'createTask') return mutationFailure(operation, 'notFound', 'NOT_FOUND', 'Wrike task was not found');
    return mutationFailure(operation, 'providerRejected', 'PROVIDER_REJECTION', `Wrike rejected HTTP ${exchange.status}`);
  }
  if (exchange.error) return writeRetry(operation, 'RESPONSE_TOO_LARGE', 'Wrike write response exceeded the configured limit');
  if (Buffer.from(exchange.body).includes(token)) return writeRetry(operation, 'PROTOCOL', 'Wrike write response could not be trusted');
  const task = singleTask(exchange.body);
  if (!task) return writeRetry(operation, 'PROTOCOL', 'Wrike write response is invalid');
  if (fence) {
    try { await fence.recordProviderId(task.id); }
    catch { return writeRetry(operation, 'AVAILABILITY', 'task identity checkpoint is unavailable'); }
  }
  return newMutationBranch(success, task);
}

async function recordCanResend(fence: ReturnType<typeof newFence>): Promise<boolean> {
  try { await fence.recordCanResend(); return true; }
  catch { return false; }
}

async function readBackTask(client: WrikeClient, call: Call, taskID: string): Promise<MutationAttempt<TaskStatus>> {
  if (!isValidTaskID(taskID)) return createUncertain('PROTOCOL', 'created task could not be confirmed');
  const exchange = await client.get(call, taskID);
  if (exchange.error || exchange.status === 429 || exchange.status >= 500) return writeRetry('createTask', 'AVAILABILITY', 'created task read-back is unavailable');
  if (exchange.status === 200) {
    const task = singleTask(exchange.body);
    if (task?.id === taskID) return newMutationBranch('created', task);
  }
  return createUncertain('PROTOCOL', 'created task could not be confirmed');
}

function isDefiniteRefusal(exchange: Exchange): boolean {
  if (exchange.error || !refusalStatuses.has(exchange.status)) return false;
  const body = parseJSON(exchange.body);
  return isObject(body) && !Object.hasOwn(body, 'id') && !Object.hasOwn(body, 'data') &&
    typeof body.error === 'string' && !!body.error && typeof body.errorDescription === 'string' && !!body.errorDescription;
}

function taskPath(taskID: string): string { return '/tasks/' + encodeID(taskID); }

function folderTasksPath(folderID: string, parameters: Record<string, string[]>): string {
  const query = encodeQueryValues(parameters);
  return `/folders/${encodeID(folderID)}/tasks` + (query ? '?' + query : '');
}

function encodeID(value: string): string { return encodeURIComponent(value).replace(/%3A/g, ':').replace(/%3D/g, '='); }

function parseJSON(body: Uint8Array): unknown {
  try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; }
  catch { return undefined; }
}

function taskEnvelope(body: Uint8Array): { data: unknown[]; nextPageToken: unknown } | undefined {
  const document = parseJSON(body);
  return isObject(document) && document.kind === 'tasks' && Array.isArray(document.data)
    ? { data: document.data as unknown[], nextPageToken: document.nextPageToken } : undefined;
}

function taskStatus(data: unknown): TaskStatus | undefined {
  if (!isObject(data) || !isValidTaskID(data.id) || typeof data.title !== 'string' || !data.title.trim() ||
    typeof data.status !== 'string' || !data.status) return undefined;
  return { id: data.id, title: data.title, status: data.status };
}

function singleTask(body: Uint8Array): TaskStatus | undefined {
  const tasks = taskEnvelope(body)?.data;
  return tasks?.length === 1 ? taskStatus(tasks[0]) : undefined;
}

function writeFailure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { provider: 'wrike', operation, kind, message };
}

function mutationFailure(operation: string, branch: string, kind: Failure['kind'], message: string): MutationAttempt<TaskStatus> {
  return newMutationBranch(branch, emptyTask(), {}, writeFailure(operation, kind, message));
}

function writeRetry(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<TaskStatus> {
  return newMutationRetry(writeFailure(operation, kind, message), delay);
}

function createUncertain(kind: Failure['kind'], message: string): MutationAttempt<TaskStatus> {
  return newMutationUncertain(emptyTask(), writeFailure('createTask', kind, message));
}
