// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newMutationBranch, newMutationRetry, type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition } from '@superdurable/connectors-sdk';
import { z } from 'zod';
import { isValidCandidateID, type AshbyClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { application, candidate, job, object, schedule, text, uuid } from './queries.js';

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** Common Ashby Mutation identity and outcomes. */
export abstract class AshbyMutation<Input, Output> implements Mutation<Input, Output> {
  constructor(protected readonly client: AshbyClient, protected readonly contract: MutationDefinition,
    protected readonly empty: () => Output, protected readonly branch: string) {}

  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return this.contract; }

  /** Use the stable Dex call identity without sending an unsupported provider key. */
  idempotencyKey(callID: string, input: Input): string {
    void input;
    return callID;
  }

  abstract invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;

  protected async write(call: Call, path: string, payload: Record<string, unknown>, decode: (raw: unknown) => Output,
    options: { candidate?: boolean; notFoundBranch?: boolean } = {},
  ): Promise<MutationAttempt<Output>> {
    const response = await this.client.post(call, path, payload);
    const isRetry = call.context.attempt > 1;
    if (response.error === 'credential') {
      if (isRetry) return this.retry('TRANSPORT', 'Earlier Ashby write remains unconfirmed');
      return this.terminal('defect', 'AUTHENTICATION', 'Ashby credentials are unavailable');
    }
    if (response.error === 'request') return this.retry('TRANSPORT', 'Ashby write request failed');
    if (response.status === 429) return this.retry('RATE_LIMIT', 'Ashby rate limited the write', response.retryAfterMs);
    if (response.status === 408 || response.status >= 500)
      return this.retry('AVAILABILITY', 'Ashby is temporarily unavailable', response.retryAfterMs);
    if (response.status !== 200) {
      if (response.error || isRetry || !isHTTPRefusal(response.status, response.body))
        return this.retry('TRANSPORT', 'Ashby write outcome is unknown', options.candidate ? 0 : response.retryAfterMs);
      return this.rejection(options.notFoundBranch === true && response.status === 404);
    }
    if (response.error === 'tooLarge') return this.retry('RESPONSE_TOO_LARGE', 'Ashby write response exceeded its limit');
    if (response.error) return this.retry('TRANSPORT', 'Ashby write response was interrupted');
    try {
      const document = object(JSON.parse(Buffer.from(response.body).toString('utf8')));
      if (document.success === false) {
        if (document.results != null) object(document.results);
        const code = text(object(document.errorInfo), 'code');
        if (!(options.candidate ? code.trim() : code)) throw new TypeError('Ashby write error code is missing');
        if (isRetry || !isBusinessRefusal(document, code)) return this.retry('TRANSPORT', 'Earlier Ashby write remains unconfirmed');
        return this.rejection(options.notFoundBranch === true && code === 'candidate_not_found');
      }
      if (document.success !== true) throw new TypeError('Ashby write confirmation is missing');
      return newMutationBranch(this.branch, decode(document.results));
    } catch { return this.retry('PROTOCOL', 'Ashby write result cannot be confirmed'); }
  }

  private rejection(notFound: boolean): MutationAttempt<Output> {
    if (notFound) return this.terminal('notFound', 'NOT_FOUND', 'Ashby did not find the candidate');
    return this.terminal('providerRejected', 'PROVIDER_REJECTION', 'Ashby rejected the write');
  }

  protected invalid(): MutationAttempt<Output> {
    return this.terminal('defect', 'VALIDATION', 'Ashby write input is invalid');
  }

  protected terminal(branch: string, kind: Failure['kind'], message: string): MutationAttempt<Output> {
    return newMutationBranch(branch, this.empty(), {}, this.failure(kind, message));
  }

  protected retry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }

  protected failure(kind: Failure['kind'], message: string): Failure {
    return { provider: 'ashby', operation: this.contract.operation.operationId, kind, message };
  }
}

function isEmptyResponseField(value: unknown, allowEmptyString = false): boolean {
  return value == null || (typeof value === 'object' && Object.keys(value).length === 0)
    || (allowEmptyString && value === '');
}

/** Check for a diagnostic response without an accepted resource. */
export function isHTTPRefusal(status: number, body: Uint8Array): boolean {
  if (!refusalStatuses.has(status)) return false;
  try {
    const response = object(JSON.parse(Buffer.from(body).toString('utf8')));
    return response.success !== true && ['data', 'result', 'results'].every(field => isEmptyResponseField(response[field]))
      && ['code', 'message', 'error', 'errors', 'errorInfo'].some(field => !isEmptyResponseField(response[field], true));
  } catch { return false; }
}

