// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { encodeQueryValues } from '@superdurable/connectors-sdk/providerhttp';
import { newFence } from '@superdurable/connectors-sdk/singledispatch';
import { definiteRefusal, pathEscape, retryableStatus, type GitLabClient } from './client.js';
import * as definitions from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';
import type * as models from './generated/models.js';
import { decodeIssue, decodeProject, emptyIssue, integerValue, queryOutcome, stringField } from './operations.js';

type Document = Record<string, unknown>;
type Decoder<Output> = (document: unknown) => Output;
const emptyRelease: models.Release = { tag_name: '', name: '', description: '' };
const emptyComment: models.IssueComment = { id: 0, body: '' };

abstract class GitLabQuery {
  protected abstract readonly contract: QueryDefinition;
  /** Bind the authenticated GitLab client. */
  constructor(protected readonly client: GitLabClient) {}
  /** Return the manifest definition. */
  definition(): QueryDefinition { return this.contract; }
}

abstract class GitLabMutation {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the authenticated GitLab client. */
  constructor(protected readonly client: GitLabClient) {}
  /** Return the manifest definition. */
  definition(): MutationDefinition { return this.contract; }
  /** Use the stable Call ID as the logical write key. */
  idempotencyKey(callID: string): string { return callID; }
}

/** Read one issue by project-local IID. */
export class GetIssueOperation extends GitLabQuery implements Query<models.GetIssueInput, models.Issue> {
  protected readonly contract = definitions.GetIssueDefinition;
  /** Return the selected issue metadata. */
  invoke(call: Call, input: models.GetIssueInput): Promise<QueryAttempt<models.Issue>> {
    return read(this.client, call, issuePath(input), emptyIssue, 'found', confirmedIssue);
  }
}

/** Replace selected issue fields. */
export class EditIssueOperation extends GitLabMutation implements Mutation<models.EditIssueInput, models.Issue> {
  protected readonly contract = definitions.EditIssueDefinition;
  /** Verify the returned IID and any supplied title. */
  invoke(call: Call, input: models.EditIssueInput): Promise<MutationAttempt<models.Issue>> {
    const fields: Record<string, string[]> = {};
    if (input.description != null) fields.description = [input.description];
    if (input.stateEvent) fields.state_event = [input.stateEvent];
    if (input.title != null) fields.title = [input.title];
    const isValid = Object.keys(fields).length && (input.title == null || input.title.trim()) &&
      (!input.stateEvent || input.stateEvent === 'close' || input.stateEvent === 'reopen');
    return update(this.client, call, isValid ? issuePath(input) : '', encodeQueryValues(fields), emptyIssue, 'updated', document => {
      const value = confirmedIssue(document);
      if (integerValue(value.iid) !== integerValue(input.issueIid) || (input.title != null && input.title !== value.title))
        throw new TypeError('different issue update');
      return value;
    });
  }
}

/** Lock discussion on one issue. */
export class LockIssueOperation extends GitLabMutation implements Mutation<models.GetIssueInput, models.Issue> {
  protected readonly contract = definitions.LockIssueDefinition;
  /** Require provider confirmation of the lock. */
  invoke(call: Call, input: models.GetIssueInput): Promise<MutationAttempt<models.Issue>> {
    return update(this.client, call, issuePath(input), 'discussion_locked=true', emptyIssue, 'locked', document => {
      const value = confirmedIssue(document);
      if (integerValue(value.iid) !== integerValue(input.issueIid) || object(document).discussion_locked !== true)
        throw new TypeError('unconfirmed lock');
      return value;
    });
  }
}

/** Permanently delete a project issue by IID. */
export class DeleteIssueOperation extends GitLabMutation implements Mutation<models.GetIssueInput, models.DeleteIssueOutput> {
  protected readonly contract = definitions.DeleteIssueDefinition;
  /** Return the project and IID of the deleted issue. */
  invoke(call: Call, input: models.GetIssueInput): Promise<MutationAttempt<models.DeleteIssueOutput>> {
    return remove(this.client, call, issuePath(input), { projectId: '', issueIid: 0 }, { projectId: input.projectId, issueIid: input.issueIid });
  }
}

