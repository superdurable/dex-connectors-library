// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newMutationBranch, newMutationRetry, type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition } from '@superdurable/connectors-sdk';
import type { MeisterTaskClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { decodeChecklistItemSummary, decodeChecklistSummary, decodeProjectSummary, decodeProviderJSON,
  decodeSectionSummary, decodeTaskSummary } from './queries.js';

type Payload = Record<string, string | number>;
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** Shared connector identity and outcome classification for repeat-safe mutations. */
export abstract class SafeMutation<Input, Output> implements Mutation<Input, Output> {
  constructor(protected readonly client: MeisterTaskClient, protected readonly contract: MutationDefinition,
    protected readonly empty: () => Output, protected readonly branch: string) {}

  /** Return the manifest-generated Mutation definition. */
  definition(): MutationDefinition { return this.contract; }
  /** Preserve the stable Dex call identity across retries. */
  idempotencyKey(callID: string, input: Input): string {
    void input;
    return callID;
  }
  abstract invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;

  protected async write(call: Call, path: string, decode: (body: Uint8Array) => Output, payload?: Payload): Promise<MutationAttempt<Output>> {
    const method = payload === undefined ? 'DELETE' : 'PUT';
    const response = await this.client.request(call, method, path, payload);
    if (response.error === 'credential') return this.terminal('defect', 'AUTHENTICATION', 'MeisterTask credentials are unavailable');
    if (response.error === 'request') return this.retry('TRANSPORT', 'MeisterTask request failed');
    if (response.status === 429) return this.retry('RATE_LIMIT', 'MeisterTask rate limited the request', response.retryAfterMs);
    if (response.status === 408 || response.status >= 500) return this.retry('AVAILABILITY', 'MeisterTask is temporarily unavailable', response.retryAfterMs);
    if (response.status !== 200 && !(method === 'DELETE' && response.status === 204)) {
      if (isDefiniteRefusal(response.status, response.body)) {
        if (response.status === 404) return this.terminal('notFound', 'NOT_FOUND', 'MeisterTask did not expose the resource');
        return this.terminal('providerRejected', 'PROVIDER_REJECTION', 'MeisterTask rejected the request');
      }
      return this.retry('TRANSPORT', 'MeisterTask write outcome is unknown', response.retryAfterMs);
    }
    if (response.error === 'tooLarge') return method === 'PUT'
      ? this.retry('RESPONSE_TOO_LARGE', 'MeisterTask response exceeded the configured limit')
      : this.retry('TRANSPORT', 'MeisterTask response was interrupted');
    if (response.error) return this.retry('TRANSPORT', 'MeisterTask response was interrupted');
    try { return newMutationBranch(this.branch, decode(response.body)); }
    catch { return this.retry('PROTOCOL', 'MeisterTask write response did not confirm the result'); }
  }

  protected defect(): MutationAttempt<Output> { return this.terminal('defect', 'VALIDATION', 'MeisterTask mutation input is invalid'); }
  protected terminal(branch: string, kind: Failure['kind'], message: string): MutationAttempt<Output> {
    return newMutationBranch(branch, this.empty(), {}, this.failure(kind, message));
  }
  protected retry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }
  protected failure(kind: Failure['kind'], message: string): Failure {
    return { provider: 'meistertask', operation: this.contract.operation.operationId, kind, message };
  }
}

/** Confirm explicit rejection in an eligible provider response. */
export function isDefiniteRefusal(status: number, body: Uint8Array): boolean {
  if (!refusalStatuses.has(status)) return false;
  let parsed: unknown;
  try { parsed = JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return false; }
  if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return false;
  const envelope = parsed as Record<string, unknown>;
  if (envelope.success === true || envelope.accepted === true) return false;
  if (['id', 'content', 'data'].some(key => envelope[key] != null && !isEmptyObject(envelope[key]))) return false;
  return ['error', 'errors', 'message'].some(key => {
    const value = envelope[key];
    return value != null && value !== '' && !(Array.isArray(value) && !value.length) && !isEmptyObject(value);
  });
}

function isEmptyObject(value: unknown): boolean {
  return value != null && typeof value === 'object' && !Array.isArray(value) && !Object.keys(value).length;
}

/** Validate a decimal MeisterTask resource identifier. */
export function isValidID(value: string | number): boolean {
  return /^[1-9][0-9]{0,9}$/.test(String(value)) && Number(value) <= 2147483647;
}

