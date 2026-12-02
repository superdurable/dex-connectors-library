// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query,
  type QueryDefinition, type QueryAttempt,
} from '@superdurable/connectors-sdk';
import { newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { GetSurveyDefinition, CreateSurveyDefinition, UpdateSurveyDefinition, DeleteSurveyDefinition, ListCollectorsDefinition, GetCollectorDefinition, CreateCollectorDefinition, UpdateCollectorDefinition, DeleteCollectorDefinition, ListResponsesDefinition, DeleteResponseDefinition } from './generated/definitions.js';
import type { CollectorMetadata, CollectorsPage, CreateCollectorInput, CreateSurveyInput, DeleteCollectorInput, DeleteCollectorOutput, DeleteResponseInput, DeleteResponseOutput, DeleteSurveyInput, DeleteSurveyOutput, GetCollectorInput, GetSurveyInput, ListCollectorsInput, ListResponsesInput, ResponseIDsPage, SurveyMetadata, UpdateCollectorInput, UpdateSurveyInput } from './generated/models.js';
import { failure, invalid, isNumericId, isObject, pageSize, parseJSON, positivePage,
  type SurveyMonkeyClient, type SurveyMutationRequest, type SurveyMutationResponse } from './client.js';

class ResourceQuery<Input, Output> implements Query<Input, Output> {
  constructor(private readonly client: SurveyMonkeyClient, private readonly contract: QueryDefinition,
    private readonly success: string, private readonly empty: () => Output,
    private readonly path: (input: Input) => string, private readonly decode: (document: unknown, input: Input) => Output) {
    if (!client) throw new TypeError('SurveyMonkey client is required');
  }

  /** Return the generated query contract. */
  definition(): QueryDefinition { return this.contract; }

  /** Validate input and read one resource or page. */
  async invoke(call: Call, input: Input): Promise<QueryAttempt<Output>> {
    const operation = this.contract.operation.operationId;
    let path: string;
    try { path = this.path(input); }
    catch { return newQueryBranch('defect', this.empty(), {}, failure(operation, 'VALIDATION', 'invalid SurveyMonkey input')); }
    const result = await this.client.exchange(call, operation, path, true);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, this.empty(), {}, result.failure);
    try { return newQueryBranch(this.success, this.decode(parseJSON(result.body!), input), {}); }
    catch { return invalid(operation, this.empty()); }
  }
}

class ResourceMutation<Input, Output> implements Mutation<Input, Output> {
  constructor(private readonly client: SurveyMonkeyClient, private readonly contract: MutationDefinition,
    private readonly empty: () => Output, private readonly request: (input: Input) => SurveyMutationRequest,
    private readonly decode: (document: unknown) => Output) {
    if (!client) throw new TypeError('SurveyMonkey client is required');
  }

  /** Return the generated mutation contract and send policy. */
  definition(): MutationDefinition { return this.contract; }

  /** Use the Dex call identity for the receipt. */
  idempotencyKey(callId: string): string { return callId; }

  /** Validate and execute the selected resource mutation. */
  async invoke(call: Call, input: Input): Promise<MutationAttempt<Output>> {
    const operation = this.contract.operation.operationId;
    let request: SurveyMutationRequest;
    try { request = this.request(input); }
    catch { return mutationBranch(operation, 'defect', this.empty(), 'VALIDATION'); }
    if (request.method === 'POST') return this.create(call, operation, request);

    const response = await this.client.exchangeMutation(call, request, call.context.cancellationSignal);
    const retryable = retryKind(response);
    if (retryable) return retry(operation, retryable, response.retryAfterMs);
    if (response.error === 'credentials') return mutationBranch(operation, 'defect', this.empty(), 'AUTHENTICATION');
    const refused = definiteRefusal(response);
    if (request.method === 'DELETE') {
      const identity = request.identity!;
      if ((refused && response.status === 404) || confirmedDelete(response, identity)) {
        return newMutationBranch('deleted', this.decode(identity), {});
      }
      if (refused) return mutationBranch(operation, 'providerRejected', this.empty(), refusalKind(response.status));
      return retry(operation, 'AVAILABILITY', response.retryAfterMs);
    }
    if (refused) {
      if (response.status === 404) return mutationBranch(operation, 'notFound', this.empty(), 'NOT_FOUND');
      return mutationBranch(operation, 'providerRejected', this.empty(), refusalKind(response.status));
    }
    if (response.status !== 200) return retry(operation, 'AVAILABILITY', response.retryAfterMs);
    if (response.error === 'tooLarge') return retry(operation, 'RESPONSE_TOO_LARGE');
    try { return newMutationBranch('updated', this.decode(parseJSON(response.body)), {}); }
    catch { return retry(operation, 'PROTOCOL'); }
  }

