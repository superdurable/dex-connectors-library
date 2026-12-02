// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { definitionMaxSends, newMutationBranch, newMutationUncertain, type Call, type MutationAttempt } from '@superdurable/connectors-sdk';
import { newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import type { AshbyClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { AshbyMutation, confirmed, isBusinessRefusal, isHTTPRefusal, validIDs } from './mutations.js';
import { application, candidate, isValidEmail, job, note, object, schedule, text, uuid } from './queries.js';

type ProviderResponse = Awaited<ReturnType<AshbyClient['post']>>;
const timestampPattern = /^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,]([0-9]+))?(Z|([+-])([0-9]{2}):([0-9]{2}))$/;

abstract class LimitedWrite<Input, Output> extends AshbyMutation<Input, Output> {
  protected async sendLimited(call: Call, path: string, payload: Record<string, unknown>,
    decode: (raw: unknown) => Output, options: { applicationWrite?: boolean; readBackID?: string } = {},
  ): Promise<MutationAttempt<Output>> {
    const { applicationWrite = false, readBackID } = options;
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
    catch { return this.terminal('defect', 'LOCAL_DEFECT', 'Ashby dispatch fence unavailable'); }
    const decision = await fence.decide();
    if (decision.kind === 'failClosed') return this.retry('TRANSPORT', 'Ashby dispatch checkpoint is unreadable');
    const prior = decision.priorSendUpperBound ?? 0;
    if (prior && readBackID) {
      const existing = await this.readApplication(call, readBackID, decode);
      if (existing !== undefined) return newMutationBranch(this.branch, existing);
    }
    if (decision.kind === 'readBackRequired')
      return newMutationUncertain(this.empty(), this.failure('TRANSPORT', 'Ashby write could not be confirmed'));

    let response: ProviderResponse;
    try { response = await fence.dispatch(signal => this.client.post(call, path, payload, signal)); }
    catch { return this.retry('AVAILABILITY', 'Ashby request was not dispatched'); }
    if (response.error === 'credential') {
      if (prior) return this.retry(applicationWrite ? 'TRANSPORT' : 'AUTHENTICATION', 'Earlier Ashby write remains unconfirmed');
      return this.terminal('defect', 'AUTHENTICATION', 'Ashby credentials are unavailable');
    }
    if (response.status === 429 || response.status === 503) {
      try { await fence.recordCanResend(); }
      catch { return this.retry('AVAILABILITY', 'Ashby resend checkpoint unavailable'); }
      return this.retry(response.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Ashby temporarily rejected the write', response.retryAfterMs);
    }
    if (response.error || response.status === 408 || response.status >= 500)
      return this.retry('TRANSPORT', 'Ashby write outcome is unknown', response.retryAfterMs);
    if (response.status !== 200) {
      if (!isHTTPRefusal(response.status, response.body)) return this.retry('TRANSPORT', 'Ashby write outcome is unknown');
      return this.refused(fence, prior > 0, applicationWrite, true);
    }
    try {
      const document = object(JSON.parse(Buffer.from(response.body).toString('utf8')));
      if (document.success === false) {
        if (document.results != null) object(document.results);
        const code = text(object(document.errorInfo), 'code', true);
        if (!isBusinessRefusal(document, code)) return this.retry('TRANSPORT', 'Ashby response does not prove refusal');
        return this.refused(fence, prior > 0, applicationWrite, !applicationWrite);
      }
      if (document.success !== true) throw new TypeError('Ashby confirmation missing');
      return newMutationBranch(this.branch, decode(document.results));
    } catch { return this.retry('PROTOCOL', 'Ashby write confirmation is invalid'); }
  }

  private async readApplication(call: Call, applicationID: string, decode: (raw: unknown) => Output): Promise<Output | undefined> {
    const response = await this.client.post(call, '/application.info', { applicationId: applicationID });
    if (response.error || response.status !== 200) return undefined;
    try {
      const document = object(JSON.parse(Buffer.from(response.body).toString('utf8')));
      return document.success === true ? decode(document.results) : undefined;
    } catch { return undefined; }
  }

  private async refused(fence: Fence, hasPriorSend: boolean, applicationWrite: boolean, recordResend: boolean): Promise<MutationAttempt<Output>> {
    if (hasPriorSend) return this.retry(applicationWrite ? 'TRANSPORT' : 'PROVIDER_REJECTION', 'Earlier Ashby write remains unconfirmed');
    if (recordResend) {
      try { await fence.recordCanResend(); }
      catch { return this.retry('TRANSPORT', 'Ashby refusal checkpoint unavailable'); }
    }
    return this.terminal('providerRejected', 'PROVIDER_REJECTION', 'Ashby rejected the write');
  }
}

function feedbackRequest(raw: unknown): models.FeedbackRequestReceipt {
  const row = object(raw);
  return { applicationId: uuid(row, 'applicationId'), interviewEventId: uuid(row, 'interviewEventId'), interviewerUserId: uuid(row, 'interviewerUserId') };
}

function interviewEvents(events: models.CreateInterviewScheduleInput['interviewEvents']): Record<string, unknown>[] {
  if (!events || events.length === 0 || events.length > 10) throw new TypeError('Ashby schedule event count is invalid');
  return events.map(event => {
    const start = instant(event.startTime), end = instant(event.endTime);
    if (start === undefined || end === undefined || start >= end || !event.interviewers
      || event.interviewers.length === 0 || event.interviewers.length > 20
      || (event.interviewId && !validIDs(event.interviewId))) throw new TypeError('Ashby schedule event is invalid');
    const interviewers = event.interviewers.map(interviewer => {
      if (Buffer.byteLength(interviewer.email) > 254 || !isValidEmail(interviewer.email))
        throw new TypeError('Ashby interviewer email is invalid');
      return { email: interviewer.email,
        ...(interviewer.feedbackRequired !== undefined ? { feedbackRequired: interviewer.feedbackRequired } : {}) };
    });
    return { startTime: event.startTime, endTime: event.endTime, interviewers,
      ...(event.interviewId ? { interviewId: event.interviewId } : {}) };
  });
}

function instant(value: string): bigint | undefined {
  const parts = timestampPattern.exec(value);
  if (!parts || parts[0] !== value) return undefined;
  const [year, month, day, hour, minute, second] = parts.slice(1, 7).map(Number) as [number, number, number, number, number, number];
  if (hour > 23 || minute > 59 || second > 59) return undefined;
  const date = new Date(0);
  date.setUTCFullYear(year, month - 1, day);
  if (date.getUTCFullYear() !== year || date.getUTCMonth() !== month - 1 || date.getUTCDate() !== day) return undefined;
  let offset = 0;
  if (parts[8] !== 'Z') {
    const offsetHours = Number(parts[10]), offsetMinutes = Number(parts[11]);
    if (offsetHours > 24 || offsetMinutes > 60) return undefined;
    offset = (offsetHours * 60 + offsetMinutes) * (parts[9] === '-' ? -1 : 1);
  }
  const seconds = date.getTime() / 1000 + (hour * 60 + minute - offset) * 60 + second;
  return BigInt(seconds) * 1_000_000_000n + BigInt((parts[7] ?? '').padEnd(9, '0').slice(0, 9));
}


/** Request feedback from an interviewer for one application. */
export class RequestApplicationFeedbackOperation extends LimitedWrite<models.RequestApplicationFeedbackInput, models.FeedbackRequestReceipt> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.RequestApplicationFeedbackDefinition, () => ({ applicationId: '', interviewEventId: '', interviewerUserId: '' }), 'requested'); }

  /** Validate inputs and send the bounded Ashby write. */
  async invoke(call: Call, input: models.RequestApplicationFeedbackInput): Promise<MutationAttempt<models.FeedbackRequestReceipt>> {
    if (!validIDs(input.applicationId, input.interviewId, input.interviewerUserId)) return this.invalid();
    return this.sendLimited(call, '/applicationFeedbackRequest.create', { applicationId: input.applicationId, interviewId: input.interviewId, interviewerUserId: input.interviewerUserId },
      raw => confirmed(feedbackRequest(raw), value => value.applicationId === input.applicationId && value.interviewerUserId === input.interviewerUserId));
  }
}


