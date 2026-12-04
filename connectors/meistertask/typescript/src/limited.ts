// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { definitionMaxSends, newMutationBranch, newMutationUncertain, type Call, type Failure,
  type MutationAttempt, type ReceiptDraft } from '@superdurable/connectors-sdk';
import { isHeaderSafeCredential } from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import type { MeisterTaskClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { isDefiniteRefusal, isValidID, SafeMutation } from './mutations.js';
import { decodeChecklistItemSummary, decodeChecklistSummary, decodeCommentSummary, decodeProjectSummary,
  decodeProviderJSON, decodeSectionSummary, decodeTaskLabelSummary, decodeTaskSummary } from './queries.js';

type Payload = Record<string, string | number>;

abstract class LimitedMutation<Input, Output extends { id: string }> extends SafeMutation<Input, Output> {
  protected async create(
    call: Call, path: string, payload: Payload, readbackPrefix: string,
    decode: (value: unknown, identity: string) => Output, matches: (value: Output) => boolean,
  ): Promise<MutationAttempt<Output>> {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
    catch { return this.terminal('defect', 'LOCAL_DEFECT', 'MeisterTask dispatch fence is unavailable'); }
    const decision = await fence.decide();
    if (decision.kind === 'failClosed') return this.retry('AVAILABILITY', 'MeisterTask dispatch checkpoint is unavailable');
    const providerID = decision.marker?.providerId;
    const atCap = decision.kind === 'readBackRequired';
    if (providerID) return this.readBack(call, path, readbackPrefix, providerID, atCap, decode, matches);
    if (atCap) return this.uncertain('TRANSPORT', 'An earlier MeisterTask write may have succeeded');
    const prior = decision.priorSendUpperBound ?? 0;
    const canResend = prior + 1 < maxSends;
    const token = await this.client.resolveToken(call);
    if (!token) {
      if (prior) return this.uncertain('AUTHENTICATION', 'An earlier write may have succeeded');
      try { await fence.recordNotSent(); }
      catch { return this.retry('AVAILABILITY', 'MeisterTask credential checkpoint is unavailable'); }
      return this.terminal('defect', 'AUTHENTICATION', 'MeisterTask credentials are unavailable');
    }
    if (!isHeaderSafeCredential(token.reveal())) return this.terminal('defect', 'AUTHENTICATION', 'MeisterTask credentials are invalid');
    let response: Awaited<ReturnType<MeisterTaskClient['request']>>;
    try { response = await fence.dispatch(signal => this.client.request(call, 'POST', path, payload, token, signal)); }
    catch (error) {
      if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError) {
        return this.retry('TRANSPORT', 'MeisterTask dispatch was deferred');
      }
      return this.retryOrUncertain(canResend, 'TRANSPORT');
    }
    if (response.error === 'request') {
      if (response.isProvablyNotSent) {
        try { await fence.recordCanResend(); }
        catch { return this.retryOrUncertain(canResend, 'TRANSPORT'); }
        return this.retry('TRANSPORT', 'MeisterTask was unreachable before sending');
      }
      return this.retryOrUncertain(canResend, 'TRANSPORT');
    }
    if (response.status === 429 || response.status === 503) {
      try { await fence.recordCanResend(); }
      catch { return this.retry('AVAILABILITY', 'MeisterTask resend checkpoint is unavailable'); }
      return this.retry(response.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'MeisterTask did not process the write', response.retryAfterMs);
    }
    if (response.status === 408 || response.status >= 500) return this.retryOrUncertain(canResend, 'AVAILABILITY', response.retryAfterMs);
    if (response.status < 200 || response.status >= 300) {
      if (!response.error && isDefiniteRefusal(response.status, response.body)) {
        if (prior) return this.uncertain('TRANSPORT', 'An earlier MeisterTask write may have succeeded');
        try { await fence.recordCanResend(); }
        catch { return this.retry('TRANSPORT', 'MeisterTask refusal checkpoint is unavailable'); }
        return this.terminal('providerRejected', 'PROVIDER_REJECTION', 'MeisterTask rejected the request');
      }
      return this.retryOrUncertain(canResend, 'TRANSPORT', response.retryAfterMs);
    }
    if (response.error) return this.retryOrUncertain(canResend, 'TRANSPORT');
    let value: Output;
    try {
      value = decode(decodeProviderJSON(response.body), '');
      if (!matches(value)) throw new TypeError('MeisterTask returned different resource metadata');
    } catch { return this.retryOrUncertain(canResend, 'PROTOCOL'); }
    try { await fence.recordProviderId(value.id); }
    catch { return this.uncertain('LOCAL_DEFECT', 'MeisterTask provider ID could not be checkpointed'); }
    return newMutationBranch(this.branch, value);
  }

  private async readBack(
    call: Call, path: string, prefix: string, providerID: string, atCap: boolean,
    decode: (value: unknown, identity: string) => Output, matches: (value: Output) => boolean,
  ): Promise<MutationAttempt<Output>> {
    const response = await this.client.getPath(call, prefix ? prefix + encodeURIComponent(providerID) : path);
    if (response.status === 200 && !response.error) {
      try {
        const raw = decodeProviderJSON(response.body);
        const value = prefix ? decode(raw, providerID) : findAttachment(raw, providerID, decode, matches);
        return newMutationBranch(this.branch, value, { providerObjectId: providerID });
      } catch { /* No confirmation of the checkpointed ID. */ }
    }
    if (atCap) return this.uncertain('TRANSPORT', 'MeisterTask read-back did not confirm the write',
      prefix ? { providerObjectId: providerID } : {});
    return this.retry(prefix ? 'TRANSPORT' : 'AVAILABILITY', 'MeisterTask read-back is unavailable', response.retryAfterMs);
  }

  private retryOrUncertain(canResend: boolean, kind: Failure['kind'], delay = 0): MutationAttempt<Output> {
    const message = 'MeisterTask write outcome is unknown';
    return canResend ? this.retry(kind, message, delay) : this.uncertain(kind, message);
  }

  private uncertain(kind: Failure['kind'], message: string, receipt: ReceiptDraft = {}): MutationAttempt<Output> {
    return newMutationUncertain(this.empty(), this.failure(kind, message), receipt);
  }
}