/** Create a project issue with a bounded send budget. */
export class CreateIssueOperation extends GitLabMutation implements Mutation<models.CreateIssueInput, models.Issue> {
  protected readonly contract = definitions.CreateIssueDefinition;
  /** Recover an accepted issue by its checkpointed provider IID. */
  async invoke(call: Call, input: models.CreateIssueInput): Promise<MutationAttempt<models.Issue>> {
    if (!input.projectId?.trim() || !input.title?.trim() || Buffer.byteLength(input.title) > 255 ||
        Buffer.byteLength(input.description ?? '') > 1048576) return branch(call, 'defect', emptyIssue, 'VALIDATION');
    const fields: Record<string, string[]> = { title: [input.title] };
    if (input.description) fields.description = [input.description];
    return limitedWrite(this.client, call, this.contract, projectPath(input.projectId) + '/issues', encodeQueryValues(fields),
      emptyIssue, confirmedIssue, value => String(integerValue(value.iid)));
  }
}

/** Add an issue note with a bounded send budget. */
export class CreateIssueCommentOperation extends GitLabMutation implements Mutation<models.CreateIssueCommentInput, models.IssueComment> {
  protected readonly contract = definitions.CreateIssueCommentDefinition;
  /** Recover an accepted note by its checkpointed provider ID. */
  async invoke(call: Call, input: models.CreateIssueCommentInput): Promise<MutationAttempt<models.IssueComment>> {
    const path = issuePath(input);
    if (!path || !input.body?.trim() || Buffer.byteLength(input.body) > 1000000)
      return branch(call, 'defect', emptyComment, 'VALIDATION');
    return limitedWrite(this.client, call, this.contract, path + '/notes', encodeQueryValues({ body: [input.body] }),
      emptyComment, decodeComment, value => String(integerValue(value.id)));
  }
}

/** Create a release for a Git tag with bounded resends. */
export class CreateReleaseOperation extends GitLabMutation implements Mutation<models.CreateReleaseInput, models.Release> {
  protected readonly contract = definitions.CreateReleaseDefinition;
  /** Validate the tag and supplied fields when reading back an accepted write. */
  async invoke(call: Call, input: models.CreateReleaseInput): Promise<MutationAttempt<models.Release>> {
    const path = releasePath(input);
    if (!path) return branch(call, 'defect', emptyRelease, 'VALIDATION');
    const fields = { tag_name: input.tagName, ...(input.name ? { name: input.name } : {}),
      ...(input.description ? { description: input.description } : {}), ...(input.ref ? { ref: input.ref } : {}) };
    function matches(value: models.Release): boolean {
      return value.tag_name === input.tagName && (!input.name || value.name === input.name) &&
        (!input.description || value.description === input.description);
    }
    return limitedWrite(this.client, call, this.contract, path.slice(0, path.lastIndexOf('/')), JSON.stringify(fields),
      emptyRelease, decodeRelease, value => value.tag_name, 'application/json', matches);
  }
}

/** Read one release by Git tag. */
export class GetReleaseOperation extends GitLabQuery implements Query<models.GetReleaseInput, models.Release> {
  protected readonly contract = definitions.GetReleaseDefinition;
  /** Return the tag, title, and notes. */
  invoke(call: Call, input: models.GetReleaseInput): Promise<QueryAttempt<models.Release>> {
    return read(this.client, call, releasePath(input), emptyRelease, 'found', decodeRelease);
  }
}

/** Read one page of project releases. */
export class ListReleasesOperation extends GitLabQuery implements Query<models.ListReleasesInput, models.ReleasesPage> {
  protected readonly contract = definitions.ListReleasesDefinition;
  /** Return release metadata for the requested page. */
  invoke(call: Call, input: models.ListReleasesInput): Promise<QueryAttempt<models.ReleasesPage>> {
    const path = input.projectId?.trim() ? pagedPath(projectPath(input.projectId) + '/releases', input) : '';
    return read(this.client, call, path, { releases: [] }, 'listed', value => ({ releases: items(value).map(decodeRelease) }));
  }
}

