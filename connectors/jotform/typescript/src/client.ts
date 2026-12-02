// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { GetSubmissionDefinition, ListFormsDefinition, GetFormDefinition, ListFormSubmissionsDefinition, CreateFormDefinition, UpdateFormTitleDefinition, DeleteFormDefinition, CreateSubmissionDefinition, UpdateSubmissionDefinition, DeleteSubmissionDefinition } from './generated/definitions.js';
import type { Config, Credentials, FormMetadata, FormsPage, GetSubmissionInput, ListFormsInput, SubmissionMetadata, CreateFormInput, CreateSubmissionInput, GetFormInput, ListFormSubmissionsInput, SubmissionsPage, UpdateFormTitleInput, UpdateSubmissionInput, WriteResult } from './generated/models.js';

const emptyPage = (): FormsPage => ({ forms: [], offset: 0, limit: 0 });
const emptySubmission = (): SubmissionMetadata => ({ id: '', formId: '', status: '', createdAt: '' });
const numericID = /^[0-9]{1,24}$/;

/** Optional provider transport for local tests and examples. */
export interface JotformClientOptions {
  /** One bounded provider request sender. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface ProviderOutcome {
  body?: Uint8Array;
  branch?: string;
  failure?: Failure;
  retry?: boolean;
  retryAfterMs?: number;
}

interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'tooLarge' | 'interrupted';
}

const requestProvider = Symbol('Jotform provider request');

/** Authenticated Jotform client with call-time API key resolution. */
export class JotformClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate configuration without contacting Jotform. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: JotformClientOptions = {}) {
    if (!credentials) throw new TypeError('Jotform credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://api.jotform.com');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('Jotform timeout is invalid');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Jotform response limit is invalid');
    this.sendRequest = options.send ?? sendProviderRequest;
  }

  /** Bind the form-list Query. */ listForms(): ListFormsOperation { return new ListFormsOperation(this); }
  /** Bind the submission metadata Query. */ getSubmission(): GetSubmissionOperation { return new GetSubmissionOperation(this); }

  /** Read Jotform form identity, title, and status. */
  getForm(): GetFormOperation { return new GetFormOperation(this); }
  /** List one page of Jotform submission metadata. */
  listFormSubmissions(): ListFormSubmissionsOperation { return new ListFormSubmissionsOperation(this); }
  /** Create a titled Jotform form with the default questions. */
  createForm(): CreateFormOperation { return new CreateFormOperation(this); }
  /** Replace the title of a Jotform form. */
  updateFormTitle(): UpdateFormTitleOperation { return new UpdateFormTitleOperation(this); }
  /** Delete a Jotform form by ID. */
  deleteForm(): DeleteFormOperation { return new DeleteFormOperation(this); }
  /** Submit answers to a Jotform form. */
  createSubmission(): CreateSubmissionOperation { return new CreateSubmissionOperation(this); }
  /** Replace selected answers on a Jotform submission. */
  updateSubmission(): UpdateSubmissionOperation { return new UpdateSubmissionOperation(this); }
  /** Delete a Jotform submission by ID. */
  deleteSubmission(): DeleteSubmissionOperation { return new DeleteSubmissionOperation(this); }

  /** Fetch one provider response and classify transport and HTTP failures. */
  async exchange(call: Call, operation: string, path: string, hasNotFound: boolean): Promise<ProviderOutcome> {
    const response = await this[requestProvider](call, 'GET', path);
    if (response.error === 'credential') return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid') };
    if (response.error === 'request') return { retry: true, failure: failure(operation, 'TRANSPORT', 'Jotform request failed') };
    const transient = transientStatus(response.status);
    if (transient) return { retry: true, retryAfterMs: response.retryAfterMs, failure: failure(operation, ...transient) };
    if (response.status === 404 && hasNotFound) return { branch: 'notFound', failure: failure(operation, 'NOT_FOUND', 'Jotform did not find the resource') };
    if (response.status !== 200) return { branch: 'providerRejected', failure: failure(operation, 'PROVIDER_REJECTION', `Jotform rejected HTTP ${response.status}`) };
    if (response.error === 'tooLarge') return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'Jotform response exceeded the configured limit') };
    if (response.error) return { retry: true, failure: failure(operation, 'TRANSPORT', 'Jotform response was interrupted') };
    return { body: response.body, retryAfterMs: response.retryAfterMs };
  }

  async [requestProvider](call: Call, method: 'GET' | 'POST' | 'PUT' | 'DELETE', path: string, body?: Uint8Array, contentType = '', signal = call.context.cancellationSignal): Promise<Exchange> {
    let apiKey: string;
    try {
      const resolved = await this.credentials.resolve(call, signal);
      apiKey = resolved.apiKey instanceof SecretString ? resolved.apiKey.reveal() : '';
    } catch { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error: 'credential' }; }
    if (!apiKey || !isHeaderSafeCredential(apiKey)) return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error: 'credential' };
    const request: ProviderRequest = {
      url: this.baseUrl + path, method, headers: { Accept: 'application/json', APIKEY: apiKey, ...(body ? { 'Content-Type': contentType } : {}) },
      ...(body ? { body } : {}), maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseUrl.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP', signal,
    };
    try {
      const response = await this.sendRequest(request);
      const retryAfterMs = parseRetryAfter(retryAfterHeader(response.headers));
      if (response.body.length > this.maxResponseBytes) {
        return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
      }
      return { status: response.status, body: response.body, retryAfterMs };
    } catch (error) {
      if ((error instanceof BodyTooLargeError || error instanceof ProviderTransportError) && error.status !== undefined) {
        return { status: error.status, body: new Uint8Array(),
          retryAfterMs: parseRetryAfter(retryAfterHeader(error.headers ?? {})),
          error: error instanceof BodyTooLargeError ? 'tooLarge' : 'interrupted' };
      }
      return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error: 'request' };
    }
  }

}

