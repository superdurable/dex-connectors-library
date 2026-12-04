// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry, type Call, type Failure, type Mutation, type MutationAttempt, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import { encodeQueryValues } from '@superdurable/connectors-sdk/providerhttp';
import type { GitLabClient, GitLabExchange } from './client.js';
import { pathEscape } from './client.js';
import { GetProjectDefinition, ListIssuesDefinition, UpdateIssueLabelsDefinition } from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';
import type { SignedInteger, GetProjectInput, Issue, IssuesPage, ListIssuesInput, Project, UpdateIssueLabelsInput } from './generated/models.js';

const emptyProject: Project = { id: 0, name: '', path_with_namespace: '', web_url: '' };
/** Empty issue fields for unsuccessful outcomes. */
export const emptyIssue: Issue = { id: 0, iid: 0, title: '', labels: [], web_url: '' };
const emptyPage: IssuesPage = { issues: [] };

/** Read one GitLab project by ID or namespace path. */
export class GetProjectOperation implements Query<GetProjectInput, Project> {
  /** Bind the authenticated client. */ constructor(private readonly client: GitLabClient) {}
  /** Return the manifest definition. */ definition() { return GetProjectDefinition; }
  /** Validate and classify one project lookup. */
  async invoke(call: Call, input: GetProjectInput): Promise<QueryAttempt<Project>> {
    if (!input.projectId?.trim()) return queryDefect('getProject', emptyProject, 'projectId is required');
    const result = await this.client.exchange(call, 'getProject', 'GET', `/projects/${pathEscape(input.projectId)}`);
    if (!('response' in result)) return queryOutcome(result, emptyProject);
    try {
      const value = decodeProject(parseJSONNumberTokens(Buffer.from(result.response.body).toString('utf8')));
      if (integerValue(value.id) <= 0n) throw new Error('missing project ID');
      return newQueryBranch('found', value, {});
    } catch { return queryFailure('getProject', 'invalidResponse', emptyProject); }
  }
}

/** Read the first issue page for one project. */
export class ListIssuesOperation implements Query<ListIssuesInput, IssuesPage> {
  /** Bind the authenticated client. */ constructor(private readonly client: GitLabClient) {}
  /** Return the manifest definition. */ definition() { return ListIssuesDefinition; }
  /** Validate and classify one issue list. */
  async invoke(call: Call, input: ListIssuesInput): Promise<QueryAttempt<IssuesPage>> {
    if (!input.projectId?.trim()) return queryDefect('listIssues', emptyPage, 'projectId is required');
    const result = await this.client.exchange(call, 'listIssues', 'GET', `/projects/${pathEscape(input.projectId)}/issues`);
    if (!('response' in result)) return queryOutcome(result, emptyPage);
    try {
      const values: unknown = parseJSONNumberTokens(Buffer.from(result.response.body).toString('utf8'));
      if (!Array.isArray(values)) throw new Error('missing issues');
      return newQueryBranch('listed', { issues: values.map(decodeIssue) }, {});
    } catch { return queryFailure('listIssues', 'invalidResponse', emptyPage); }
  }
}