/** Replace the title or notes of one release. */
export class UpdateReleaseOperation extends GitLabMutation implements Mutation<models.UpdateReleaseInput, models.Release> {
  protected readonly contract = definitions.UpdateReleaseDefinition;
  /** Allow explicit empty release notes and require matching provider output. */
  invoke(call: Call, input: models.UpdateReleaseInput): Promise<MutationAttempt<models.Release>> {
    const fields: Record<string, string> = {};
    if (input.name != null) fields.name = input.name;
    if (input.description != null) fields.description = input.description;
    const path = Object.keys(fields).length && (input.name == null || input.name.trim()) ? releasePath(input) : '';
    return update(this.client, call, path, JSON.stringify(fields), emptyRelease, 'updated', document => {
      const value = decodeRelease(document);
      if (value.tag_name !== input.tagName || (input.name != null && input.name !== value.name) ||
        (input.description != null && input.description !== value.description)) throw new TypeError('different release update');
      return value;
    }, 'application/json');
  }
}

/** Delete a release while keeping its Git tag. */
export class DeleteReleaseOperation extends GitLabMutation implements Mutation<models.GetReleaseInput, models.DeleteReleaseOutput> {
  protected readonly contract = definitions.DeleteReleaseDefinition;
  /** Check whether a previous attempt already removed the release. */
  invoke(call: Call, input: models.GetReleaseInput): Promise<MutationAttempt<models.DeleteReleaseOutput>> {
    return remove(this.client, call, releasePath(input), { projectId: '', tagName: '' },
      { projectId: input.projectId, tagName: input.tagName }, input.tagName);
  }
}

/** Read files and directories at one project repository path and ref. */
export class ListRepositoryTreeOperation extends GitLabQuery implements Query<models.ListRepositoryTreeInput, models.RepositoryTreePage> {
  protected readonly contract = definitions.ListRepositoryTreeDefinition;
  /** Return paths and Git object IDs without fetching file contents. */
  invoke(call: Call, input: models.ListRepositoryTreeInput): Promise<QueryAttempt<models.RepositoryTreePage>> {
    const directory = input.path ?? '';
    const path = input.projectId?.trim() && !directory.startsWith('/') && !directory.includes('..') ?
      pagedPath(projectPath(input.projectId) + '/repository/tree', input, { path: directory, ref: input.ref }) : '';
    return read(this.client, call, path, { entries: [] }, 'listed', value => ({ entries: items(value).map(decodeTreeEntry) }));
  }
}

/** Read one page of a user's personal projects. */
export class ListUserProjectsOperation extends GitLabQuery implements Query<models.ListUserProjectsInput, models.UserProjectsPage> {
  protected readonly contract = definitions.ListUserProjectsDefinition;
  /** Return project metadata visible to the authorized caller. */
  invoke(call: Call, input: models.ListUserProjectsInput): Promise<QueryAttempt<models.UserProjectsPage>> {
    const path = input.userId?.trim() ? pagedPath('/users/' + pathEscape(input.userId) + '/projects', input) : '';
    return read(this.client, call, path, { projects: [] }, 'listed', value => ({ projects: items(value).map(decodeProject) }));
  }
}

async function read<Output>(
  client: GitLabClient, call: Call, path: string, empty: Output, success: string, decode: Decoder<Output>,
): Promise<QueryAttempt<Output>> {
  if (!path) return newQueryBranch('defect', empty, {}, failure(call, 'VALIDATION'));
  const result = await client.exchange(call, call.operation.operationId, 'GET', path);
  if (!('response' in result)) return queryOutcome(result, empty);
  try { return newQueryBranch(success, decode(parse(result.response.body))); }
  catch { return newQueryBranch('invalidResponse', empty, {}, failure(call, 'PROTOCOL')); }
}

async function update<Output>(client: GitLabClient, call: Call, path: string, body: string, empty: Output,
  success: string, decode: Decoder<Output>, contentType?: string): Promise<MutationAttempt<Output>> {
  if (!path) return branch(call, 'defect', empty, 'VALIDATION');
  const result = await client.exchange(call, call.operation.operationId, 'PUT', path, body, contentType);
  if (!('response' in result)) {
    if (result.branch === 'retry') return newMutationRetry(result.failure, result.retryAfterMs);
    return newMutationBranch(result.branch, empty, {}, result.failure);
  }
  try { return newMutationBranch(success, decode(parse(result.response.body))); }
  catch { return retry(call, 'PROTOCOL'); }
}