function isValidDue(value: string): boolean {
  const match = /^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))$/.exec(value);
  if (!match) return false;
  const year = Number(match[1]), month = Number(match[2]), day = Number(match[3]);
  const date = new Date(0);
  date.setUTCFullYear(year, month - 1, day);
  return date.getUTCFullYear() === year && date.getUTCMonth() === month - 1 && date.getUTCDate() === day
    && Number(match[4]) < 24 && Number(match[5]) < 60 && Number(match[6]) < 60
    && Number(match[7] ?? 0) <= 24 && Number(match[8] ?? 0) <= 60;
}

/** Update a MeisterTask checklistitem. */
export class UpdateChecklistItemOperation extends SafeMutation<models.UpdateChecklistItemInput, models.ChecklistItemSummary> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.UpdateChecklistItemDefinition, () => ({"id": "", "name": "", "status": "", "checklistId": ""}), 'updated');
  }

  /** Validate input and send an idempotent write. */
  async invoke(call: Call, input: models.UpdateChecklistItemInput): Promise<MutationAttempt<models.ChecklistItemSummary>> {
    const identity = input.checklistItemId;
    if (typeof identity !== 'string' || !isValidID(identity)) return this.defect();
    const payload: Payload = {};
    if (input.name != null) {
      if (typeof input.name !== 'string' || !input.name.trim()) return this.defect();
      payload.name = input.name;
    }
    if (input.status != null) {
      if (![1, 5].includes(input.status)) return this.defect();
      payload.status = input.status;
    }
    if (!Object.keys(payload).length) return this.defect();
    return this.write(call, `/checklist_items/${identity}`, body => decodeChecklistItemSummary(decodeProviderJSON(body), identity), payload);
  }
}

/** Remove a MeisterTask checklistitem. */
export class DeleteChecklistItemOperation extends SafeMutation<models.DeleteChecklistItemInput, models.DeletedChecklistItem> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.DeleteChecklistItemDefinition, () => ({"checklistItemId": ""}), 'deleted');
  }

  /** Validate input and send an idempotent write. */
  async invoke(call: Call, input: models.DeleteChecklistItemInput): Promise<MutationAttempt<models.DeletedChecklistItem>> {
    const identity = input.checklistItemId;
    if (typeof identity !== 'string' || !isValidID(identity)) return this.defect();
    return this.write(call, `/checklist_items/${identity}`, () => ({ checklistItemId: identity }));
  }
}

/** Update a MeisterTask checklist. */
export class UpdateChecklistOperation extends SafeMutation<models.UpdateChecklistInput, models.ChecklistSummary> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.UpdateChecklistDefinition, () => ({"id": "", "name": "", "taskId": ""}), 'updated');
  }

  /** Validate input and send an idempotent write. */
  async invoke(call: Call, input: models.UpdateChecklistInput): Promise<MutationAttempt<models.ChecklistSummary>> {
    const identity = input.checklistId;
    if (typeof identity !== 'string' || !isValidID(identity)) return this.defect();
    const payload: Payload = {};
    if (input.name != null) {
      if (typeof input.name !== 'string' || !input.name.trim()) return this.defect();
      payload.name = input.name;
    }
    if (!Object.keys(payload).length) return this.defect();
    return this.write(call, `/checklists/${identity}`, body => decodeChecklistSummary(decodeProviderJSON(body), identity), payload);
  }
}

/** Remove a MeisterTask checklist. */
export class DeleteChecklistOperation extends SafeMutation<models.DeleteChecklistInput, models.DeletedChecklist> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.DeleteChecklistDefinition, () => ({"checklistId": ""}), 'deleted');
  }

  /** Validate input and send an idempotent write. */
  async invoke(call: Call, input: models.DeleteChecklistInput): Promise<MutationAttempt<models.DeletedChecklist>> {
    const identity = input.checklistId;
    if (typeof identity !== 'string' || !isValidID(identity)) return this.defect();
    return this.write(call, `/checklists/${identity}`, () => ({ checklistId: identity }));
  }
}

/** Remove a MeisterTask tasklabel. */
export class RemoveTaskLabelOperation extends SafeMutation<models.RemoveTaskLabelInput, models.RemovedTaskLabel> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.RemoveTaskLabelDefinition, () => ({"taskLabelId": ""}), 'removed');
  }

  /** Validate input and send an idempotent write. */
  async invoke(call: Call, input: models.RemoveTaskLabelInput): Promise<MutationAttempt<models.RemovedTaskLabel>> {
    const identity = input.taskLabelId;
    if (typeof identity !== 'string' || !isValidID(identity)) return this.defect();
    return this.write(call, `/task_labels/${identity}`, () => ({ taskLabelId: identity }));
  }
}

