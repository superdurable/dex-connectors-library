// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newMutationBranch, newMutationRetry, type Call, type Failure, type MutationAttempt, type MutationDefinition, type ReceiptDraft } from '@superdurable/connectors-sdk';
import * as definitions from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';
import type * as models from './generated/models.js';
import { decodeOpportunity, isValidOpportunityID, type Exchange, type LeverClient } from './client.js';
import { id, interview, isValidEmail, isValidPostingState, object, positiveInteger, posting, user, withQuery } from './queries.js';

/** Shared by the Lever write operations. @internal */
export abstract class LeverMutation<Input, Output> {
  constructor(
    protected readonly client: LeverClient, private readonly contract: MutationDefinition, protected readonly empty: Output,
  ) {}

  /** Return the manifest-generated mutation contract. */
  definition(): MutationDefinition { return this.contract; }

  /** Correlate Dex attempts without sending a deduplication header to Lever. */
  idempotencyKey(callID: string, input: Input): string { void input; return callID; }

  protected failure(kind: Failure['kind'], message: string): Failure {
    return { provider: 'lever', operation: this.contract.operation.operationId, kind, message };
  }

  protected branch(branch: string, kind: Failure['kind'], message: string, receipt: ReceiptDraft): MutationAttempt<Output> {
    return newMutationBranch(branch, this.empty, receipt, this.failure(kind, message));
  }

  protected invalid(message: string): MutationAttempt<Output> { return this.branch('defect', 'VALIDATION', message, {}); }

  protected retry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }

  protected exchangeFailure(
    response: Exchange, receipt: ReceiptDraft, action: string, prioritizeStatus = false,
  ): MutationAttempt<Output> | undefined {
    if (response.error === 'credential') return this.branch('defect', 'AUTHENTICATION', 'Lever credentials are unavailable', receipt);
    if (response.error === 'request' || (response.error && !prioritizeStatus)) return this.retry('TRANSPORT', `Lever ${action} outcome is unknown`);
    if (response.status === 429) return this.retry('RATE_LIMIT', `Lever rate limited ${action}`, response.retryAfterMs);
    if (response.status === 408 || response.status >= 500) return this.retry('AVAILABILITY', `Lever ${action} outcome is unknown`, response.retryAfterMs);
    return undefined;
  }

  protected notFound(resource: string, receipt: ReceiptDraft): MutationAttempt<Output> {
    return this.branch('notFound', 'NOT_FOUND', `Lever did not find the ${resource}`, receipt);
  }

  protected rejected(action: string, receipt: ReceiptDraft): MutationAttempt<Output> {
    return this.branch('providerRejected', 'PROVIDER_REJECTION', `Lever rejected ${action}`, receipt);
  }

  protected confirmed(
    response: Exchange, decode: (value: unknown) => Output, matches: (value: Output) => boolean,
    action: string, receipt: ReceiptDraft, branch = 'updated',
  ): MutationAttempt<Output> {
    const result = readConfirmed(response.body, decode, matches);
    return result === undefined ? this.retry('PROTOCOL', `Lever did not confirm ${action}`) : newMutationBranch(branch, result, receipt);
  }
}

abstract class OpportunityStateWrite<Input, Output> extends LeverMutation<Input, Output> {
  protected async replace(
    call: Call, opportunityID: string, action: string, suffix: string, payload: Record<string, unknown>,
    decode: (body: Uint8Array, opportunityID: string) => Output | undefined, matches: (state: Output) => boolean,
  ): Promise<MutationAttempt<Output>> {
    const receipt = providerReceipt(call, opportunityID);
    const path = `/opportunities/${opportunityID}`;
    const current = await this.client.request(call, 'GET', path);
    const initialFailure = this.readFailure(current, receipt, action, false);
    if (initialFailure) return initialFailure;
    const initial = decode(current.body, opportunityID);
    if (initial === undefined) return this.branch('invalidResponse', 'PROTOCOL', 'Lever returned invalid opportunity JSON', receipt);
    if (matches(initial)) return newMutationBranch('updated', initial, receipt);
    const write = await this.client.request(call, 'PUT', path + suffix, payload);
    const writeFailure = this.exchangeFailure(write, receipt, action, true);
    if (writeFailure) return writeFailure;
    if (write.status === 404) return this.notFound('opportunity', receipt);
    if (write.status < 200 || write.status >= 300) return this.rejected(`HTTP ${write.status}`, receipt);
    if (write.error === 'tooLarge') return this.retry('RESPONSE_TOO_LARGE', 'Lever write response exceeded the configured limit');
    if (write.error) return this.retry('TRANSPORT', 'Lever write response was interrupted');
    const updated = await this.client.request(call, 'GET', path);
    const readFailure = this.readFailure(updated, receipt, action, true);
    if (readFailure) return readFailure;
    const state = decode(updated.body, opportunityID);
    if (state === undefined) return this.retry('PROTOCOL', `Lever ${action} read-back was invalid`);
    if (!matches(state)) return this.retry('AVAILABILITY', `Lever has not shown the requested ${action} state yet`);
    return newMutationBranch('updated', state, receipt);
  }

