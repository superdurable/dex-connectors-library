// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, type Call, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import type { MeisterTaskClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';

abstract class ResourceQuery<Input, Output> implements Query<Input, Output> {
  constructor(private readonly client: MeisterTaskClient, private readonly contract: QueryDefinition,
    private readonly empty: () => Output, private readonly branch: 'found' | 'listed') {}

  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition { return this.contract; }

  abstract invoke(call: Call, input: Input): Promise<QueryAttempt<Output>>;

  protected async read(call: Call, path: string, decode: (value: unknown) => Output): Promise<QueryAttempt<Output>> {
    if (!path) return this.terminal('defect', 'VALIDATION', 'MeisterTask query input is invalid');
    const exchange = await this.client.getPath(call, path);
    if (exchange.error === 'credential') return this.terminal('defect', 'AUTHENTICATION', 'MeisterTask credentials are unavailable');
    if (exchange.error === 'request') return this.retry('TRANSPORT', 'MeisterTask request failed');
    if (exchange.status === 429) return this.retry('RATE_LIMIT', 'MeisterTask rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return this.retry('AVAILABILITY', 'MeisterTask is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status === 404 && this.branch === 'found') return this.terminal('notFound', 'NOT_FOUND', 'MeisterTask did not expose the resource');
    if (exchange.status !== 200) return this.terminal('providerRejected', 'PROVIDER_REJECTION', 'MeisterTask rejected the request');
    if (exchange.error === 'tooLarge') return this.terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'MeisterTask response exceeded the configured limit');
    if (exchange.error) return this.retry('TRANSPORT', 'MeisterTask response was interrupted');
    try {
      return newQueryBranch(this.branch, decode(decodeProviderJSON(exchange.body)));
    } catch {
      return this.terminal('invalidResponse', 'PROTOCOL', 'MeisterTask returned invalid metadata');
    }
  }

  private terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<Output> {
    return newQueryBranch(branch, this.empty(), {}, this.failure(kind, message));
  }

  private retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<Output> {
    return newQueryRetry(this.failure(kind, message), delay);
  }

  private failure(kind: Failure['kind'], message: string): Failure {
    return { provider: 'meistertask', operation: this.contract.operation.operationId, kind, message };
  }
}

function isResourceID(value: unknown): value is string {
  return typeof value === 'string' && /^[1-9][0-9]{0,9}$/.test(value) && Number(value) <= 2147483647;
}

function pagePath(path: string, page: number, items: number, status = '', statuses: readonly string[] = []): string {
  if (!path || !Number.isSafeInteger(page) || page < 0 || !Number.isInteger(items) || items < 0 || items > 100
    || (status !== '' && !statuses.includes(status))) return '';
  const params = new URLSearchParams();
  if (items) params.set('items', String(items));
  params.set('page', String(page || 1));
  if (status) params.set('status', status);
  return `${path}?${params}`;
}

function decodeList<Item>(value: unknown, decode: (entry: unknown) => Item, acceptsNull = false): Item[] {
  if (value === null && acceptsNull) return [];
  if (!Array.isArray(value)) throw new TypeError('MeisterTask returned a non-array list');
  return value.map(entry => decode(entry));
}

/** Decode provider JSON without rounding integer IDs or status codes. */
export function decodeProviderJSON(body: Uint8Array): unknown {
  return JSON.parse(Buffer.from(body).toString('utf8'), preserveIntegers) as unknown;
}

function preserveIntegers(_key: string, value: unknown, context?: { source?: string }): unknown {
  if (typeof value === 'number' && context?.source && /^-?\d+$/.test(context.source)) return BigInt(context.source);
  return value;
}

function metadata(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('MeisterTask returned a non-object resource');
  return value as Record<string, unknown>;
}

