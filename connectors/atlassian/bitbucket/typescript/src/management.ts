// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type CallID, type Failure, type IdempotencyKey, type MutationAttempt,
  type MutationDefinition, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { Fence } from '@superdurable/connectors-sdk/singledispatch';
import type { BitbucketClient } from './client.js';
import { prepareWrite, type WriteExchange } from './transport.js';
import { escapePathSegment, goBoolean, goInteger, goObject, goString, validSegment } from './operations.js';
import * as contracts from './generated/definitions.js';
import * as models from './generated/models.js';

type Kind = Failure['kind'];
type Document = Record<string, unknown>;
type Decoder<Output> = (document: unknown) => Output;
type Integer = models.SignedInteger;
type AuthorizationStatus = '' | 'repository' | 'title' | 'action';

const auth = 'Bitbucket credentials are unavailable';
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

abstract class Operation<Output> {
  protected abstract readonly operation: string;
  protected abstract empty(): Output;

  constructor(protected readonly client: BitbucketClient) {
    if (!client) throw new TypeError('Bitbucket client is required');
  }

  protected failure(kind: Kind, message: string): Failure {
    return { kind, message, provider: 'bitbucket', operation: this.operation };
  }
}

abstract class QueryOperation<Output> extends Operation<Output> {
  protected abstract readonly contract: QueryDefinition;

  /** Return the generated Query contract. */
  definition(): QueryDefinition { return this.contract; }

  protected defect(): QueryAttempt<Output> {
    return newQueryBranch('defect', this.empty(), {}, this.failure('VALIDATION', 'Bitbucket resource identity is invalid'));
  }

  protected async read(call: Call, path: string, branch: string, decode: Decoder<Output>): Promise<QueryAttempt<Output>> {
    const outcome = await this.client.read(call, this.operation, path);
    if ('retry' in outcome) return newQueryRetry(outcome.failure, outcome.retryAfterMs);
    if ('failure' in outcome) return newQueryBranch(outcome.branch, this.empty(), {}, outcome.failure);
    try { return newQueryBranch(branch, decode(providerJSON(outcome.response.body))); }
    catch {
      return newQueryBranch('invalidResponse', this.empty(), {},
        this.failure('PROTOCOL', 'Bitbucket returned invalid resource data'));
    }
  }
}

interface Confirmation<Output> {
  path: string;
  statuses: readonly number[];
  comment?: boolean;
  identity?: (result: Output) => boolean;
}

interface Write<Output> {
  method: string;
  path: string;
  payload?: object;
  branch: string;
  decode: Decoder<Output>;
  matches: (output: Output) => boolean;
  statuses?: readonly number[];
  authStatus?: AuthorizationStatus;
  availabilityDelay?: boolean;
  confirmation?: Confirmation<Output>;
}