  private readFailure(response: Exchange, receipt: ReceiptDraft, action: string, afterWrite: boolean): MutationAttempt<Output> | undefined {
    const failure = this.exchangeFailure(response, receipt, `${action} read`, true);
    if (failure) return failure;
    if (response.status !== 200) {
      if (afterWrite) {
        const delay = response.status === 404 ? 0 : response.retryAfterMs;
        return this.retry('AVAILABILITY', `Lever ${action} read-back failed`, delay);
      }
      return response.status === 404 ? this.notFound('opportunity', receipt) : this.rejected(`HTTP ${response.status}`, receipt);
    }
    if (response.error === 'tooLarge') {
      const message = 'Lever response exceeded the configured limit';
      return afterWrite ? this.retry('RESPONSE_TOO_LARGE', message) : this.branch('invalidResponse', 'RESPONSE_TOO_LARGE', message, receipt);
    }
    return response.error ? this.retry('TRANSPORT', 'Lever response was interrupted') : undefined;
  }
}

/** Replace an opportunity's absolute stage and verify it with a provider read-back. */
export class UpdateOpportunityStageOperation extends OpportunityStateWrite<models.UpdateOpportunityStageInput, models.OpportunityStage> {
  /** Bind the provider client. */
  constructor(client: LeverClient) { super(client, definitions.UpdateOpportunityStageDefinition, { id: '', name: '', stage: '' }); }

  /** Set the stage when the provider has not already applied it. */
  async invoke(call: Call, input: models.UpdateOpportunityStageInput): Promise<MutationAttempt<models.OpportunityStage>> {
    if (!validIDs(input.opportunityId, input.stageId)) return this.invalid('opportunity and stage IDs must be UUIDs');
    return this.replace(call, input.opportunityId, 'stage', '/stage', { stage: input.stageId }, decodeOpportunity, state => state.stage === input.stageId);
  }
}

/** Set the archive reason or restore an opportunity to the active pipeline. */
export class SetOpportunityArchiveStateOperation extends OpportunityStateWrite<models.SetOpportunityArchiveStateInput, models.OpportunityArchiveState> {
  /** Bind the provider client. */
  constructor(client: LeverClient) { super(client, definitions.SetOpportunityArchiveStateDefinition, { opportunityId: '', archived: false, reasonId: '' }); }

  /** Set and confirm the desired archive state. */
  async invoke(call: Call, input: models.SetOpportunityArchiveStateInput): Promise<MutationAttempt<models.OpportunityArchiveState>> {
    if (!isValidOpportunityID(input.opportunityId) || (input.reasonId !== '' && !isValidOpportunityID(input.reasonId))) {
      return this.invalid('opportunity and archive reason IDs must be UUIDs');
    }
    return this.replace(call, input.opportunityId, 'archive', '/archived', { reason: input.reasonId || null }, archiveState, state => state.reasonId === input.reasonId);
  }
}

/** Replace and verify a posting's title and state. */
export class UpdatePostingOperation extends LeverMutation<models.UpdatePostingInput, models.Posting> {
  /** Bind the provider client. */
  constructor(client: LeverClient) { super(client, definitions.UpdatePostingDefinition, { id: '', title: '', state: '' }); }