/** Replace the complete label set on a GitLab issue. */
export class UpdateIssueLabelsOperation implements Mutation<UpdateIssueLabelsInput, Issue> {
  /** Bind the authenticated client. */ constructor(private readonly client: GitLabClient) {}
  /** Return the manifest definition. */ definition() { return UpdateIssueLabelsDefinition; }
  /** Reuse the Dex Call ID because absolute replacement is repeat safe. */ idempotencyKey(callId: string) { return callId; }
  /** Validate and classify one absolute label replacement. */
  async invoke(call: Call, input: UpdateIssueLabelsInput): Promise<MutationAttempt<Issue>> {
    let iid: bigint;
    try { iid = integerValue(decodeSignedInteger(input.issueIid)); } catch { iid = 0n; }
    if (!input.projectId?.trim() || iid <= 0n) return mutationDefect('updateIssueLabels', 'projectId and positive issueIid are required');
    const labels = input.labels ?? [];
    if (!Array.isArray(labels) || labels.some(label => typeof label !== 'string' || !label.trim() || label.includes(','))) return mutationDefect('updateIssueLabels', 'labels must be nonblank and cannot contain commas');
    const form = encodeQueryValues({ labels: [labels.join(',')] });
    const result = await this.client.exchange(call, 'updateIssueLabels', 'PUT', `/projects/${pathEscape(input.projectId)}/issues/${iid}`, form);
    if (!('response' in result)) return mutationOutcome(result);
    try {
      const value = decodeIssue(parseJSONNumberTokens(Buffer.from(result.response.body).toString('utf8')) as unknown);
      if (integerValue(value.id) <= 0n || integerValue(value.iid) <= 0n) throw new Error('missing issue identity');
      return newMutationBranch('updated', value, {});
    } catch {
      // Replacing the complete label set is safe to repeat, so a malformed answer retries.
      return newMutationRetry(failure('updateIssueLabels', 'PROTOCOL', 'response was malformed'));
    }
  }
}

/** Decode GitLab's optional scalar string fields. */
export function stringField(value: unknown): string {
  if (value === undefined || value === null) return '';
  if (typeof value !== 'string') throw new Error('invalid string field');
  return value;
}

/** Convert a validated signed provider ID to an exact integer for comparison. */
export function integerValue(value: SignedInteger): bigint {
  return BigInt(typeof value === 'number' ? value : value.rawJSON);
}

/** Decode a GitLab project record with its exact provider ID. */
export function decodeProject(input: unknown): Project {
  const value = object(input);
  return { id: decodeSignedInteger(value.id ?? 0), name: stringField(value.name),
    path_with_namespace: stringField(value.path_with_namespace), web_url: stringField(value.web_url) };
}

/** Decode a GitLab issue record with exact IDs. */
export function decodeIssue(input: unknown): Issue {
  const issue = object(input);
  const labels = issue.labels == null ? [] : issue.labels;
  if (!Array.isArray(labels)) throw new Error('invalid labels');
  return { id: decodeSignedInteger(issue.id ?? 0), iid: decodeSignedInteger(issue.iid ?? 0), title: stringField(issue.title),
    labels: labels.map(stringField), web_url: stringField(issue.web_url) };
}

function object(input: unknown): Record<string, unknown> {
  if (input === null) return {};
  if (!input || typeof input !== 'object' || Array.isArray(input)) throw new TypeError('invalid provider record');
  return input as Record<string, unknown>;
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { kind, provider: 'gitlab', operation, message }; }
function queryDefect<T>(operation: string, empty: T, message: string): QueryAttempt<T> { return newQueryBranch('defect', empty, {}, failure(operation, 'VALIDATION', message)); }
function mutationDefect(operation: string, message: string): MutationAttempt<Issue> { return newMutationBranch('defect', emptyIssue, {}, failure(operation, 'VALIDATION', message)); }
function queryFailure<T>(operation: string, branch: string, empty: T): QueryAttempt<T> { return newQueryBranch(branch, empty, {}, failure(operation, 'PROTOCOL', 'response was malformed')); }
/** Project an exchange failure onto the Query attempt. */
export function queryOutcome<T>(result: Exclude<GitLabExchange, { response: unknown }>, empty: T): QueryAttempt<T> {
  if (result.branch === 'retry') return newQueryRetry(result.failure, result.retryAfterMs);
  return newQueryBranch(result.branch, empty, {}, result.failure);
}
function mutationOutcome(result: Exclude<GitLabExchange, { response: unknown }>): MutationAttempt<Issue> {
  if (result.branch === 'retry') return newMutationRetry(result.failure, result.retryAfterMs);
  return newMutationBranch(result.branch, emptyIssue, {}, result.failure);
}