/** Create a scheduled interview event for an application. */
export class CreateInterviewScheduleOperation extends LimitedWrite<models.CreateInterviewScheduleInput, models.InterviewScheduleSummary> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.CreateInterviewScheduleDefinition, () => ({ id: '', applicationId: '', interviewStageId: '', status: '', createdAt: '', updatedAt: '' }), 'created'); }

  /** Validate inputs and send the bounded Ashby write. */
  async invoke(call: Call, input: models.CreateInterviewScheduleInput): Promise<MutationAttempt<models.InterviewScheduleSummary>> {
    if (!validIDs(input.applicationId)) return this.invalid();
    let events: Record<string, unknown>[];
    try { events = interviewEvents(input.interviewEvents); }
    catch { return this.invalid(); }
    return this.sendLimited(call, '/interviewSchedule.create', { applicationId: input.applicationId, interviewEvents: events },
      raw => confirmed(schedule(raw), value => value.applicationId === input.applicationId));
  }
}


/** Consider an existing candidate for an Ashby job. */
export class CreateApplicationOperation extends LimitedWrite<models.CreateApplicationInput, models.ApplicationSummary> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.CreateApplicationDefinition, () => ({ id: '', candidateId: '', jobId: '', interviewStageId: '', status: '', createdAt: '', updatedAt: '' }), 'created'); }

  /** Validate inputs and send the bounded Ashby write. */
  async invoke(call: Call, input: models.CreateApplicationInput): Promise<MutationAttempt<models.ApplicationSummary>> {
    if (!validIDs(input.candidateId, input.jobId)) return this.invalid();
    return this.sendLimited(call, '/application.create', { candidateId: input.candidateId, jobId: input.jobId },
      raw => confirmed(application(raw), value => value.candidateId === input.candidateId && value.jobId === input.jobId), { applicationWrite: true });
  }
}