/** List form IDs, titles, and statuses without questions or answers. */
export class ListFormsOperation implements Query<ListFormsInput, FormsPage> {
  /** Bind the provider client. */ constructor(private readonly client: JotformClient) {}
  /** Return the manifest-generated contract. */ definition(): QueryDefinition { return ListFormsDefinition; }
  /** Read one page or select a Go-compatible optional branch. */
  async invoke(call: Call, input: ListFormsInput): Promise<QueryAttempt<FormsPage>> {
    const offset = input?.offset ?? 0;
    if (!input || !Number.isSafeInteger(offset) || offset < 0 || (input.limit !== undefined && (!Number.isSafeInteger(input.limit) || input.limit < 0 || input.limit > 100))) {
      return terminal('listForms', 'defect', 'VALIDATION', 'offset or limit is invalid', emptyPage());
    }
    const limit = input.limit || 20;
    const path = `/user/forms?${new URLSearchParams({ offset: String(offset), limit: String(limit) })}`;
    const result = await this.client.exchange(call, 'listForms', path, false);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyPage(), {}, result.failure);
    const document = parseJSON(result.body!);
    if (!isObject(document)) return invalid('listForms', emptyPage());
    const providerDecision = responseCodeDecision('listForms', document, emptyPage(), false);
    if (providerDecision) return providerDecision;
    if (!Array.isArray(document.content)) return invalid('listForms', emptyPage());
    const forms: FormMetadata[] = [];
    for (const item of document.content) {
      if (!isObject(item) || typeof item.id !== 'string' || !numericID.test(item.id) || typeof item.title !== 'string' || !item.title || (item.status != null && typeof item.status !== 'string')) return invalid('listForms', emptyPage());
      forms.push({ id: item.id, title: item.title, status: item.status as string | undefined ?? '' });
    }
    return newQueryBranch('listed', { forms, offset, limit });
  }
}