function resourceID(raw: Record<string, unknown>, key: string, requested = '', isTaskList = false): string {
  const value = raw[key];
  if (typeof value !== 'bigint' || value < 1n || value > (isTaskList ? 9223372036854775807n : 2147483647n)) {
    throw new TypeError('MeisterTask returned an invalid ID');
  }
  const id = String(value);
  if (requested && requested !== id) throw new TypeError('MeisterTask returned a different resource');
  return id;
}

function resourceName(raw: Record<string, unknown>): string {
  if (typeof raw.name !== 'string' || !raw.name) throw new TypeError('MeisterTask returned an invalid name');
  return raw.name;
}

function resourceStatus(raw: Record<string, unknown>, accepted: readonly number[] = []): string {
  const status = raw.status;
  if (typeof status !== 'bigint' || status < 0n || status > 9223372036854775807n
    || (accepted.length && !accepted.includes(Number(status)))) {
    throw new TypeError('MeisterTask returned an invalid status');
  }
  return String(status);
}

/** Validate the provider checklistitem metadata and expected identity. */
export function decodeChecklistItemSummary(value: unknown, requested = "", parent = ""): models.ChecklistItemSummary {
  const raw = metadata(value);
  return { id: resourceID(raw, "id", requested),
    checklistId: resourceID(raw, "checklist_id", parent),
    name: resourceName(raw),
    status: resourceStatus(raw, [1, 5]),
  };
}

/** Validate the provider checklist metadata and expected identity. */
export function decodeChecklistSummary(value: unknown, requested = "", parent = ""): models.ChecklistSummary {
  const raw = metadata(value);
  return { id: resourceID(raw, "id", requested),
    taskId: resourceID(raw, "task_id", parent),
    name: resourceName(raw),
  };
}

function decodeProjectLabelSummary(value: unknown, requested = "", parent = ""): models.ProjectLabelSummary {
  const raw = metadata(value);
  return { id: resourceID(raw, "id", requested),
    projectId: resourceID(raw, "project_id", parent),
    name: resourceName(raw),
  };
}

/** Verify tasklabel response metadata. */
export function decodeTaskLabelSummary(value: unknown, requested = "", parent = ""): models.TaskLabelSummary {
  const raw = metadata(value);
  return { id: resourceID(raw, "id", requested),
    taskId: resourceID(raw, "task_id", parent),
    labelId: resourceID(raw, "label_id"),
  };
}

/** Verify comment response metadata. */
export function decodeCommentSummary(value: unknown, requested = "", parent = ""): models.CommentSummary {
  const raw = metadata(value);
  return { id: resourceID(raw, "id", requested),
    taskId: resourceID(raw, "task_id", parent),
    personId: resourceID(raw, "person_id"),
  };
}

/** Validate the provider section metadata and expected identity. */
export function decodeSectionSummary(value: unknown, requested = "", parent = ""): models.SectionSummary {
  const raw = metadata(value);
  return { id: resourceID(raw, "id", requested),
    name: resourceName(raw),
    status: resourceStatus(raw, [1, 2]),
    projectId: resourceID(raw, "project_id", parent),
  };
}

/** Validate the provider project metadata and expected identity. */
export function decodeProjectSummary(value: unknown, requested = ""): models.ProjectSummary {
  const raw = metadata(value);
  return { id: resourceID(raw, "id", requested),
    name: resourceName(raw),
    status: resourceStatus(raw, [1, 4, 5]),
  };
}

/** Validate the provider task metadata and expected identity. */
export function decodeTaskSummary(value: unknown, requested = ""): models.TaskSummary {
  const raw = metadata(value);
  return { id: resourceID(raw, "id", requested, true),
    name: resourceName(raw),
    status: resourceStatus(raw),
  };
}

