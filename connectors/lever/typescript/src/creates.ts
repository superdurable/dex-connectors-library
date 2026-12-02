// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { definitionMaxSends, newMutationBranch, newMutationUncertain, type Call, type Failure, type MutationAttempt,
  type MutationDefinition, type ReceiptDraft } from '@superdurable/connectors-sdk';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { isValidOpportunityID, type Exchange, type LeverClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import {
  interviewPath, interviewPayload, interviewWrite, integerValue, isValidCandidateName, isValidInterview, LeverMutation,
  noteIdentity, providerReceipt, readConfirmed,
} from './mutations.js';
import { id, interview, isValidEmail, object, note, posting, user, withQuery } from './queries.js';

interface CreateRequest {
  path: string;
  payload: Record<string, unknown>;
  readbackPath: string;
}

interface CreatePolicy {
  acceptsSuccessfulStatus?: boolean;
  usesTransportDelay?: boolean;
  failClosedKind?: Failure['kind'];
  checksReadbackBeforeFailClosed?: boolean;
  canRetryMissingResource?: boolean;
  isMissingAtCapUncertain?: boolean;
  omitsInvalidFenceReceipt?: boolean;
}

abstract class LimitedCreate<Input, Output extends { id: string }> extends LeverMutation<Input, Output> {
  constructor(
    client: LeverClient, private readonly contractDefinition: MutationDefinition,
    empty: Output, private readonly policy: CreatePolicy = {},
  ) {
    super(client, contractDefinition, empty);
  }

  protected async create(call: Call, input: Input, request: CreateRequest): Promise<MutationAttempt<Output>> {
    const receipt = providerReceipt(call, '');
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contractDefinition);
    let fence: Fence;
    try {
      fence = newFence(call, this.contractDefinition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends });
    } catch {
      return this.branch('defect', 'LOCAL_DEFECT', 'Lever create checkpoint could not be initialized',
        this.policy.omitsInvalidFenceReceipt ? {} : receipt);
    }
    const decision = await fence.decide();
    const failClosedKind = this.policy.failClosedKind ?? 'TRANSPORT';
    if (decision.kind === 'failClosed' && !this.policy.checksReadbackBeforeFailClosed) {
      return this.retry(failClosedKind, 'Lever create checkpoint is unreadable');
    }
    const savedID = decision.marker?.providerId;
    if (savedID) {
      const response = await this.client.request(call, 'GET', `${request.readbackPath}/${encodeURIComponent(savedID)}`);
      if (response.status === 200 && !response.error) {
        const result = readConfirmed(response.body, value => this.project(value, input, true), value => value?.id === savedID);
        if (result !== undefined) return newMutationBranch('created', result, providerReceipt(call, result.id));
      }
      const isMissing = response.status === 404;
      if (isMissing && this.policy.isMissingAtCapUncertain && decision.kind === 'readBackRequired') {
        return this.uncertain('TRANSPORT', 'Lever create read-back did not find the saved ID', receipt);
      }
      if (!isMissing || !this.policy.canRetryMissingResource) {
        return this.retry('AVAILABILITY', 'Lever create read-back is unavailable', response.retryAfterMs);
      }
    }
    if (decision.kind === 'failClosed') return this.retry(failClosedKind, 'Lever create checkpoint is unreadable');
    if (decision.kind === 'readBackRequired') {
      return this.uncertain('TRANSPORT', 'Lever create could not be confirmed at the send cap', receipt);
    }
    const prior = decision.priorSendUpperBound ?? 0;
    let response: Exchange;
    try {
      response = await fence.dispatch(signal => this.client.request(call, 'POST', request.path, request.payload, signal));
    } catch (error) {
      if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError ||
        error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError)) {
        return this.retry('AVAILABILITY', 'Lever create send claim was not durable');
      }
      return this.unknown(prior, maxSends, 'TRANSPORT', receipt);
    }
    if (response.status === 429 || response.status === 503) {
      if (!await recordResend(fence)) return this.retry('AVAILABILITY', 'Lever retry checkpoint unavailable');
      return this.retry(response.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY',
        'Lever temporarily refused creation', response.retryAfterMs);
    }
    if (response.error === 'credential') {
      if (prior > 0) return this.uncertain('AUTHENTICATION', 'credentials unavailable after a possible create', receipt);
      return this.branch('defect', 'AUTHENTICATION', 'Lever credentials are unavailable', receipt);
    }
    if (response.error || response.status === 408 || response.status >= 500) {
      return this.unknown(prior, maxSends, 'TRANSPORT', receipt, this.policy.usesTransportDelay ? response.retryAfterMs : 0);
    }
    const isAccepted = this.policy.acceptsSuccessfulStatus ? response.status >= 200 && response.status < 300 : response.status === 201;
    if (!isAccepted) return this.refusal(fence, response, prior, maxSends, receipt);
    const result = readConfirmed(response.body, value => this.project(value, input, false), value => value !== undefined);
    if (result === undefined) return this.unknown(prior, maxSends, 'PROTOCOL', receipt);
    try { await fence.recordProviderId(result.id); }
    catch { return this.retry('AVAILABILITY', 'Lever provider ID checkpoint unavailable'); }
    return newMutationBranch('created', result, providerReceipt(call, result.id));
  }

  protected abstract project(value: unknown, input: Input, isReadback: boolean): Output | undefined;

  private async refusal(
    fence: Fence, response: Exchange, prior: number, maxSends: number, receipt: ReceiptDraft,
  ): Promise<MutationAttempt<Output>> {
    if (!isDefiniteRefusal(response)) return this.unknown(prior, maxSends, 'TRANSPORT', receipt, response.retryAfterMs);
    if (prior > 0) return this.uncertain('TRANSPORT', 'Lever write outcome is unknown', receipt);
    if (!await recordResend(fence)) return this.retry('TRANSPORT', 'Lever refusal checkpoint unavailable');
    return this.rejected('the create request', receipt);
  }

  private unknown(prior: number, maxSends: number, kind: Failure['kind'], receipt: ReceiptDraft, delay = 0): MutationAttempt<Output> {
    if (prior + 1 < maxSends) return this.retry(kind, 'Lever creation outcome is unknown', delay);
    return this.uncertain(kind, 'Lever creation outcome is unknown at the send cap', receipt);
  }

  private uncertain(kind: Failure['kind'], message: string, receipt: ReceiptDraft): MutationAttempt<Output> {
    return newMutationUncertain(this.empty, this.failure(kind, message), receipt);
  }
}