/** Read one submission's ID, form ID, status, and timestamp without answers. */
export class GetSubmissionOperation implements Query<GetSubmissionInput, SubmissionMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: JotformClient) {}
  /** Return the manifest-generated contract. */ definition(): QueryDefinition { return GetSubmissionDefinition; }
  /** Read a submission or select a Go-compatible optional branch. */
  async invoke(call: Call, input: GetSubmissionInput): Promise<QueryAttempt<SubmissionMetadata>> {
    if (!input || typeof input.submissionId !== 'string' || !numericID.test(input.submissionId)) return terminal('getSubmission', 'defect', 'VALIDATION', 'submission ID must be numeric', emptySubmission());
    const result = await this.client.exchange(call, 'getSubmission', `/submission/${input.submissionId}`, true);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptySubmission(), {}, result.failure);
    const document = parseJSON(result.body!);
    if (!isObject(document)) return invalid('getSubmission', emptySubmission());
    const providerDecision = responseCodeDecision('getSubmission', document, emptySubmission(), true);
    if (providerDecision) return providerDecision;
    const content = document.content;
    if (!isObject(content) || typeof content.id !== 'string' || !numericID.test(content.id) || typeof content.form_id !== 'string' || !numericID.test(content.form_id) || typeof content.created_at !== 'string' || !content.created_at || (content.status != null && typeof content.status !== 'string')) return invalid('getSubmission', emptySubmission());
    return newQueryBranch('found', { id: content.id, formId: content.form_id, status: content.status as string | undefined ?? '', createdAt: content.created_at });
  }
}

function responseCodeDecision<Output>(operation: string, document: Record<string, unknown>, empty: Output, hasNotFound: boolean): QueryAttempt<Output> | undefined {
  const code = document.responseCode;
  if (code != null && (!Number.isInteger(code) || typeof code !== 'number')) return invalid(operation, empty);
  if (code === 200) return undefined;
  if (code === 429 || (typeof code === 'number' && code >= 500)) return newQueryRetry(failure(operation, 'AVAILABILITY', 'Jotform reported temporary unavailability'));
  if (code === 404 && hasNotFound) return terminal(operation, 'notFound', 'NOT_FOUND', 'Jotform did not find the submission', empty);
  return terminal(operation, 'providerRejected', 'PROVIDER_REJECTION', 'Jotform rejected the request', empty);
}
function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider: 'jotform', operation, kind, message }; }
function terminal<Output>(operation: string, branch: string, kind: Failure['kind'], message: string, empty: Output): QueryAttempt<Output> { return newQueryBranch(branch, empty, {}, failure(operation, kind, message)); }
function invalid<Output>(operation: string, empty: Output): QueryAttempt<Output> { return terminal(operation, 'invalidResponse', 'PROTOCOL', 'Jotform returned invalid JSON', empty); }
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function parseJSON(body: Uint8Array): unknown { try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; } }
function headerValue(value: string | string[] | undefined): string { return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }


/** Read Jotform form identity, title, and status. */
export class GetFormOperation implements Query<GetFormInput, FormMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: JotformClient) {}
  /** Return the manifest Query contract. */ definition(): QueryDefinition { return GetFormDefinition; }

  /** Validate input and classify the provider response. */
  async invoke(call: Call, input: GetFormInput): Promise<QueryAttempt<FormMetadata>> {
    const operation = 'getForm';
    if (!validID(input.formId)) return terminal(operation, 'defect', 'VALIDATION', 'form ID must be numeric', emptyForm);
    return read(this.client, call, operation, `/form/${input.formId}`, 'found', emptyForm, decodeForm);
  }
}


/** List one page of Jotform submission metadata. */
export class ListFormSubmissionsOperation implements Query<ListFormSubmissionsInput, SubmissionsPage> {
  /** Bind the provider client. */ constructor(private readonly client: JotformClient) {}
  /** Return the manifest Query contract. */ definition(): QueryDefinition { return ListFormSubmissionsDefinition; }