  private async create(call: Call, operation: string, request: SurveyMutationRequest): Promise<MutationAttempt<Output>> {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
    catch { return mutationBranch(operation, 'defect', this.empty(), 'LOCAL_DEFECT'); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return retry(operation, 'AVAILABILITY');
    if (decision.kind === 'readBackRequired') return uncertain(operation, this.empty());

    let response: SurveyMutationResponse;
    try { response = await fence.dispatch(signal => this.client.exchangeMutation(call, request, signal)); }
    catch { return retry(operation, 'AVAILABILITY'); }
    const canResend = response.status === 429 || response.status === 503;
    if (canResend && !await recordCanResend(fence)) return retry(operation, 'AVAILABILITY');
    const priorSends = decision.priorSendUpperBound ?? 0;
    const atCap = priorSends + 1 >= maxSends;
    const retryable = retryKind(response);
    if (retryable) {
      if (!canResend && atCap) return uncertain(operation, this.empty());
      return retry(operation, retryable, response.retryAfterMs);
    }
    if (!priorSends && definiteRefusal(response)) {
      await recordCanResend(fence);
      return mutationBranch(operation, 'providerRejected', this.empty(), refusalKind(response.status));
    }
    if (response.error === 'credentials' || response.status >= 400) {
      if (atCap) return uncertain(operation, this.empty());
      return operation === 'createSurvey' ? retry(operation, 'AVAILABILITY', response.retryAfterMs) : retry(operation, 'PROTOCOL');
    }
    if (response.status === 200 || response.status === 201) {
      try { return newMutationBranch('created', this.decode(parseJSON(response.body)), {}); }
      catch { /* An invalid success body consumes the possible send. */ }
    }
    return atCap ? uncertain(operation, this.empty()) : retry(operation, 'PROTOCOL');
  }
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

async function recordCanResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); } catch { return false; }
  return true;
}

function retryKind(response: SurveyMutationResponse): Failure['kind'] | undefined {
  if (response.error === 'transport') return 'TRANSPORT';
  if (response.status === 429) return 'RATE_LIMIT';
  if (response.status === 408 || response.status >= 500 || response.error === 'interrupted') return 'AVAILABILITY';
  return undefined;
}

function refusalKind(status: number): Failure['kind'] {
  return status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION';
}

function definiteRefusal(response: SurveyMutationResponse): boolean {
  if (response.error || !refusalStatuses.has(response.status)) return false;
  const document = parseJSON(response.body);
  return isObject(document) && Object.keys(document).length === 1 && typeof document.error === 'string' && document.error !== '';
}

function confirmedDelete(response: SurveyMutationResponse, identity: string): boolean {
  if (response.error) return false;
  if (response.status === 204) return response.body.length === 0;
  if (response.status !== 200) return false;
  const document = parseJSON(response.body);
  return isObject(document) && document.id === identity;
}

function mutationFailure(operation: string, kind: Failure['kind']): Failure {
  return failure(operation, kind, 'SurveyMonkey ' + kind.toLowerCase().replaceAll('_', ' '));
}

function mutationBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind']): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, mutationFailure(operation, kind));
}

function retry<Output>(operation: string, kind: Failure['kind'], after = 0): MutationAttempt<Output> {
  return newMutationRetry(mutationFailure(operation, kind), after);
}

