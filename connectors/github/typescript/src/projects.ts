// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry, type Call, type Failure, type Mutation, type MutationAttempt, type Query, type QueryAttempt, type ReceiptDraft } from '@superdurable/connectors-sdk';
import type { ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { AddProjectItemDefinition, ListProjectItemsDefinition, SetProjectItemFieldDefinition } from './generated/definitions.js';
import type { AddedProjectItem, AddProjectItemInput, ListProjectItemsInput, ProjectItem, ProjectItemFieldValue, ProjectItemPage, SetProjectItemFieldInput, UpdatedProjectItemField } from './generated/models.js';
import { failure, hasExactGrantedScopes, projectsOAuthScopes, ProjectsAuthMethodID, responseHeader, type GitHubClient, type GitHubExchange } from './client.js';
import { bounded, loginPattern, record, safeURL, timestamp } from './operations.js';

const addProjectItemOperationId = 'addProjectItem';
const setProjectItemFieldOperationId = 'setProjectItemField';
const listProjectItemsOperationId = 'listProjectItems';
const defaultProjectItemPageSize = 30;
const maximumProjectItemPageSize = 100;
// GitHub's GraphQL Int is 32-bit, so a project number above it cannot exist.
const maximumProjectNumber = 2_147_483_647;
const maximumProjectFieldNameCharacters = 256;
const maximumProjectTextValueCharacters = 1024;
const maximumProjectOptionNameCharacters = 256;
const maximumProjectCursorBytes = 1024;
const maximumProjectContentUrlBytes = 2048;
const maximumProjectValueBytes = 4096;
const maximumProjectRepositoryBytes = 256;
const maximumNodeIdBytes = 128;
const maximumStateBytes = 32;
const maximumTitleBytes = 1024;
const projectNodeIdPattern = /^[A-Za-z0-9_=-]{1,128}$/;
const encoder = new TextEncoder();

/** A text field. */
export const ProjectFieldKindText = 'text';
/** A number field. */
export const ProjectFieldKindNumber = 'number';
/** A date field holding a YYYY-MM-DD day. */
export const ProjectFieldKindDate = 'date';
/** A single select field holding one named option. */
export const ProjectFieldKindSingleSelect = 'singleSelect';
/** An iteration field; listProjectItems reads it and setProjectItemField can only clear it. */
export const ProjectFieldKindIteration = 'iteration';
/** An item that holds an issue. */
export const ProjectItemContentTypeIssue = 'issue';
/** An item that holds a pull request. */
export const ProjectItemContentTypePullRequest = 'pullRequest';
/** A draft issue that exists only in the project. */
export const ProjectItemContentTypeDraftIssue = 'draftIssue';
/** An item whose content the connection cannot read. */
export const ProjectItemContentTypeRedacted = 'redacted';

// GitHub GraphQL documents, byte for byte the Go connector's, so conformance compares them.
const projectContentByUrlDocument = 'query($owner: String!, $number: Int!, $url: URI!) { repositoryOwner(login: $owner) { ... on ProjectV2Owner { projectV2(number: $number) { id } } } resource(url: $url) { __typename ... on Issue { id } ... on PullRequest { id } } }';
const projectContentByNodeIdDocument = 'query($owner: String!, $number: Int!, $contentId: ID!) { repositoryOwner(login: $owner) { ... on ProjectV2Owner { projectV2(number: $number) { id } } } node(id: $contentId) { __typename ... on Issue { id } ... on PullRequest { id } } }';
const addProjectItemDocument = 'mutation($projectId: ID!, $contentId: ID!) { addProjectV2ItemById(input: {projectId: $projectId, contentId: $contentId}) { item { id } } }';
const projectFieldsDocument = 'query($owner: String!, $number: Int!, $itemId: ID!) { repositoryOwner(login: $owner) { ... on ProjectV2Owner { projectV2(number: $number) { id fields(first: 100) { nodes { ... on ProjectV2FieldCommon { id name dataType } ... on ProjectV2SingleSelectField { options { id name } } } } } } } node(id: $itemId) { ... on ProjectV2Item { id project { id } } } }';
const updateProjectItemFieldDocument = 'mutation($projectId: ID!, $itemId: ID!, $fieldId: ID!, $value: ProjectV2FieldValue!) { updateProjectV2ItemFieldValue(input: {projectId: $projectId, itemId: $itemId, fieldId: $fieldId, value: $value}) { projectV2Item { id } } }';
const clearProjectItemFieldDocument = 'mutation($projectId: ID!, $itemId: ID!, $fieldId: ID!) { clearProjectV2ItemFieldValue(input: {projectId: $projectId, itemId: $itemId, fieldId: $fieldId}) { projectV2Item { id } } }';
const listProjectItemsDocument = 'query($owner: String!, $number: Int!, $first: Int!, $after: String) { repositoryOwner(login: $owner) { ... on ProjectV2Owner { projectV2(number: $number) { id items(first: $first, after: $after) { pageInfo { hasNextPage endCursor } nodes { id type isArchived updatedAt content { __typename ... on Issue { id number url title state repository { nameWithOwner } } ... on PullRequest { id number url title state repository { nameWithOwner } } ... on DraftIssue { id title } } fieldValues(first: 50) { pageInfo { hasNextPage } nodes { __typename ... on ProjectV2ItemFieldTextValue { text field { ... on ProjectV2FieldCommon { id name } } } ... on ProjectV2ItemFieldNumberValue { number field { ... on ProjectV2FieldCommon { id name } } } ... on ProjectV2ItemFieldDateValue { date field { ... on ProjectV2FieldCommon { id name } } } ... on ProjectV2ItemFieldSingleSelectValue { name optionId field { ... on ProjectV2FieldCommon { id name } } } ... on ProjectV2ItemFieldIterationValue { title iterationId startDate field { ... on ProjectV2FieldCommon { id name } } } } } } } } } } }';

/** One classified GraphQL answer; data holds the decoded data object when status is data. */
type GraphQLAnswer =
  | { status: 'data'; data: Record<string, unknown>; receipt: ReceiptDraft }
  | { status: 'retry'; failure: Failure; retryAfterMs: number }
  | { status: 'authorizationRevoked' | 'insufficientScope' | 'notFound' | 'providerRejected' | 'invalidResponse'; failure: Failure; receipt: ReceiptDraft };

/** GitHub Projects item addition; GitHub returns the existing item, so an unknown outcome sends again. */
export class AddProjectItemOperation implements Mutation<AddProjectItemInput, AddedProjectItem> {
  definition() { return AddProjectItemDefinition; }
  constructor(private readonly client: GitHubClient) {}

  /** Record the stable Call ID as the key; GitHub accepts none, and adding the same content is safe to repeat. */
  idempotencyKey(callId: string): string { return callId; }

  /**
   * Read the project ID and the content's node ID with one GraphQL query, then add the content with one
   * mutation. Invalid input and a connection without the github-oauth-projects method select a branch before
   * GitHub is called; unknown outcomes retry.
   */
  async invoke(call: Call, input: AddProjectItemInput): Promise<MutationAttempt<AddedProjectItem>> {
    try { return await this.doInvoke(call, input); }
    catch (error) {
      // A GraphQL answer of the wrong shape may follow an applied write, which is safe to send again.
      if (error instanceof TypeError) return newMutationRetry(failure(this.definition().operation.operationId, 'PROTOCOL', 'GitHub returned an invalid GraphQL response'));
      throw error;
    }
  }

  private async doInvoke(call: Call, input: AddProjectItemInput): Promise<MutationAttempt<AddedProjectItem>> {
    const operation = addProjectItemOperationId;
    const requested: AddedProjectItem = {};
    const lookup = buildProjectContentLookup(input);
    if (!('document' in lookup)) return newMutationBranch('defect', requested, {}, lookup);
    const accessAttempt = await this.resolveProjectsAccess(call, requested);
    if (accessAttempt) return accessAttempt;
    const answer = await graphQL(this.client, call, operation, lookup.document, lookup.variables);
    if (answer.status !== 'data') return projectMutationAttempt(answer, requested);
    const projectId = projectIdOf(answer.data);
    if (!projectId) return newMutationBranch('notFound', requested, answer.receipt, failure(operation, 'NOT_FOUND', 'GitHub project was not found'));
    const content = optionalRecord(answer.data[lookup.document === projectContentByNodeIdDocument ? 'node' : 'resource']);
    const typeName = content ? stringValue(content, '__typename') : '';
    const contentId = content ? stringValue(content, 'id') : '';
    if (!content || (typeName !== 'Issue' && typeName !== 'PullRequest') || !contentId) {
      return newMutationBranch('notFound', requested, answer.receipt, failure(operation, 'NOT_FOUND', 'GitHub issue or pull request was not found'));
    }
    const added = await graphQL(this.client, call, operation, addProjectItemDocument, { projectId, contentId });
    if (added.status !== 'data') return projectMutationAttempt(added, requested);
    const itemId = optionalString(optionalRecord(optionalRecord(added.data.addProjectV2ItemById)?.item), 'id');
    if (!projectNodeIdPattern.test(itemId)) return newMutationRetry(failure(operation, 'PROTOCOL', 'GitHub returned an invalid project item'));
    return newMutationBranch('added', { projectId, itemId, contentNodeId: contentId }, { ...added.receipt, providerObjectId: itemId });
  }

  private resolveProjectsAccess(call: Call, requested: AddedProjectItem) {
    return resolveProjectsAccess(this.client, call, addProjectItemOperationId, requested);
  }
}

/** GitHub Projects item field update by field name; setting an absolute value is safe to repeat. */
export class SetProjectItemFieldOperation implements Mutation<SetProjectItemFieldInput, UpdatedProjectItemField> {
  definition() { return SetProjectItemFieldDefinition; }
  constructor(private readonly client: GitHubClient) {}

  /** Record the stable Call ID as the key; GitHub accepts none, and the absolute value is safe to repeat. */
  idempotencyKey(callId: string): string { return callId; }

  /**
   * Read the project's fields and the item's project with one GraphQL query, resolve the field and any option
   * by name, then set or clear the value with one mutation. An unknown field, an unknown option, and a value
   * the field's kind does not take select their branches before the mutation is sent.
   */
  async invoke(call: Call, input: SetProjectItemFieldInput): Promise<MutationAttempt<UpdatedProjectItemField>> {
    try { return await this.doInvoke(call, input); }
    catch (error) {
      // A GraphQL answer of the wrong shape may follow an applied write, which is safe to send again.
      if (error instanceof TypeError) return newMutationRetry(failure(this.definition().operation.operationId, 'PROTOCOL', 'GitHub returned an invalid GraphQL response'));
      throw error;
    }
  }

  private async doInvoke(call: Call, input: SetProjectItemFieldInput): Promise<MutationAttempt<UpdatedProjectItemField>> {
    const operation = setProjectItemFieldOperationId;
    const requested: UpdatedProjectItemField = { itemId: String(input.itemId ?? '').trim(), fieldName: String(input.fieldName ?? '').trim(), cleared: false };
    const update = buildProjectFieldUpdate(input);
    if (!('isClear' in update)) return newMutationBranch('defect', requested, {}, update);
    const accessAttempt = await resolveProjectsAccess(this.client, call, operation, requested);
    if (accessAttempt) return accessAttempt;
    const answer = await graphQL(this.client, call, operation, projectFieldsDocument, { owner: update.owner, number: update.projectNumber, itemId: update.itemId });
    if (answer.status !== 'data') return projectMutationAttempt(answer, requested);
    const projectId = projectIdOf(answer.data);
    if (!projectId) return newMutationBranch('notFound', requested, answer.receipt, failure(operation, 'NOT_FOUND', 'GitHub project was not found'));
    const project = record(record(answer.data.repositoryOwner).projectV2);
    const node = optionalRecord(answer.data.node);
    if (!node || stringValue(node, 'id') !== update.itemId || optionalString(optionalRecord(node.project), 'id') !== projectId || !optionalRecord(node.project)) {
      return newMutationBranch('notFound', requested, answer.receipt, failure(operation, 'NOT_FOUND', 'GitHub project item was not found in the project'));
    }
    const fields = optionalRecord(project.fields);
    if (!fields) return newMutationRetry(failure(operation, 'PROTOCOL', 'GitHub returned an invalid project field list'));
    const field = findProjectField(arrayValue(fields, 'nodes'), update.fieldName);
    if (!field) return newMutationBranch('fieldNotFound', requested, answer.receipt, failure(operation, 'NOT_FOUND', 'GitHub project has no field with the requested name'));
    const fieldKind = projectFieldKind(field.dataType);
    if (update.isClear ? fieldKind === '' : fieldKind !== update.kind) {
      return newMutationBranch('fieldTypeMismatch', requested, answer.receipt, failure(operation, 'VALIDATION', 'GitHub project field does not accept the requested value'));
    }
    const output: UpdatedProjectItemField = { ...requested, projectId, fieldId: field.id, fieldKind, cleared: update.isClear };
    const variables: Record<string, unknown> = { projectId, itemId: update.itemId, fieldId: field.id };
    let document = clearProjectItemFieldDocument;
    if (!update.isClear) {
      let value = update.value;
      if (update.kind === ProjectFieldKindSingleSelect) {
        const option = field.options.find(candidate => candidate.id !== '' && candidate.name.trim() === update.optionName);
        if (!option) return newMutationBranch('optionNotFound', requested, answer.receipt, failure(operation, 'NOT_FOUND', 'GitHub project field has no option with the requested name'));
        value = { singleSelectOptionId: option.id };
        output.singleSelectOptionId = option.id;
      }
      document = updateProjectItemFieldDocument;
      variables.value = value;
    }
    const updated = await graphQL(this.client, call, operation, document, variables);
    if (updated.status !== 'data') return projectMutationAttempt(updated, requested);
    const result = optionalRecord(updated.data[update.isClear ? 'clearProjectV2ItemFieldValue' : 'updateProjectV2ItemFieldValue']);
    if (optionalString(optionalRecord(result?.projectV2Item), 'id') !== update.itemId) return newMutationRetry(failure(operation, 'PROTOCOL', 'GitHub returned an invalid project item'));
    if (!output.singleSelectOptionId) delete output.singleSelectOptionId;
    return newMutationBranch('updated', output, { ...updated.receipt, providerObjectId: update.itemId });
  }
}

/** One page of a GitHub Project's items with their field values by field name. */
export class ListProjectItemsOperation implements Query<ListProjectItemsInput, ProjectItemPage> {
  definition() { return ListProjectItemsDefinition; }
  constructor(private readonly client: GitHubClient) {}

  /** Read one page with one GraphQL query; invalid input and another method select a branch before GitHub is called. */
  async invoke(call: Call, input: ListProjectItemsInput): Promise<QueryAttempt<ProjectItemPage>> {
    const operation = listProjectItemsOperationId;
    const empty: ProjectItemPage = { projectId: '', items: [], nextCursor: '' };
    const project = validateProject(operation, input.owner, input.projectNumber);
    if (!Array.isArray(project)) return newQueryBranch('defect', empty, {}, project);
    const pageSize = input.pageSize || defaultProjectItemPageSize;
    const cursor = input.cursor ?? '';
    if (!Number.isSafeInteger(pageSize) || pageSize < 1 || pageSize > maximumProjectItemPageSize) return newQueryBranch('defect', empty, {}, failure(operation, 'VALIDATION', 'page size must be 1 through 100'));
    if (encoder.encode(cursor).length > maximumProjectCursorBytes || !isSingleLineText(cursor)) return newQueryBranch('defect', empty, {}, failure(operation, 'VALIDATION', 'project item cursor is invalid'));
    const access = await this.client.resolveAccess(call, operation);
    if ('failure' in access) return newQueryBranch('defect', empty, access.receipt, access.failure);
    if (access.authMethodId !== ProjectsAuthMethodID) {
      return newQueryBranch('insufficientScope', empty, {}, failure(operation, 'AUTHORIZATION', 'listProjectItems requires a connection authorized with the github-oauth-projects method'));
    }
    const variables: Record<string, unknown> = { owner: project[0], number: project[1], first: pageSize };
    if (cursor !== '') variables.after = cursor;
    const answer = await graphQL(this.client, call, operation, listProjectItemsDocument, variables);
    if (answer.status === 'retry') return newQueryRetry(answer.failure, answer.retryAfterMs);
    if (answer.status !== 'data') return newQueryBranch(answer.status, empty, answer.receipt, answer.failure);
    const projectId = projectIdOf(answer.data);
    if (!projectId) return newQueryBranch('notFound', empty, answer.receipt, failure(operation, 'NOT_FOUND', 'GitHub project was not found'));
    let page: ProjectItemPage | undefined;
    try { page = projectItemPage(record(record(answer.data.repositoryOwner).projectV2), projectId, pageSize, cursor); }
    catch { page = undefined; }
    if (!page) return newQueryBranch('invalidResponse', empty, answer.receipt, failure(operation, 'PROTOCOL', 'GitHub returned an invalid project item page'));
    return newQueryBranch('listed', page, answer.receipt);
  }
}

/** Return Retry for a transient credential failure, defect for a terminal one, and insufficientScope for another method. */
async function resolveProjectsAccess<Output>(client: GitHubClient, call: Call, operation: string, requested: Output): Promise<MutationAttempt<Output> | undefined> {
  const access = await client.resolveAccess(call, operation);
  if ('failure' in access && access.isTransientCredentialFailure) return newMutationRetry(access.failure);
  if ('failure' in access) return newMutationBranch('defect', requested, access.receipt, access.failure);
  if (access.authMethodId !== ProjectsAuthMethodID) {
    return newMutationBranch('insufficientScope', requested, {}, failure(operation, 'AUTHORIZATION', `${operation} requires a connection authorized with the github-oauth-projects method`));
  }
  return undefined;
}

/** Map a non-data answer; an invalid or oversized answer retries, because both Mutations are safe to send again. */
function projectMutationAttempt<Output>(answer: Exclude<GraphQLAnswer, { status: 'data' }>, requested: Output): MutationAttempt<Output> {
  if (answer.status === 'retry') return newMutationRetry(answer.failure, answer.retryAfterMs);
  if (answer.status === 'invalidResponse') return newMutationRetry(answer.failure);
  return newMutationBranch(answer.status, requested, answer.receipt, answer.failure);
}

/** Send one GraphQL request, check the granted scopes, and classify GitHub's GraphQL errors by type. */
async function graphQL(client: GitHubClient, call: Call, operation: string, document: string, variables: Record<string, unknown>): Promise<GraphQLAnswer> {
  const exchange: GitHubExchange = await client.postGraphQL(call, operation, encoder.encode(JSON.stringify({ query: document, variables })));
  if ('failure' in exchange) {
    // A POST answers an oversized body with Retry; the Go connector reports it as an invalid answer.
    if (exchange.failure.kind === 'RESPONSE_TOO_LARGE') return { status: 'invalidResponse', failure: exchange.failure, receipt: exchange.receipt };
    if (exchange.branch === undefined) return { status: 'retry', failure: exchange.failure, retryAfterMs: exchange.retryAfterMs ?? 0 };
    return { status: exchange.branch as 'authorizationRevoked' | 'insufficientScope' | 'notFound' | 'providerRejected', failure: exchange.failure, receipt: exchange.receipt };
  }
  const { response, receipt } = exchange;
  if (!hasExactGrantedScopes(response.headers, projectsOAuthScopes)) {
    return { status: 'insufficientScope', failure: failure(operation, 'AUTHORIZATION', 'GitHub OAuth grant does not match the project and repo scopes'), receipt };
  }
  const invalid: GraphQLAnswer = { status: 'invalidResponse', failure: failure(operation, 'PROTOCOL', 'GitHub returned an invalid GraphQL response'), receipt };
  let envelope: Record<string, unknown>;
  let errorTypes: { type: string; code: string }[] = [];
  try {
    envelope = record(JSON.parse(Buffer.from(response.body).toString('utf8')));
    if (envelope.errors != null) {
      if (!Array.isArray(envelope.errors)) throw new TypeError('invalid GraphQL errors');
      errorTypes = envelope.errors.map(entry => {
        const graphQLError = record(entry);
        const extensions = optionalRecord(graphQLError.extensions);
        return { type: optionalString(graphQLError, 'type'), code: optionalString(extensions, 'code') };
      });
    }
  } catch { return invalid; }
  if (errorTypes.length > 0) return graphQLErrorAnswer(operation, response, errorTypes, client.now(), receipt);
  const data = envelope.data;
  if (!data || typeof data !== 'object' || Array.isArray(data)) return invalid;
  return { status: 'data', data: data as Record<string, unknown>, receipt };
}

/** Classify GraphQL errors; a rate limit retries after GitHub's delay and an untyped error is an unknown outcome. */
function graphQLErrorAnswer(operation: string, response: ProviderResponse, errors: { type: string; code: string }[], now: Date, receipt: ReceiptDraft): GraphQLAnswer {
  const hasType = (...types: string[]) => errors.some(entry => types.includes(entry.type));
  if (hasType('RATE_LIMITED')) return { status: 'retry', failure: failure(operation, 'RATE_LIMIT', 'GitHub rate limit was reached'), retryAfterMs: rateLimitResetDelayMs(response, now) };
  if (hasType('INSUFFICIENT_SCOPES', 'FORBIDDEN')) return { status: 'insufficientScope', failure: failure(operation, 'AUTHORIZATION', 'GitHub authorization is forbidden or lacks scope'), receipt };
  if (hasType('NOT_FOUND')) return { status: 'notFound', failure: failure(operation, 'NOT_FOUND', 'GitHub resource was not found'), receipt };
  if (hasType('VALIDATION', 'UNPROCESSABLE', 'BAD_REQUEST', 'ARGUMENT_ERROR') || errors.some(entry => entry.type === '' && entry.code !== '')) {
    return { status: 'providerRejected', failure: failure(operation, 'VALIDATION', 'GitHub rejected the GraphQL request'), receipt };
  }
  return { status: 'retry', failure: failure(operation, 'AVAILABILITY', 'GitHub GraphQL request failed'), retryAfterMs: 0 };
}

/** Retry-After, else X-RateLimit-Reset when X-RateLimit-Remaining is 0, else one minute, as the Go connector waits. */
function rateLimitResetDelayMs(response: ProviderResponse, now: Date): number {
  const retryAfter = responseHeader(response.headers, 'retry-after');
  if (/^[+-]?\d+$/.test(retryAfter) && Number(retryAfter) > 0) return Number(retryAfter) * 1000;
  const reset = responseHeader(response.headers, 'x-ratelimit-reset');
  if (responseHeader(response.headers, 'x-ratelimit-remaining') === '0' && /^[+-]?\d+$/.test(reset)) {
    const delay = Number(reset) * 1000 - now.getTime();
    if (delay > 0) return delay;
  }
  return 60_000;
}

/** Validate addProjectItem input and return the lookup query and its variables; a Failure selects defect. */
function buildProjectContentLookup(input: AddProjectItemInput): { document: string; variables: Record<string, unknown> } | Failure {
  const operation = addProjectItemOperationId;
  const project = validateProject(operation, input.owner, input.projectNumber);
  if (!Array.isArray(project)) return project;
  const contentUrl = String(input.contentUrl ?? '').trim(), contentNodeId = String(input.contentNodeId ?? '').trim();
  if ((contentUrl === '') === (contentNodeId === '')) return failure(operation, 'VALIDATION', 'set exactly one of contentUrl and contentNodeId');
  if (contentNodeId !== '') {
    if (!projectNodeIdPattern.test(contentNodeId)) return failure(operation, 'VALIDATION', 'GitHub content node ID is invalid');
    return { document: projectContentByNodeIdDocument, variables: { owner: project[0], number: project[1], contentId: contentNodeId } };
  }
  if (!isAbsoluteContentUrl(contentUrl)) return failure(operation, 'VALIDATION', 'GitHub content URL must be an absolute issue or pull request URL');
  return { document: projectContentByUrlDocument, variables: { owner: project[0], number: project[1], url: contentUrl } };
}

// Mirrors Go url.Parse: an http or https scheme, a host, and no user information.
function isAbsoluteContentUrl(value: string): boolean {
  if (encoder.encode(value).length > maximumProjectContentUrlBytes || !isSingleLineText(value)) return false;
  const match = /^([A-Za-z][A-Za-z0-9+.-]*):\/\/([^/?#]*)/.exec(value);
  if (!match || !['http', 'https'].includes(match[1]!.toLowerCase()) || match[1] !== match[1]!.toLowerCase() || match[2]!.includes('@')) return false;
  try { return new URL(value).hostname !== ''; } catch { return false; }
}

/** One validated setProjectItemField request. */
interface ProjectFieldUpdate {
  owner: string; projectNumber: number; itemId: string; fieldName: string; kind: string;
  value: Record<string, unknown>; optionName: string; isClear: boolean;
}

function buildProjectFieldUpdate(input: SetProjectItemFieldInput): ProjectFieldUpdate | Failure {
  const operation = setProjectItemFieldOperationId;
  const project = validateProject(operation, input.owner, input.projectNumber);
  if (!Array.isArray(project)) return project;
  const update: ProjectFieldUpdate = {
    owner: project[0], projectNumber: project[1], itemId: String(input.itemId ?? '').trim(), fieldName: String(input.fieldName ?? '').trim(),
    kind: '', value: {}, optionName: String(input.singleSelectOptionName ?? '').trim(), isClear: input.clear === true,
  };
  if (!projectNodeIdPattern.test(update.itemId)) return failure(operation, 'VALIDATION', 'GitHub project item ID is invalid');
  if (!update.fieldName || !isSingleLineText(update.fieldName) || [...update.fieldName].length > maximumProjectFieldNameCharacters) {
    return failure(operation, 'VALIDATION', 'GitHub project field name must be one line of 1 through 256 characters');
  }
  const hasText = input.text !== undefined && input.text !== null, hasNumber = input.number !== undefined && input.number !== null;
  const valueCount = [hasText, hasNumber, Boolean(input.date), Boolean(input.singleSelectOptionName), update.isClear].filter(Boolean).length;
  if (valueCount !== 1) return failure(operation, 'VALIDATION', 'set exactly one of text, number, date, singleSelectOptionName, and clear');
  if (hasText) {
    const text = String(input.text);
    if (!isWellFormedText(text) || text.includes('\0') || [...text].length > maximumProjectTextValueCharacters) return failure(operation, 'VALIDATION', 'GitHub project text value must be valid text of at most 1024 characters');
    update.kind = ProjectFieldKindText; update.value = { text };
  } else if (hasNumber) {
    if (typeof input.number !== 'number' || !Number.isFinite(input.number)) return failure(operation, 'VALIDATION', 'GitHub project number value must be finite');
    update.kind = ProjectFieldKindNumber; update.value = { number: input.number };
  } else if (input.date) {
    const date = String(input.date).trim();
    if (!isCalendarDate(date)) return failure(operation, 'VALIDATION', 'GitHub project date value must be a YYYY-MM-DD day');
    update.kind = ProjectFieldKindDate; update.value = { date };
  } else if (input.singleSelectOptionName) {
    if (!update.optionName || !isSingleLineText(update.optionName) || [...update.optionName].length > maximumProjectOptionNameCharacters) {
      return failure(operation, 'VALIDATION', 'GitHub project option name must be one line of 1 through 256 characters');
    }
    update.kind = ProjectFieldKindSingleSelect;
  }
  return update;
}

function isCalendarDate(value: string): boolean {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);
  if (!match) return false;
  const year = Number(match[1]), month = Number(match[2]), day = Number(match[3]);
  const leap = year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0);
  const days = [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  return month >= 1 && month <= 12 && day >= 1 && day <= days[month - 1]!;
}

/** Check the owner login and the project number; a Failure selects defect. */
function validateProject(operation: string, owner: string, projectNumber: number): [string, number] | Failure {
  const trimmedOwner = String(owner ?? '').trim();
  if (!loginPattern.test(trimmedOwner)) return failure(operation, 'VALIDATION', 'GitHub project owner login is invalid');
  if (!Number.isSafeInteger(projectNumber) || projectNumber < 1 || projectNumber > maximumProjectNumber) return failure(operation, 'VALIDATION', 'GitHub project number must be positive');
  return [trimmedOwner, projectNumber];
}

/** The project's node ID, or empty when the owner or project is missing. */
function projectIdOf(data: Record<string, unknown>): string {
  const owner = optionalRecord(data.repositoryOwner);
  return optionalString(optionalRecord(owner?.projectV2), 'id');
}

interface ProjectField { id: string; name: string; dataType: string; options: { id: string; name: string }[] }

// Matches the field name exactly; GitHub keeps field names unique within a project.
function findProjectField(nodes: unknown[], name: string): ProjectField | undefined {
  for (const node of nodes) {
    const source = record(node);
    const field: ProjectField = {
      id: stringValue(source, 'id'), name: stringValue(source, 'name'), dataType: stringValue(source, 'dataType'),
      options: arrayValue(source, 'options').map(option => { const value = record(option); return { id: stringValue(value, 'id'), name: stringValue(value, 'name') }; }),
    };
    if (field.id !== '' && field.name.trim() === name) return field;
  }
  return undefined;
}

/** Map GitHub's ProjectV2FieldType to a connector kind, or empty for a kind the connector cannot set. */
function projectFieldKind(dataType: string): string {
  switch (dataType) {
    case 'TEXT': return ProjectFieldKindText;
    case 'NUMBER': return ProjectFieldKindNumber;
    case 'DATE': return ProjectFieldKindDate;
    case 'SINGLE_SELECT': return ProjectFieldKindSingleSelect;
    case 'ITERATION': return ProjectFieldKindIteration;
    default: return '';
  }
}

/** Bound one page; undefined or a thrown error marks a page that breaks GitHub's contract. */
function projectItemPage(project: Record<string, unknown>, projectId: string, pageSize: number, cursor: string): ProjectItemPage | undefined {
  const items = optionalRecord(project.items);
  if (!items || !Array.isArray(items.nodes) || items.nodes.length > pageSize) return undefined;
  const page: ProjectItemPage = { projectId, items: [], nextCursor: '' };
  for (const node of items.nodes) {
    const item = projectItem(node);
    if (!item) return undefined;
    page.items!.push(item);
  }
  const pageInfo = optionalRecord(items.pageInfo) ?? {};
  if (booleanValue(pageInfo, 'hasNextPage')) {
    const endCursor = stringValue(pageInfo, 'endCursor');
    if (endCursor === '' || endCursor === cursor || encoder.encode(endCursor).length > maximumProjectCursorBytes || !isSingleLineText(endCursor)) return undefined;
    page.nextCursor = endCursor;
  }
  return page;
}

function projectItem(node: unknown): ProjectItem | undefined {
  if (node === null) return undefined;
  const source = record(node);
  const id = stringValue(source, 'id');
  const updatedAt = timestamp(source.updatedAt);
  const fieldValues = optionalRecord(source.fieldValues);
  if (!projectNodeIdPattern.test(id) || updatedAt === undefined || !fieldValues) return undefined;
  const contentType = projectItemContentType(stringValue(source, 'type'));
  if (contentType === '') return undefined;
  const fieldPageInfo = optionalRecord(fieldValues.pageInfo) ?? {};
  const item: ProjectItem = { itemId: id, contentType, isArchived: booleanValue(source, 'isArchived'), updatedAt, fieldValues: [], fieldValuesTruncated: booleanValue(fieldPageInfo, 'hasNextPage') };
  const content = optionalRecord(source.content);
  if (content) {
    const contentNodeId = bounded(stringValue(content, 'id'), maximumNodeIdBytes); if (contentNodeId) item.contentNodeId = contentNodeId;
    const number = integerValue(content, 'number'); if (number > 0) item.number = number;
    const url = safeURL(stringValue(content, 'url')); if (url) item.url = url;
    const title = bounded(stringValue(content, 'title'), maximumTitleBytes); if (title) item.title = title;
    const state = bounded(stringValue(content, 'state'), maximumStateBytes).toLowerCase(); if (state) item.state = state;
    const repository = optionalRecord(content.repository);
    const nameWithOwner = repository ? bounded(stringValue(repository, 'nameWithOwner'), maximumProjectRepositoryBytes) : '';
    if (nameWithOwner) item.repository = nameWithOwner;
  }
  for (const value of arrayValue(fieldValues, 'nodes')) {
    const fieldValue = projectItemFieldValue(value);
    if (fieldValue) item.fieldValues!.push(fieldValue);
  }
  return item;
}

/** Keep the value kinds the connector reads; others, such as labels, are left out. */
function projectItemFieldValue(node: unknown): ProjectItemFieldValue | undefined {
  if (node === null) return undefined;
  const source = record(node);
  const field = optionalRecord(source.field);
  const fieldId = field ? stringValue(field, 'id') : '';
  if (!field || fieldId === '') return undefined;
  const value: ProjectItemFieldValue = { fieldId: bounded(fieldId, maximumNodeIdBytes), fieldName: bounded(stringValue(field, 'name'), maximumProjectValueBytes), kind: '' };
  const assign = (key: keyof ProjectItemFieldValue, text: string) => { if (text) (value as unknown as Record<string, unknown>)[key] = text; };
  switch (stringValue(source, '__typename')) {
    case 'ProjectV2ItemFieldTextValue':
      value.kind = ProjectFieldKindText; assign('text', bounded(stringValue(source, 'text'), maximumProjectValueBytes)); break;
    case 'ProjectV2ItemFieldNumberValue': {
      value.kind = ProjectFieldKindNumber;
      const number = source.number;
      if (number != null) { if (typeof number !== 'number') throw new TypeError('invalid GitHub number'); value.number = number; }
      break;
    }
    case 'ProjectV2ItemFieldDateValue':
      value.kind = ProjectFieldKindDate; assign('date', bounded(stringValue(source, 'date'), maximumStateBytes)); break;
    case 'ProjectV2ItemFieldSingleSelectValue':
      value.kind = ProjectFieldKindSingleSelect;
      assign('singleSelectOptionName', bounded(stringValue(source, 'name'), maximumProjectValueBytes));
      assign('singleSelectOptionId', bounded(stringValue(source, 'optionId'), maximumNodeIdBytes));
      break;
    case 'ProjectV2ItemFieldIterationValue':
      value.kind = ProjectFieldKindIteration;
      assign('iterationTitle', bounded(stringValue(source, 'title'), maximumProjectValueBytes));
      assign('iterationId', bounded(stringValue(source, 'iterationId'), maximumNodeIdBytes));
      assign('iterationStartDate', bounded(stringValue(source, 'startDate'), maximumStateBytes));
      break;
    default: return undefined;
  }
  return value;
}

function projectItemContentType(itemType: string): string {
  switch (itemType) {
    case 'ISSUE': return ProjectItemContentTypeIssue;
    case 'PULL_REQUEST': return ProjectItemContentTypePullRequest;
    case 'DRAFT_ISSUE': return ProjectItemContentTypeDraftIssue;
    case 'REDACTED': return ProjectItemContentTypeRedacted;
    // A content type GitHub adds later stays readable.
    default: return bounded(itemType, maximumStateBytes).toLowerCase();
  }
}

// These decoders follow Go encoding/json: null reads as the zero value and a wrong JSON type is an error.
function optionalRecord(value: unknown): Record<string, unknown> | undefined { return value == null ? undefined : record(value); }
function optionalString(source: Record<string, unknown> | undefined, key: string): string { return source ? stringValue(source, key) : ''; }
function stringValue(source: Record<string, unknown>, key: string): string {
  const value = source[key];
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError(`invalid GitHub ${key}`);
  return value;
}
function booleanValue(source: Record<string, unknown>, key: string): boolean {
  const value = source[key];
  if (value == null) return false;
  if (typeof value !== 'boolean') throw new TypeError(`invalid GitHub ${key}`);
  return value;
}
function integerValue(source: Record<string, unknown>, key: string): number {
  const value = source[key];
  if (value == null) return 0;
  if (!Number.isSafeInteger(value)) throw new TypeError(`invalid GitHub ${key}`);
  return value as number;
}
function arrayValue(source: Record<string, unknown>, key: string): unknown[] {
  const value = source[key];
  if (value == null) return [];
  if (!Array.isArray(value)) throw new TypeError(`invalid GitHub ${key}`);
  return value;
}
function isSingleLineText(value: string): boolean { return isWellFormedText(value) && !/\p{Cc}/u.test(value); }
// In Unicode mode a surrogate class matches only an unpaired surrogate, which is not valid UTF-8.
function isWellFormedText(value: string): boolean { return !/\p{Cs}/u.test(value); }