abstract class MutationOperation<Input, Output> extends Operation<Output> {
  protected abstract readonly contract: MutationDefinition;

  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return this.contract; }

  /** Use the stable call identity across attempts. */
  idempotencyKey(callId: CallID, input: Input): IdempotencyKey {
    void input;
    return callId as unknown as IdempotencyKey;
  }

  protected branch(branch: string, kind: Kind, message: string): MutationAttempt<Output> {
    return newMutationBranch(branch, this.empty(), {}, this.failure(kind, message));
  }

  protected defect(): MutationAttempt<Output> {
    return this.branch('defect', 'VALIDATION', 'Bitbucket write input is invalid');
  }

  private retry(kind: Kind, message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }

  private async exchange(call: Call, method: string, path: string, payload?: object): Promise<WriteExchange> {
    const sender = await this.client[prepareWrite](call, method, path, payload);
    return typeof sender === 'function' ? sender(call.context.cancellationSignal) : sender;
  }

  private transient(
    call: Call, exchange: WriteExchange, availabilityDelay = false, confirming = false, comment = false,
  ): MutationAttempt<Output> | undefined {
    const { status, error, retryAfterMs } = exchange;
    if (error === 'credential') {
      if (attempt(call) > 1) return this.retry('TRANSPORT', 'An earlier Bitbucket write remains unconfirmed');
      return this.branch(confirming ? 'invalidResponse' : 'defect', 'AUTHENTICATION', auth);
    }
    if (error === 'transport') return this.retry('TRANSPORT', 'Bitbucket write request failed');
    if (status === 429) {
      if (confirming && comment) return this.retry('AVAILABILITY', 'Bitbucket confirmation is unavailable');
      return this.retry('RATE_LIMIT', 'Bitbucket rate limited the request', retryAfterMs);
    }
    if (status >= 500 || (status === 408 && !(confirming && comment)))
      return this.retry('AVAILABILITY', 'Bitbucket is temporarily unavailable', availabilityDelay ? retryAfterMs : 0);
  }

  private refusal(call: Call, exchange: WriteExchange, authStatus: AuthorizationStatus): MutationAttempt<Output> {
    if (attempt(call) > 1 || !definiteRefusal(exchange))
      return this.retry('TRANSPORT', 'Bitbucket write outcome is unknown');
    if (exchange.status === 404) return this.branch('notFound', 'NOT_FOUND', 'Bitbucket resource was not found');
    let kind: Kind = 'PROVIDER_REJECTION';
    if (authStatus && (exchange.status === 401 || exchange.status === 403))
      kind = exchange.status === 401 && authStatus === 'title' ? 'AUTHENTICATION' : 'AUTHORIZATION';
    return this.branch('providerRejected', kind, `Bitbucket rejected HTTP ${exchange.status}`);
  }

  protected async write(call: Call, request: Write<Output>): Promise<MutationAttempt<Output>> {
    const exchange = await this.exchange(call, request.method, request.path, request.payload);
    const transient = this.transient(call, exchange, request.availabilityDelay);
    if (transient) return transient;
    const confirmation = request.confirmation;
    if (confirmation?.statuses.includes(exchange.status)) return this.confirm(call, request, confirmation);
    const authStatus = request.authStatus ?? '';
    if (!(request.statuses ?? [200]).includes(exchange.status)) return this.refusal(call, exchange, authStatus);
    if (authStatus === 'repository' || authStatus === 'title') {
      if (exchange.error === 'tooLarge') return this.retry('RESPONSE_TOO_LARGE', 'Bitbucket response exceeded the limit');
      if (exchange.error === 'read') return this.retry('TRANSPORT', 'Bitbucket response was interrupted');
    }
    try {
      const value = decodeExchange(exchange, request.decode);
      if (!request.matches(value)) throw new TypeError('Bitbucket returned different state');
      return newMutationBranch(request.branch, value);
    } catch { return this.retry('PROTOCOL', 'Bitbucket returned an unconfirmed resource'); }
  }

  private async confirm(call: Call, request: Write<Output>, confirmation: Confirmation<Output>):
    Promise<MutationAttempt<Output>> {
    const exchange = await this.exchange(call, 'GET', confirmation.path);
    const transient = this.transient(call, exchange, false, true, confirmation.comment);
    if (transient) return transient;
    if (exchange.status !== 200) return this.retry('TRANSPORT', 'Bitbucket did not confirm the resource state');
    let value: Output;
    try {
      value = decodeExchange(exchange, request.decode);
      if (confirmation.identity && !confirmation.identity(value)) throw new TypeError('Bitbucket returned a different resource');
    } catch { return this.retry('PROTOCOL', 'Bitbucket returned an invalid confirmation'); }
    if (!request.matches(value)) return this.retry('TRANSPORT', 'Bitbucket resource state remains unconfirmed');
    return newMutationBranch(request.branch, value);
  }

  protected async delete(call: Call, path: string, value: Output, isRepository = false): Promise<MutationAttempt<Output>> {
    const exchange = await this.exchange(call, 'DELETE', path);
    const transient = this.transient(call, exchange, isRepository);
    if (transient) return transient;
    if (exchange.status === 204) {
      if (exchange.body.length || exchange.error) return this.retry('PROTOCOL', 'Bitbucket deletion acknowledgment is invalid');
      return newMutationBranch('deleted', value);
    }
    if (exchange.status === 200 && isRepository)
      return this.retry('PROTOCOL', 'Bitbucket returned an unexpected deletion response');
    return this.refusal(call, exchange, isRepository ? 'repository' : '');
  }

  protected async createLimited(
    call: Call, path: string, payload: object, decode: Decoder<Output>, matches: (value: Output) => boolean,
  ): Promise<MutationAttempt<Output>> {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = new Fence(call, this.contract.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
    catch { return this.branch('defect', 'LOCAL_DEFECT', 'Bitbucket dispatch checkpoint is unavailable'); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return this.retry('TRANSPORT', 'Bitbucket dispatch checkpoint is unreadable');
    if (decision.kind === 'readBackRequired')
      return newMutationUncertain(this.empty(), this.failure('TRANSPORT', 'Bitbucket creation could not be confirmed within the send cap'), {});
    const prior = decision.priorSendUpperBound ?? 0;
    const send = await this.client[prepareWrite](call, 'POST', path, payload);
    if (typeof send !== 'function') {
      if (prior) return this.retry('AUTHENTICATION', 'An earlier Bitbucket creation may have succeeded');
      if (this.operation === 'createPullRequest' && attempt(call) > 1)
        return this.retry('TRANSPORT', 'An earlier Bitbucket creation remains unconfirmed');
      return this.branch('defect', 'AUTHENTICATION', auth);
    }
    let exchange: WriteExchange;
    try { exchange = await fence.dispatch(send); }
    catch { return this.retry('AVAILABILITY', 'Bitbucket request was not dispatched'); }
    const { status, error, retryAfterMs } = exchange;
    if (error === 'transport') return this.retry('TRANSPORT', 'Bitbucket creation request failed');
    if (status === 429 || status === 503) {
      if (!await recordResend(fence)) return this.retry('AVAILABILITY', 'Bitbucket resend checkpoint is unavailable');
      return this.retry(status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY',
        'Bitbucket temporarily rejected creation', retryAfterMs);
    }
    if (status === 408 || status >= 500) return this.retry('AVAILABILITY', 'Bitbucket creation outcome is unknown');
    if (status !== 201) {
      if (!definiteRefusal(exchange)) return this.retry('TRANSPORT', 'Bitbucket creation outcome is unknown');
      if (prior) return this.retry('PROVIDER_REJECTION', 'An earlier Bitbucket creation may have succeeded');
      if (!await recordResend(fence)) return this.retry('TRANSPORT', 'Bitbucket refusal checkpoint is unavailable');
      return this.branch('providerRejected', 'PROVIDER_REJECTION', `Bitbucket rejected HTTP ${status}`);
    }
    try {
      const value = decodeExchange(exchange, decode);
      if (!matches(value)) throw new TypeError('Bitbucket returned different state');
      return newMutationBranch('created', value);
    } catch { return this.retry('PROTOCOL', 'Bitbucket returned an unconfirmed created resource'); }
  }
}

async function recordResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); return true; }
  catch { return false; }
}