function uncertain<Output>(operation: string, empty: Output): MutationAttempt<Output> {
  return newMutationUncertain(empty, mutationFailure(operation, 'AVAILABILITY'), {});
}

function text(document: Record<string, unknown>, name: string): string {
  const value = document[name];
  if (value === undefined || value === null) return '';
  if (typeof value !== 'string') throw new Error('expected a text field');
  return value;
}

function object(value: unknown): Record<string, unknown> {
  if (!isObject(value)) throw new Error('expected a JSON object');
  return value;
}

function id(value: unknown): string {
  if (!isNumericId(value)) throw new Error('invalid resource ID');
  return value;
}

function nonblank(value: string): string {
  if (!value.trim()) throw new Error('a nonblank value is required');
  return value;
}

function survey(value: unknown): SurveyMetadata {
  const document = object(value);
  return { id: id(document.id), title: text(document, 'title') };
}

function collector(value: unknown): CollectorMetadata {
  const document = object(value);
  const identifier = id(document.id);
  const name = text(document, 'name');
  if (!name) throw new Error('collector name is missing');
  const surveyId = text(document, 'survey_id');
  const type = text(document, 'type');
  const url = text(document, 'url');
  return { id: identifier, name, ...(surveyId ? { surveyId } : {}), ...(type ? { type } : {}), ...(url ? { url } : {}) };
}

function pagePath(survey: string, resource: string, pageInput?: number, sizeInput?: number): string {
  const page = positivePage(pageInput), size = pageSize(sizeInput);
  if (page === undefined || size === undefined) throw new Error('invalid pagination');
  return '/surveys/' + id(survey) + '/' + resource + '?page=' + page + '&per_page=' + size;
}

function page(value: unknown, requestedPage?: number) {
  const document = object(value), size = document.per_page, total = document.total ?? 0;
  const expectedPage = requestedPage || 1;
  if (!Array.isArray(document.data) || document.page !== expectedPage || typeof size !== 'number' || !Number.isInteger(size) || size < 1
      || typeof total !== 'number' || !Number.isInteger(total) || total < 0) throw new Error('invalid page');
  return { data: document.data as unknown[], page: expectedPage, perPage: size, total };
}

function collectorsPage(value: unknown, input: ListCollectorsInput): CollectorsPage {
  const { data, ...pagination } = page(value, input.page);
  return { ...pagination, collectors: data.map(value => {
    const row = object(value);
    return { id: id(row.id), name: text(row, 'name') };
  }) };
}

function responsesPage(value: unknown, input: ListResponsesInput): ResponseIDsPage {
  const { data, ...pagination } = page(value, input.page);
  return { ...pagination, responseIds: data.map(value => id(object(value).id)) };
}

/** Read one survey's metadata. */
export class GetSurveyOperation extends ResourceQuery<GetSurveyInput, SurveyMetadata> {
  /** Bind this operation to an authenticated client. */
  constructor(client: SurveyMonkeyClient) {
    super(client, GetSurveyDefinition, 'found', () => ({ id: '', title: '' }),
      input => '/surveys/' + id(input.surveyId), survey);
  }
}

/** Create an empty survey with a title. */
export class CreateSurveyOperation extends ResourceMutation<CreateSurveyInput, SurveyMetadata> {
  /** Bind this operation to an authenticated client. */
  constructor(client: SurveyMonkeyClient) {
    super(client, CreateSurveyDefinition, () => ({ id: '', title: '' }),
      input => ({ method: 'POST', path: '/surveys', payload: { title: nonblank(input.title) } }), survey);
  }
}

/** Replace the survey title. */
export class UpdateSurveyOperation extends ResourceMutation<UpdateSurveyInput, SurveyMetadata> {
  /** Bind this operation to an authenticated client. */
  constructor(client: SurveyMonkeyClient) {
    super(client, UpdateSurveyDefinition, () => ({ id: '', title: '' }),
      input => ({ method: 'PATCH', path: '/surveys/' + id(input.surveyId), payload: { title: nonblank(input.title) } }), survey);
  }
}