/** Check that the provider explicitly refused the requested write. */
export function isBusinessRefusal(document: Record<string, unknown>, code: string): boolean {
  return Boolean(code.trim()) && isEmptyResponseField(document.data) && isEmptyResponseField(document.results);
}

export function validIDs(...values: string[]): boolean {
  return values.every(isValidCandidateID);
}

export function confirmed<Output>(value: Output, matches: (value: Output) => boolean): Output {
  if (!matches(value)) throw new TypeError('Ashby returned a different resource or outcome');
  return value;
}

function candidateWrite(raw: unknown, candidateID: string, name?: string): models.CandidateProfile {
  const profile = candidate(raw, true);
  if (profile.id.toLowerCase() !== candidateID.toLowerCase() || !profile.createdAt.trim() || !profile.updatedAt.trim()
    || (name !== undefined && profile.name !== name)) throw new TypeError('Ashby did not confirm the candidate change');
  return profile;
}

function scheduleWithoutEvent(raw: unknown, eventID: string, scheduleID: string): models.InterviewScheduleSummary {
  const { interviewEvents } = object(raw);
  if (!Array.isArray(interviewEvents) || interviewEvents.some(event => event != null && text(object(event), 'id') === eventID))
    throw new TypeError('Ashby did not confirm the event removal');
  return confirmed(schedule(raw), value => value.id === scheduleID);
}

const jsonValue = z.json();

function feedbackFields(fields: models.SubmitApplicationFeedbackInput['fieldSubmissions']): Array<{ path: string; value: unknown }> {
  if (!fields || fields.length === 0 || fields.length > 100) throw new TypeError('Ashby feedback field count is invalid');
  return fields.map(({ path, value }) => {
    if (!path.trim() || Buffer.byteLength(path) > 256 || !jsonValue.safeParse(value).success || Buffer.byteLength(JSON.stringify(value)) > 8192)
      throw new TypeError('Ashby feedback field is invalid');
    return { path, value };
  });
}

function feedbackSubmission(raw: unknown): models.FeedbackSubmissionReceipt {
  return { submissionId: uuid(object(object(raw).submittedFormInstance), 'id') };
}

function deletedApplication(raw: unknown): models.DeletedApplication {
  return { applicationId: uuid(object(raw), 'applicationId') };
}


/** Submit or replace feedback for an interview event and user. */
export class SubmitApplicationFeedbackOperation extends AshbyMutation<models.SubmitApplicationFeedbackInput, models.FeedbackSubmissionReceipt> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.SubmitApplicationFeedbackDefinition, () => ({ submissionId: '' }), 'submitted'); }

  /** Validate inputs and send the Ashby write. */
  async invoke(call: Call, input: models.SubmitApplicationFeedbackInput): Promise<MutationAttempt<models.FeedbackSubmissionReceipt>> {
    if (!validIDs(input.applicationId, input.formDefinitionId, input.userId, input.interviewEventId)) return this.invalid();
    let fields: ReturnType<typeof feedbackFields>;
    try { fields = feedbackFields(input.fieldSubmissions); }
    catch { return this.invalid(); }
    return this.write(call, '/applicationFeedback.submit', { applicationId: input.applicationId, formDefinitionId: input.formDefinitionId, userId: input.userId, interviewEventId: input.interviewEventId, feedbackForm: { fieldSubmissions: fields } },
      feedbackSubmission);
  }
}


/** Cancel an existing interview schedule. */
export class CancelInterviewScheduleOperation extends AshbyMutation<models.CancelInterviewScheduleInput, models.InterviewScheduleSummary> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.CancelInterviewScheduleDefinition, () => ({ id: '', applicationId: '', interviewStageId: '', status: '', createdAt: '', updatedAt: '' }), 'cancelled'); }

  /** Validate inputs and send the Ashby write. */
  async invoke(call: Call, input: models.CancelInterviewScheduleInput): Promise<MutationAttempt<models.InterviewScheduleSummary>> {
    if (!validIDs(input.interviewScheduleId)) return this.invalid();
    return this.write(call, '/interviewSchedule.cancel', { id: input.interviewScheduleId, allowReschedule: false },
      raw => confirmed(schedule(raw), value => value.id === input.interviewScheduleId && value.status === 'Cancelled'));
  }
}