  /** Send one absolute posting update. */
  async invoke(call: Call, input: models.UpdatePostingInput): Promise<MutationAttempt<models.Posting>> {
    if (!validIDs(input.id, input.performAsUserId) || !isValidCandidateName(input.title) || !isValidPostingState(input.state)) {
      return this.invalid('posting ID, title, state, or actor is invalid');
    }
    const receipt = providerReceipt(call, input.id);
    const path = withQuery(`/postings/${input.id}`, { perform_as: input.performAsUserId });
    const response = await this.client.request(call, 'POST', path, { text: input.title, state: input.state });
    const failure = this.exchangeFailure(response, receipt, 'posting update', true);
    if (failure) return failure;
    if (response.status === 404) return this.notFound('posting', receipt);
    if (response.status !== 200) return this.rejected('posting update', receipt);
    if (response.error === 'tooLarge') return this.retry('RESPONSE_TOO_LARGE', 'Lever posting response exceeded the limit');
    if (response.error) return this.retry('TRANSPORT', 'Lever posting response was interrupted');
    return this.confirmed(response, posting, result => result.id === input.id && result.title === input.title && result.state === input.state,
      'posting update', receipt);
  }
}

abstract class NoteWrite<Input> extends LeverMutation<Input, models.NoteIdentity> {
  constructor(client: LeverClient, definition: MutationDefinition) { super(client, definition, { id: '' }); }

  protected async send(
    call: Call, opportunityID: string, noteID: string, payload?: Record<string, unknown>,
  ): Promise<MutationAttempt<models.NoteIdentity>> {
    const receipt = providerReceipt(call, noteID);
    const isDelete = payload === undefined;
    const response = await this.client.request(call, isDelete ? 'DELETE' : 'PUT', `/opportunities/${opportunityID}/notes/${noteID}`, payload);
    const failure = this.exchangeFailure(response, receipt, 'note write');
    if (failure) return failure;
    if (isDelete && (response.status === 204 || response.status === 404)) return newMutationBranch('deleted', { id: noteID }, receipt);
    if (response.status === 404) return this.notFound('note', receipt);
    if (response.status !== 200) return this.rejected('note write', receipt);
    return this.confirmed(response, noteIdentity, result => result.id === noteID, 'note write', receipt, isDelete ? 'deleted' : 'updated');
  }
}

/** Replace the complete set of comments on one API-created note. */
export class UpdateNoteOperation extends NoteWrite<models.UpdateNoteInput> {
  /** Bind the provider client. */
  constructor(client: LeverClient) { super(client, definitions.UpdateNoteDefinition); }

  /** Validate and replace note comments. */
  async invoke(call: Call, input: models.UpdateNoteInput): Promise<MutationAttempt<models.NoteIdentity>> {
    if (!validIDs(input.opportunityId, input.noteId) || !input.values?.length) return this.invalid('note ID or replacement comments are invalid');
    if (!input.values.every(value => typeof value === 'string' && value.trim())) return this.invalid('note comment is blank');
    return this.send(call, input.opportunityId, input.noteId, { values: input.values.map(value => ({ value })) });
  }
}

/** Remove an API-created note, including when it is already absent. */
export class DeleteNoteOperation extends NoteWrite<models.DeleteNoteInput> {
  /** Bind the provider client. */
  constructor(client: LeverClient) { super(client, definitions.DeleteNoteDefinition); }

  /** Delete the requested note. */
  async invoke(call: Call, input: models.DeleteNoteInput): Promise<MutationAttempt<models.NoteIdentity>> {
    if (!validIDs(input.opportunityId, input.noteId)) return this.invalid('note or opportunity ID is invalid');
    return this.send(call, input.opportunityId, input.noteId);
  }
}

/** Replace the schedule of one externally managed interview. */
export class UpdateInterviewOperation extends LeverMutation<models.UpdateInterviewInput, models.InterviewSummary> {
  /** Bind the provider client. */
  constructor(client: LeverClient) { super(client, definitions.UpdateInterviewDefinition, { id: '', panelId: '', date: 0, durationMinutes: 0 }); }

  /** Replace and confirm the interview identity and schedule. */
  async invoke(call: Call, input: models.UpdateInterviewInput): Promise<MutationAttempt<models.InterviewSummary>> {
    if (!isValidOpportunityID(input.interviewId) || !isValidInterview(input)) return this.invalid('interview schedule or IDs are invalid');
    const receipt = providerReceipt(call, input.interviewId);
    const path = interviewPath(input.opportunityId, input.performAsUserId, input.interviewId);
    const response = await this.client.request(call, 'PUT', path, interviewPayload(input));
    const failure = this.exchangeFailure(response, receipt, 'interview replacement');
    if (failure) return failure;
    if (response.status === 404) return this.notFound('interview', receipt);
    if (response.status !== 200 && response.status !== 201) return this.rejected('interview replacement', receipt);
    return this.confirmed(response, interviewWrite, result => result.id === input.interviewId && result.panelId === input.panelId &&
      integerValue(result.date) === integerValue(input.date) && integerValue(result.durationMinutes) === integerValue(input.durationMinutes),
    'interview replacement', receipt);
  }
}