/** Lis MeisterTask t checklist items. */
export class ListChecklistItemsOperation extends ResourceQuery<models.ListChecklistItemsInput, models.ChecklistItemsPage> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.ListChecklistItemsDefinition, () => ({"items": [], "page": 0}), "listed");
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.ListChecklistItemsInput): Promise<QueryAttempt<models.ChecklistItemsPage>> {
    const identity = input.checklistId;
    const path = isResourceID(identity) ? `/checklists/${identity}/checklist_items` : "";
    const requestPath = pagePath(path, input.page, input.items);
    return this.read(call, requestPath, value => ({
      items: decodeList(value, entry => decodeChecklistItemSummary(entry, "", identity)),
      page: input.page || 1,
    }));
  }
}

/** Get MeisterTask checklist item. */
export class GetChecklistItemOperation extends ResourceQuery<models.GetChecklistItemInput, models.ChecklistItemSummary> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.GetChecklistItemDefinition, () => ({"id": "", "checklistId": "", "name": "", "status": ""}), "found");
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.GetChecklistItemInput): Promise<QueryAttempt<models.ChecklistItemSummary>> {
    const identity = input.checklistItemId;
    const path = isResourceID(identity) ? `/checklist_items/${identity}` : "";
    return this.read(call, path, value => decodeChecklistItemSummary(value, identity));
  }
}

/** Lis MeisterTask t task checklists. */
export class ListTaskChecklistsOperation extends ResourceQuery<models.ListTaskChecklistsInput, models.TaskChecklistsPage> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.ListTaskChecklistsDefinition, () => ({"checklists": [], "page": 0}), "listed");
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.ListTaskChecklistsInput): Promise<QueryAttempt<models.TaskChecklistsPage>> {
    const identity = input.taskId;
    const path = isResourceID(identity) ? `/tasks/${identity}/checklists` : "";
    const requestPath = pagePath(path, input.page, input.items);
    return this.read(call, requestPath, value => ({
      checklists: decodeList(value, entry => decodeChecklistSummary(entry, "", identity)),
      page: input.page || 1,
    }));
  }
}

/** Get MeisterTask checklist. */
export class GetChecklistOperation extends ResourceQuery<models.GetChecklistInput, models.ChecklistSummary> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.GetChecklistDefinition, () => ({"id": "", "taskId": "", "name": ""}), "found");
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.GetChecklistInput): Promise<QueryAttempt<models.ChecklistSummary>> {
    const identity = input.checklistId;
    const path = isResourceID(identity) ? `/checklists/${identity}` : "";
    return this.read(call, path, value => decodeChecklistSummary(value, identity));
  }
}

/** Lis MeisterTask t project labels. */
export class ListProjectLabelsOperation extends ResourceQuery<models.ListProjectLabelsInput, models.ProjectLabels> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.ListProjectLabelsDefinition, () => ({"labels": [], "projectId": ""}), "listed");
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.ListProjectLabelsInput): Promise<QueryAttempt<models.ProjectLabels>> {
    const identity = input.projectId;
    const path = isResourceID(identity) ? `/projects/${identity}/labels` : "";
    return this.read(call, path, value => ({
      labels: decodeList(value, entry => decodeProjectLabelSummary(entry, "", identity)),
      projectId: identity,
    }));
  }
}

/** Lis MeisterTask t task labels. */
export class ListTaskLabelsOperation extends ResourceQuery<models.ListTaskLabelsInput, models.TaskLabels> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.ListTaskLabelsDefinition, () => ({"labels": [], "taskId": ""}), "listed");
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.ListTaskLabelsInput): Promise<QueryAttempt<models.TaskLabels>> {
    const identity = input.taskId;
    const path = isResourceID(identity) ? `/tasks/${identity}/task_labels` : "";
    return this.read(call, path, value => ({
      labels: decodeList(value, entry => decodeTaskLabelSummary(entry, "", identity)),
      taskId: identity,
    }));
  }
}