function attempt(call: Call): number { return call.context.attempt ?? 1; }

function providerJSON(body: Uint8Array): unknown {
  return models.parseJSONNumberTokens(Buffer.from(body).toString('utf8'));
}

function decodeExchange<Output>(exchange: WriteExchange, decode: Decoder<Output>): Output {
  if (exchange.error) throw new TypeError('Bitbucket response could not be read');
  return decode(providerJSON(exchange.body));
}

function definiteRefusal(exchange: WriteExchange): boolean {
  if (exchange.error || !refusalStatuses.has(exchange.status)) return false;
  try {
    const response = goObject(providerJSON(exchange.body));
    return response.type === 'error' && !!goString(goObject(response.error).message) &&
      response.data == null && response.result == null;
  } catch { return false; }
}

function entity(value: unknown): Document {
  const row = goObject(value);
  if (row.success === false || row.type === 'error' || ['error', 'errors'].some(field => {
    const item = row[field];
    if (item == null) return false;
    return typeof item !== 'object' || Object.keys(item).length !== 0;
  })) throw new TypeError('Bitbucket response contains contradictory error data');
  return row;
}

function repository(value: unknown): models.Repository {
  const row = entity(value);
  const uuid = goString(row.uuid);
  const name = goString(row.name);
  const fullName = goString(row.full_name);
  if (!uuid || !name || !fullName) throw new TypeError('Bitbucket repository identity is incomplete');
  return { uuid, name, full_name: fullName, is_private: goBoolean(row.is_private) };
}

function pullRequest(value: unknown): models.PullRequest {
  const row = entity(value);
  const id = goInteger(row.id);
  const title = goString(row.title);
  const state = goString(row.state);
  if (!validId(id) || !title || !state) throw new TypeError('Bitbucket pull request identity is incomplete');
  return { id, title, state };
}

function branchFields(row: Document): models.Branch {
  const name = goString(row.name);
  const hash = goString(goObject(row.target).hash);
  if (!branchName(name) || !hash) throw new TypeError('Bitbucket branch identity is incomplete');
  return { name, target: { hash } };
}
function branchValue(value: unknown): models.Branch { return branchFields(entity(value)); }