/** Remove an externally managed interview, including when it is already absent. */
export class DeleteInterviewOperation extends LeverMutation<models.DeleteInterviewInput, models.InterviewIdentity> {
  /** Bind the provider client. */
  constructor(client: LeverClient) { super(client, definitions.DeleteInterviewDefinition, { id: '' }); }

  /** Delete the requested interview. */
  async invoke(call: Call, input: models.DeleteInterviewInput): Promise<MutationAttempt<models.InterviewIdentity>> {
    if (!validIDs(input.opportunityId, input.interviewId, input.performAsUserId)) return this.invalid('opportunity, interview, or actor ID is invalid');
    const receipt = providerReceipt(call, input.interviewId);
    const response = await this.client.request(call, 'DELETE', interviewPath(input.opportunityId, input.performAsUserId, input.interviewId));
    const failure = this.exchangeFailure(response, receipt, 'interview deletion');
    if (failure) return failure;
    if (response.status === 204 || response.status === 404) return newMutationBranch('deleted', { id: input.interviewId }, receipt);
    return this.rejected('interview deletion', receipt);
  }
}

/** Replace a user's supplied profile fields and verify the resulting role. */
export class UpdateUserOperation extends LeverMutation<models.UpdateUserInput, models.UserSummary> {
  /** Bind the provider client. */
  constructor(client: LeverClient) { super(client, definitions.UpdateUserDefinition, { id: '', accessRole: '', active: false }); }

  /** Send one absolute profile replacement. */
  async invoke(call: Call, input: models.UpdateUserInput): Promise<MutationAttempt<models.UserSummary>> {
    if (!isValidOpportunityID(input.id) || !isValidCandidateName(input.name) || !isValidEmail(input.email) ||
      !input.accessRole?.trim() || (input.managerId && !isValidOpportunityID(input.managerId))) {
      return this.invalid('user ID, name, email, role, or manager is invalid');
    }
    if (!validIDs(...(input.linkedContactIds ?? []))) return this.invalid('linked contact ID is invalid');
    const receipt = providerReceipt(call, input.id);
    const response = await this.client.request(call, 'PUT', `/users/${input.id}`, {
      name: input.name, email: input.email, accessRole: input.accessRole,
      ...(input.externalDirectoryId ? { externalDirectoryId: input.externalDirectoryId } : {}),
      ...(input.jobTitle ? { jobTitle: input.jobTitle } : {}),
      ...(input.managerId ? { managerId: input.managerId } : {}),
      ...(input.linkedContactIds?.length ? { linkedContactIds: input.linkedContactIds } : {}),
    });
    const failure = this.exchangeFailure(response, receipt, 'user replacement');
    if (failure) return failure;
    if (response.status === 404) return this.notFound('user', receipt);
    if (response.status !== 200 && response.status !== 201) return this.rejected('user replacement', receipt);
    return this.confirmed(response, user, result => result.id === input.id && result.accessRole === input.accessRole, 'user replacement', receipt);
  }
}

abstract class UserActivation extends LeverMutation<models.SetUserActivationInput, models.UserSummary> {
  constructor(client: LeverClient, definition: MutationDefinition, private readonly isActive: boolean) {
    super(client, definition, { id: '', accessRole: '', active: false });
  }

  /** Set and confirm the requested login state. */
  async invoke(call: Call, input: models.SetUserActivationInput): Promise<MutationAttempt<models.UserSummary>> {
    if (!isValidOpportunityID(input.id)) return this.invalid('user ID is invalid');
    const receipt = providerReceipt(call, input.id);
    const path = `/users/${input.id}`;
    const response = await this.client.request(call, 'POST', `${path}/${this.isActive ? 'reactivate' : 'deactivate'}`);
    const failure = this.exchangeFailure(response, receipt, 'user activation');
    if (failure) return failure;
    if (response.status === 404) return this.notFound('user', receipt);
    if (response.status === 200) return this.confirmed(response, user, result =>
      result.id === input.id && result.active === this.isActive, 'user activation', receipt);
    if (response.status === 400 || response.status === 409) {
      const current = await this.client.request(call, 'GET', path);
      if (current.status === 200 && !current.error) {
        const result = readConfirmed(current.body, user, value => value.active === this.isActive);
        if (result !== undefined) return newMutationBranch('updated', result, receipt);
      }
    }
    return this.rejected('user activation', receipt);
  }
}