/** Create one candidate opportunity with bounded dispatch. */
export class CreateOpportunityOperation extends LimitedCreate<models.CreateOpportunityInput, models.CreatedOpportunity> {
  /** Bind the provider client. */
  constructor(client: LeverClient) {
    super(client, definitions.CreateOpportunityDefinition, { id: '' }, { acceptsSuccessfulStatus: true,
      usesTransportDelay: true, failClosedKind: 'LOCAL_DEFECT', canRetryMissingResource: true, omitsInvalidFenceReceipt: true });
  }

  /** Create and confirm an opportunity identity. */
  async invoke(call: Call, input: models.CreateOpportunityInput): Promise<MutationAttempt<models.CreatedOpportunity>> {
    if (!isValidOpportunityID(input.performAsUserId) || !isValidCandidateName(input.name) || !isValidEmail(input.email)) {
      return this.invalid('performing user, candidate name, or email is invalid');
    }
    return this.create(call, input, {
      path: withQuery('/opportunities', { perform_as: input.performAsUserId }),
      payload: { name: input.name, emails: [input.email] }, readbackPath: '/opportunities',
    });
  }

  protected project(value: unknown): models.CreatedOpportunity { return { id: id(object(value).id) }; }
}

/** Create one draft posting with required categories. */
export class CreatePostingOperation extends LimitedCreate<models.CreatePostingInput, models.Posting> {
  /** Bind the provider client. */
  constructor(client: LeverClient) {
    super(client, definitions.CreatePostingDefinition, { id: '', title: '', state: '' },
      { usesTransportDelay: true, omitsInvalidFenceReceipt: true });
  }

  /** Create and confirm the posting title and identity. */
  async invoke(call: Call, input: models.CreatePostingInput): Promise<MutationAttempt<models.Posting>> {
    if (!isValidOpportunityID(input.performAsUserId) ||
      ![input.title, input.team, input.department, input.location].every(isValidCandidateName)) {
      return this.invalid('posting title, categories, or actor is invalid');
    }
    return this.create(call, input, {
      path: withQuery('/postings', { perform_as: input.performAsUserId }), readbackPath: '/postings',
      payload: { text: input.title, state: 'draft', categories: { team: input.team, department: input.department, location: input.location } },
    });
  }

  protected project(value: unknown, input: models.CreatePostingInput): models.Posting | undefined {
    const result = posting(value);
    return result.title === input.title ? result : undefined;
  }
}

/** Create one note and return only its identity. */
export class CreateNoteOperation extends LimitedCreate<models.CreateNoteInput, models.NoteIdentity> {
  /** Bind the provider client. */
  constructor(client: LeverClient) { super(client, definitions.CreateNoteDefinition, { id: '' }); }