function commentFields(row: Document): models.PullRequestComment {
  const id = goInteger(row.id);
  if (!validId(id)) throw new TypeError('Bitbucket comment identity is incomplete');
  const raw = goString(goObject(row.content ?? null).raw);
  return { id, content: { raw }, deleted: goBoolean(row.deleted),
    ...(row.resolution == null ? {} : { resolution: { created_on: goString(goObject(row.resolution).created_on) } }) };
}
function comment(value: unknown): models.PullRequestComment { return commentFields(entity(value)); }

function page<Row>(value: unknown, decode: (row: Document) => Row) {
  const row = goObject(value);
  if (!Array.isArray(row.values)) throw new TypeError('Bitbucket page is missing values');
  return { values: row.values.map(item => decode(goObject(item))), next: goString(row.next),
    page: goInteger(row.page), pagelen: goInteger(row.pagelen) };
}

function validId(value: unknown): value is Integer {
  try { return BigInt(idText(models.decodeSignedInteger(value))) > 0n; }
  catch { return false; }
}
function idText(value: Integer): string { return typeof value === 'number' ? String(value) : value.rawJSON; }
function sameId(first: Integer, second: Integer): boolean { return idText(first) === idText(second); }

function validRepository(workspace: string, repositoryName: string): boolean {
  return validSegment(workspace) && validSegment(repositoryName);
}
function repositoryPath(workspace: string, repositoryName: string): string {
  return `/repositories/${escapePathSegment(workspace)}/${escapePathSegment(repositoryName)}`;
}
function branches(workspace: string, repositoryName: string): string {
  return repositoryPath(workspace, repositoryName) + '/refs/branches';
}
function pullRequests(workspace: string, repositoryName: string): string {
  return repositoryPath(workspace, repositoryName) + '/pullrequests';
}
function pull(workspace: string, repositoryName: string, id: Integer): string {
  return `${pullRequests(workspace, repositoryName)}/${idText(id)}`;
}
function comments(workspace: string, repositoryName: string, id: Integer): string {
  return pull(workspace, repositoryName, id) + '/comments';
}

function branchName(name: string): boolean {
  return !!name && name !== '@' && !name.startsWith('/') && !name.endsWith('/') &&
    !name.startsWith('refs/heads/') && !['//', '..', '@{'].some(part => name.includes(part)) &&
    ![...' \t\r\n~^:?*[\\'].some(character => name.includes(character));
}
function writtenText(value: string, length?: number): boolean {
  return !!value.trim() && (length === undefined || Buffer.byteLength(value) <= length);
}

/** List branches in a Bitbucket repository. */
export class ListBranchesOperation extends QueryOperation<models.BranchPage> {
  protected readonly operation = 'listBranches';
  protected readonly contract = contracts.ListBranchesDefinition;
  protected empty(): models.BranchPage { return { values: [], next: '', page: 0, pagelen: 0 }; }

  /** List branches in a Bitbucket repository. */
  async invoke(call: Call, input: models.ListBranchesInput): Promise<QueryAttempt<models.BranchPage>> {
    if (!validRepository(input.workspace, input.repository)) return this.defect();
    const path = branches(input.workspace, input.repository);
    return this.read(call, path, 'listed', value => page(value, branchFields));
  }
}

/** Read a branch in a Bitbucket repository. */
export class GetBranchOperation extends QueryOperation<models.Branch> {
  protected readonly operation = 'getBranch';
  protected readonly contract = contracts.GetBranchDefinition;
  protected empty(): models.Branch { return { name: '', target: { hash: '' } }; }

  /** Read a branch in a Bitbucket repository. */
  async invoke(call: Call, input: models.BranchRefInput): Promise<QueryAttempt<models.Branch>> {
    if (!validRepository(input.workspace, input.repository) ||
        !branchName(input.name)) return this.defect();
    const path = branches(input.workspace, input.repository) + '/' + escapePathSegment(input.name);
    return this.read(call, path, 'found', branchValue);
  }
}

/** Create a branch in a Bitbucket repository. */
export class CreateBranchOperation extends MutationOperation<models.CreateBranchInput, models.Branch> {
  protected readonly operation = 'createBranch';
  protected readonly contract = contracts.CreateBranchDefinition;
  protected empty(): models.Branch { return { name: '', target: { hash: '' } }; }