/** Remove a MeisterTask comment. */
export class DeleteCommentOperation extends SafeMutation<models.DeleteCommentInput, models.DeletedComment> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.DeleteCommentDefinition, () => ({"commentId": ""}), 'deleted');
  }

  /** Validate input and send an idempotent write. */
  async invoke(call: Call, input: models.DeleteCommentInput): Promise<MutationAttempt<models.DeletedComment>> {
    const identity = input.commentId;
    if (typeof identity !== 'string' || !isValidID(identity)) return this.defect();
    return this.write(call, `/comments/${identity}`, () => ({ commentId: identity }));
  }
}

/** Update a MeisterTask section. */
export class UpdateSectionOperation extends SafeMutation<models.UpdateSectionInput, models.SectionSummary> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.UpdateSectionDefinition, () => ({"id": "", "name": "", "status": "", "projectId": ""}), 'updated');
  }

  /** Validate input and send an idempotent write. */
  async invoke(call: Call, input: models.UpdateSectionInput): Promise<MutationAttempt<models.SectionSummary>> {
    const identity = input.sectionId;
    if (typeof identity !== 'string' || !isValidID(identity)) return this.defect();
    const payload: Payload = {};
    if (input.name != null) {
      if (typeof input.name !== 'string' || !input.name.trim()) return this.defect();
      payload.name = input.name;
    }
    if (input.status != null) {
      if (![1, 2].includes(input.status)) return this.defect();
      payload.status = input.status;
    }
    if (!Object.keys(payload).length) return this.defect();
    return this.write(call, `/sections/${identity}`, body => decodeSectionSummary(decodeProviderJSON(body), identity), payload);
  }
}

/** Update a MeisterTask project. */
export class UpdateProjectOperation extends SafeMutation<models.UpdateProjectInput, models.ProjectSummary> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.UpdateProjectDefinition, () => ({"id": "", "name": "", "status": ""}), 'updated');
  }

  /** Validate input and send an idempotent write. */
  async invoke(call: Call, input: models.UpdateProjectInput): Promise<MutationAttempt<models.ProjectSummary>> {
    const identity = input.projectId;
    if (typeof identity !== 'string' || !isValidID(identity)) return this.defect();
    const payload: Payload = {};
    if (input.name != null) {
      if (typeof input.name !== 'string' || !input.name.trim()) return this.defect();
      payload.name = input.name;
    }
    if (input.notes != null) {
      if (typeof input.notes !== 'string') return this.defect();
      payload.notes = input.notes;
    }
    if (input.status != null) {
      if (![1, 4, 5].includes(input.status)) return this.defect();
      payload.status = input.status;
    }
    if (!Object.keys(payload).length) return this.defect();
    return this.write(call, `/projects/${identity}`, body => decodeProjectSummary(decodeProviderJSON(body), identity), payload);
  }
}

/** Update a MeisterTask task. */
export class UpdateTaskOperation extends SafeMutation<models.UpdateTaskInput, models.TaskSummary> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.UpdateTaskDefinition, () => ({"id": "", "name": "", "status": ""}), 'updated');
  }

  /** Validate input and send an idempotent write. */
  async invoke(call: Call, input: models.UpdateTaskInput): Promise<MutationAttempt<models.TaskSummary>> {
    const identity = input.taskId;
    if (typeof identity !== 'string' || !isValidID(identity)) return this.defect();
    const payload: Payload = {};
    if (input.name != null) {
      if (typeof input.name !== 'string' || !input.name.trim()) return this.defect();
      payload.name = input.name;
    }
    if (input.notes != null) {
      if (typeof input.notes !== 'string') return this.defect();
      payload.notes = input.notes;
    }
    if (input.status != null) {
      if (![1, 2, 8, 18].includes(input.status)) return this.defect();
      payload.status = input.status;
    }
    if (input.assignedToId != null) {
      if (typeof input.assignedToId !== 'number' || !isValidID(input.assignedToId)) return this.defect();
      payload.assigned_to_id = input.assignedToId;
    }
    if (input.sectionId != null) {
      if (typeof input.sectionId !== 'number' || !isValidID(input.sectionId)) return this.defect();
      payload.section_id = input.sectionId;
    }
    if (input.due != null) {
      if (typeof input.due !== 'string' || !isValidDue(input.due)) return this.defect();
      payload.due = input.due;
    }
    if (!Object.keys(payload).length) return this.defect();
    return this.write(call, `/tasks/${identity}`, body => decodeTaskSummary(decodeProviderJSON(body), identity), payload);
  }
}
