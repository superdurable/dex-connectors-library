// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { GetTaskDefinition, ListTasksDefinition, CreateTaskDefinition, UpdateTaskDefinition, DeleteTaskDefinition, ListProjectsDefinition, GetProjectDefinition, CreateProjectDefinition, UpdateProjectDefinition } from './generated/definitions.js';
import type { Config, Credentials, TaskSummary, GetTaskInput, CreateProjectInput, CreateTaskInput, DeleteTaskInput, DeleteTaskOutput, GetProjectInput, ListProjectsInput, ListTasksInput, ProjectID, ProjectPage, ProjectSummary, TaskPage, UpdateProjectInput, UpdateTaskInput } from './generated/models.js';

const emptyTask = (): TaskSummary => ({ id: '', status: '', name: '' });

/** Injectable provider sender for tests and local applications. */
export interface TeamworkClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'interrupted' | 'tooLarge';
}

const providerRequest = Symbol('Teamwork provider request');

/** Authenticated Teamwork REST API client for bounded task and project requests. */
export class TeamworkClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate provider configuration without contacting Teamwork. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: TeamworkClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Teamwork configuration and credentials are required');
    if (!config.baseUrl) throw new TypeError('Teamwork site URL is required');
    this.baseURL = validateBaseURL(config.baseUrl);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Teamwork request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the getTask Query. */ getTask(): GetTaskOperation { return new GetTaskOperation(this); }

  /** List one page of Teamwork task summaries. */
  listTasks(): ListTasksOperation { return new ListTasksOperation(this); }
  /** Create one task in a Teamwork task list. */
  createTask(): CreateTaskOperation { return new CreateTaskOperation(this); }
  /** Replace the name of a Teamwork task. */
  updateTask(): UpdateTaskOperation { return new UpdateTaskOperation(this); }
  /** Delete a Teamwork task by ID. */
  deleteTask(): DeleteTaskOperation { return new DeleteTaskOperation(this); }
  /** List one page of Teamwork project summaries. */
  listProjects(): ListProjectsOperation { return new ListProjectsOperation(this); }
  /** Read the identity, name, and status of a Teamwork project. */
  getProject(): GetProjectOperation { return new GetProjectOperation(this); }
  /** Create one Teamwork project. */
  createProject(): CreateProjectOperation { return new CreateProjectOperation(this); }
  /** Replace the name of a Teamwork project. */
  updateProject(): UpdateProjectOperation { return new UpdateProjectOperation(this); }

  /** Resolve the API token and send one bounded task lookup. */
  async get(call: Call, taskID: string): Promise<Exchange> {
    return this[providerRequest](call, 'GET', '/projects/api/v3/tasks/' + encodeURIComponent(taskID) + '.json');
  }

  private async resolveToken(call: Call): Promise<string | undefined> {
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      const token = credentials.apiToken instanceof SecretString ? credentials.apiToken.reveal() : '';
      return token && isHeaderSafeCredential(token) ? token : undefined;
    } catch { return undefined; }
  }

  async [providerRequest](call: Call, method: 'GET' | 'POST' | 'PATCH' | 'PUT' | 'DELETE', path: string, payload?: object, signal = call.context.cancellationSignal): Promise<Exchange> {
    const token = await this.resolveToken(call);
    if (!token) return emptyExchange('credential');
    const request: ProviderRequest = {
      url: this.baseURL + path, method,
      headers: { Accept: 'application/json', Authorization: `Basic ${Buffer.from(token + ":").toString("base64")}`, ...(payload ? { 'Content-Type': 'application/json' } : {}) },
      ...(payload ? { body: Buffer.from(JSON.stringify(payload)) } : {}),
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
      } else if (error instanceof ProviderTransportError && error.status !== undefined) {
        return { status: error.status, body: new Uint8Array(), retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after')), error: 'interrupted' };
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Read one task's ID, name, and status. */
export class GetTaskOperation implements Query<GetTaskInput, TaskSummary> {
  /** Bind the provider client. */ constructor(private readonly client: TeamworkClient) {}
  /** Return the generated Query task. */ definition(): QueryDefinition { return GetTaskDefinition; }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(call: Call, input: GetTaskInput): Promise<QueryAttempt<TaskSummary>> {
    if (!isValidTaskID(input?.taskId))
      return terminal('defect', 'VALIDATION', 'task ID must be a positive decimal integer');
    const exchange = await this.client.get(call, input.taskId);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Teamwork credentials are unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'Teamwork request failed');
    if (exchange.status === 429) return retry('RATE_LIMIT', 'Teamwork rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'Teamwork is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status === 404) return terminal('notFound', 'NOT_FOUND', 'Teamwork did not expose the task');
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `Teamwork rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Teamwork response exceeded the configured limit');
    if (exchange.error) return retry('TRANSPORT', 'Teamwork response was interrupted');
    const taskSummary = decodeTask(exchange.body, input.taskId);
    if (!taskSummary) return terminal('invalidResponse', 'PROTOCOL', 'Teamwork returned invalid task JSON');
    return newQueryBranch('found', taskSummary);
  }
}

function isValidTaskID(value: unknown): value is string {
  return typeof value === 'string' && /^[1-9][0-9]{0,18}$/.exec(value)?.[0] === value && BigInt(value) <= 9007199254740991n;
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'teamwork', operation: 'getTask', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<TaskSummary> { return newQueryBranch(branch, emptyTask(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<TaskSummary> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function decodeTask(body: Uint8Array, taskID: string): TaskSummary | undefined {
  let raw: unknown;
  try { raw = JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; }
  if (!isObject(raw)) return undefined;
  if (!isObject(raw.task) || typeof raw.task.id !== 'number' || !Number.isSafeInteger(raw.task.id) ||
    String(raw.task.id) !== taskID || typeof raw.task.status !== 'string' || !raw.task.status.trim() ||
    typeof raw.task.name !== 'string' || !raw.task.name.trim()) return undefined;
  return { id: taskID, status: raw.task.status, name: raw.task.name };
}


/** List one page of Teamwork task summaries. */
export class ListTasksOperation implements Query<ListTasksInput, TaskPage> {
  /** Bind the provider client. */ constructor(private readonly client: TeamworkClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return ListTasksDefinition; }

  /** Validate the input and classify the provider outcome. */
  async invoke(call: Call, input: ListTasksInput): Promise<QueryAttempt<TaskPage>> {
    const operation = 'listTasks';
    const page = pageParameters(input.page, input.pageSize);
    if (!page) return queryBranch(operation, emptyTaskPage, 'defect', 'VALIDATION', 'invalid page selection');
    const [number, size] = page;
    return query(this.client, call, operation, pagePath('/projects/api/v3/tasks.json', number, size), 'listed', emptyTaskPage,
      document => ({ page: number, tasks: summaries(document, 'tasks') }));
  }
}


/** Create one task in a Teamwork task list. */
export class CreateTaskOperation implements Mutation<CreateTaskInput, TaskSummary> {
  /** Bind the provider client. */ constructor(private readonly client: TeamworkClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition { return CreateTaskDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the input and classify the provider outcome. */
  async invoke(call: Call, input: CreateTaskInput): Promise<MutationAttempt<TaskSummary>> {
    const operation = 'createTask';
    if (!isValidTaskID(input.tasklistId) || !input.name.trim()) {
      return mutationBranch(operation, emptyTask(), 'defect', 'VALIDATION', 'task list ID and name are required');
    }
    return create(this.client, call, operation, 'task', `/projects/api/v3/tasklists/${input.tasklistId}/tasks.json`,
      input.name, this.definition(), emptyTask(), document => summary(field(document, 'task')));
  }
}


/** Replace the name of a Teamwork task. */
export class UpdateTaskOperation implements Mutation<UpdateTaskInput, TaskSummary> {
  /** Bind the provider client. */ constructor(private readonly client: TeamworkClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition { return UpdateTaskDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the input and classify the provider outcome. */
  async invoke(call: Call, input: UpdateTaskInput): Promise<MutationAttempt<TaskSummary>> {
    const operation = 'updateTask';
    if (!isValidTaskID(input.taskId) || !input.name.trim()) {
      return mutationBranch(operation, emptyTask(), 'defect', 'VALIDATION', 'task ID and name are required');
    }
    const response = await this.client[providerRequest](call, 'PATCH', `/projects/api/v3/tasks/${input.taskId}.json`, { task: { name: input.name } });
    return updated(operation, 'task', response, emptyTask(), document => matchingSummary(document, 'task', input.taskId));
  }
}


/** Delete a Teamwork task by ID. */
export class DeleteTaskOperation implements Mutation<DeleteTaskInput, DeleteTaskOutput> {
  /** Bind the provider client. */ constructor(private readonly client: TeamworkClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition { return DeleteTaskDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the input and classify the provider outcome. */
  async invoke(call: Call, input: DeleteTaskInput): Promise<MutationAttempt<DeleteTaskOutput>> {
    const operation = 'deleteTask';
    if (!isValidTaskID(input.taskId)) return mutationBranch(operation, emptyDeletion, 'defect', 'VALIDATION', 'task ID is invalid');
    const response = await this.client[providerRequest](call, 'DELETE', `/projects/api/v3/tasks/${input.taskId}.json`);
    const shouldRetry = retryFailure(operation, response);
    if (shouldRetry) return newMutationRetry(shouldRetry, response.retryAfterMs);
    if (response.error === 'credential') return mutationBranch(operation, emptyDeletion, 'defect', 'AUTHENTICATION', 'credentials unavailable');
    const refused = isDefiniteRefusal(response);
    if ((response.status === 204 && !response.error && !response.body.length) || (response.status === 404 && refused)) {
      return newMutationBranch('deleted', { id: input.taskId });
    }
    if (refused) return mutationBranch(operation, emptyDeletion, 'providerRejected', 'PROVIDER_REJECTION', 'Teamwork rejected task delete');
    return mutationRetry(operation, 'AVAILABILITY', 'task delete outcome unknown', response.retryAfterMs);
  }
}


/** List one page of Teamwork project summaries. */
export class ListProjectsOperation implements Query<ListProjectsInput, ProjectPage> {
  /** Bind the provider client. */ constructor(private readonly client: TeamworkClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return ListProjectsDefinition; }

  /** Validate the input and classify the provider outcome. */
  async invoke(call: Call, input: ListProjectsInput): Promise<QueryAttempt<ProjectPage>> {
    const operation = 'listProjects';
    const page = pageParameters(input.page, input.pageSize);
    if (!page) return queryBranch(operation, emptyProjectPage, 'defect', 'VALIDATION', 'invalid project page');
    const [number, size] = page;
    return query(this.client, call, operation, pagePath('/projects/api/v3/projects.json', number, size), 'listed', emptyProjectPage,
      document => ({ page: number, projects: summaries(document, 'projects') }));
  }
}


/** Read the identity, name, and status of a Teamwork project. */
export class GetProjectOperation implements Query<GetProjectInput, ProjectSummary> {
  /** Bind the provider client. */ constructor(private readonly client: TeamworkClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetProjectDefinition; }

  /** Validate the input and classify the provider outcome. */
  async invoke(call: Call, input: GetProjectInput): Promise<QueryAttempt<ProjectSummary>> {
    const operation = 'getProject';
    if (!isValidTaskID(input.projectId)) return queryBranch(operation, emptyProject, 'defect', 'VALIDATION', 'project ID invalid');
    return query(this.client, call, operation, `/projects/api/v3/projects/${input.projectId}.json`, 'found', emptyProject,
      document => matchingSummary(document, 'project', input.projectId), true);
  }
}


/** Create one Teamwork project. */
export class CreateProjectOperation implements Mutation<CreateProjectInput, ProjectID> {
  /** Bind the provider client. */ constructor(private readonly client: TeamworkClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition { return CreateProjectDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the input and classify the provider outcome. */
  async invoke(call: Call, input: CreateProjectInput): Promise<MutationAttempt<ProjectID>> {
    const operation = 'createProject';
    if (!input.name.trim()) return mutationBranch(operation, emptyProjectID, 'defect', 'VALIDATION', 'project name required');
    return create(this.client, call, operation, 'project', '/projects.json', input.name, this.definition(), emptyProjectID, document => {
      const id = field(document, 'id');
      if (!isValidTaskID(id) || field(document, 'STATUS') !== 'Created') throw new TypeError('invalid project creation');
      return { id };
    });
  }
}


/** Replace the name of a Teamwork project. */
export class UpdateProjectOperation implements Mutation<UpdateProjectInput, ProjectID> {
  /** Bind the provider client. */ constructor(private readonly client: TeamworkClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition { return UpdateProjectDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the input and classify the provider outcome. */
  async invoke(call: Call, input: UpdateProjectInput): Promise<MutationAttempt<ProjectID>> {
    const operation = 'updateProject';
    if (!isValidTaskID(input.projectId) || !input.name.trim()) {
      return mutationBranch(operation, emptyProjectID, 'defect', 'VALIDATION', 'project ID and name required');
    }
    const response = await this.client[providerRequest](call, 'PUT', `/projects/${input.projectId}.json`, { project: { name: input.name } });
    return updated(operation, 'project', response, emptyProjectID, document => {
      if (field(document, 'STATUS') !== 'OK') throw new TypeError('invalid project update');
      return { id: input.projectId };
    });
  }
}

type Document = Record<string, unknown>;
const emptyTaskPage: TaskPage = { tasks: [], page: 0 };
const emptyProjectPage: ProjectPage = { projects: [], page: 0 };
const emptyProject: ProjectSummary = { id: '', name: '', status: '' };
const emptyProjectID: ProjectID = { id: '' };
const emptyDeletion: DeleteTaskOutput = { id: '' };
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

async function query<Output>(
  client: TeamworkClient, call: Call, operation: string, path: string, success: string, empty: Output,
  decode: (document: Document) => Output, hasNotFoundBranch = false,
): Promise<QueryAttempt<Output>> {
  const response = await client[providerRequest](call, 'GET', path);
  const retry = retryFailure(operation, response);
  if (retry) return newQueryRetry(retry, response.retryAfterMs);
  if (response.error === 'credential') return queryBranch(operation, empty, 'defect', 'AUTHENTICATION', 'credentials unavailable');
  if (response.status === 404 && hasNotFoundBranch) return queryBranch(operation, empty, 'notFound', 'NOT_FOUND', 'project not found');
  if (response.status !== 200) return queryBranch(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', 'Teamwork rejected the request');
  if (response.error) return queryBranch(operation, empty, 'invalidResponse', 'RESPONSE_TOO_LARGE', 'Teamwork response exceeded limit');
  try { return newQueryBranch(success, decode(parseDocument(response.body))); }
  catch { return queryBranch(operation, empty, 'invalidResponse', 'PROTOCOL', 'Teamwork response invalid'); }
}

function updated<Output>(
  operation: string, resource: string, response: Exchange, empty: Output, decode: (document: Document) => Output,
): MutationAttempt<Output> {
  const retry = retryFailure(operation, response);
  if (retry) return newMutationRetry(retry, response.retryAfterMs);
  if (response.error === 'credential') return mutationBranch(operation, empty, 'defect', 'AUTHENTICATION', 'credentials unavailable');
  if (response.status !== 200) {
    if (isDefiniteRefusal(response)) {
      if (response.status === 404) return mutationBranch(operation, empty, 'notFound', 'NOT_FOUND', `${resource} not found`);
      return mutationBranch(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', `Teamwork rejected ${resource} update`);
    }
    return mutationRetry(operation, 'AVAILABILITY', `${resource} update outcome unknown`, response.retryAfterMs);
  }
  if (response.error) return mutationRetry(operation, 'RESPONSE_TOO_LARGE', `${resource} response exceeded limit`);
  try { return newMutationBranch('updated', decode(parseDocument(response.body))); }
  catch { return mutationRetry(operation, 'PROTOCOL', `${resource} response invalid`); }
}

async function create<Output>(
  client: TeamworkClient, call: Call, operation: string, resource: 'task' | 'project', path: string, name: string,
  definition: MutationDefinition, empty: Output, decode: (document: Document) => Output,
): Promise<MutationAttempt<Output>> {
  const maxSends = call.maxSendsOverride ?? definitionMaxSends(definition);
  let fence: Fence;
  try { fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
  catch { return mutationBranch(operation, empty, 'defect', 'LOCAL_DEFECT', 'create checkpoint unavailable'); }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return mutationRetry(operation, 'AVAILABILITY', 'create checkpoint unavailable');
  if (decision.kind === 'readBackRequired') return createUncertain(operation, empty, `${resource} create could not be confirmed`);
  const prior = decision.priorSendUpperBound ?? 0;
  const finalSend = prior + 1 >= maxSends;
  const payload = { [resource]: { name } };
  let response: Exchange;
  try { response = await fence.dispatch(signal => client[providerRequest](call, 'POST', path, payload, signal)); }
  catch { return mutationRetry(operation, 'AVAILABILITY', `${resource} create outcome unknown`); }
  const canResend = response.status === 429 || response.status === 503;
  if (canResend) {
    try { await fence.recordCanResend(); }
    catch { return mutationRetry(operation, 'AVAILABILITY', 'retry checkpoint unavailable'); }
  }
  const retry = retryFailure(operation, response);
  if (retry) {
    if (finalSend && !canResend) return createUncertain(operation, empty, `${resource} create could not be confirmed`);
    return newMutationRetry(retry, response.retryAfterMs);
  }
  if (!prior && isDefiniteRefusal(response)) {
    try { await fence.recordCanResend(); }
    catch { /* A definite refusal still proves this request did not apply. */ }
    return mutationBranch(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', `Teamwork rejected ${resource} create`);
  }
  if (response.error === 'credential' || response.status >= 400) {
    const message = `${resource} create outcome unknown`;
    if (finalSend) return createUncertain(operation, empty, message);
    if (resource === 'task') return mutationRetry(operation, 'AVAILABILITY', message, response.retryAfterMs);
    return mutationRetry(operation, 'PROTOCOL', message);
  }
  let message = `${resource} create response unconfirmed`;
  if (response.status === 201) {
    try { return newMutationBranch('created', decode(parseDocument(response.body))); }
    catch { message = `${resource} create response invalid`; }
  }
  if (finalSend) return createUncertain(operation, empty, message);
  return mutationRetry(operation, 'PROTOCOL', message);
}

function createUncertain<Output>(operation: string, empty: Output, message: string): MutationAttempt<Output> {
  return newMutationUncertain(empty, operationFailure(operation, 'AVAILABILITY', message));
}

function retryFailure(operation: string, response: Exchange): Failure | undefined {
  if (response.error === 'request') return operationFailure(operation, 'TRANSPORT', 'Teamwork request failed');
  if (response.status === 429) return operationFailure(operation, 'RATE_LIMIT', 'Teamwork rate limited the request');
  if (response.status === 408 || response.status >= 500) return operationFailure(operation, 'AVAILABILITY', 'Teamwork is unavailable');
  if (response.error === 'interrupted') return operationFailure(operation, 'TRANSPORT', 'Teamwork response interrupted');
  return undefined;
}

function isDefiniteRefusal(response: Exchange): boolean {
  if (response.error || !refusalStatuses.has(response.status)) return false;
  try {
    const document = parseDocument(response.body);
    const id = field(document, 'id');
    return field(document, 'STATUS') === 'ERROR' && (id == null || id === '');
  } catch { return false; }
}

function pageParameters(page = 0, size = 0): [number, number] | undefined {
  if (!Number.isSafeInteger(page) || !Number.isSafeInteger(size) || page < 0 || size < 0 || size > 500) return undefined;
  return [page || 1, size || 50];
}

function pagePath(path: string, page: number, size: number): string {
  return `${path}?page=${page}&pageSize=${size}`;
}

function parseDocument(body: Uint8Array): Document {
  const document: unknown = JSON.parse(Buffer.from(body).toString('utf8'), (key: string, value: unknown, context?: { source?: string }) => {
    // Match Go int64 decoding for numeric ID tokens.
    if (key.toLowerCase() === 'id' && typeof value === 'number' && context?.source && !/^[1-9][0-9]*$/u.test(context.source)) {
      return Number.NaN;
    }
    return value;
  });
  if (!isObject(document)) throw new TypeError('Teamwork response object missing');
  return document;
}

function field(document: Document, name: string): unknown {
  const key = Object.keys(document).reverse().find(key => key.toLowerCase() === name.toLowerCase());
  return key === undefined ? undefined : document[key];
}

function summary(entry: unknown): { id: string; name: string; status: string } {
  if (!isObject(entry)) throw new TypeError('Teamwork resource missing');
  const id = field(entry, 'id'), name = field(entry, 'name'), status = field(entry, 'status');
  if (typeof id !== 'number' || !Number.isSafeInteger(id) || id <= 0 ||
      typeof name !== 'string' || !name.trim() || typeof status !== 'string' || !status.trim()) {
    throw new TypeError('Teamwork resource identity missing');
  }
  return { id: String(id), name, status };
}

function summaries(document: Document, name: string): { id: string; name: string; status: string }[] {
  const entries = field(document, name);
  if (!Array.isArray(entries)) throw new TypeError('Teamwork page missing');
  return entries.map(summary);
}

function matchingSummary(document: Document, resource: string, requestedID: string): TaskSummary | ProjectSummary {
  const selected = summary(field(document, resource));
  if (selected.id !== requestedID) throw new TypeError('Teamwork resource identity differs');
  return selected;
}

function operationFailure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { provider: 'teamwork', operation, kind, message };
}

function queryBranch<Output>(operation: string, value: Output, branch: string, kind: Failure['kind'], message: string): QueryAttempt<Output> {
  return newQueryBranch(branch, value, {}, operationFailure(operation, kind, message));
}

function mutationBranch<Output>(operation: string, value: Output, branch: string, kind: Failure['kind'], message: string): MutationAttempt<Output> {
  return newMutationBranch(branch, value, {}, operationFailure(operation, kind, message));
}

function mutationRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
  return newMutationRetry(operationFailure(operation, kind, message), delay);
}