  /** Create a branch in a Bitbucket repository. */
  async invoke(call: Call, input: models.CreateBranchInput): Promise<MutationAttempt<models.Branch>> {
    if (!validRepository(input.workspace, input.repository) ||
        !branchName(input.name) ||
        !/^[0-9a-fA-F]{40}(?![\s\S])/u.test(input.targetHash)) return this.defect();
    const path = branches(input.workspace, input.repository);
    return this.write(call, { method: 'POST', path, payload: { name: input.name, target: { hash: input.targetHash } },
      branch: 'created', decode: branchValue, statuses: [201],
      matches: value => value.name === input.name && value.target.hash.toLowerCase() === input.targetHash.toLowerCase(),
    });
  }
}

/** Delete a branch in a Bitbucket repository. */
export class DeleteBranchOperation extends MutationOperation<models.BranchRefInput, models.DeletedBranch> {
  protected readonly operation = 'deleteBranch';
  protected readonly contract = contracts.DeleteBranchDefinition;
  protected empty(): models.DeletedBranch { return { workspace: '', repository: '', name: '' }; }

  /** Delete a branch in a Bitbucket repository. */
  async invoke(call: Call, input: models.BranchRefInput): Promise<MutationAttempt<models.DeletedBranch>> {
    if (!validRepository(input.workspace, input.repository) ||
        !branchName(input.name)) return this.defect();
    const path = branches(input.workspace, input.repository) + '/' + escapePathSegment(input.name);
    return this.delete(call, path, { workspace: input.workspace, repository: input.repository, name: input.name });
  }
}

/** List comments on a pull request. */
export class ListPullRequestCommentsOperation extends QueryOperation<models.PullRequestCommentPage> {
  protected readonly operation = 'listPullRequestComments';
  protected readonly contract = contracts.ListPullRequestCommentsDefinition;
  protected empty(): models.PullRequestCommentPage { return { values: [], next: '', page: 0, pagelen: 0 }; }

  /** List comments on a pull request. */
  async invoke(call: Call, input: models.PullRequestActionInput): Promise<QueryAttempt<models.PullRequestCommentPage>> {
    if (!validRepository(input.workspace, input.repository) ||
        !validId(input.pullRequestId)) return this.defect();
    const path = comments(input.workspace, input.repository, input.pullRequestId);
    return this.read(call, path, 'listed', value => page(value, commentFields));
  }
}

/** Read one pull request comment. */
export class GetPullRequestCommentOperation extends QueryOperation<models.PullRequestComment> {
  protected readonly operation = 'getPullRequestComment';
  protected readonly contract = contracts.GetPullRequestCommentDefinition;
  protected empty(): models.PullRequestComment { return { id: 0, content: { raw: '' }, deleted: false }; }

  /** Read one pull request comment. */
  async invoke(call: Call, input: models.PullRequestCommentIDInput): Promise<QueryAttempt<models.PullRequestComment>> {
    if (!validRepository(input.workspace, input.repository) ||
        !validId(input.pullRequestId) ||
        !validId(input.commentId)) return this.defect();
    const path = comments(input.workspace, input.repository, input.pullRequestId) + '/' + idText(input.commentId);
    return this.read(call, path, 'found', comment);
  }
}

/** Create a pull request comment. */
export class CreatePullRequestCommentOperation extends MutationOperation<models.CreatePullRequestCommentInput, models.PullRequestComment> {
  protected readonly operation = 'createPullRequestComment';
  protected readonly contract = contracts.CreatePullRequestCommentDefinition;
  protected empty(): models.PullRequestComment { return { id: 0, content: { raw: '' }, deleted: false }; }

  /** Create a pull request comment. */
  async invoke(call: Call, input: models.CreatePullRequestCommentInput): Promise<MutationAttempt<models.PullRequestComment>> {
    if (!validRepository(input.workspace, input.repository) ||
        !validId(input.pullRequestId) ||
        !writtenText(input.raw)) return this.defect();
    const path = comments(input.workspace, input.repository, input.pullRequestId);
    return this.createLimited(call, path, { content: { raw: input.raw } }, comment,
      value => value.content.raw === input.raw);
  }
}