/** Lis MeisterTask t comments. */
export class ListCommentsOperation extends ResourceQuery<models.ListCommentsInput, models.CommentsPage> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.ListCommentsDefinition, () => ({"comments": [], "page": 0}), "listed");
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.ListCommentsInput): Promise<QueryAttempt<models.CommentsPage>> {
    const identity = input.taskId;
    const path = isResourceID(identity) ? `/tasks/${identity}/comments` : "";
    const requestPath = pagePath(path, input.page, input.items);
    return this.read(call, requestPath, value => ({
      comments: decodeList(value, entry => decodeCommentSummary(entry, "", identity)),
      page: input.page || 1,
    }));
  }
}

/** Get MeisterTask comment. */
export class GetCommentOperation extends ResourceQuery<models.GetCommentInput, models.CommentSummary> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.GetCommentDefinition, () => ({"id": "", "taskId": "", "personId": ""}), "found");
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.GetCommentInput): Promise<QueryAttempt<models.CommentSummary>> {
    const identity = input.commentId;
    const path = isResourceID(identity) ? `/comments/${identity}` : "";
    return this.read(call, path, value => decodeCommentSummary(value, identity));
  }
}

/** Lis MeisterTask t sections. */
export class ListSectionsOperation extends ResourceQuery<models.ListSectionsInput, models.SectionsPage> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.ListSectionsDefinition, () => ({"sections": [], "page": 0}), "listed");
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.ListSectionsInput): Promise<QueryAttempt<models.SectionsPage>> {
    const path = "/sections";
    const requestPath = pagePath(path, input.page, input.items, input.status, ["active", "trashed", "all"]);
    return this.read(call, requestPath, value => ({
      sections: decodeList(value, decodeSectionSummary),
      page: input.page || 1,
    }));
  }
}

/** Get MeisterTask section. */
export class GetSectionOperation extends ResourceQuery<models.GetSectionInput, models.SectionSummary> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.GetSectionDefinition, () => ({"id": "", "name": "", "status": "", "projectId": ""}), "found");
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.GetSectionInput): Promise<QueryAttempt<models.SectionSummary>> {
    const identity = input.sectionId;
    const path = isResourceID(identity) ? `/sections/${identity}` : "";
    return this.read(call, path, value => decodeSectionSummary(value, identity));
  }
}

/** Lis MeisterTask t projects. */
export class ListProjectsOperation extends ResourceQuery<models.ListProjectsInput, models.ProjectsPage> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.ListProjectsDefinition, () => ({"projects": [], "page": 0}), "listed");
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.ListProjectsInput): Promise<QueryAttempt<models.ProjectsPage>> {
    const path = "/projects";
    const requestPath = pagePath(path, input.page, input.items, input.status, ["active", "archived", "all"]);
    return this.read(call, requestPath, value => ({
      projects: decodeList(value, decodeProjectSummary),
      page: input.page || 1,
    }));
  }
}

/** Get MeisterTask project. */
export class GetProjectOperation extends ResourceQuery<models.GetProjectInput, models.ProjectSummary> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.GetProjectDefinition, () => ({"id": "", "name": "", "status": ""}), "found");
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.GetProjectInput): Promise<QueryAttempt<models.ProjectSummary>> {
    const identity = input.projectId;
    const path = isResourceID(identity) ? `/projects/${identity}` : "";
    return this.read(call, path, value => decodeProjectSummary(value, identity));
  }
}

/** Lis MeisterTask t tasks. */
export class ListTasksOperation extends ResourceQuery<models.ListTasksInput, models.TasksPage> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.ListTasksDefinition, () => ({"tasks": [], "page": 0}), "listed");
  }

  /** Validate input and read bounded provider metadata. */
  invoke(call: Call, input: models.ListTasksInput): Promise<QueryAttempt<models.TasksPage>> {
    const path = "/tasks";
    const requestPath = pagePath(path, input.page, input.items, input.status, ["open", "completed", "completed_archived", "trashed"]);
    return this.read(call, requestPath, value => ({
      tasks: decodeList(value, decodeTaskSummary, true),
      page: input.page || 1,
    }));
  }
}
