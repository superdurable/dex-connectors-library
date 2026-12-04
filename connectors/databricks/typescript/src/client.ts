// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type ReceiptDraft, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { GetJobRunDefinition, CreateJobDefinition, UpdateJobNameDefinition, DeleteJobDefinition, ListJobsDefinition, GetJobDefinition, ListJobRunsDefinition, RunJobDefinition, CancelJobRunDefinition } from './generated/definitions.js';
import type { Config, Credentials, JobRunStatus, GetJobRunInput, CancelJobRunInput, CancelledJobRun, CreateJobInput, DeleteJobInput, DeletedJob, GetJobInput, JobPage, JobRunPage, JobSummary, ListJobRunsInput, ListJobsInput, RunJobInput, StartedJobRun, UpdateJobNameInput } from './generated/models.js';

const emptyJobRun = (): JobRunStatus => ({ id: '', status: '', resultState: '' });

/** Injectable provider sender for tests and local applications. */
export interface DatabricksClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'interrupted' | 'tooLarge';
}

const providerRequest = Symbol('Databricks jobs request');
const canResolveCredentials = Symbol('Databricks credential preflight');

/** Authenticated Databricks REST API client for bounded jobs requests. */
export class DatabricksClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate provider configuration without contacting Databricks. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: DatabricksClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Databricks configuration and credentials are required');
    if (!config.baseUrl) throw new TypeError('Databricks workspace URL is required');
    this.baseURL = validateBaseURL(config.baseUrl);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Databricks request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the getJobRun Query. */ getJobRun(): GetJobRunOperation { return new GetJobRunOperation(this); }

  /** Create a notebook job on a Databricks cluster. */
  createJob(): CreateJobOperation { return new CreateJobOperation(this); }
  /** Replace the name of a Databricks job. */
  updateJobName(): UpdateJobNameOperation { return new UpdateJobNameOperation(this); }
  /** Delete a saved Databricks job by ID. */
  deleteJob(): DeleteJobOperation { return new DeleteJobOperation(this); }
  /** List one page of jobs and their names. */
  listJobs(): ListJobsOperation { return new ListJobsOperation(this); }
  /** Read a Databricks job ID and name. */
  getJob(): GetJobOperation { return new GetJobOperation(this); }
  /** List one page of runs for a Databricks job. */
  listJobRuns(): ListJobRunsOperation { return new ListJobRunsOperation(this); }
  /** Start a Databricks job using the Dex call ID as a repeat token. */
  runJob(): RunJobOperation { return new RunJobOperation(this); }
  /** Ask Databricks to cancel a job run. */
  cancelJobRun(): CancelJobRunOperation { return new CancelJobRunOperation(this); }

  /** Resolve the API token and send one bounded job_run lookup. */
  async get(call: Call, runID: string): Promise<Exchange> {
    return this[providerRequest](call, 'GET', '/runs/get?run_id=' + encodeURIComponent(runID));
  }

  private async resolveToken(call: Call): Promise<string | undefined> {
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      const token = credentials.apiToken instanceof SecretString ? credentials.apiToken.reveal() : '';
      return token && isHeaderSafeCredential(token) ? token : undefined;
    } catch { return undefined; }
  }

  async [canResolveCredentials](call: Call): Promise<boolean> {
    return (await this.resolveToken(call)) !== undefined;
  }

  async [providerRequest](call: Call, method: 'GET' | 'POST', path: string, payload?: object, signal = call.context.cancellationSignal): Promise<Exchange> {
    const token = await this.resolveToken(call);
    if (!token) return emptyExchange('credential');
    const request: ProviderRequest = {
      url: this.baseURL + '/api/2.2/jobs' + path, method,
      headers: { Accept: 'application/json', Authorization: `Bearer ${token}`, ...(payload ? { 'Content-Type': 'application/json' } : {}) },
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

/** Read one job_run's ID, status, and result state. */
export class GetJobRunOperation implements Query<GetJobRunInput, JobRunStatus> {
  /** Bind the provider client. */ constructor(private readonly client: DatabricksClient) {}
  /** Return the generated Query job_run. */ definition(): QueryDefinition { return GetJobRunDefinition; }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(call: Call, input: GetJobRunInput): Promise<QueryAttempt<JobRunStatus>> {
    if (!isValidRunID(input?.runId))
      return terminal('defect', 'VALIDATION', 'job_run ID must be a positive decimal integer');
    const exchange = await this.client.get(call, input.runId);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Databricks credentials are unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'Databricks request failed');
    if (exchange.status === 429) return retry('RATE_LIMIT', 'Databricks rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'Databricks is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status === 404) return terminal('notFound', 'NOT_FOUND', 'Databricks did not expose the job_run');
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `Databricks rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Databricks response exceeded the configured limit');
    if (exchange.error) return retry('TRANSPORT', 'Databricks response was interrupted');
    const jobRunStatus = decodeJobRun(exchange.body, input.runId);
    if (!jobRunStatus) return terminal('invalidResponse', 'PROTOCOL', 'Databricks returned invalid job_run JSON');
    return newQueryBranch('found', jobRunStatus);
  }
}

function isValidRunID(value: unknown): value is string {
  return typeof value === 'string' && /^[1-9][0-9]{0,18}$/.exec(value)?.[0] === value && BigInt(value) <= 9007199254740991n;
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'databricks', operation: 'getJobRun', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<JobRunStatus> { return newQueryBranch(branch, emptyJobRun(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<JobRunStatus> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function decodeJobRun(body: Uint8Array, runID: string): JobRunStatus | undefined {
  let raw: unknown;
  try { raw = JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; }
  if (!isObject(raw)) return undefined;
  if (typeof raw.run_id !== 'number' || !Number.isSafeInteger(raw.run_id) || String(raw.run_id) !== runID ||
    !isObject(raw.status) || typeof raw.status.state !== 'string' || !raw.status.state.trim()) return undefined;
  const resultState = isObject(raw.state) ? raw.state.result_state ?? '' : '';
  if (typeof resultState !== 'string') return undefined;
  return { id: runID, status: raw.status.state, resultState };
}


/** Create a notebook job on a Databricks cluster. */
export class CreateJobOperation implements Mutation<CreateJobInput, JobSummary> {
  /** Bind the provider client. */ constructor(private readonly client: DatabricksClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition { return CreateJobDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the input and classify the provider outcome. */
  async invoke(call: Call, input: CreateJobInput): Promise<MutationAttempt<JobSummary>> {
    if (!input.name.trim() || !validListText(input.name, 255) || !input.notebookPath.startsWith('/') ||
        !validListText(input.notebookPath, 4096) || clusterID.exec(input.existingClusterId)?.[0] !== input.existingClusterId) {
      return mutationBranch('createJob', emptyJob, 'defect', 'VALIDATION', 'valid name, absolute notebook path, and cluster ID are required');
    }
    return createJob(this.client, call, input);
  }
}


/** Replace the name of a Databricks job. */
export class UpdateJobNameOperation implements Mutation<UpdateJobNameInput, JobSummary> {
  /** Bind the provider client. */ constructor(private readonly client: DatabricksClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition { return UpdateJobNameDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the input and classify the provider outcome. */
  async invoke(call: Call, input: UpdateJobNameInput): Promise<MutationAttempt<JobSummary>> {
    const operation = 'updateJobName';
    if (!isValidRunID(input.jobId) || !input.name.trim() || !validListText(input.name, 255)) {
      return mutationBranch(operation, emptyJob, 'defect', 'VALIDATION', 'valid job ID and replacement name are required');
    }
    const body = { job_id: Number(input.jobId), new_settings: { name: input.name } };
    return safeWrite(this.client, call, operation, '/update', body, 'updated', emptyJob, () =>
      [{ id: input.jobId, name: input.name }, input.jobId]);
  }
}


/** Delete a saved Databricks job by ID. */
export class DeleteJobOperation implements Mutation<DeleteJobInput, DeletedJob> {
  /** Bind the provider client. */ constructor(private readonly client: DatabricksClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition { return DeleteJobDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the input and classify the provider outcome. */
  async invoke(call: Call, input: DeleteJobInput): Promise<MutationAttempt<DeletedJob>> {
    const operation = 'deleteJob';
    if (!isValidRunID(input.jobId)) return mutationBranch(operation, emptyDeletedJob, 'defect', 'VALIDATION', 'job ID must be a positive decimal integer');
    return safeWrite(this.client, call, operation, '/delete', { job_id: Number(input.jobId) }, 'deleted', emptyDeletedJob,
      () => [{ id: input.jobId }, input.jobId]);
  }
}


/** List one page of jobs and their names. */
export class ListJobsOperation implements Query<ListJobsInput, JobPage> {
  /** Bind the provider client. */ constructor(private readonly client: DatabricksClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return ListJobsDefinition; }

  /** Validate the input and classify the provider outcome. */
  async invoke(call: Call, input: ListJobsInput): Promise<QueryAttempt<JobPage>> {
    const operation = 'listJobs';
    const { name = '', pageToken = '', limit = 0 } = input;
    if (!validLimit(limit, 100) || !validListText(name, 4096) || !validListText(pageToken, 4096)) {
      return queryBranch(operation, emptyJobPage, 'defect', 'VALIDATION', 'invalid name, page token, or limit');
    }
    return query(this.client, call, operation, queryPath('/list', { name, page_token: pageToken, limit }), 'listed', emptyJobPage, decodeJobsPage);
  }
}


/** Read a Databricks job ID and name. */
export class GetJobOperation implements Query<GetJobInput, JobSummary> {
  /** Bind the provider client. */ constructor(private readonly client: DatabricksClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetJobDefinition; }

  /** Validate the input and classify the provider outcome. */
  async invoke(call: Call, input: GetJobInput): Promise<QueryAttempt<JobSummary>> {
    const operation = 'getJob';
    if (!isValidRunID(input.jobId)) return queryBranch(operation, emptyJob, 'defect', 'VALIDATION', 'job ID must be a positive decimal integer');
    return query(this.client, call, operation, queryPath('/get', { job_id: input.jobId }), 'found', emptyJob,
      document => jobByID(input.jobId, document), true);
  }
}


/** List one page of runs for a Databricks job. */
export class ListJobRunsOperation implements Query<ListJobRunsInput, JobRunPage> {
  /** Bind the provider client. */ constructor(private readonly client: DatabricksClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return ListJobRunsDefinition; }

  /** Validate the input and classify the provider outcome. */
  async invoke(call: Call, input: ListJobRunsInput): Promise<QueryAttempt<JobRunPage>> {
    const operation = 'listJobRuns';
    const { jobId, pageToken = '', limit = 0 } = input;
    if (!isValidRunID(jobId) || !validLimit(limit, 25) || !validListText(pageToken, 4096)) {
      return queryBranch(operation, emptyRunPage, 'defect', 'VALIDATION', 'invalid job ID, page token, or limit');
    }
    return query(this.client, call, operation, queryPath('/runs/list', { job_id: jobId, page_token: pageToken, limit }), 'listed', emptyRunPage, decodeRunsPage);
  }
}


/** Start a Databricks job using the Dex call ID as a repeat token. */
export class RunJobOperation implements Mutation<RunJobInput, StartedJobRun> {
  /** Bind the provider client. */ constructor(private readonly client: DatabricksClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition { return RunJobDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the input and classify the provider outcome. */
  async invoke(call: Call, input: RunJobInput): Promise<MutationAttempt<StartedJobRun>> {
    const operation = 'runJob';
    const key = call.idempotencyKey;
    if (!isValidRunID(input.jobId) || !key || Buffer.byteLength(key) > 64) {
      return mutationBranch(operation, emptyStarted, 'defect', 'VALIDATION', 'valid job ID and stable call identity are required');
    }
    return safeWrite(this.client, call, operation, '/run-now', { job_id: Number(input.jobId), idempotency_token: key }, 'started', emptyStarted, bytes => {
      const runId = providerID(field(parseDocument(bytes), 'run_id'));
      return [{ runId }, runId];
    });
  }
}


/** Ask Databricks to cancel a job run. */
export class CancelJobRunOperation implements Mutation<CancelJobRunInput, CancelledJobRun> {
  /** Bind the provider client. */ constructor(private readonly client: DatabricksClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition { return CancelJobRunDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the input and classify the provider outcome. */
  async invoke(call: Call, input: CancelJobRunInput): Promise<MutationAttempt<CancelledJobRun>> {
    const operation = 'cancelJobRun';
    if (!isValidRunID(input.runId)) return mutationBranch(operation, emptyCancelled, 'defect', 'VALIDATION', 'run ID must be a positive decimal integer');
    return safeWrite(this.client, call, operation, '/runs/cancel', { run_id: Number(input.runId) }, 'cancelled', emptyCancelled,
      () => [{ runId: input.runId }, input.runId]);
  }
}

type Document = Record<string, unknown>;
const emptyJob: JobSummary = { id: '', name: '' };
const emptyJobPage: JobPage = { jobs: [], nextPageToken: '' };
const emptyRunPage: JobRunPage = { runs: [], nextPageToken: '' };
const emptyDeletedJob: DeletedJob = { id: '' };
const emptyStarted: StartedJobRun = { runId: '' };
const emptyCancelled: CancelledJobRun = { runId: '' };
const clusterID = /^[A-Za-z0-9_-]{1,128}$/u;
const invalidProviderID = Symbol("invalid provider ID");
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

async function query<Output>(
  client: DatabricksClient, call: Call, operation: string, path: string, success: string, empty: Output,
  decode: (document: Document) => Output, hasNotFoundBranch = false,
): Promise<QueryAttempt<Output>> {
  const response = await client[providerRequest](call, 'GET', path);
  if (response.error === 'credential') return queryBranch(operation, empty, 'defect', 'AUTHENTICATION', 'Databricks credentials are unavailable or invalid');
  if (response.error === 'request') return newQueryRetry(operationFailure(operation, 'TRANSPORT', 'Databricks request failed'));
  const transient = transientStatus(response.status);
  if (transient) return newQueryRetry(operationFailure(operation, ...transient), response.retryAfterMs);
  if (response.status === 404 && hasNotFoundBranch) return queryBranch(operation, empty, 'notFound', 'NOT_FOUND', 'Databricks did not expose the resource');
  if (response.status !== 200) return queryBranch(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', `Databricks rejected HTTP ${response.status}`);
  if (response.error === 'tooLarge') return queryBranch(operation, empty, 'invalidResponse', 'RESPONSE_TOO_LARGE', 'Databricks response exceeded the configured limit');
  if (response.error) return newQueryRetry(operationFailure(operation, 'TRANSPORT', 'Databricks response was interrupted'));
  try { return newQueryBranch(success, decode(parseDocument(response.body))); }
  catch { return queryBranch(operation, empty, 'invalidResponse', 'PROTOCOL', 'Databricks returned an invalid resource'); }
}

async function safeWrite<Output>(
  client: DatabricksClient, call: Call, operation: string, path: string, payload: object, success: string,
  empty: Output, decode: (bytes: Uint8Array) => [Output, string],
): Promise<MutationAttempt<Output>> {
  const response = await client[providerRequest](call, 'POST', path, payload);
  if (response.error === 'credential') return mutationBranch(operation, empty, 'defect', 'AUTHENTICATION', 'Databricks credentials are unavailable or invalid');
  if (response.error === 'request') return mutationRetry(operation, 'TRANSPORT', 'Databricks request failed');
  const transient = transientStatus(response.status);
  if (transient) return mutationRetry(operation, ...transient, response.retryAfterMs);
  if (response.status !== 200 && response.status !== 204) {
    if (definiteRefusal(response)) {
      if (response.status === 404) return mutationBranch(operation, empty, 'notFound', 'NOT_FOUND', 'Databricks did not expose the resource');
      return mutationBranch(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', `Databricks rejected HTTP ${response.status}`);
    }
    return mutationRetry(operation, 'AVAILABILITY', 'Databricks write outcome is unknown', response.retryAfterMs);
  }
  if (response.error === 'tooLarge' && operation === 'runJob') return mutationRetry(operation, 'RESPONSE_TOO_LARGE', 'Databricks run response exceeded the configured limit', response.retryAfterMs);
  if (response.error) return mutationRetry(operation, 'TRANSPORT', 'Databricks write response was interrupted', response.retryAfterMs);
  try {
    const [value, objectID] = decode(response.body);
    return newMutationBranch(success, value, jobReceipt(call, objectID));
  } catch { return mutationRetry(operation, 'PROTOCOL', 'Databricks returned an invalid run ID', response.retryAfterMs); }
}

async function createJob(client: DatabricksClient, call: Call, input: CreateJobInput): Promise<MutationAttempt<JobSummary>> {
  const operation = 'createJob';
  const maxSends = call.maxSendsOverride ?? definitionMaxSends(CreateJobDefinition);
  let fence: Fence;
  try { fence = newFence(call, CreateJobDefinition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
  catch { return mutationBranch(operation, emptyJob, 'defect', 'LOCAL_DEFECT', 'job creation checkpoint could not be initialized'); }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return mutationRetry(operation, 'AVAILABILITY', 'job creation checkpoint is unreadable');
  if (decision.marker?.providerId) return readCreatedJob(client, call, input, decision.marker.providerId);
  if (decision.kind === 'readBackRequired') return uncertainCreate(call, 'earlier job creation may have applied without a confirmed ID');
  const prior = decision.priorSendUpperBound ?? 0;
  if (!await client[canResolveCredentials](call)) {
    if (prior) return mutationRetry(operation, 'AVAILABILITY', 'earlier job creation may have succeeded');
    if (decision.kind === 'sendAllowed') {
      try { await fence.recordNotSent(); }
      catch { /* Credential failure still proves this attempt did not send. */ }
    }
    return mutationBranch(operation, emptyJob, 'defect', 'AUTHENTICATION', 'Databricks credentials are unavailable or invalid');
  }
  const payload = { name: input.name, tasks: [{
    task_key: 'main', existing_cluster_id: input.existingClusterId, notebook_task: { notebook_path: input.notebookPath },
  }] };
  const finalSend = prior + 1 >= maxSends;
  let response: Exchange;
  try { response = await fence.dispatch(signal => client[providerRequest](call, 'POST', '/create', payload, signal)); }
  catch (error) {
    if (error instanceof CheckpointError || error instanceof InsufficientTimeError || error instanceof DispatchNotAllowedError ||
        error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError)) {
      return mutationRetry(operation, 'AVAILABILITY', 'job creation was not dispatched after checkpoint');
    }
    return unknownCreate(call, finalSend, 'Databricks job creation outcome is unknown');
  }
  if (response.error === 'credential' || response.status === 429 || response.status === 503) {
    await recordCanResend(fence);
    if (response.error === 'credential') return mutationRetry(operation, 'AUTHENTICATION', 'Databricks credentials became unavailable before dispatch');
    return mutationRetry(operation, 'AVAILABILITY', 'Databricks temporarily refused job creation', response.retryAfterMs);
  }
  if (response.error || response.status >= 500) return unknownCreate(call, finalSend, 'Databricks job creation outcome is unknown', response.retryAfterMs);
  if (response.status !== 200) {
    if (prior || !definiteRefusal(response)) return unknownCreate(call, finalSend, 'an earlier job creation may have applied before this refusal');
    if (!await recordCanResend(fence)) return mutationRetry(operation, 'AVAILABILITY', 'refusal checkpoint unavailable');
    return mutationBranch(operation, emptyJob, 'providerRejected', 'PROVIDER_REJECTION', `Databricks rejected job creation with HTTP ${response.status}`);
  }
  let jobID: string;
  try { jobID = providerID(field(parseDocument(response.body), 'job_id')); }
  catch { return unknownCreate(call, finalSend, 'Databricks accepted job creation without a usable job ID'); }
  try { await fence.recordProviderId(jobID); }
  catch { /* An acknowledged ID remains usable when its recovery checkpoint fails. */ }
  return newMutationBranch('created', { id: jobID, name: input.name }, jobReceipt(call, jobID));
}

async function recordCanResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); }
  catch { return false; }
  return true;
}

async function readCreatedJob(client: DatabricksClient, call: Call, input: CreateJobInput, jobID: string): Promise<MutationAttempt<JobSummary>> {
  const response = await client[providerRequest](call, 'GET', queryPath('/get', { job_id: jobID }));
  if (response.error || response.status === 429 || response.status >= 500) {
    return mutationRetry('createJob', 'AVAILABILITY', 'created job read-back is unavailable', response.retryAfterMs);
  }
  try {
    const job = jobByID(jobID, parseDocument(response.body));
    if (response.status !== 200 || job.name !== input.name) throw new TypeError('created job differs');
    return newMutationBranch('created', job, jobReceipt(call, jobID));
  } catch { return uncertainCreate(call, 'created job could not be confirmed by ID and name'); }
}

function unknownCreate(call: Call, finalSend: boolean, message: string, delay = 0): MutationAttempt<JobSummary> {
  if (finalSend) return uncertainCreate(call, message);
  return mutationRetry('createJob', 'AVAILABILITY', message, delay);
}

function uncertainCreate(call: Call, message: string): MutationAttempt<JobSummary> {
  return newMutationUncertain(emptyJob, operationFailure('createJob', 'TRANSPORT', message), jobReceipt(call, ''));
}

function transientStatus(status: number): [Failure['kind'], string] | undefined {
  if (status === 429) return ['RATE_LIMIT', 'Databricks rate limited the request'];
  if (status === 408 || status >= 500) return ['AVAILABILITY', 'Databricks is temporarily unavailable'];
  return undefined;
}

function definiteRefusal(response: Exchange): boolean {
  if (response.error || !refusalStatuses.has(response.status)) return false;
  try {
    const document = parseDocument(response.body);
    const code = field(document, 'error_code');
    return typeof code === 'string' && !!code && !Object.keys(document).some(key => ['job_id', 'run_id'].includes(key.toLowerCase()));
  } catch { return false; }
}

function validListText(value: string, maximum: number): boolean {
  return !/[\uD800-\uDFFF]/u.test(value) && !value.includes('\0') && !value.includes('\r') && !value.includes('\n') && Buffer.byteLength(value) <= maximum;
}

function validLimit(value: number, maximum: number): boolean {
  return Number.isSafeInteger(value) && value >= 0 && value <= maximum;
}

function queryPath(path: string, values: Record<string, string | number>): string {
  const parameters = new URLSearchParams();
  for (const [name, value] of Object.entries(values).sort(([left], [right]) => left.localeCompare(right))) {
    if (value) parameters.set(name, String(value));
  }
  return parameters.size ? path + '?' + parameters.toString() : path;
}

function parseDocument(bytes: Uint8Array): Document {
  // Databricks IDs are int64 tokens. Preserve the source digits before JS rounds large numbers.
  const parsed: unknown = JSON.parse(Buffer.from(bytes).toString('utf8'), (key: string, value: unknown, context?: {source?: string}) => {
    if ((key.toLowerCase() === 'job_id' || key.toLowerCase() === 'run_id') && typeof value === 'number') {
      const digits = context?.source;
      if (digits !== undefined) return /^[1-9][0-9]{0,18}$/u.test(digits) ? BigInt(digits) : invalidProviderID;
      return Number.isSafeInteger(value) ? BigInt(value) : invalidProviderID;
    }
    return value;
  });
  return object(parsed);
}

function object(value: unknown): Document {
  if (value === null) return {};
  if (!isObject(value)) throw new TypeError('Databricks response object missing');
  return value;
}

function optionalObject(value: unknown): Document { return value === undefined ? {} : object(value); }

function field(document: Document, name: string): unknown {
  if (Object.hasOwn(document, name)) return document[name];
  const key = Object.keys(document).find(key => key.toLowerCase() === name.toLowerCase());
  return key === undefined ? undefined : document[key];
}

function string(value: unknown): string {
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('Databricks response string invalid');
  return value;
}

function providerID(value: unknown): string {
  if (typeof value !== 'bigint' || value <= 0n || value > 9223372036854775807n) throw new TypeError('Databricks ID invalid');
  return value.toString();
}

function jobSummary(document: Document): JobSummary {
  const id = providerID(field(document, 'job_id'));
  const name = string(field(optionalObject(field(document, 'settings')), 'name'));
  if (!name.trim()) throw new TypeError('Databricks job name missing');
  return { id, name };
}

function jobByID(id: string, document: Document): JobSummary {
  const job = jobSummary(document);
  if (job.id !== id) throw new TypeError('Databricks job ID differs');
  return job;
}

function page(document: Document, name: string, maximum: number): [unknown[], string] {
  const token = string(field(document, 'next_page_token'));
  const entries = field(document, name) ?? [];
  if (!validListText(token, 4096) || !Array.isArray(entries) || entries.length > maximum) throw new TypeError('Databricks page invalid');
  return [entries, token];
}

function decodeJobsPage(document: Document): JobPage {
  const [entries, nextPageToken] = page(document, 'jobs', 100);
  return { jobs: entries.map(entry => jobSummary(object(entry))), nextPageToken };
}

function decodeRunsPage(document: Document): JobRunPage {
  const [entries, nextPageToken] = page(document, 'runs', 25);
  const runs = entries.map(entry => {
    const run = object(entry);
    const id = providerID(field(run, 'run_id'));
    const status = optionalObject(field(run, 'status'));
    string(field(optionalObject(field(status, 'termination_details')), 'code'));
    const state = string(field(status, 'state'));
    if (!state.trim()) throw new TypeError('Databricks run state missing');
    const resultState = string(field(optionalObject(field(run, 'state')), 'result_state'));
    return { id, status: state, resultState };
  });
  return { runs, nextPageToken };
}

function jobReceipt(call: Call, id: string): ReceiptDraft {
  return { callId: call.id, provider: 'databricks', ...(call.idempotencyKey ? {idempotencyKey: call.idempotencyKey} : {}),
    ...(id ? {providerObjectId: id} : {}), observedAt: new Date().toISOString() };
}

function operationFailure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { provider: 'databricks', operation, kind, message };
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