/** Replace pull request comment text. */
export class UpdatePullRequestCommentOperation extends MutationOperation<models.UpdatePullRequestCommentInput, models.PullRequestComment> {
  protected readonly operation = 'updatePullRequestComment';
  protected readonly contract = contracts.UpdatePullRequestCommentDefinition;
  protected empty(): models.PullRequestComment { return { id: 0, content: { raw: '' }, deleted: false }; }

  /** Replace pull request comment text. */
  async invoke(call: Call, input: models.UpdatePullRequestCommentInput): Promise<MutationAttempt<models.PullRequestComment>> {
    if (!validRepository(input.workspace, input.repository) ||
        !validId(input.pullRequestId) ||
        !validId(input.commentId) ||
        !writtenText(input.raw)) return this.defect();
    const path = comments(input.workspace, input.repository, input.pullRequestId) + '/' + idText(input.commentId);
    return this.write(call, { method: 'PUT', path, payload: { content: { raw: input.raw } },
      branch: 'updated', decode: comment, matches: value => sameId(value.id, input.commentId) && value.content.raw === input.raw });
  }
}

/** Delete a pull request comment. */
export class DeletePullRequestCommentOperation extends MutationOperation<models.PullRequestCommentIDInput, models.DeletedPullRequestComment> {
  protected readonly operation = 'deletePullRequestComment';
  protected readonly contract = contracts.DeletePullRequestCommentDefinition;
  protected empty(): models.DeletedPullRequestComment { return { workspace: '', repository: '', pullRequestId: 0, commentId: 0 }; }

  /** Delete a pull request comment. */
  async invoke(call: Call, input: models.PullRequestCommentIDInput): Promise<MutationAttempt<models.DeletedPullRequestComment>> {
    if (!validRepository(input.workspace, input.repository) ||
        !validId(input.pullRequestId) ||
        !validId(input.commentId)) return this.defect();
    const path = comments(input.workspace, input.repository, input.pullRequestId) + '/' + idText(input.commentId);
    return this.delete(call, path, { workspace: input.workspace, repository: input.repository, pullRequestId: input.pullRequestId, commentId: input.commentId });
  }
}

/** Resolve a pull request comment. */
export class ResolvePullRequestCommentOperation extends MutationOperation<models.PullRequestCommentIDInput, models.PullRequestComment> {
  protected readonly operation = 'resolvePullRequestComment';
  protected readonly contract = contracts.ResolvePullRequestCommentDefinition;
  protected empty(): models.PullRequestComment { return { id: 0, content: { raw: '' }, deleted: false }; }

  /** Resolve a pull request comment. */
  async invoke(call: Call, input: models.PullRequestCommentIDInput): Promise<MutationAttempt<models.PullRequestComment>> {
    if (!validRepository(input.workspace, input.repository) ||
        !validId(input.pullRequestId) ||
        !validId(input.commentId)) return this.defect();
    const path = comments(input.workspace, input.repository, input.pullRequestId) + '/' + idText(input.commentId);
    return this.write(call, { method: 'POST', path: path + '/resolve', branch: 'resolved', decode: comment,
      matches: value => sameId(value.id, input.commentId) && value.resolution !== undefined,
      confirmation: { path, statuses: [204, 409], comment: true },
    });
  }
}

/** Reopen a resolved pull request comment. */
export class UnresolvePullRequestCommentOperation extends MutationOperation<models.PullRequestCommentIDInput, models.PullRequestComment> {
  protected readonly operation = 'unresolvePullRequestComment';
  protected readonly contract = contracts.UnresolvePullRequestCommentDefinition;
  protected empty(): models.PullRequestComment { return { id: 0, content: { raw: '' }, deleted: false }; }

  /** Reopen a resolved pull request comment. */
  async invoke(call: Call, input: models.PullRequestCommentIDInput): Promise<MutationAttempt<models.PullRequestComment>> {
    if (!validRepository(input.workspace, input.repository) ||
        !validId(input.pullRequestId) ||
        !validId(input.commentId)) return this.defect();
    const path = comments(input.workspace, input.repository, input.pullRequestId) + '/' + idText(input.commentId);
    return this.write(call, { method: 'DELETE', path: path + '/resolve', branch: 'unresolved', decode: comment,
      matches: value => sameId(value.id, input.commentId) && value.resolution === undefined,
      confirmation: { path, statuses: [204, 409], comment: true },
    });
  }
}