/** Cancel one event on an API-created interview schedule. */
export class CancelInterviewEventOperation extends AshbyMutation<models.CancelInterviewEventInput, models.InterviewScheduleSummary> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.CancelInterviewEventDefinition, () => ({ id: '', applicationId: '', interviewStageId: '', status: '', createdAt: '', updatedAt: '' }), 'cancelled'); }

  /** Validate inputs and send the Ashby write. */
  async invoke(call: Call, input: models.CancelInterviewEventInput): Promise<MutationAttempt<models.InterviewScheduleSummary>> {
    if (!validIDs(input.interviewScheduleId, input.interviewEventId)) return this.invalid();
    return this.write(call, '/interviewSchedule.update', { interviewScheduleId: input.interviewScheduleId, interviewEventIdToCancel: input.interviewEventId, allowFeedbackDeletion: false },
      raw => scheduleWithoutEvent(raw, input.interviewEventId, input.interviewScheduleId));
  }
}


/** Transfer an Ashby application to an absolute job and stage. */
export class TransferApplicationOperation extends AshbyMutation<models.TransferApplicationInput, models.ApplicationSummary> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.TransferApplicationDefinition, () => ({ id: '', candidateId: '', jobId: '', interviewStageId: '', status: '', createdAt: '', updatedAt: '' }), 'transferred'); }

  /** Validate inputs and send the Ashby write. */
  async invoke(call: Call, input: models.TransferApplicationInput): Promise<MutationAttempt<models.ApplicationSummary>> {
    if (!validIDs(input.applicationId, input.jobId, input.interviewPlanId, input.interviewStageId)) return this.invalid();
    return this.write(call, '/application.transfer', { applicationId: input.applicationId, jobId: input.jobId, interviewPlanId: input.interviewPlanId, interviewStageId: input.interviewStageId, startAutomaticActivities: false },
      raw => confirmed(application(raw), value => value.id === input.applicationId && value.jobId === input.jobId && value.interviewStageId === input.interviewStageId));
  }
}


/** Replace an Ashby application's source. */
export class SetApplicationSourceOperation extends AshbyMutation<models.SetApplicationSourceInput, models.ApplicationSummary> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.SetApplicationSourceDefinition, () => ({ id: '', candidateId: '', jobId: '', interviewStageId: '', status: '', createdAt: '', updatedAt: '' }), 'set'); }

  /** Validate inputs and send the Ashby write. */
  async invoke(call: Call, input: models.SetApplicationSourceInput): Promise<MutationAttempt<models.ApplicationSummary>> {
    if (!validIDs(input.applicationId, input.sourceId)) return this.invalid();
    return this.write(call, '/application.changeSource', { applicationId: input.applicationId, sourceId: input.sourceId },
      raw => confirmed(application(raw), value => value.id === input.applicationId));
  }
}


/** Delete an Ashby application by ID. */
export class DeleteApplicationOperation extends AshbyMutation<models.DeleteApplicationInput, models.DeletedApplication> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.DeleteApplicationDefinition, () => ({ applicationId: '' }), 'deleted'); }

  /** Validate inputs and send the Ashby write. */
  async invoke(call: Call, input: models.DeleteApplicationInput): Promise<MutationAttempt<models.DeletedApplication>> {
    if (!validIDs(input.applicationId)) return this.invalid();
    return this.write(call, '/application.delete', { applicationId: input.applicationId },
      raw => confirmed(deletedApplication(raw), value => value.applicationId === input.applicationId));
  }
}


/** Replace an Ashby job title by ID. */
export class UpdateJobTitleOperation extends AshbyMutation<models.UpdateJobTitleInput, models.JobSummary> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.UpdateJobTitleDefinition, () => ({ id: '', title: '', status: '', createdAt: '', updatedAt: '' }), 'updated'); }

  /** Validate inputs and send the Ashby write. */
  async invoke(call: Call, input: models.UpdateJobTitleInput): Promise<MutationAttempt<models.JobSummary>> {
    if (!validIDs(input.jobId) || !input.title.trim() || Buffer.byteLength(input.title) > 512) return this.invalid();
    return this.write(call, '/job.update', { jobId: input.jobId, title: input.title },
      raw => confirmed(job(raw), value => value.id.toLowerCase() === input.jobId.toLowerCase() && value.title === input.title));
  }
}