  /** Create and confirm a new note. */
  async invoke(call: Call, input: models.CreateNoteInput): Promise<MutationAttempt<models.NoteIdentity>> {
    if (!isValidOpportunityID(input.opportunityId) || !input.value?.trim()) return this.invalid('opportunity ID or note text is invalid');
    const path = `/opportunities/${input.opportunityId}/notes`;
    return this.create(call, input, { path, payload: { value: input.value }, readbackPath: path });
  }

  protected project(value: unknown, input: models.CreateNoteInput, isReadback: boolean): models.NoteIdentity {
    void input;
    return isReadback ? { id: note(value).id } : noteIdentity(value);
  }
}

/** Schedule one interview on an externally managed panel. */
export class CreateInterviewOperation extends LimitedCreate<models.CreateInterviewInput, models.InterviewSummary> {
  /** Bind the provider client. */
  constructor(client: LeverClient) {
    super(client, definitions.CreateInterviewDefinition, { id: '', panelId: '', date: 0, durationMinutes: 0 });
  }

  /** Create and confirm the interview schedule. */
  async invoke(call: Call, input: models.CreateInterviewInput): Promise<MutationAttempt<models.InterviewSummary>> {
    if (!isValidInterview(input)) return this.invalid('interview schedule or IDs are invalid');
    return this.create(call, input, { path: interviewPath(input.opportunityId, input.performAsUserId),
      payload: interviewPayload(input), readbackPath: `/opportunities/${input.opportunityId}/interviews` });
  }

  protected project(value: unknown, input: models.CreateInterviewInput, isReadback: boolean): models.InterviewSummary | undefined {
    const result = isReadback ? interview(value) : interviewWrite(value);
    return result.panelId === input.panelId && integerValue(result.date) === integerValue(input.date) &&
      integerValue(result.durationMinutes) === integerValue(input.durationMinutes) ? result : undefined;
  }
}

/** Create one Lever user with the requested access role. */
export class CreateUserOperation extends LimitedCreate<models.CreateUserInput, models.UserSummary> {
  /** Bind the provider client. */
  constructor(client: LeverClient) {
    super(client, definitions.CreateUserDefinition, { id: '', accessRole: '', active: false },
      { isMissingAtCapUncertain: true, checksReadbackBeforeFailClosed: true });
  }

  /** Create and confirm the user's role and identity. */
  async invoke(call: Call, input: models.CreateUserInput): Promise<MutationAttempt<models.UserSummary>> {
    if (!isValidCandidateName(input.name) || !isValidEmail(input.email) || !input.accessRole?.trim()) {
      return this.invalid('user name, email, or role is invalid');
    }
    return this.create(call, input, { path: '/users', readbackPath: '/users',
      payload: { name: input.name, email: input.email, accessRole: input.accessRole } });
  }

  protected project(value: unknown, input: models.CreateUserInput): models.UserSummary | undefined {
    const result = user(value);
    return result.accessRole === input.accessRole ? result : undefined;
  }
}

async function recordResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); }
  catch { return false; }
  return true;
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function isDefiniteRefusal(response: Exchange): boolean {
  if (!refusalStatuses.has(response.status)) return false;
  let fields: Map<string, string>;
  try { fields = rawFields(Buffer.from(response.body).toString('utf8')); }
  catch { return false; }
  if (['success', 'accepted'].some(key => fields.get(key) === 'true')) return false;
  if (['id', 'content', 'data'].some(key => !['', 'null', '{}'].includes(fields.get(key) ?? ''))) return false;
  return ['error', 'errors', 'message'].some(key => !['', 'null', '""', '[]', '{}'].includes(fields.get(key) ?? ''));
}

function rawFields(text: string): Map<string, string> {
  // Go retains the provider's exact JSON tokens when testing refusal fields.
  object(JSON.parse(text));
  const tokens = text.matchAll(/"(?:\\.|[^"\\])*"|[{}[\],:]|[^"{}[\],:\s]+/gu);
  const fields = new Map<string, string>();
  tokens.next();
  for (;;) {
    const key = tokens.next().value;
    if (!key || key[0] === '}') return fields;
    tokens.next();
    const first = tokens.next().value!;
    let last = first;
    let depth = first[0] === '{' || first[0] === '[' ? 1 : 0;
    while (depth > 0) {
      last = tokens.next().value!;
      if (last[0] === '}' || last[0] === ']') depth--;
      if (last[0] === '{' || last[0] === '[') depth++;
    }
    fields.set(JSON.parse(key[0]) as string, text.slice(first.index, last.index + last[0].length));
    if (tokens.next().value?.[0] === '}') return fields;
  }
}