/** Create a pull request between two branches of one repository. */
export class CreatePullRequestOperation extends MutationOperation<models.CreatePullRequestInput, models.PullRequest> {
  protected readonly operation = 'createPullRequest';
  protected readonly contract = contracts.CreatePullRequestDefinition;
  protected empty(): models.PullRequest { return { id: 0, title: '', state: '' }; }

  /** Create a pull request between two branches of one repository. */
  async invoke(call: Call, input: models.CreatePullRequestInput): Promise<MutationAttempt<models.PullRequest>> {
    if (!validRepository(input.workspace, input.repository) ||
        !writtenText(input.title, 512) ||
        !writtenText(input.sourceBranch) ||
        !writtenText(input.destinationBranch) ||
        input.sourceBranch === input.destinationBranch) return this.defect();
    const path = pullRequests(input.workspace, input.repository);
    const payload = { title: input.title,
      source: { branch: { name: input.sourceBranch } }, destination: { branch: { name: input.destinationBranch } },
    };
    return this.createLimited(call, path, payload, pullRequest, value => value.title === input.title && value.state === 'OPEN');
  }
}

/** Merge an open pull request into its destination branch. */
export class MergePullRequestOperation extends MutationOperation<models.PullRequestActionInput, models.PullRequest> {
  protected readonly operation = 'mergePullRequest';
  protected readonly contract = contracts.MergePullRequestDefinition;
  protected empty(): models.PullRequest { return { id: 0, title: '', state: '' }; }

  /** Merge an open pull request into its destination branch. */
  async invoke(call: Call, input: models.PullRequestActionInput): Promise<MutationAttempt<models.PullRequest>> {
    if (!validRepository(input.workspace, input.repository) ||
        !validId(input.pullRequestId)) return this.defect();
    const path = pull(input.workspace, input.repository, input.pullRequestId);
    return this.write(call, { method: 'POST', path: path + '/merge', branch: 'merged', decode: pullRequest,
      authStatus: 'action', matches: value => sameId(value.id, input.pullRequestId) && value.state === 'MERGED',
      confirmation: { path, statuses: [409], identity: value => sameId(value.id, input.pullRequestId) },
    });
  }
}

/** Decline an open pull request. */
export class DeclinePullRequestOperation extends MutationOperation<models.PullRequestActionInput, models.PullRequest> {
  protected readonly operation = 'declinePullRequest';
  protected readonly contract = contracts.DeclinePullRequestDefinition;
  protected empty(): models.PullRequest { return { id: 0, title: '', state: '' }; }

  /** Decline an open pull request. */
  async invoke(call: Call, input: models.PullRequestActionInput): Promise<MutationAttempt<models.PullRequest>> {
    if (!validRepository(input.workspace, input.repository) ||
        !validId(input.pullRequestId)) return this.defect();
    const path = pull(input.workspace, input.repository, input.pullRequestId);
    return this.write(call, { method: 'POST', path: path + '/decline', branch: 'declined', decode: pullRequest,
      authStatus: 'action', matches: value => sameId(value.id, input.pullRequestId) && value.state === 'DECLINED',
      confirmation: { path, statuses: [409], identity: value => sameId(value.id, input.pullRequestId) },
    });
  }
}

/** Create a private Bitbucket repository under a workspace. */
export class CreateRepositoryOperation extends MutationOperation<models.CreateRepositoryInput, models.Repository> {
  protected readonly operation = 'createRepository';
  protected readonly contract = contracts.CreateRepositoryDefinition;
  protected empty(): models.Repository { return { uuid: '', name: '', full_name: '', is_private: false }; }

  /** Create a private Bitbucket repository under a workspace. */
  async invoke(call: Call, input: models.CreateRepositoryInput): Promise<MutationAttempt<models.Repository>> {
    if (!validRepository(input.workspace, input.repository) ||
        !writtenText(input.name, 255) ||
        typeof input.is_private !== 'boolean') return this.defect();
    const path = repositoryPath(input.workspace, input.repository);
    const fullName = `${input.workspace}/${input.repository}`;
    return this.write(call, { method: 'POST', path, payload: { scm: 'git', name: input.name, is_private: input.is_private },
      branch: 'created', decode: repository, statuses: [200, 201], availabilityDelay: true, authStatus: 'repository',
      matches: value => value.full_name === fullName && value.name === input.name && value.is_private === input.is_private,
    });
  }
}