/** Move an Ashby application to an absolute interview stage. */
export class ChangeApplicationStageOperation extends LimitedWrite<models.ChangeApplicationStageInput, models.ApplicationSummary> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.ChangeApplicationStageDefinition, () => ({ id: '', candidateId: '', jobId: '', interviewStageId: '', status: '', createdAt: '', updatedAt: '' }), 'changed'); }

  /** Validate inputs and send the bounded Ashby write. */
  async invoke(call: Call, input: models.ChangeApplicationStageInput): Promise<MutationAttempt<models.ApplicationSummary>> {
    if (!validIDs(input.applicationId, input.interviewStageId) || (input.archiveReasonId && !validIDs(input.archiveReasonId))) return this.invalid();
    return this.sendLimited(call, '/application.changeStage', { applicationId: input.applicationId, interviewStageId: input.interviewStageId, ...(input.archiveReasonId ? { archiveReasonId: input.archiveReasonId } : {}) },
      raw => confirmed(application(raw), value => value.id === input.applicationId && value.interviewStageId === input.interviewStageId), { applicationWrite: true, readBackID: input.applicationId });
  }
}


/** Create an Ashby job with a title, team, and location. */
export class CreateJobOperation extends LimitedWrite<models.CreateJobInput, models.JobSummary> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.CreateJobDefinition, () => ({ id: '', title: '', status: '', createdAt: '', updatedAt: '' }), 'created'); }

  /** Validate inputs and send the bounded Ashby write. */
  async invoke(call: Call, input: models.CreateJobInput): Promise<MutationAttempt<models.JobSummary>> {
    if (!validIDs(input.teamId, input.locationId) || !input.title.trim() || Buffer.byteLength(input.title) > 512) return this.invalid();
    return this.sendLimited(call, '/job.create', { teamId: input.teamId, locationId: input.locationId, title: input.title },
      raw => confirmed(job(raw), value => value.title === input.title));
  }
}


/** Create a plaintext note on a candidate, omitting its content from the result. */
export class CreateCandidateNoteOperation extends LimitedWrite<models.CreateCandidateNoteInput, models.CandidateNoteSummary> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.CreateCandidateNoteDefinition, () => ({ id: '', createdAt: '', isPrivate: false }), 'created'); }

  /** Validate inputs and send the bounded Ashby write. */
  async invoke(call: Call, input: models.CreateCandidateNoteInput): Promise<MutationAttempt<models.CandidateNoteSummary>> {
    if (!validIDs(input.candidateId) || !input.note.trim() || Buffer.byteLength(input.note) > 8192) return this.invalid();
    return this.sendLimited(call, '/candidate.createNote', { candidateId: input.candidateId, note: input.note },
      note);
  }
}


/** Create a candidate with a display name; a duplicate after an ambiguous send may be acceptable. */
export class CreateCandidateOperation extends LimitedWrite<models.CreateCandidateInput, models.CandidateProfile> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.CreateCandidateDefinition, () => ({ id: '', name: '', createdAt: '', updatedAt: '' }), 'created'); }

  /** Validate inputs and send the bounded Ashby write. */
  async invoke(call: Call, input: models.CreateCandidateInput): Promise<MutationAttempt<models.CandidateProfile>> {
    if (!input.name.trim() || Buffer.byteLength(input.name) > 512) return this.invalid();
    return this.sendLimited(call, '/candidate.create', { name: input.name },
      raw => confirmed(candidate(raw, true), value => value.name === input.name));
  }
}