/** Delete a survey by ID. */
export class DeleteSurveyOperation extends ResourceMutation<DeleteSurveyInput, DeleteSurveyOutput> {
  /** Bind this operation to an authenticated client. */
  constructor(client: SurveyMonkeyClient) {
    super(client, DeleteSurveyDefinition, () => ({ id: '' }),
      input => ({ method: 'DELETE', path: '/surveys/' + id(input.surveyId), identity: input.surveyId }), value => ({ id: id(value) }));
  }
}

/** List one page of a survey's collectors. */
export class ListCollectorsOperation extends ResourceQuery<ListCollectorsInput, CollectorsPage> {
  /** Bind this operation to an authenticated client. */
  constructor(client: SurveyMonkeyClient) {
    super(client, ListCollectorsDefinition, 'listed', () => ({ collectors: [], page: 0, perPage: 0, total: 0 }),
      input => pagePath(input.surveyId, 'collectors', input.page, input.perPage), collectorsPage);
  }
}

/** Read a collector's metadata. */
export class GetCollectorOperation extends ResourceQuery<GetCollectorInput, CollectorMetadata> {
  /** Bind this operation to an authenticated client. */
  constructor(client: SurveyMonkeyClient) {
    super(client, GetCollectorDefinition, 'found', () => ({ id: '', name: '' }),
      input => '/collectors/' + id(input.collectorId), collector);
  }
}

/** Create a named weblink collector. */
export class CreateCollectorOperation extends ResourceMutation<CreateCollectorInput, CollectorMetadata> {
  /** Bind this operation to an authenticated client. */
  constructor(client: SurveyMonkeyClient) {
    super(client, CreateCollectorDefinition, () => ({ id: '', name: '' }),
      input => ({ method: 'POST', path: '/surveys/' + id(input.surveyId) + '/collectors', payload: { name: nonblank(input.name), type: 'weblink' } }), collector);
  }
}

/** Replace the collector name. */
export class UpdateCollectorOperation extends ResourceMutation<UpdateCollectorInput, CollectorMetadata> {
  /** Bind this operation to an authenticated client. */
  constructor(client: SurveyMonkeyClient) {
    super(client, UpdateCollectorDefinition, () => ({ id: '', name: '' }),
      input => ({ method: 'PATCH', path: '/collectors/' + id(input.collectorId), payload: { name: nonblank(input.name) } }), collector);
  }
}

/** Delete a collector by ID. */
export class DeleteCollectorOperation extends ResourceMutation<DeleteCollectorInput, DeleteCollectorOutput> {
  /** Bind this operation to an authenticated client. */
  constructor(client: SurveyMonkeyClient) {
    super(client, DeleteCollectorDefinition, () => ({ id: '' }),
      input => ({ method: 'DELETE', path: '/collectors/' + id(input.collectorId), identity: input.collectorId }), value => ({ id: id(value) }));
  }
}

/** List one page of response IDs. */
export class ListResponsesOperation extends ResourceQuery<ListResponsesInput, ResponseIDsPage> {
  /** Bind this operation to an authenticated client. */
  constructor(client: SurveyMonkeyClient) {
    super(client, ListResponsesDefinition, 'listed', () => ({ responseIds: [], page: 0, perPage: 0, total: 0 }),
      input => pagePath(input.surveyId, 'responses', input.page, input.perPage), responsesPage);
  }
}

/** Delete a response from its collector. */
export class DeleteResponseOperation extends ResourceMutation<DeleteResponseInput, DeleteResponseOutput> {
  /** Bind this operation to an authenticated client. */
  constructor(client: SurveyMonkeyClient) {
    super(client, DeleteResponseDefinition, () => ({ id: '' }),
      input => ({ method: 'DELETE', path: '/collectors/' + id(input.collectorId) + '/responses/' + id(input.responseId), identity: input.responseId }), value => ({ id: id(value) }));
  }
}