  /** Validate input and classify the provider response. */
  async invoke(call: Call, input: ListFormSubmissionsInput): Promise<QueryAttempt<SubmissionsPage>> {
    const operation = 'listFormSubmissions';
    const { formId, limit = 0, offset = 0 } = input;
    if (!validID(formId) || !Number.isSafeInteger(limit) || limit < 0 || limit > 100 || !Number.isSafeInteger(offset) || offset < 0) {
      return terminal(operation, 'defect', 'VALIDATION', 'form ID, offset, or limit is invalid', emptySubmissions);
    }
    const pageSize = limit || 20;
    return read(this.client, call, operation, `/form/${formId}/submissions?limit=${pageSize}&offset=${offset}`,
      'listed', emptySubmissions, (content, requireIdentity) => decodeSubmissions(content, requireIdentity, formId, offset, pageSize));
  }
}


/** Create a titled Jotform form with the default questions. */
export class CreateFormOperation implements Mutation<CreateFormInput, WriteResult> {
  /** Bind the provider client. */ constructor(private readonly client: JotformClient) {}
  /** Return the manifest Mutation contract. */ definition(): MutationDefinition { return CreateFormDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate input and classify the provider response. */
  async invoke(call: Call, input: CreateFormInput): Promise<MutationAttempt<WriteResult>> {
    const operation = 'createForm';
    if (!validTitle(input.title)) return writeBranch(operation, 'defect', 'VALIDATION', 'bounded form title is required');
    const payload = Buffer.from(JSON.stringify({
      properties: { title: input.title },
      questions: [
        { type: 'control_head', text: input.title, order: '1', name: 'Header' },
        { type: 'control_textbox', text: 'Answer', order: '2', name: 'answer', validation: 'None',
          required: 'No', readonly: 'No', size: '20', labelAlign: 'Auto', hint: '' },
      ],
    }));
    return limitedCreate(this.client, call, operation, 'PUT', '/user/forms', payload, 'application/json', this.definition());
  }
}


/** Replace the title of a Jotform form. */
export class UpdateFormTitleOperation implements Mutation<UpdateFormTitleInput, WriteResult> {
  /** Bind the provider client. */ constructor(private readonly client: JotformClient) {}
  /** Return the manifest Mutation contract. */ definition(): MutationDefinition { return UpdateFormTitleDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate input and classify the provider response. */
  async invoke(call: Call, input: UpdateFormTitleInput): Promise<MutationAttempt<WriteResult>> {
    const operation = 'updateFormTitle';
    if (!validID(input.formId) || !validTitle(input.title)) {
      return writeBranch(operation, 'defect', 'VALIDATION', 'numeric form ID and bounded title are required');
    }
    const payload = encodedForm([['properties[title]', input.title]]);
    const response = await this.client[requestProvider](call, 'POST', `/form/${input.formId}/properties`, payload, formContentType);
    return safeWrite(operation, response, 'updated', input.formId);
  }
}


/** Delete a Jotform form by ID. */
export class DeleteFormOperation implements Mutation<GetFormInput, WriteResult> {
  /** Bind the provider client. */ constructor(private readonly client: JotformClient) {}
  /** Return the manifest Mutation contract. */ definition(): MutationDefinition { return DeleteFormDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate input and classify the provider response. */
  async invoke(call: Call, input: GetFormInput): Promise<MutationAttempt<WriteResult>> {
    const operation = 'deleteForm';
    if (!validID(input.formId)) return writeBranch(operation, 'defect', 'VALIDATION', 'numeric form ID is required');
    const response = await this.client[requestProvider](call, 'DELETE', `/form/${input.formId}`);
    return safeWrite(operation, response, 'deleted', input.formId);
  }
}


/** Submit answers to a Jotform form. */
export class CreateSubmissionOperation implements Mutation<CreateSubmissionInput, WriteResult> {
  /** Bind the provider client. */ constructor(private readonly client: JotformClient) {}
  /** Return the manifest Mutation contract. */ definition(): MutationDefinition { return CreateSubmissionDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate input and classify the provider response. */
  async invoke(call: Call, input: CreateSubmissionInput): Promise<MutationAttempt<WriteResult>> {
    const operation = 'createSubmission';
    if (!validID(input.formId)) return writeBranch(operation, 'defect', 'VALIDATION', 'numeric form ID is required');
    const payload = encodeAnswers(input.answers);
    if (!payload) return writeBranch(operation, 'defect', 'VALIDATION', 'numeric question IDs and bounded non-empty answers are required');
    return limitedCreate(this.client, call, operation, 'POST', `/form/${input.formId}/submissions`, payload, formContentType, this.definition());
  }
}


/** Replace selected answers on a Jotform submission. */
export class UpdateSubmissionOperation implements Mutation<UpdateSubmissionInput, WriteResult> {
  /** Bind the provider client. */ constructor(private readonly client: JotformClient) {}
  /** Return the manifest Mutation contract. */ definition(): MutationDefinition { return UpdateSubmissionDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate input and classify the provider response. */
  async invoke(call: Call, input: UpdateSubmissionInput): Promise<MutationAttempt<WriteResult>> {
    const operation = 'updateSubmission';
    if (!validID(input.submissionId)) return writeBranch(operation, 'defect', 'VALIDATION', 'numeric submission ID is required');
    const payload = encodeAnswers(input.answers);
    if (!payload) return writeBranch(operation, 'defect', 'VALIDATION', 'numeric question IDs and bounded non-empty answers are required');
    const response = await this.client[requestProvider](call, 'POST', `/submission/${input.submissionId}`, payload, formContentType);
    return safeWrite(operation, response, 'updated', input.submissionId);
  }
}


/** Delete a Jotform submission by ID. */
export class DeleteSubmissionOperation implements Mutation<GetSubmissionInput, WriteResult> {
  /** Bind the provider client. */ constructor(private readonly client: JotformClient) {}
  /** Return the manifest Mutation contract. */ definition(): MutationDefinition { return DeleteSubmissionDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate input and classify the provider response. */
  async invoke(call: Call, input: GetSubmissionInput): Promise<MutationAttempt<WriteResult>> {
    const operation = 'deleteSubmission';
    if (!validID(input.submissionId)) return writeBranch(operation, 'defect', 'VALIDATION', 'numeric submission ID is required');
    const response = await this.client[requestProvider](call, 'DELETE', `/submission/${input.submissionId}`);
    return safeWrite(operation, response, 'deleted', input.submissionId);
  }
}

type Document = Record<string, unknown>;
const emptyForm: FormMetadata = { id: '', title: '', status: '' };
const emptySubmissions: SubmissionsPage = { submissions: [], limit: 0, offset: 0 };
const emptyWrite: WriteResult = { id: '', accepted: false };
const formContentType = 'application/x-www-form-urlencoded';
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

async function read<Output>(
  client: JotformClient, call: Call, operation: string, path: string, success: string,
  empty: Output, decode: (content: unknown, requireIdentity: boolean) => Output,
): Promise<QueryAttempt<Output>> {
  const response = await client.exchange(call, operation, path, true);
  if (response.failure) return response.retry
    ? newQueryRetry(response.failure, response.retryAfterMs)
    : newQueryBranch(response.branch ?? 'defect', empty, {}, response.failure);
  try {
    const document = asObject(parseBody(response.body ?? new Uint8Array()));
    const code = readCode(document);
    const value = decode(field(document, 'content'), code === 200);
    if (code === 429 || code >= 500) return newQueryRetry(failure(operation, 'AVAILABILITY', 'Jotform reported temporary unavailability'), response.retryAfterMs);
    if (code === 404) return terminal(operation, 'notFound', 'NOT_FOUND', 'Jotform did not find the resource', empty);
    if (code !== 200) return terminal(operation, 'providerRejected', 'PROVIDER_REJECTION', 'Jotform rejected the request', empty);
    return newQueryBranch(success, value);
  } catch { return invalid(operation, empty); }
}

function safeWrite(operation: string, response: Exchange, success: string, id: string): MutationAttempt<WriteResult> {
  if (response.error === 'credential') return writeBranch(operation, 'defect', 'AUTHENTICATION', 'Jotform credentials are unavailable or invalid');
  if (response.error === 'request' || response.error === 'interrupted') return writeRetry(operation, 'TRANSPORT', 'Jotform request or response was interrupted');
  const transient = transientStatus(response.status);
  if (transient) return writeRetry(operation, ...transient, response.retryAfterMs);
  if (response.status !== 200) {
    if (definiteRefusal(response.status, response.body)) return rejectedWrite(operation, response.status);
    return writeRetry(operation, 'TRANSPORT', 'Jotform write outcome is unknown', response.retryAfterMs);
  }
  if (response.error === 'tooLarge') return writeRetry(operation, 'RESPONSE_TOO_LARGE', 'Jotform write response exceeded the configured limit');
  let code: number;
  try {
    code = readCode(asObject(parseBody(response.body)));
    if (!code) throw new TypeError('response code missing');
  } catch { return writeRetry(operation, 'PROTOCOL', 'Jotform write response did not confirm the result'); }
  if (code === 429 || code >= 500) return writeRetry(operation, 'AVAILABILITY', 'Jotform reported temporary unavailability', response.retryAfterMs);
  if (code !== 200) {
    if (definiteRefusal(code, response.body)) return rejectedWrite(operation, code);
    return writeRetry(operation, 'PROTOCOL', 'Jotform write response was contradictory');
  }
  return newMutationBranch(success, { id, accepted: true });
}

async function limitedCreate(
  client: JotformClient, call: Call, operation: string, method: 'PUT' | 'POST', path: string,
  payload: Uint8Array, contentType: string, definition: MutationDefinition,
): Promise<MutationAttempt<WriteResult>> {
  const cap = call.maxSendsOverride ?? definitionMaxSends(definition);
  let fence: Fence;
  try { fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends: cap }); }
  catch { return writeBranch(operation, 'defect', 'LOCAL_DEFECT', 'Jotform dispatch fence could not be constructed'); }
  const decision = fence.decide();
  const prior = decision.priorSendUpperBound ?? 0;
  if (decision.kind === 'failClosed') return writeRetry(operation, 'TRANSPORT', 'an earlier Jotform create may have succeeded');
  if (decision.kind === 'readBackRequired') return uncertain(operation, 'TRANSPORT', 'an earlier Jotform create may have succeeded');
  const finalSend = prior + 1 >= cap;
  let response: Exchange;
  try { response = await fence.dispatch(signal => client[requestProvider](call, method, path, payload, contentType, signal)); }
  catch (error) {
    if (error instanceof CheckpointError || error instanceof InsufficientTimeError || error instanceof DispatchNotAllowedError ||
        error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError)) {
      return writeRetry(operation, 'AVAILABILITY', 'Jotform dispatch could not start safely');
    }
    return unknownCreate(operation, finalSend, 'TRANSPORT', 'Jotform create outcome is unknown');
  }
  if (response.error === 'credential') {
    if (prior) return uncertain(operation, 'AUTHENTICATION', 'an earlier Jotform create may have succeeded, but credentials are unavailable');
    return writeBranch(operation, 'defect', 'AUTHENTICATION', 'Jotform credentials are unavailable or invalid');
  }
  if (response.status === 429 || response.status === 503) {
    try { await fence.recordCanResend(); }
    catch { return writeRetry(operation, 'AVAILABILITY', 'Jotform retry checkpoint could not be recorded'); }
    return writeRetry(operation, response.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Jotform did not process the create', response.retryAfterMs);
  }
  if (response.status !== 200) {
    if (!definiteRefusal(response.status, response.body)) {
      return unknownCreate(operation, finalSend, 'TRANSPORT', 'Jotform create outcome is unknown', response.retryAfterMs);
    }
    if (prior) return uncertain(operation, 'PROVIDER_REJECTION', 'an earlier Jotform create may have succeeded');
    try { await fence.recordCanResend(); }
    catch { return writeRetry(operation, 'AVAILABILITY', 'Jotform rejection checkpoint failed'); }
    return writeBranch(operation, 'providerRejected', 'PROVIDER_REJECTION', 'Jotform rejected the create');
  }
  let code: number;
  let id: string;
  try {
    const document = asObject(parseBody(response.body));
    code = readCode(document);
    id = text(field(asObject(field(document, 'content')), 'id'));
    if (!code) throw new TypeError('response code missing');
  } catch { return unknownCreate(operation, finalSend, 'PROTOCOL', 'Jotform create response cannot be confirmed', response.retryAfterMs); }
  if (code === 429 || code >= 500) {
    return unknownCreate(operation, finalSend, 'AVAILABILITY', 'Jotform reported an unknown create outcome', response.retryAfterMs);
  }
  if (code !== 200 || !validID(id)) return unknownCreate(operation, finalSend, 'PROTOCOL', 'Jotform create response lacked confirmation', response.retryAfterMs);
  return newMutationBranch('created', { id, accepted: true });
}

function unknownCreate(operation: string, finalSend: boolean, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<WriteResult> {
  if (finalSend) return uncertain(operation, kind, message);
  return writeRetry(operation, kind, message, delay);
}

function uncertain(operation: string, kind: Failure['kind'], message: string): MutationAttempt<WriteResult> {
  return newMutationUncertain(emptyWrite, failure(operation, kind, message));
}

function definiteRefusal(status: number, body: Uint8Array): boolean {
  if (!refusalStatuses.has(status)) return false;
  const source = Buffer.from(body).toString('utf8').trim();
  const document = parseJSON(body);
  if (!isObject(document) || document.success === true || document.accepted === true) return false;
  const values = rawFields(source);
  if (['id', 'content', 'data'].some(key => !['', 'null', '{}'].includes(values.get(key) ?? ''))) return false;
  return ['error', 'errors', 'message'].some(key => !['', 'null', '""', '[]', '{}'].includes(values.get(key) ?? ''));
}

function rawFields(source: string): Map<string, string> {
  // Refusal checks distinguish exact empty containers from unrecognized values.
  const fields = new Map<string, string>();
  let depth = 0, start = 1;
  for (const match of source.matchAll(/"(?:[^"\\]|\\.)*"|[[\]{},]/gsu)) {
    const token = match[0];
    if (depth === 1 && (token === ',' || token === '}')) {
      const member = /^("(?:[^"\\]|\\.)*")\s*:\s*([\s\S]+)$/u.exec(source.slice(start, match.index).trim());
      if (member?.[1] && member[2]) fields.set(JSON.parse(member[1]) as string, member[2].trim());
      start = match.index + 1;
    }
    if (token === '{' || token === '[') depth++;
    if (token === '}' || token === ']') depth--;
  }
  return fields;
}

function parseBody(bytes: Uint8Array): unknown {
  return JSON.parse(Buffer.from(bytes).toString('utf8'), (key: string, value: unknown, context?: { source?: string }) => {
    if (key.toLowerCase() === 'responsecode' && typeof value === 'number' &&
        context?.source && !/^-?[0-9]+$/u.test(context.source)) return Number.NaN;
    return value;
  }) as unknown;
}

function asObject(value: unknown): Document {
  if (value == null) return {};
  if (!isObject(value)) throw new TypeError('Jotform response object missing');
  return value;
}

function field(document: Document, name: string): unknown {
  const key = Object.keys(document).reverse().find(candidate => candidate.toLowerCase() === name);
  return key === undefined ? undefined : document[key];
}

function text(value: unknown): string {
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('Jotform response string invalid');
  return value;
}

function readCode(document: Document): number {
  const code = field(document, 'responsecode');
  if (code == null) return 0;
  if (typeof code !== 'number' || !Number.isSafeInteger(code)) throw new TypeError('Jotform response code invalid');
  return code;
}

function decodeForm(content: unknown, requireIdentity: boolean): FormMetadata {
  const form = asObject(content);
  const id = text(field(form, 'id')), title = text(field(form, 'title')), status = text(field(form, 'status'));
  if (requireIdentity && (!validID(id) || !title)) throw new TypeError('form identity missing');
  return { id, title, status };
}

function decodeSubmissions(content: unknown, requireIdentity: boolean, id: string, offset: number, limit: number): SubmissionsPage {
  if (content == null && !requireIdentity) return emptySubmissions;
  if (!Array.isArray(content)) throw new TypeError('submission list missing');
  const submissions = content.map((entry: unknown) => {
    const item = asObject(entry);
    const itemID = text(field(item, 'id')), formId = text(field(item, 'form_id'));
    const status = text(field(item, 'status')), createdAt = text(field(item, 'created_at'));
    if (requireIdentity && (!validID(itemID) || formId !== id || !createdAt)) throw new TypeError('submission identity missing');
    return { id: itemID, formId, status, createdAt };
  });
  return { submissions, offset, limit };
}

function validID(value: string): boolean { return numericID.exec(value)?.[0] === value; }

function validTitle(value: string): boolean {
  return !!value.trim() && !/[\uD800-\uDFFF]/u.test(value) && Buffer.byteLength(value) <= 256;
}

function encodeAnswers(answers: Record<string, string> | null | undefined): Uint8Array | undefined {
  if (!answers) return undefined;
  const entries = Object.entries(answers);
  if (!entries.length || entries.some(([key, value]) => !validID(key) || /[\uD800-\uDFFF]/u.test(value) || Buffer.byteLength(value) > 8192)) {
    return undefined;
  }
  const payload = encodedForm(entries.map(([key, value]) => [`submission[${key}]`, value]));
  return payload.byteLength <= 65536 ? payload : undefined;
}

function encodedForm(fields: [string, string][]): Uint8Array {
  fields.sort(([left], [right]) => left < right ? -1 : left > right ? 1 : 0);
  return Buffer.from(fields.map(([name, value]) => `${encodeFormValue(name)}=${encodeFormValue(value)}`).join('&'));
}

function encodeFormValue(value: string): string {
  return encodeURIComponent(value).replace(/[!'()*]/gu, character => '%' + character.charCodeAt(0).toString(16).toUpperCase()).replaceAll('%20', '+');
}

function retryAfterHeader(headers: ProviderResponse['headers']): string {
  return headerValue(Object.entries(headers).find(([name]) => name.toLowerCase() === 'retry-after')?.[1]);
}

function transientStatus(status: number): [Failure['kind'], string] | undefined {
  if (status === 429) return ['RATE_LIMIT', 'Jotform rate limited the request'];
  if (status === 408 || status >= 500) return ['AVAILABILITY', 'Jotform is temporarily unavailable'];
  return undefined;
}

function rejectedWrite(operation: string, status: number): MutationAttempt<WriteResult> {
  if (status === 404) return writeBranch(operation, 'notFound', 'NOT_FOUND', 'Jotform did not find the resource');
  return writeBranch(operation, 'providerRejected', 'PROVIDER_REJECTION', `Jotform rejected HTTP ${status}`);
}

function writeBranch(operation: string, branch: string, kind: Failure['kind'], message: string): MutationAttempt<WriteResult> {
  return newMutationBranch(branch, emptyWrite, {}, failure(operation, kind, message));
}

function writeRetry(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<WriteResult> {
  return newMutationRetry(failure(operation, kind, message), delay);
}