/** Replace a repository's name and visibility. */
export class UpdateRepositoryOperation extends MutationOperation<models.UpdateRepositoryInput, models.Repository> {
  protected readonly operation = 'updateRepository';
  protected readonly contract = contracts.UpdateRepositoryDefinition;
  protected empty(): models.Repository { return { uuid: '', name: '', full_name: '', is_private: false }; }

  /** Replace a repository's name and visibility. */
  async invoke(call: Call, input: models.UpdateRepositoryInput): Promise<MutationAttempt<models.Repository>> {
    if (!validRepository(input.workspace, input.repository) ||
        !writtenText(input.name, 255) ||
        typeof input.is_private !== 'boolean') return this.defect();
    const path = repositoryPath(input.workspace, input.repository);
    const fullName = `${input.workspace}/${input.repository}`;
    return this.write(call, { method: 'PUT', path, payload: { name: input.name, is_private: input.is_private },
      branch: 'updated', decode: repository, statuses: [200, 201], availabilityDelay: true, authStatus: 'repository',
      matches: value => value.full_name === fullName && value.name === input.name && value.is_private === input.is_private,
    });
  }
}

/** Delete a repository by workspace and slug. */
export class DeleteRepositoryOperation extends MutationOperation<models.DeleteRepositoryInput, models.DeletedRepository> {
  protected readonly operation = 'deleteRepository';
  protected readonly contract = contracts.DeleteRepositoryDefinition;
  protected empty(): models.DeletedRepository { return { workspace: '', repository: '' }; }

  /** Delete a repository by workspace and slug. */
  async invoke(call: Call, input: models.DeleteRepositoryInput): Promise<MutationAttempt<models.DeletedRepository>> {
    if (!validRepository(input.workspace, input.repository)) return this.defect();
    const path = repositoryPath(input.workspace, input.repository);
    return this.delete(call, path, { workspace: input.workspace, repository: input.repository }, true);
  }
}

/** Read one repository by workspace and repository slug. */
export class GetRepositoryOperation extends QueryOperation<models.Repository> {
  protected readonly operation = 'getRepository';
  protected readonly contract = contracts.GetRepositoryDefinition;
  protected empty(): models.Repository { return { uuid: '', name: '', full_name: '', is_private: false }; }

  /** Read one repository by workspace and repository slug. */
  async invoke(call: Call, input: models.GetRepositoryInput): Promise<QueryAttempt<models.Repository>> {
    if (!validRepository(input.workspace, input.repository)) return this.defect();
    const path = repositoryPath(input.workspace, input.repository);
    return this.read(call, path, 'found', repository);
  }
}

/** Read one pull request by workspace, repository, and numeric ID. */
export class GetPullRequestOperation extends QueryOperation<models.PullRequest> {
  protected readonly operation = 'getPullRequest';
  protected readonly contract = contracts.GetPullRequestDefinition;
  protected empty(): models.PullRequest { return { id: 0, title: '', state: '' }; }

  /** Read one pull request by workspace, repository, and numeric ID. */
  async invoke(call: Call, input: models.GetPullRequestInput): Promise<QueryAttempt<models.PullRequest>> {
    if (!validRepository(input.workspace, input.repository) ||
        !validId(input.pullRequestId)) return this.defect();
    const path = pull(input.workspace, input.repository, input.pullRequestId);
    return this.read(call, path, 'found', pullRequest);
  }
}

/** Replace one pull request title with an absolute value. */
export class UpdatePullRequestTitleOperation extends MutationOperation<models.UpdatePullRequestTitleInput, models.PullRequest> {
  protected readonly operation = 'updatePullRequestTitle';
  protected readonly contract = contracts.UpdatePullRequestTitleDefinition;
  protected empty(): models.PullRequest { return { id: 0, title: '', state: '' }; }

  /** Replace one pull request title with an absolute value. */
  async invoke(call: Call, input: models.UpdatePullRequestTitleInput): Promise<MutationAttempt<models.PullRequest>> {
    if (!validRepository(input.workspace, input.repository) ||
        !validId(input.pullRequestId) ||
        !writtenText(input.title, 512)) return this.defect();
    const path = pull(input.workspace, input.repository, input.pullRequestId);
    return this.write(call, { method: 'PUT', path, payload: { title: input.title },
      branch: 'updated', decode: pullRequest, availabilityDelay: true, authStatus: 'title',
      matches: value => sameId(value.id, input.pullRequestId) && value.title === input.title,
    });
  }
}