async function remove<Output>(client: GitLabClient, call: Call, path: string, empty: Output, output: Output,
  releaseTag = ''): Promise<MutationAttempt<Output>> {
  if (!path) return branch(call, 'defect', empty, 'VALIDATION');
  if (releaseTag && call.context.attempt > 1) {
    const readBack = await client.request(call, 'GET', path);
    if (readBack.error === 'credential') return retry(call, 'AUTHENTICATION');
    if (!readBack.status) return retry(call, 'TRANSPORT');
    if (readBack.status === 404) return newMutationBranch('deleted', output, receipt(call, releaseTag));
    if (readBack.status !== 200) return retry(call, 'AVAILABILITY');
  }
  const result = await client.request(call, 'DELETE', path);
  if (result.error === 'credential') return branch(call, 'defect', empty, 'AUTHENTICATION');
  if (!result.status) return retry(call, 'TRANSPORT');
  if (retryableStatus(result.status)) return retry(call, result.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', result.retryAfterMs);
  if (releaseTag && result.status === 200) {
    try {
      if (result.error || decodeRelease(parse(result.body)).tag_name !== releaseTag) return retry(call, 'PROTOCOL');
    } catch { return retry(call, 'PROTOCOL'); }
  } else if (result.status !== 204) {
    if (!definiteRefusal(result)) return retry(call, 'AVAILABILITY');
    if (result.status === 404) return branch(call, 'notFound', empty, 'NOT_FOUND');
    return branch(call, 'providerRejected', empty, 'PROVIDER_REJECTION');
  }
  return newMutationBranch('deleted', output, receipt(call, releaseTag));
}

async function limitedWrite<Output>(
  client: GitLabClient, call: Call, contract: MutationDefinition, path: string, body: string, empty: Output,
  decode: Decoder<Output>, providerID: (value: Output) => string, contentType?: string, matches?: (value: Output) => boolean,
): Promise<MutationAttempt<Output>> {
  const defaultMaxSends = definitionMaxSends(contract);
  const maxSends = call.maxSendsOverride ?? defaultMaxSends;
  let fence: ReturnType<typeof newFence>;
  try { fence = newFence(call, contract.stepDefaults.executeMethodTimeoutMs!, { maxSends: defaultMaxSends }); }
  catch { return branch(call, 'defect', empty, 'LOCAL_DEFECT'); }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return retry(call, 'AVAILABILITY');
  if (decision.kind !== 'sendAllowed') {
    const checkpoint = decision.marker?.providerId;
    if (checkpoint) {
      const result = await client.request(call, 'GET', path + '/' + pathEscape(checkpoint));
      if (result.status === 200) {
        try {
          const value = decode(parse(result.body));
          if (matches && !matches(value)) return uncertain(call, empty);
          return newMutationBranch('created', value, receipt(call, providerID(value)));
        } catch { return retry(call, 'AVAILABILITY'); }
      }
      if (result.status !== 404) return retry(call, 'AVAILABILITY');
    }
    if (decision.kind === 'readBackRequired') return uncertain(call, empty);
  }
  const prior = decision.priorSendUpperBound ?? 0;
  const canResend = prior + 1 < maxSends;
  const selected = await client.credential(call);
  try {
    if ('error' in selected) {
      if (prior) return uncertain(call, empty);
      await fence.recordNotSent();
      return branch(call, 'defect', empty, 'AUTHENTICATION');
    }
    const result = await fence.dispatch(signal => client.request(call, 'POST', path, body, contentType, signal, selected.token));
    if (result.status === 429 || result.status === 503) {
      await fence.recordCanResend();
      return retry(call, result.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', result.retryAfterMs);
    }
    if (!result.error && result.status === 201) {
      let value: Output;
      try { value = decode(parse(result.body)); }
      catch { return unknownOutcome(call, empty, canResend, result.retryAfterMs); }
      const id = providerID(value);
      try { await fence.recordProviderId(id); }
      catch { /* The validated response already confirms acceptance. */ }
      return newMutationBranch('created', value, receipt(call, id));
    }
    if (!prior && definiteRefusal(result)) {
      await fence.recordCanResend();
      return branch(call, 'providerRejected', empty, 'PROVIDER_REJECTION');
    }
    return unknownOutcome(call, empty, canResend, result.retryAfterMs);
  } catch { return retry(call, 'AVAILABILITY'); }
}

function issuePath(input: models.GetIssueInput): string {
  if (!input.projectId?.trim()) return '';
  try {
    const iid = integerValue(decodeSignedInteger(input.issueIid));
    return iid > 0n ? projectPath(input.projectId) + '/issues/' + iid : '';
  } catch { return ''; }
}

function releasePath(input: models.GetReleaseInput): string {
  return input.projectId?.trim() && input.tagName?.trim() && !/[\r\n]/.test(input.tagName) ?
    projectPath(input.projectId) + '/releases/' + pathEscape(input.tagName) : '';
}

function projectPath(projectID: string): string {
  return '/projects/' + pathEscape(projectID);
}

function pagedPath(path: string, input: { page?: models.SignedInteger | undefined; perPage?: models.SignedInteger | undefined },
  filters: Record<string, string | undefined> = {}): string {
  try {
    const page = integerValue(decodeSignedInteger(input.page ?? 0));
    const perPage = integerValue(decodeSignedInteger(input.perPage ?? 0));
    if (page < 0 || perPage < 0 || perPage > 100) return '';
    const parameters: Record<string, string[]> = {};
    for (const [name, value] of Object.entries(filters)) if (value) parameters[name] = [value];
    if (page) parameters.page = [String(page)];
    if (perPage) parameters.per_page = [String(perPage)];
    const query = encodeQueryValues(parameters);
    return path + (query ? '?' + query : '');
  } catch { return ''; }
}

function confirmedIssue(document: unknown): models.Issue {
  const value = decodeIssue(document);
  if (integerValue(value.id) <= 0n || integerValue(value.iid) <= 0n) throw new TypeError('missing issue identity');
  return value;
}

function decodeComment(document: unknown): models.IssueComment {
  const value = object(document);
  const id = decodeSignedInteger(value.id ?? 0);
  if (integerValue(id) <= 0n) throw new TypeError('missing note identity');
  return { id, body: stringField(value.body) };
}

function decodeRelease(document: unknown): models.Release {
  const value = object(document);
  const tag_name = stringField(value.tag_name);
  if (!tag_name) throw new TypeError('missing release tag');
  return { tag_name, name: stringField(value.name), description: stringField(value.description) };
}

function decodeTreeEntry(document: unknown): models.RepositoryTreeEntry {
  const value = object(document);
  return { id: stringField(value.id), name: stringField(value.name), path: stringField(value.path), type: stringField(value.type) };
}

function object(value: unknown): Document {
  if (value === null) return {};
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('expected provider object');
  return value as Document;
}

function items(value: unknown): unknown[] {
  if (!Array.isArray(value)) throw new TypeError('expected provider array');
  return value;
}

function parse(body: Uint8Array): unknown {
  return parseJSONNumberTokens(Buffer.from(body).toString('utf8'));
}

function failure(call: Call, kind: Failure['kind']): Failure {
  return { kind, provider: 'gitlab', operation: call.operation.operationId, message: 'GitLab request failed: ' + kind };
}

function branch<Output>(call: Call, name: string, empty: Output, kind: Failure['kind']): MutationAttempt<Output> {
  return newMutationBranch(name, empty, {}, failure(call, kind));
}

function retry<Output>(call: Call, kind: Failure['kind'], delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(call, kind), delay);
}

function receipt(call: Call, providerObjectId: string) {
  return { callId: call.id, provider: 'gitlab', providerObjectId };
}

function uncertain<Output>(call: Call, empty: Output): MutationAttempt<Output> {
  return newMutationUncertain(empty, failure(call, 'TRANSPORT'), receipt(call, ''));
}

function unknownOutcome<Output>(call: Call, empty: Output, canResend: boolean, delay: number): MutationAttempt<Output> {
  return canResend ? retry(call, 'AVAILABILITY', delay) : uncertain(call, empty);
}