/** Set an Ashby job status to Draft, Open, Closed, or Archived. */
export class SetJobStatusOperation extends AshbyMutation<models.SetJobStatusInput, models.JobSummary> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.SetJobStatusDefinition, () => ({ id: '', title: '', status: '', createdAt: '', updatedAt: '' }), 'set'); }

  /** Validate inputs and send the Ashby write. */
  async invoke(call: Call, input: models.SetJobStatusInput): Promise<MutationAttempt<models.JobSummary>> {
    if (!validIDs(input.jobId) || !['Draft', 'Open', 'Closed', 'Archived'].includes(input.status) || (input.closeReasonId && (input.status !== 'Closed' || !validIDs(input.closeReasonId)))) return this.invalid();
    return this.write(call, '/job.setStatus', { jobId: input.jobId, status: input.status, ...(input.closeReasonId ? { closeReasonId: input.closeReasonId } : {}) },
      raw => confirmed(job(raw), value => value.id.toLowerCase() === input.jobId.toLowerCase() && value.status === input.status));
  }
}


/** Add a candidate to an existing Ashby project. */
export class AddCandidateProjectOperation extends AshbyMutation<models.CandidateProjectInput, models.CandidateProfile> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.AddCandidateProjectDefinition, () => ({ id: '', name: '', createdAt: '', updatedAt: '' }), 'added'); }

  /** Validate inputs and send the Ashby write. */
  async invoke(call: Call, input: models.CandidateProjectInput): Promise<MutationAttempt<models.CandidateProfile>> {
    if (!validIDs(input.candidateId, input.projectId)) return this.invalid();
    return this.write(call, '/candidate.addProject', { candidateId: input.candidateId, projectId: input.projectId },
      raw => candidateWrite(raw, input.candidateId), { candidate: true });
  }
}


/** Remove a candidate from an Ashby project. */
export class RemoveCandidateProjectOperation extends AshbyMutation<models.CandidateProjectInput, models.CandidateProfile> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.RemoveCandidateProjectDefinition, () => ({ id: '', name: '', createdAt: '', updatedAt: '' }), 'removed'); }

  /** Validate inputs and send the Ashby write. */
  async invoke(call: Call, input: models.CandidateProjectInput): Promise<MutationAttempt<models.CandidateProfile>> {
    if (!validIDs(input.candidateId, input.projectId)) return this.invalid();
    return this.write(call, '/candidate.removeProject', { candidateId: input.candidateId, projectId: input.projectId },
      raw => candidateWrite(raw, input.candidateId), { candidate: true });
  }
}


/** Add an existing tag to a candidate. */
export class AddCandidateTagOperation extends AshbyMutation<models.CandidateTagInput, models.CandidateProfile> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.AddCandidateTagDefinition, () => ({ id: '', name: '', createdAt: '', updatedAt: '' }), 'added'); }

  /** Validate inputs and send the Ashby write. */
  async invoke(call: Call, input: models.CandidateTagInput): Promise<MutationAttempt<models.CandidateProfile>> {
    if (!validIDs(input.candidateId, input.tagId)) return this.invalid();
    return this.write(call, '/candidate.addTag', { candidateId: input.candidateId, tagId: input.tagId },
      raw => candidateWrite(raw, input.candidateId), { candidate: true });
  }
}


/** Remove an existing tag from a candidate. */
export class RemoveCandidateTagOperation extends AshbyMutation<models.CandidateTagInput, models.CandidateProfile> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.RemoveCandidateTagDefinition, () => ({ id: '', name: '', createdAt: '', updatedAt: '' }), 'removed'); }

  /** Validate inputs and send the Ashby write. */
  async invoke(call: Call, input: models.CandidateTagInput): Promise<MutationAttempt<models.CandidateProfile>> {
    if (!validIDs(input.candidateId, input.tagId)) return this.invalid();
    return this.write(call, '/candidate.removeTag', { candidateId: input.candidateId, tagId: input.tagId },
      raw => candidateWrite(raw, input.candidateId), { candidate: true });
  }
}


/** Replace a candidate's display name by ID. */
export class UpdateCandidateOperation extends AshbyMutation<models.UpdateCandidateInput, models.CandidateProfile> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) { super(client, definitions.UpdateCandidateDefinition, () => ({ id: '', name: '', createdAt: '', updatedAt: '' }), 'updated'); }

  /** Validate inputs and send the Ashby write. */
  async invoke(call: Call, input: models.UpdateCandidateInput): Promise<MutationAttempt<models.CandidateProfile>> {
    if (!validIDs(input.candidateId) || !input.name.trim() || Buffer.byteLength(input.name) > 512) return this.invalid();
    return this.write(call, '/candidate.update', { candidateId: input.candidateId, name: input.name },
      raw => candidateWrite(raw, input.candidateId, input.name), { candidate: true, notFoundBranch: true });
  }
}
