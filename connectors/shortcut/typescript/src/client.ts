// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry, type Mutation, type MutationAttempt, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import { CreateStoryDefinition, DeleteStoryDefinition, GetStoryDefinition, SearchStoriesDefinition, UpdateStoryDefinition } from './generated/definitions.js';
import type { Config, Credentials, CreateStoryInput, DeleteStoryInput, DeleteStoryOutput, GetStoryInput, SearchStoriesInput, SearchStoriesOutput, StoryMetadata, UpdateStoryInput } from './generated/models.js';

const defaultBaseURL = 'https://api.app.shortcut.com/api/v3';
const emptyStory = (): StoryMetadata => ({ storyId: '', name: '', storyType: '', workflowStateId: '', archived: false });
const maxSafeStoryID = 9007199254740991;

/** Injectable provider sender for tests and local applications. */
export interface ShortcutClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'tooLarge' | 'interrupted';
}

/** Authenticated Shortcut REST API v3 client for Story metadata. */
export class ShortcutClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate provider configuration without contacting Shortcut. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: ShortcutClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Shortcut configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Shortcut request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the getStory Query. */ getStory(): GetStoryOperation { return new GetStoryOperation(this); }

  /** Bind the story search Query. */
  searchStories(): SearchStoriesOperation { return new SearchStoriesOperation(this); }
  /** Bind the fenced create Mutation. */
  createStory(): CreateStoryOperation { return new CreateStoryOperation(this); }
  /** Bind the repeat-safe update Mutation. */
  updateStory(): UpdateStoryOperation { return new UpdateStoryOperation(this); }
  /** Bind the repeat-safe delete Mutation. */
  deleteStory(): DeleteStoryOperation { return new DeleteStoryOperation(this); }

  /** Resolve the token and send one bounded Story lookup. */
  async get(call: Call, storyID: string): Promise<Exchange> {
    return this.request(call, 'GET', '/stories/' + storyID);
  }

  /** Send one bounded request using the current call or dispatch fence signal. */
  async request(call: Call, method: 'GET' | 'POST' | 'PUT' | 'DELETE', path: string,
    fields?: Record<string, string | number | boolean>, signal = call.context.cancellationSignal): Promise<Exchange> {
    let token: string;
    try {
      const credentials = await this.credentials.resolve(call, signal);
      token = credentials.apiToken instanceof SecretString ? credentials.apiToken.reveal() : '';
    } catch { return emptyExchange('credential'); }
    if (!token || !isHeaderSafeCredential(token)) return emptyExchange('credential');
    const request: ProviderRequest = {
      url: this.baseURL + path, method,
      headers: { Accept: 'application/json', 'Shortcut-Token': token, ...(fields ? { 'Content-Type': 'application/json' } : {}) },
      ...(fields ? { body: Buffer.from(JSON.stringify(fields)) } : {}),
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
      } else if ((error instanceof ProviderTransportError || error instanceof ProviderStalledError) &&
          error.status !== undefined) {
        return { status: error.status, body: new Uint8Array(), retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after')), error: 'interrupted' };
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Read one Story's ID, title, type, workflow state, and archived flag. */
export class GetStoryOperation implements Query<GetStoryInput, StoryMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: ShortcutClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetStoryDefinition; }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(call: Call, input: GetStoryInput): Promise<QueryAttempt<StoryMetadata>> {
    if (!isValidStoryID(input?.storyId))
      return terminal('defect', 'VALIDATION', 'story ID must be a positive decimal ID within the safe integer range');
    const exchange = await this.client.get(call, input.storyId);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Shortcut credentials are unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'Shortcut request failed');
    if (exchange.status === 429) return retry('RATE_LIMIT', 'Shortcut rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'Shortcut is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status === 404) return terminal('notFound', 'NOT_FOUND', 'Shortcut did not find the story');
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `Shortcut rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Shortcut response exceeded the configured limit');
    if (exchange.error === 'interrupted') return retry('TRANSPORT', 'Shortcut response was interrupted');
    const story = decodeStory(decodeJSON(exchange.body), input.storyId);
    if (!story) return terminal('invalidResponse', 'PROTOCOL', 'Shortcut returned invalid story JSON');
    return newQueryBranch('found', story);
  }
}

function isValidStoryID(value: unknown): value is string {
  return typeof value === 'string' && /^[1-9][0-9]*$/.test(value) && value.length <= 16 && Number(value) <= maxSafeStoryID;
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'shortcut', operation: 'getStory', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<StoryMetadata> { return newQueryBranch(branch, emptyStory(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<StoryMetadata> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function decodeStory(raw: unknown, storyID?: string): StoryMetadata | undefined {
  if (!isObject(raw) || typeof raw.id !== 'number' || !Number.isSafeInteger(raw.id) || raw.id <= 0 ||
      (storyID !== undefined && String(raw.id) !== storyID) || typeof raw.name !== 'string' || !raw.name ||
      typeof raw.story_type !== 'string' || !raw.story_type || typeof raw.workflow_state_id !== 'number' ||
      !Number.isSafeInteger(raw.workflow_state_id) || raw.workflow_state_id <= 0 || typeof raw.archived !== 'boolean') return undefined;
  return { storyId: String(raw.id), name: raw.name, storyType: raw.story_type, workflowStateId: String(raw.workflow_state_id), archived: raw.archived };
}

/** Read one page of compact story summaries. */
export class SearchStoriesOperation implements Query<SearchStoriesInput, SearchStoriesOutput> {
  /** Bind the provider client. */
  constructor(private readonly client: ShortcutClient) {}
  /** Return the generated search contract. */
  definition() { return SearchStoriesDefinition; }
  /** Validate the search and classify the result. */
  async invoke(call: Call, input: SearchStoriesInput): Promise<QueryAttempt<SearchStoriesOutput>> {
    const query = input.query.trim();
    const pageSize = (input.pageSize ?? 0) || 25;
    if (!query || Buffer.byteLength(query) > 512 || !Number.isInteger(pageSize) ||
        pageSize < 1 || pageSize > 250 || Buffer.byteLength(input.next ?? '') > 2048)
      return searchBranch('defect', 'VALIDATION', 'Shortcut search query, page size, or cursor is invalid');
    const parameters = new URLSearchParams({ detail: 'slim', page_size: String(pageSize), query });
    if (input.next) parameters.set('next', input.next);
    parameters.sort();
    const reply = await this.client.request(call, 'GET', '/search/stories?' + parameters.toString());
    if (reply.error === 'credential') return searchBranch('defect', 'AUTHENTICATION', 'Shortcut credentials are unavailable');
    if (reply.status === 429) return newQueryRetry(storyFailure('searchStories', 'RATE_LIMIT', 'Shortcut rate limited search'), reply.retryAfterMs);
    if (isRetryStatus(reply)) return newQueryRetry(storyFailure('searchStories', 'AVAILABILITY', 'Shortcut search is unavailable'), reply.retryAfterMs);
    if (reply.status !== 200) return searchBranch('providerRejected', 'PROVIDER_REJECTION', 'Shortcut rejected search');
    if (reply.error === 'tooLarge') return searchBranch('invalidResponse', 'RESPONSE_TOO_LARGE', 'Shortcut search exceeded the response limit');

    if (reply.error === 'interrupted') return newQueryRetry(storyFailure('searchStories', 'TRANSPORT', 'Shortcut search response was interrupted'));
    const raw = decodeJSON(reply.body);
    if (!isObject(raw) || !Array.isArray(raw.data)) return invalidSearch();
    const total = raw.total ?? 0;
    const next = raw.next ?? '';
    if (typeof total !== 'number' || !Number.isSafeInteger(total) || total < 0 || typeof next !== 'string')
      return invalidSearch();
    const stories: StoryMetadata[] = [];
    for (const item of raw.data) {
      const story = decodeStory(item);
      if (!story) return invalidSearch();
      stories.push(story);
    }
    return newQueryBranch('found', { stories, ...(next ? { next } : {}), total });
  }
}

/** Create a story with a durable limit on possible sends. */
export class CreateStoryOperation implements Mutation<CreateStoryInput, StoryMetadata> {
  /** Bind the provider client. */
  constructor(private readonly client: ShortcutClient) {}
  /** Return the generated story creation contract. */
  definition() { return CreateStoryDefinition; }
  /** Correlate dispatch checkpoints with the stable Dex call ID. */
  idempotencyKey(callID: string): string { return callID; }
  /** Create a story or confirm a prior dispatch by reading its recorded ID. */
  async invoke(call: Call, input: CreateStoryInput): Promise<MutationAttempt<StoryMetadata>> {
    const operation = 'createStory';
    const name = input.name.trim();
    if (!name || Buffer.byteLength(name) > 512 || !isValidStoryID(input.workflowStateId) ||
        !['feature', 'bug', 'chore'].includes(input.storyType))
      return mutationBranch(operation, 'defect', 'VALIDATION', 'Shortcut story name, type, or workflow state ID is invalid', emptyStory());
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(CreateStoryDefinition);
    let fence: ReturnType<typeof newFence>;
    try { fence = newFence(call, CreateStoryDefinition.stepDefaults?.executeMethodTimeoutMs ?? 0, { maxSends }); }
    catch { return mutationBranch(operation, 'defect', 'LOCAL_DEFECT', 'Shortcut create checkpoint could not be initialized', emptyStory()); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return mutationRetry(operation, 'AVAILABILITY', 'Shortcut create checkpoint is unavailable');
    const providerID = decision.marker?.providerId;
    if (isValidStoryID(providerID)) {
      const priorReply = await this.client.get(call, providerID);
      const story = priorReply.status === 200 && !priorReply.error ? decodeStory(decodeJSON(priorReply.body), providerID) : undefined;
      if (story && story.name === name && story.storyType === input.storyType && story.workflowStateId === input.workflowStateId)
        return newMutationBranch('created', story, { providerObjectId: story.storyId });
    }
    if (decision.kind === 'readBackRequired')
      return newMutationUncertain(emptyStory(), storyFailure(operation, 'AVAILABILITY', 'Shortcut story creation cannot be confirmed'));

    const fields = { name, story_type: input.storyType, workflow_state_id: Number(input.workflowStateId) };
    let reply: Exchange;
    try { reply = await fence.dispatch(signal => this.client.request(call, 'POST', '/stories', fields, signal)); }
    catch { return mutationRetry(operation, 'AVAILABILITY', 'Shortcut create dispatch could not be checkpointed'); }
    const priorSends = decision.priorSendUpperBound ?? 0;
    if (reply.error === 'credential' && priorSends === 0)
      return mutationBranch(operation, 'defect', 'AUTHENTICATION', 'Shortcut credentials are unavailable', emptyStory());
    if (reply.status === 429 || reply.status === 503) {
      await recordCanResend(fence);
      return mutationRetry(operation, 'RATE_LIMIT', 'Shortcut temporarily refused story creation', reply.retryAfterMs);
    }
    if (reply.error || reply.status === 408 || reply.status >= 500) return createUnknown(maxSends, priorSends, reply);
    if (reply.status !== 200 && reply.status !== 201) {
      if (priorSends === 0 && isDefiniteRefusal(reply)) {
        await recordCanResend(fence);
        return mutationBranch(operation, 'providerRejected', 'PROVIDER_REJECTION', 'Shortcut rejected story creation', emptyStory());
      }
      return createUnknown(maxSends, priorSends, reply);
    }
    const story = decodeStory(decodeJSON(reply.body));
    if (!story) return createUnknown(maxSends, priorSends, reply);
    try { await fence.recordProviderId(story.storyId); }
    catch (error) { if (!(error instanceof CheckpointError)) throw error; }
    return newMutationBranch('created', story, { providerObjectId: story.storyId });
  }
}

/** Replace the supplied story fields with absolute values. */
export class UpdateStoryOperation implements Mutation<UpdateStoryInput, StoryMetadata> {
  /** Bind the provider client. */
  constructor(private readonly client: ShortcutClient) {}
  /** Return the generated story update contract. */
  definition() { return UpdateStoryDefinition; }
  /** Identify this repeat-safe update by its Dex call ID. */
  idempotencyKey(callID: string): string { return callID; }
  /** Send an absolute update and retry unknown outcomes. */
  async invoke(call: Call, input: UpdateStoryInput): Promise<MutationAttempt<StoryMetadata>> {
    const operation = 'updateStory';
    const fields = updateFields(input);
    if (!fields) return mutationBranch(operation, 'defect', 'VALIDATION', 'Shortcut story ID or update fields are invalid', emptyStory());
    const reply = await this.client.request(call, 'PUT', '/stories/' + input.storyId, fields);
    if (isRetryStatus(reply)) return mutationRetry(operation, 'AVAILABILITY', 'Shortcut update is temporarily unavailable', reply.retryAfterMs);
    if (reply.error === 'credential') return mutationBranch(operation, 'defect', 'AUTHENTICATION', 'Shortcut credentials are unavailable', emptyStory());
    if (reply.status !== 200) {
      if (isDefiniteRefusal(reply)) {
        if (reply.status === 404) return mutationBranch(operation, 'notFound', 'NOT_FOUND', 'Shortcut did not find the story', emptyStory());
        return mutationBranch(operation, 'providerRejected', 'PROVIDER_REJECTION', 'Shortcut rejected the update', emptyStory());
      }
      return mutationRetry(operation, 'AVAILABILITY', 'Shortcut update outcome is unknown', reply.retryAfterMs);
    }
    const story = reply.error ? undefined : decodeStory(decodeJSON(reply.body), input.storyId);
    if (!story) return mutationRetry(operation, 'PROTOCOL', 'Shortcut returned invalid story JSON');
    return newMutationBranch('updated', story, { providerObjectId: story.storyId });
  }
}

/** Delete one story by its public ID. */
export class DeleteStoryOperation implements Mutation<DeleteStoryInput, DeleteStoryOutput> {
  /** Bind the provider client. */
  constructor(private readonly client: ShortcutClient) {}
  /** Return the generated story deletion contract. */
  definition() { return DeleteStoryDefinition; }
  /** Identify this repeat-safe deletion by its Dex call ID. */
  idempotencyKey(callID: string): string { return callID; }
  /** Accept a definite missing story as success after a retry. */
  async invoke(call: Call, input: DeleteStoryInput): Promise<MutationAttempt<DeleteStoryOutput>> {
    const operation = 'deleteStory';
    const empty = { storyId: '' };
    if (!isValidStoryID(input.storyId)) return mutationBranch(operation, 'defect', 'VALIDATION', 'Shortcut story ID is invalid', empty);
    const reply = await this.client.request(call, 'DELETE', '/stories/' + input.storyId);
    if (isRetryStatus(reply)) return mutationRetry(operation, 'AVAILABILITY', 'Shortcut delete is temporarily unavailable', reply.retryAfterMs);
    if (reply.error === 'credential') return mutationBranch(operation, 'defect', 'AUTHENTICATION', 'Shortcut credentials are unavailable', empty);
    const refused = isDefiniteRefusal(reply);
    if (reply.status === 404 && refused && call.context.attempt === 1)
      return mutationBranch(operation, 'notFound', 'NOT_FOUND', 'Shortcut did not find the story', empty);
    if (reply.status === 204 || (reply.status === 404 && refused))
      return newMutationBranch('deleted', { storyId: input.storyId }, { providerObjectId: input.storyId });
    if (refused) return mutationBranch(operation, 'providerRejected', 'PROVIDER_REJECTION', 'Shortcut rejected the delete', empty);
    return mutationRetry(operation, 'AVAILABILITY', 'Shortcut delete outcome is unknown', reply.retryAfterMs);
  }
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function decodeJSON(body: Uint8Array): unknown {
  try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; }
  catch { return undefined; }
}

function isDefiniteRefusal(reply: Exchange): boolean {
  if (reply.error || !refusalStatuses.has(reply.status)) return false;
  const body = decodeJSON(reply.body);
  return isObject(body) && typeof body.message === 'string' && body.message.length > 0 &&
    (body.id === undefined || body.id === null || body.id === 0);
}

function isRetryStatus(reply: Exchange): boolean {
  return reply.status === 408 || reply.status === 429 || reply.status >= 500 || reply.error === 'request';
}

function updateFields(input: UpdateStoryInput): Record<string, string | number | boolean> | undefined {
  if (!isValidStoryID(input.storyId)) return undefined;
  const fields: Record<string, string | number | boolean> = {};
  if (input.name) {
    if (!input.name.trim() || Buffer.byteLength(input.name) > 512) return undefined;
    fields.name = input.name;
  }
  if (input.workflowStateId) {
    if (!isValidStoryID(input.workflowStateId)) return undefined;
    fields.workflow_state_id = Number(input.workflowStateId);
  }
  if (input.archived !== undefined) fields.archived = input.archived;
  return Object.keys(fields).length ? fields : undefined;
}

function storyFailure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { provider: 'shortcut', operation, kind, message };
}

function searchBranch(branch: string, kind: Failure['kind'], message: string): QueryAttempt<SearchStoriesOutput> {
  return newQueryBranch(branch, { stories: [], total: 0 }, {}, storyFailure('searchStories', kind, message));
}

function invalidSearch(): QueryAttempt<SearchStoriesOutput> {
  return searchBranch('invalidResponse', 'PROTOCOL', 'Shortcut returned invalid search JSON');
}

function mutationBranch<Output>(operation: string, branch: string, kind: Failure['kind'], message: string, output: Output): MutationAttempt<Output> {
  return newMutationBranch(branch, output, {}, storyFailure(operation, kind, message));
}

function mutationRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
  return newMutationRetry(storyFailure(operation, kind, message), delay);
}

function createUnknown(maxSends: number, priorSends: number, reply: Exchange): MutationAttempt<StoryMetadata> {
  const failure = storyFailure('createStory', 'AVAILABILITY', 'Shortcut story creation outcome is unknown');
  return priorSends + 1 < maxSends ? newMutationRetry(failure, reply.retryAfterMs) : newMutationUncertain(emptyStory(), failure);
}

async function recordCanResend(fence: ReturnType<typeof newFence>): Promise<void> {
  try { await fence.recordCanResend(); }
  catch (error) { if (!(error instanceof CheckpointError)) throw error; }
}
