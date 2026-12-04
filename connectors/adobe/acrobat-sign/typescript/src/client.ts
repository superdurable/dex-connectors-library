// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash } from 'node:crypto';
import { SecretString, definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, type Mutation, type MutationAttempt, type ReceiptDraft, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, encodeQueryValues, isHeaderSafeCredential, ProviderStalledError, ProviderTransportError, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import { CancelAgreementDefinition, CreateAgreementReminderDefinition, GetAgreementDefinition, ListAgreementsDefinition, UpdateAgreementVisibilityDefinition } from './generated/definitions.js';
import type { Config, Credentials, AgreementStatus, GetAgreementInput, AgreementPage, AgreementVisibility, CancelAgreementInput, CancelledAgreement, CreateAgreementReminderInput, CreatedAgreementReminder, ListAgreementsInput, UpdateAgreementVisibilityInput } from './generated/models.js';

const defaultBaseURL = 'https://api.adobesign.com/api/rest/v6';
const emptyAgreement = (): AgreementStatus => ({ id: '', name: '', status: '' });

/** Injectable provider sender for tests and local applications. */
export interface AcrobatSignClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'tooLarge' | 'invalidAccessPoint' | 'interrupted';
  discovery?: boolean;
}

/** Authenticated Adobe Acrobat Sign REST API v6 client for agreement metadata. */
export class AcrobatSignClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private cachedKeyHash = '';
  private cachedAccessPoint = '';

  /** Validate provider configuration without contacting AcrobatSign. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: AcrobatSignClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('AcrobatSign configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('AcrobatSign request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the getAgreement Query. */ getAgreement(): GetAgreementOperation { return new GetAgreementOperation(this); }

  /** Bind the paginated agreement listing. */
  listAgreements(): ListAgreementsOperation { return new ListAgreementsOperation(this); }
  /** Bind the repeat-safe cancellation. */
  cancelAgreement(): CancelAgreementOperation { return new CancelAgreementOperation(this); }
  /** Bind the fenced reminder creation. */
  createAgreementReminder(): CreateAgreementReminderOperation { return new CreateAgreementReminderOperation(this); }
  /** Bind the absolute visibility update. */
  updateAgreementVisibility(): UpdateAgreementVisibilityOperation { return new UpdateAgreementVisibilityOperation(this); }

  /** Read one agreement from the discovered regional API. */
  async get(call: Call, agreementID: string): Promise<Exchange> {
    return this.exchange(call, 'GET', agreementPath(agreementID));
  }

  /** Resolve the regional API and send one request under the caller's cancellation signal. */
  async exchange(call: Call, method: string, path: string, body?: Uint8Array,
    signal: AbortSignal = call.context.cancellationSignal): Promise<Exchange> {
    let integrationKey: string;
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      integrationKey = credentials.integrationKey instanceof SecretString ? credentials.integrationKey.reveal() : '';
    } catch { return emptyExchange('credential'); }
    if (!integrationKey || !isHeaderSafeCredential(integrationKey)) return emptyExchange('credential');
    const keyHash = createHash('sha256').update(integrationKey).digest('hex');
    let accessPoint = this.cachedKeyHash === keyHash ? this.cachedAccessPoint : '';
    if (!accessPoint) {
      const discovery = await this.request('GET', `${this.baseURL}/baseUris`, integrationKey, call.context.cancellationSignal);
      if (discovery.status !== 200 || discovery.error) return { ...discovery, discovery: true };
      try {
        const payload: unknown = JSON.parse(Buffer.from(discovery.body).toString('utf8')) as unknown;
        if (!isObject(payload)) throw new TypeError('missing access point');
        accessPoint = validateAccessPoint(payload.apiAccessPoint, this.baseURL);
      } catch { return { ...emptyExchange('invalidAccessPoint'), status: 200, discovery: true }; }
      this.cachedAccessPoint = accessPoint;
      this.cachedKeyHash = keyHash;
    }
    return this.request(method, `${accessPoint}/api/rest/v6${path}`, integrationKey, signal, body);
  }

  private async request(method: string, url: string, integrationKey: string, signal: AbortSignal, body?: Uint8Array): Promise<Exchange> {
    const request: ProviderRequest = {
      url, method,
      headers: { Accept: 'application/json', Authorization: `Bearer ${integrationKey}`, ...(body === undefined ? {} : { 'Content-Type': 'application/json' }) },
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: url.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal, ...(body === undefined ? {} : { body }),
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

/** Read one agreement's ID, name, and status. */
export class GetAgreementOperation implements Query<GetAgreementInput, AgreementStatus> {
  /** Bind the provider client. */ constructor(private readonly client: AcrobatSignClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetAgreementDefinition; }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(call: Call, input: GetAgreementInput): Promise<QueryAttempt<AgreementStatus>> {
    if (!isValidAgreementID(input?.agreementId))
      return terminal('defect', 'VALIDATION', 'agreement ID must be 1–256 printable characters');
    const exchange = await this.client.get(call, input.agreementId);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'AcrobatSign credentials are unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'AcrobatSign request failed');
    if (exchange.status === 429) return retry('RATE_LIMIT', 'AcrobatSign rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'AcrobatSign is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.error === 'invalidAccessPoint') return terminal('invalidResponse', 'PROTOCOL', 'Acrobat Sign returned an unsafe API access point');
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Acrobat Sign response exceeded the configured limit');
    if (exchange.discovery && exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `Acrobat Sign rejected discovery HTTP ${exchange.status}`);
    if (exchange.status === 404) return terminal('notFound', 'NOT_FOUND', 'AcrobatSign did not expose the agreement');
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `AcrobatSign rejected HTTP ${exchange.status}`);
    if (exchange.error) return retry('TRANSPORT', 'AcrobatSign response was interrupted');
    const agreement = decodeAgreement(exchange.body, input.agreementId);
    if (!agreement) return terminal('invalidResponse', 'PROTOCOL', 'AcrobatSign returned invalid agreement JSON');
    return newQueryBranch('found', agreement);
  }
}

function isValidAgreementID(value: unknown): value is string {
  if (typeof value !== 'string' || !value || value === '.' || value === '..' || /[\uD800-\uDFFF]/u.test(value) || Buffer.byteLength(value, 'utf8') > 256) return false;
  for (const character of value) {
    const codePoint = character.codePointAt(0) ?? 0;
    if (codePoint < 32 || (codePoint >= 127 && codePoint <= 159) || '/?#'.includes(character)) return false;
  }
  return true;
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'adobe-acrobat-sign', operation: 'getAgreement', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<AgreementStatus> { return newQueryBranch(branch, emptyAgreement(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<AgreementStatus> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function validateAccessPoint(raw: unknown, discoveryURL: string): string {
  if (typeof raw !== 'string') throw new TypeError('invalid access point');
  const accessPoint = new URL(raw);
  const discovery = new URL(discoveryURL);
  if (accessPoint.username || accessPoint.password || accessPoint.search || accessPoint.hash || accessPoint.pathname !== '/') throw new TypeError('invalid access point');
  const isLoopback = ['localhost', '127.0.0.1', '[::1]'].includes(discovery.hostname);
  if (isLoopback) {
    if (accessPoint.origin !== discovery.origin) throw new TypeError('invalid local access point');
  } else if (accessPoint.protocol !== 'https:' || accessPoint.port || !accessPoint.hostname.startsWith('api.') ||
    !(accessPoint.hostname.endsWith('.adobesign.com') || accessPoint.hostname.endsWith('.echosign.com'))) throw new TypeError('invalid Adobe access point');
  return accessPoint.origin;
}
function decodeAgreement(body: Uint8Array, agreementID: string): AgreementStatus | undefined {
  let raw: unknown;
  try { raw = JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; }
  if (!isObject(raw) || raw.id !== agreementID || typeof raw.name !== 'string' || !raw.name.trim() || typeof raw.status !== 'string' || !raw.status.trim()) return undefined;
  return { id: agreementID, name: raw.name, status: raw.status };
}

/** Read one page of public agreement identities and status. */
export class ListAgreementsOperation implements Query<ListAgreementsInput, AgreementPage> {
  /** Bind the provider client. */
  constructor(private readonly client: AcrobatSignClient) {}
  /** Return the manifest Query contract. */
  definition() { return ListAgreementsDefinition; }
  /** List one bounded page while preserving the opaque cursor. */
  async invoke(call: Call, input: ListAgreementsInput): Promise<QueryAttempt<AgreementPage>> {
    const operation = 'listAgreements';
    const empty: AgreementPage = { agreements: [], nextCursor: '' };
    const fail = (branch: string, kind: Failure['kind'], message: string) =>
      newQueryBranch(branch, empty, {}, operationFailure(operation, kind, message));
    const pageSize = input.pageSize ?? 0;
    const cursor = input.cursor ?? '';
    if (!Number.isSafeInteger(pageSize) || pageSize < 0 || pageSize > 100 || Buffer.byteLength(cursor) > 2048 || /[\r\n]/.test(cursor)) {
      return fail('defect', 'VALIDATION', 'page size or cursor is invalid');
    }
    const params = encodeQueryValues({ pageSize: pageSize ? [String(pageSize)] : [], cursor: cursor ? [cursor] : [] });
    const reply = await this.client.exchange(call, 'GET', '/agreements' + (params ? '?' + params : ''));
    const problem = retryFailure(operation, reply);
    if (problem) return newQueryRetry(problem, reply.retryAfterMs);
    if (reply.error === 'credential') return fail('defect', 'AUTHENTICATION', 'Acrobat Sign credentials are invalid');
    if (reply.error === 'invalidAccessPoint') return fail('invalidResponse', 'PROTOCOL', 'Acrobat Sign returned an unsafe API access point');
    if (reply.error === 'tooLarge') return fail('invalidResponse', 'RESPONSE_TOO_LARGE', 'Acrobat Sign response exceeded the limit');
    if (reply.status !== 200) return fail('providerRejected', 'PROVIDER_REJECTION', `Acrobat Sign rejected HTTP ${reply.status}`);
    if (reply.error) return newQueryRetry(operationFailure(operation, 'TRANSPORT', 'Acrobat Sign response was interrupted'));
    const document = jsonObject(reply.body);
    if (!Array.isArray(document?.userAgreementList) || (document.page != null && !isObject(document.page))) {
      return fail('invalidResponse', 'PROTOCOL', 'Acrobat Sign returned invalid agreement list JSON');
    }
    const nextCursor = document.page?.nextCursor ?? '';
    if (typeof nextCursor !== 'string') return fail('invalidResponse', 'PROTOCOL', 'Acrobat Sign returned invalid agreement list JSON');
    const agreements: AgreementStatus[] = [];
    for (const item of document.userAgreementList as unknown[]) {
      const agreement = agreementSummary(item);
      if (!agreement) return fail('invalidResponse', 'PROTOCOL', 'Acrobat Sign returned invalid agreement list JSON');
      agreements.push(agreement);
    }
    return newQueryBranch('listed', { agreements, nextCursor });
  }
}

/** Move an active agreement to the cancelled state. */
export class CancelAgreementOperation implements Mutation<CancelAgreementInput, CancelledAgreement> {
  /** Bind the provider client. */
  constructor(private readonly client: AcrobatSignClient) {}
  /** Return the manifest Mutation contract. */
  definition() { return CancelAgreementDefinition; }
  /** Correlate repeat-safe cancellation by Dex call identity. */
  idempotencyKey(callId: string): string { return callId; }
  /** Check the current state before sending cancellation. */
  async invoke(call: Call, input: CancelAgreementInput): Promise<MutationAttempt<CancelledAgreement>> {
    const operation = 'cancelAgreement';
    const empty = { agreementId: '', status: '' };
    if (!isValidAgreementID(input.agreementId)) return mutationFailure(operation, 'defect', empty, 'VALIDATION', 'agreement ID is invalid');
    const path = agreementPath(input.agreementId);
    const current = await this.client.exchange(call, 'GET', path);
    const lookupFailure = safeWriteFailure(call, operation, empty, current, true);
    if (lookupFailure) return lookupFailure;
    const agreement = jsonObject(current.body);
    if (agreement?.id !== input.agreementId || typeof agreement.status !== 'string' || !agreement.status) {
      return mutationRetry(operation, 'PROTOCOL', 'Acrobat Sign returned invalid agreement metadata');
    }
    if (agreement.status !== 'ABORTED' && agreement.status !== 'CANCELLED') {
      const response = await this.client.exchange(call, 'PUT', path + '/state', Buffer.from('{"state":"CANCELLED"}'));
      const writeFailure = safeWriteFailure(call, operation, empty, response);
      if (writeFailure) return writeFailure;
    }
    return newMutationBranch('cancelled', { agreementId: input.agreementId, status: 'CANCELLED' }, receipt(call, input.agreementId));
  }
}

/** Set the caller's absolute agreement visibility. */
export class UpdateAgreementVisibilityOperation implements Mutation<UpdateAgreementVisibilityInput, AgreementVisibility> {
  /** Bind the provider client. */
  constructor(private readonly client: AcrobatSignClient) {}
  /** Return the manifest Mutation contract. */
  definition() { return UpdateAgreementVisibilityDefinition; }
  /** Correlate repeat-safe visibility updates by Dex call identity. */
  idempotencyKey(callId: string): string { return callId; }
  /** Send one absolute SHOW or HIDE update. */
  async invoke(call: Call, input: UpdateAgreementVisibilityInput): Promise<MutationAttempt<AgreementVisibility>> {
    const operation = 'updateAgreementVisibility';
    const empty = { agreementId: '', visibility: '' };
    if (!isValidAgreementID(input.agreementId) || (input.visibility !== 'SHOW' && input.visibility !== 'HIDE')) {
      return mutationFailure(operation, 'defect', empty, 'VALIDATION', 'agreement ID or visibility is invalid');
    }
    const body = Buffer.from(JSON.stringify({ visibility: input.visibility }));
    const reply = await this.client.exchange(call, 'PUT', agreementPath(input.agreementId) + '/me/visibility', body);
    const failure = safeWriteFailure(call, operation, empty, reply);
    if (failure) return failure;
    return newMutationBranch('updated', { agreementId: input.agreementId, visibility: input.visibility }, receipt(call, input.agreementId));
  }
}

/** Send a signing reminder with a durable limit on possible sends. */
export class CreateAgreementReminderOperation implements Mutation<CreateAgreementReminderInput, CreatedAgreementReminder> {
  /** Bind the provider client. */
  constructor(private readonly client: AcrobatSignClient) {}
  /** Return the manifest Mutation contract. */
  definition() { return CreateAgreementReminderDefinition; }
  /** Correlate bounded sends by Dex call identity. */
  idempotencyKey(callId: string): string { return callId; }
  /** Claim one possible send and validate the returned reminder ID. */
  async invoke(call: Call, input: CreateAgreementReminderInput): Promise<MutationAttempt<CreatedAgreementReminder>> {
    const operation = 'createAgreementReminder';
    const empty = { reminderId: '' };
    const recipients = input.recipientParticipantIds;
    if (!isValidAgreementID(input.agreementId) || !recipients?.length || recipients.length > 50 ||
      recipients.some(member => !isValidAgreementID(member) || member.trim() !== member)) {
      return mutationFailure(operation, 'defect', empty, 'VALIDATION', 'agreement or participant IDs are invalid');
    }
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(CreateAgreementReminderDefinition);
    let fence: ReturnType<typeof newFence>;
    try { fence = newFence(call, CreateAgreementReminderDefinition.stepDefaults?.executeMethodTimeoutMs ?? 0, { maxSends }); }
    catch { return mutationFailure(operation, 'defect', empty, 'LOCAL_DEFECT', 'reminder checkpoint is unavailable'); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return mutationRetry(operation, 'AVAILABILITY', 'reminder checkpoint is unavailable');
    if (decision.kind === 'readBackRequired') return reminderUnknown(call, false);
    const priorSends = decision.priorSendUpperBound ?? 0;
    const canResend = priorSends + 1 < maxSends;
    const path = agreementPath(input.agreementId) + '/reminders';
    const body = Buffer.from(JSON.stringify({ recipientParticipantIds: recipients, status: 'ACTIVE' }));
    let reply: Exchange;
    try { reply = await fence.dispatch(signal => this.client.exchange(call, 'POST', path, body, signal)); }
    catch (error) {
      if (error instanceof CheckpointError || error instanceof InsufficientTimeError || error instanceof AggregateError) {
        return mutationRetry(operation, 'AVAILABILITY', 'reminder dispatch checkpoint is unavailable');
      }
      return reminderUnknown(call, canResend);
    }
    if (reply.error === 'credential' || reply.error === 'invalidAccessPoint' || reply.status === 429 || reply.status === 503) {
      if (!await recordCanResend(fence)) return mutationRetry(operation, 'AVAILABILITY', 'reminder retry checkpoint is unavailable');
      if (reply.error === 'credential') return mutationFailure(operation, 'defect', empty, 'AUTHENTICATION', 'Acrobat Sign credentials are invalid');
      if (reply.error === 'invalidAccessPoint') return mutationFailure(operation, 'defect', empty, 'PROTOCOL', 'Acrobat Sign returned an unsafe API access point');
      return mutationRetry(operation, reply.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Acrobat Sign temporarily rejected the reminder', reply.retryAfterMs);
    }
    if (reply.error) return reminderUnknown(call, canResend);
    if (reply.status < 200 || reply.status >= 300) {
      if (priorSends || !definiteRefusal(reply)) return reminderUnknown(call, canResend);
      if (!await recordCanResend(fence)) return mutationRetry(operation, 'AVAILABILITY', 'reminder refusal checkpoint is unavailable');
      return mutationFailure(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', 'Acrobat Sign rejected the reminder');
    }
    const reminderId = jsonObject(reply.body)?.id;
    if (!isValidAgreementID(reminderId)) return reminderUnknown(call, canResend);
    try { await fence.recordProviderId(reminderId); }
    catch { /* The returned receipt also carries the provider ID. */ }
    return newMutationBranch('created', { reminderId }, receipt(call, reminderId));
  }
}

const provider = 'adobe-acrobat-sign';
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function agreementPath(id: string): string {
  return '/agreements/' + encodeURIComponent(id).replace(/[!'()*]/g, char => `%${char.charCodeAt(0).toString(16).toUpperCase()}`)
    .replace(/%24/g, '$').replace(/%26/g, '&').replace(/%2B/g, '+').replace(/%3A/g, ':').replace(/%3D/g, '=').replace(/%40/g, '@');
}

function jsonObject(body: Uint8Array): Record<string, unknown> | undefined {
  try { const value: unknown = JSON.parse(Buffer.from(body).toString('utf8')); return isObject(value) ? value : undefined; }
  catch { return undefined; }
}

function agreementSummary(item: unknown): AgreementStatus | undefined {
  if (!isObject(item) || !isValidAgreementID(item.id) || typeof item.name !== 'string' || !item.name.trim() ||
    (item.status != null && typeof item.status !== 'string')) return undefined;
  return { id: item.id, name: item.name, status: item.status ?? '' };
}

function receipt(call: Call, objectId: string): ReceiptDraft {
  return { callId: call.id, idempotencyKey: call.idempotencyKey ?? '', provider, providerObjectId: objectId, observedAt: new Date().toISOString() };
}

function operationFailure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { provider, operation, kind, message };
}

function retryFailure(operation: string, reply: Exchange): Failure | undefined {
  if (reply.error === 'request') return operationFailure(operation, 'TRANSPORT', 'Acrobat Sign request failed');
  if (reply.status === 429) return operationFailure(operation, 'RATE_LIMIT', 'Acrobat Sign rate limited the request');
  if (reply.status === 408 || reply.status >= 500) return operationFailure(operation, 'AVAILABILITY', 'Acrobat Sign is temporarily unavailable');
}

function mutationFailure<Output>(operation: string, branch: string, value: Output, kind: Failure['kind'], message: string): MutationAttempt<Output> {
  return newMutationBranch(branch, value, {}, operationFailure(operation, kind, message));
}

function mutationRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
  return newMutationRetry(operationFailure(operation, kind, message), delay);
}

function safeWriteFailure<Output>(call: Call, operation: string, empty: Output, reply: Exchange, lookup = false): MutationAttempt<Output> | undefined {
  const problem = retryFailure(operation, reply);
  if (problem) return newMutationRetry(problem, reply.retryAfterMs);
  if (reply.error === 'credential') return mutationFailure(operation, 'defect', empty, 'AUTHENTICATION', 'Acrobat Sign credentials are invalid');
  const firstAttempt = (call.context.attempt ?? 1) === 1;
  if (reply.error === 'invalidAccessPoint' || reply.error === 'tooLarge') {
    if (operation === 'updateAgreementVisibility') {
      if (reply.error === 'tooLarge') return mutationRetry(operation, 'RESPONSE_TOO_LARGE', 'Acrobat Sign response exceeded the limit');
      if (firstAttempt) return mutationFailure(operation, 'invalidResponse', empty, 'PROTOCOL', 'Acrobat Sign returned an unsafe API access point');
    }
    return mutationRetry(operation, 'PROTOCOL', 'Acrobat Sign response is inconclusive');
  }
  if ((lookup && reply.status !== 200) || (reply.discovery && reply.status !== 200) || reply.status < 200 || reply.status >= 300) {
    if (firstAttempt && definiteRefusal(reply)) {
      if (reply.status === 404 && !reply.discovery && (lookup || operation === 'updateAgreementVisibility')) {
        return mutationFailure(operation, 'notFound', empty, 'NOT_FOUND', 'Acrobat Sign did not expose the agreement');
      }
      return mutationFailure(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', `Acrobat Sign rejected HTTP ${reply.status}`);
    }
    return mutationRetry(operation, 'TRANSPORT', 'Acrobat Sign response is inconclusive');
  }
  if (reply.error) return mutationRetry(operation, 'TRANSPORT', 'Acrobat Sign response was interrupted');
}

function definiteRefusal(reply: Exchange): boolean {
  if (!refusalStatuses.has(reply.status)) return false;
  const doc = jsonObject(reply.body);
  return typeof doc?.code === 'string' && !!doc.code && typeof doc.message === 'string' && !!doc.message;
}

async function recordCanResend(fence: ReturnType<typeof newFence>): Promise<boolean> {
  try { await fence.recordCanResend(); return true; }
  catch { return false; }
}

function reminderUnknown(call: Call, canResend: boolean): MutationAttempt<CreatedAgreementReminder> {
  const failure = operationFailure('createAgreementReminder', 'TRANSPORT', 'Acrobat Sign reminder outcome is unknown');
  if (canResend) return newMutationRetry(failure);
  return newMutationUncertain({ reminderId: '' }, failure, receipt(call, ''));
}