function findAttachment<Output>(
  raw: unknown, identity: string, decode: (value: unknown, id: string) => Output, matches: (value: Output) => boolean,
): Output {
  if (Array.isArray(raw)) {
    for (const entry of raw) {
      try {
        const value = decode(entry, identity);
        if (matches(value)) return value;
      } catch { /* Continue searching for the checkpointed attachment. */ }
    }
  }
  throw new TypeError('MeisterTask did not return the expected attachment');
}

function isValidText(value: string, size: number): boolean {
  return typeof value === 'string' && Boolean(value.trim()) && Buffer.byteLength(value) <= size;
}

/** Create a MeisterTask checklistitem. */
export class CreateChecklistItemOperation extends LimitedMutation<models.CreateChecklistItemInput, models.ChecklistItemSummary> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.CreateChecklistItemDefinition, () => ({"id": "", "checklistId": "", "name": "", "status": ""}), 'created');
  }

  /** Validate input and dispatch the bounded write. */
  async invoke(call: Call, input: models.CreateChecklistItemInput): Promise<MutationAttempt<models.ChecklistItemSummary>> {
    const identity = input.checklistId;
    if (typeof identity !== 'string' || !isValidID(identity)) return this.defect();
    if (!isValidText(input.name, 255)) return this.defect();
    const payload: Payload = { name: input.name };
    return this.create(call, `/checklists/${identity}/checklist_items`, payload, "/checklist_items/",
      decodeChecklistItemSummary, value => value.name === input.name && value.checklistId === identity);
  }
}

/** Create a MeisterTask checklist. */
export class CreateTaskChecklistOperation extends LimitedMutation<models.CreateTaskChecklistInput, models.ChecklistSummary> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.CreateTaskChecklistDefinition, () => ({"id": "", "taskId": "", "name": ""}), 'created');
  }

  /** Validate input and dispatch the bounded write. */
  async invoke(call: Call, input: models.CreateTaskChecklistInput): Promise<MutationAttempt<models.ChecklistSummary>> {
    const identity = input.taskId;
    if (typeof identity !== 'string' || !isValidID(identity)) return this.defect();
    if (!isValidText(input.name, 255)) return this.defect();
    const payload: Payload = { name: input.name };
    return this.create(call, `/tasks/${identity}/checklists`, payload, "/checklists/",
      decodeChecklistSummary, value => value.name === input.name && value.taskId === identity);
  }
}