/** Disable login for one Lever user. */
export class DeactivateUserOperation extends UserActivation {
  /** Bind the provider client. */
  constructor(client: LeverClient) { super(client, definitions.DeactivateUserDefinition, false); }
}

/** Restore login for one Lever user. */
export class ReactivateUserOperation extends UserActivation {
  /** Bind the provider client. */
  constructor(client: LeverClient) { super(client, definitions.ReactivateUserDefinition, true); }
}

/** Shared by the Lever write operations. @internal */
export function providerReceipt(call: Call, providerObjectId: string): ReceiptDraft {
  return { callId: call.id, provider: 'lever', providerObjectId };
}

function data(body: Uint8Array): unknown {
  return object(parseJSONNumberTokens(Buffer.from(body).toString('utf8'))).data;
}

/** Shared by the Lever write operations. @internal */
export function readConfirmed<Output>(body: Uint8Array, decode: (value: unknown) => Output, matches: (value: Output) => boolean): Output | undefined {
  try {
    const result = decode(data(body));
    return matches(result) ? result : undefined;
  } catch {
    return undefined;
  }
}

function archiveState(body: Uint8Array, opportunityId: string): models.OpportunityArchiveState | undefined {
  return readConfirmed(body, value => {
    const resource = object(value);
    if (resource.id !== opportunityId) throw new TypeError('invalid opportunity identity');
    if (resource.archiveReason == null && resource.archivedAt == null) return { opportunityId, archived: false, reasonId: '' };
    decodeSignedInteger(resource.archivedAt);
    return { opportunityId, archived: true, reasonId: id(resource.archiveReason) };
  }, () => true);
}

/** Shared by the Lever write operations. @internal */
export function noteIdentity(value: unknown): models.NoteIdentity { return { id: id(object(value).noteId) }; }

/** Shared by the Lever write operations. @internal */
export function interviewWrite(value: unknown): models.InterviewSummary {
  const records = object(value).data;
  if (!Array.isArray(records) || records.length !== 1) throw new TypeError('expected exactly one interview');
  return interview(records[0]);
}

/** Shared by the Lever write operations. @internal */
export function validIDs(...values: unknown[]): boolean { return values.every(isValidOpportunityID); }

/** Shared by the Lever write operations. @internal */
export function isValidCandidateName(value: unknown): value is string {
  return typeof value === 'string' && value !== '' && !/^\p{White_Space}|\p{White_Space}$/u.test(value) &&
    !/[\p{Cc}\p{Cs}]/u.test(value) && Buffer.byteLength(value) <= 255;
}

/** Shared by the Lever write operations. @internal */
export function isValidInterview(input: models.CreateInterviewInput | models.UpdateInterviewInput): boolean {
  if (!validIDs(input.opportunityId, input.performAsUserId, input.panelId) ||
    !input.interviewerIds?.length || !validIDs(...input.interviewerIds)) return false;
  try {
    positiveInteger(input.date);
    positiveInteger(input.durationMinutes);
    return true;
  } catch {
    return false;
  }
}

/** Shared by the Lever write operations. @internal */
export function integerValue(value: models.SignedInteger): bigint { return BigInt(typeof value === 'number' ? value : value.rawJSON); }

/** Shared by the Lever write operations. @internal */
export function interviewPayload(input: models.CreateInterviewInput | models.UpdateInterviewInput): Record<string, unknown> {
  return {
    panel: input.panelId, interviewers: (input.interviewerIds ?? []).map(id => ({ id })),
    date: input.date, duration: input.durationMinutes,
    ...(input.subject ? { subject: input.subject } : {}),
    ...(input.note ? { note: input.note } : {}),
    ...(input.location ? { location: input.location } : {}),
  };
}

/** Shared by the Lever write operations. @internal */
export function interviewPath(opportunityID: string, actorID: string, interviewID?: string): string {
  const path = `/opportunities/${opportunityID}/interviews`;
  return withQuery(interviewID ? `${path}/${interviewID}` : path, { perform_as: actorID });
}