/** Attach a label to a MeisterTask task. */
export class AddTaskLabelOperation extends LimitedMutation<models.AddTaskLabelInput, models.TaskLabelSummary> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.AddTaskLabelDefinition, () => ({"id": "", "taskId": "", "labelId": ""}), 'added');
  }

  /** Validate input and dispatch the bounded write. */
  async invoke(call: Call, input: models.AddTaskLabelInput): Promise<MutationAttempt<models.TaskLabelSummary>> {
    const identity = input.taskId;
    if (typeof identity !== 'string' || !isValidID(identity)) return this.defect();
    if (typeof input.labelId !== 'string' || !isValidID(input.labelId)) return this.defect();
    const payload: Payload = { label_id: Number(input.labelId) };
    return this.create(call, `/tasks/${identity}/task_labels`, payload, "",
      decodeTaskLabelSummary, value => value.taskId === identity && value.labelId === input.labelId);
  }
}

/** Create a MeisterTask comment. */
export class CreateCommentOperation extends LimitedMutation<models.CreateCommentInput, models.CommentSummary> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.CreateCommentDefinition, () => ({"id": "", "taskId": "", "personId": ""}), 'created');
  }

  /** Validate input and dispatch the bounded write. */
  async invoke(call: Call, input: models.CreateCommentInput): Promise<MutationAttempt<models.CommentSummary>> {
    const identity = input.taskId;
    if (typeof identity !== 'string' || !isValidID(identity)) return this.defect();
    if (!isValidText(input.text, 65536)) return this.defect();
    const payload: Payload = { text: input.text };
    return this.create(call, `/tasks/${identity}/comments`, payload, "/comments/",
      decodeCommentSummary, value => value.taskId === identity);
  }
}

/** Create a MeisterTask section. */
export class CreateSectionOperation extends LimitedMutation<models.CreateSectionInput, models.SectionSummary> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.CreateSectionDefinition, () => ({"id": "", "name": "", "status": "", "projectId": ""}), 'created');
  }

  /** Validate input and dispatch the bounded write. */
  async invoke(call: Call, input: models.CreateSectionInput): Promise<MutationAttempt<models.SectionSummary>> {
    const identity = input.projectId;
    if (typeof identity !== 'string' || !isValidID(identity)) return this.defect();
    if (!isValidText(input.name, 255)) return this.defect();
    const payload: Payload = { name: input.name };
    return this.create(call, `/projects/${identity}/sections`, payload, "/sections/",
      decodeSectionSummary, value => value.name === input.name && value.projectId === identity);
  }
}

/** Create a MeisterTask project. */
export class CreateProjectOperation extends LimitedMutation<models.CreateProjectInput, models.ProjectSummary> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.CreateProjectDefinition, () => ({"id": "", "name": "", "status": ""}), 'created');
  }

  /** Validate input and dispatch the bounded write. */
  async invoke(call: Call, input: models.CreateProjectInput): Promise<MutationAttempt<models.ProjectSummary>> {
    if (!isValidText(input.name, 255)) return this.defect();
    const payload: Payload = { name: input.name };
    if (typeof input.notes !== 'string' || Buffer.byteLength(input.notes) > 65536) return this.defect();
    if (input.notes) payload.notes = input.notes;
    return this.create(call, "/projects", payload, "/projects/",
      decodeProjectSummary, value => value.name === input.name);
  }
}

/** Create a MeisterTask task. */
export class CreateTaskOperation extends LimitedMutation<models.CreateTaskInput, models.TaskSummary> {
  /** Bind the provider client. */
  constructor(client: MeisterTaskClient) {
    super(client, definitions.CreateTaskDefinition, () => ({"id": "", "name": "", "status": ""}), 'created');
  }

  /** Validate input and dispatch the bounded write. */
  async invoke(call: Call, input: models.CreateTaskInput): Promise<MutationAttempt<models.TaskSummary>> {
    const identity = input.sectionId;
    if (typeof identity !== 'string' || !isValidID(identity)) return this.defect();
    if (!isValidText(input.name, 255)) return this.defect();
    const payload: Payload = { name: input.name };
    if (typeof input.notes !== 'string' || Buffer.byteLength(input.notes) > 65536) return this.defect();
    if (input.notes) payload.notes = input.notes;
    return this.create(call, `/sections/${identity}/tasks`, payload, "/tasks/",
      decodeTaskSummary, value => value.name === input.name);
  }
}
