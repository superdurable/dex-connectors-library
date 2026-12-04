// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { isIP } from 'node:net';
import { newQueryBranch, newQueryRetry, type Call, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { isValidCandidateID, type AshbyClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';

const trimErrorCode = new Set(['listCandidateNotes', 'listCandidateProjects', 'searchCandidates', 'listCandidates']);
const addressSpecials = '()<>[]:;@\\,"';

class AshbyQuery<Input, Output> implements Query<Input, Output> {
  constructor(private readonly client: AshbyClient, private readonly contract: QueryDefinition,
    private readonly path: string, private readonly empty: () => Output,
    private readonly request: (input: Input) => Record<string, unknown>,
    private readonly decode: (document: Record<string, unknown>) => Output, private readonly branch: string) {}

  /** Return the generated Query contract. */
  definition(): QueryDefinition { return this.contract; }

  /** Validate inputs and classify the response without returning private fields. */
  async invoke(call: Call, input: Input): Promise<QueryAttempt<Output>> {
    let request: Record<string, unknown>;
    try { request = this.request(input); }
    catch { return this.terminal('defect', 'VALIDATION', 'Ashby query input is invalid'); }
    const response = await this.client.post(call, this.path, request);
    if (response.error === 'credential') return this.terminal('defect', 'AUTHENTICATION', 'Ashby credentials are unavailable');
    if (response.error === 'request') return newQueryRetry(this.failure('TRANSPORT', 'Ashby query failed'));
    if (response.status === 429) return newQueryRetry(this.failure('RATE_LIMIT', 'Ashby rate limited the query'), response.retryAfterMs);
    if (response.status === 408 || response.status >= 500)
      return newQueryRetry(this.failure('AVAILABILITY', 'Ashby query unavailable'), response.retryAfterMs);
    if (response.status !== 200) return this.terminal('providerRejected', 'PROVIDER_REJECTION', 'Ashby rejected the query');
    if (response.error === 'tooLarge') return this.terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Ashby response exceeded its limit');
    if (response.error) return newQueryRetry(this.failure('TRANSPORT', 'Ashby response interrupted'));
    try {
      const document = object(JSON.parse(Buffer.from(response.body).toString('utf8')));
      if (document.success === false) {
        const code = text(object(document.errorInfo), 'code');
        if (!(trimErrorCode.has(this.contract.operation.operationId) ? code.trim() : code))
          throw new TypeError('Ashby error code missing');
        return this.terminal('providerRejected', 'PROVIDER_REJECTION', 'Ashby rejected the query');
      }
      if (document.success !== true) throw new TypeError('Ashby confirmation missing');
      return newQueryBranch(this.branch, this.decode(document));
    } catch { return this.terminal('invalidResponse', 'PROTOCOL', 'Ashby query response is invalid'); }
  }

  private terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<Output> {
    return newQueryBranch(branch, this.empty(), {}, this.failure(kind, message));
  }

  private failure(kind: Failure['kind'], message: string): Failure {
    return { provider: 'ashby', operation: this.contract.operation.operationId, kind, message };
  }
}

function idRequest(field: string, identity: string): Record<string, unknown> {
  if (!isValidCandidateID(identity)) throw new TypeError('Ashby identity is not a UUID');
  return { [field]: identity };
}

function pageRequest(cursor = '', limit = 0, defaultLimit = 0): Record<string, unknown> {
  validateLimit(limit);
  if (Buffer.byteLength(cursor) > 1024) throw new TypeError('Ashby cursor is too long');
  return { ...(cursor ? { cursor } : {}), ...(limit || defaultLimit ? { limit: limit || defaultLimit } : {}) };
}

function validateLimit(limit: number): void {
  if (!Number.isInteger(limit) || limit < 0 || limit > 100) throw new TypeError('Ashby limit is invalid');
}

function jobSearchRequest(input: models.SearchJobsInput): Record<string, unknown> {
  const title = input.title ?? '', requisitionId = input.requisitionId ?? '';
  if ((!title.trim() && !requisitionId.trim()) || Buffer.byteLength(title) > 512 || Buffer.byteLength(requisitionId) > 256)
    throw new TypeError('Ashby job search is invalid');
  return searchRequest({ title, requisitionId }, input.limit);
}

function candidateSearchRequest(input: models.SearchCandidatesInput): Record<string, unknown> {
  const name = input.name ?? '', email = input.email ?? '';
  if ((!name.trim() && !email.trim()) || Buffer.byteLength(name) > 512 || Buffer.byteLength(email) > 320 || (email && !isValidEmail(email)))
    throw new TypeError('Ashby candidate search is invalid');
  return searchRequest({ name, email }, input.limit);
}

function searchRequest(fields: Record<string, string>, limit = 0): Record<string, unknown> {
  validateLimit(limit);
  return { ...Object.fromEntries(Object.entries(fields).filter(([, value]) => value !== '')), ...(limit ? { limit } : {}) };
}

export function isValidEmail(value: string): boolean {
  const at = value.indexOf('@');
  if (at < 1 || !dotAtom(value.slice(0, at))) return false;
  const domain = value.slice(at + 1);
  if (domain.startsWith('[') && domain.endsWith(']')) {
    const literal = domain.slice(1, -1);
    return !literal.includes('%') && isIP(literal) !== 0;
  }
  return dotAtom(domain);
}

function dotAtom(value: string): boolean {
  return value.split('.').every(part => part.length > 0 && Array.from(part).every(character =>
    character.charCodeAt(0) >= 128 || (character >= '!' && character <= '~' && !addressSpecials.includes(character))));
}

export function object(value: unknown): Record<string, unknown> {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) throw new TypeError('Ashby JSON object missing');
  return value as Record<string, unknown>;
}

export function text(row: Record<string, unknown>, key: string, required = false): string {
  const value = row[key];
  if (value == null && !required) return '';
  if (typeof value !== 'string' || (value === '' && required)) throw new TypeError('Ashby text field invalid');
  return value;
}

export function uuid(row: Record<string, unknown>, key: string, optional = false): string {
  const value = text(row, key);
  if (optional && value === '') return value;
  if (isValidCandidateID(value)) return value;
  throw new TypeError('Ashby UUID field invalid');
}

function boolean(row: Record<string, unknown>, key: string): boolean {
  const value = row[key];
  if (value == null) return false;
  if (typeof value !== 'boolean') throw new TypeError('Ashby boolean field invalid');
  return value;
}

function records<Item>(document: Record<string, unknown>, decode: (value: unknown) => Item): Item[] {
  if (!Array.isArray(document.results)) throw new TypeError('Ashby result list missing');
  return document.results.map(value => decode(value));
}

function page<Item>(document: Record<string, unknown>, decode: (value: unknown) => Item) {
  const nextCursor = text(document, 'nextCursor');
  const moreDataAvailable = boolean(document, 'moreDataAvailable');
  if (moreDataAvailable && !nextCursor) throw new TypeError('Ashby continuation cursor missing');
  return { items: records(document, decode), fields: { ...(nextCursor ? { nextCursor } : {}), moreDataAvailable } };
}


export function application(raw: unknown): models.ApplicationSummary {
  const row = object(raw);
  const status = text(row, 'status');
  if (!['Lead', 'Active', 'Archived', 'Hired'].includes(status)) throw new TypeError('Ashby application status invalid');
  return {
    id: uuid(row, 'id'),
    candidateId: uuid(object(row.candidate), 'id'),
    jobId: uuid(object(row.job), 'id'),
    interviewStageId: uuid(object(row.currentInterviewStage), 'id'),
    status,
    createdAt: text(row, 'createdAt', true),
    updatedAt: text(row, 'updatedAt', true),
  };
}


function feedback(raw: unknown): models.ApplicationFeedbackSummary {
  const row = object(raw);
  return {
    id: uuid(row, 'id'),
    applicationId: uuid(row, 'applicationId'),
    interviewId: uuid(row, 'interviewId', true),
    interviewEventId: uuid(row, 'interviewEventId', true),
    submittedAt: text(row, 'submittedAt', true),
  };
}


function interview(raw: unknown): models.InterviewSummary {
  const row = object(raw);
  const type = text(row, 'type');
  if (!['Assessment', 'Interview', 'InterviewWithoutSchedule', 'TakeHome', 'Debrief'].includes(type)) throw new TypeError('Ashby interview type invalid');
  const jobId = uuid(row, 'jobId', true);
  return {
    id: uuid(row, 'id'),
    title: text(row, 'title', true),
    type,
    ...(jobId ? { jobId } : {}),
  };
}


export function schedule(raw: unknown): models.InterviewScheduleSummary {
  const row = object(raw);
  return {
    id: uuid(row, 'id'),
    applicationId: uuid(row, 'applicationId'),
    interviewStageId: uuid(row, 'interviewStageId'),
    status: text(row, 'status', true),
    createdAt: text(row, 'createdAt', true),
    updatedAt: text(row, 'updatedAt', true),
  };
}


export function job(raw: unknown): models.JobSummary {
  const row = object(raw);
  const status = text(row, 'status');
  if (!['Draft', 'Open', 'Closed', 'Archived'].includes(status)) throw new TypeError('Ashby job status invalid');
  const title = text(row, 'title');
  if (!title.trim()) throw new TypeError('Ashby job title missing');
  return {
    id: uuid(row, 'id'),
    title,
    status,
    createdAt: text(row, 'createdAt', true),
    updatedAt: text(row, 'updatedAt', true),
  };
}


export function note(raw: unknown): models.CandidateNoteSummary {
  const row = object(raw);
  return {
    id: uuid(row, 'id'),
    createdAt: text(row, 'createdAt', true),
    isPrivate: boolean(row, 'isPrivate'),
  };
}


function project(raw: unknown): models.CandidateProjectSummary {
  const row = object(raw);
  const title = text(row, 'title');
  if (!title.trim()) throw new TypeError('Ashby project title missing');
  return {
    id: uuid(row, 'id'),
    title,
    createdAt: text(row, 'createdAt', true),
    isArchived: boolean(row, 'isArchived'),
  };
}


export function candidate(raw: unknown, requireTimestamps = false): models.CandidateProfile {
  const row = object(raw);
  const name = text(row, 'name');
  if (!name.trim()) throw new TypeError('Ashby candidate name missing');
  return {
    id: uuid(row, 'id'),
    name,
    createdAt: text(row, 'createdAt', requireTimestamps),
    updatedAt: text(row, 'updatedAt', requireTimestamps),
  };
}


/** List feedback submission identities for one application. */
export class ListApplicationFeedbackOperation extends AshbyQuery<models.ListApplicationFeedbackInput, models.ApplicationFeedbackPage> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) {
    super(client, definitions.ListApplicationFeedbackDefinition, '/applicationFeedback.list', () => ({ feedback: [], moreDataAvailable: false }),
      input => ({ ...idRequest('applicationId', input.applicationId), ...pageRequest(input.cursor, input.limit) }),
      document => {
      const result = page(document, feedback);
      return { feedback: result.items, ...result.fields };
    }, 'listed');
  }
}


/** List Ashby interview identities and types. */
export class ListInterviewsOperation extends AshbyQuery<models.ListInterviewsInput, models.InterviewPage> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) {
    super(client, definitions.ListInterviewsDefinition, '/interview.list', () => ({ interviews: [], moreDataAvailable: false }),
      input => pageRequest(input.cursor, input.limit),
      document => {
      const result = page(document, interview);
      return { interviews: result.items, ...result.fields };
    }, 'listed');
  }
}


/** Read one Ashby interview identity. */
export class GetInterviewOperation extends AshbyQuery<models.GetInterviewInput, models.InterviewSummary> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) {
    super(client, definitions.GetInterviewDefinition, '/interview.info', () => ({ id: '', title: '', type: '' }),
      input => idRequest('id', input.interviewId),
      document => interview(document.results), 'found');
  }
}


/** List interview schedules for an application. */
export class ListInterviewSchedulesOperation extends AshbyQuery<models.ListInterviewSchedulesInput, models.InterviewSchedulePage> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) {
    super(client, definitions.ListInterviewSchedulesDefinition, '/interviewSchedule.list', () => ({ schedules: [], moreDataAvailable: false }),
      input => ({ ...idRequest('applicationId', input.applicationId), ...pageRequest(input.cursor, input.limit) }),
      document => {
      const result = page(document, schedule);
      return { schedules: result.items, ...result.fields };
    }, 'listed');
  }
}


/** Read one Ashby interview schedule. */
export class GetInterviewScheduleOperation extends AshbyQuery<models.GetInterviewScheduleInput, models.InterviewScheduleSummary> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) {
    super(client, definitions.GetInterviewScheduleDefinition, '/interviewSchedule.info', () => ({ id: '', applicationId: '', interviewStageId: '', status: '', createdAt: '', updatedAt: '' }),
      input => idRequest('id', input.interviewScheduleId),
      document => schedule(document.results), 'found');
  }
}


/** List a bounded page of Ashby application identities. */
export class ListApplicationsOperation extends AshbyQuery<models.ListApplicationsInput, models.ApplicationPage> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) {
    super(client, definitions.ListApplicationsDefinition, '/application.list', () => ({ applications: [], moreDataAvailable: false }),
      input => pageRequest(input.cursor, input.limit),
      document => {
      const result = page(document, application);
      return { applications: result.items, ...result.fields };
    }, 'listed');
  }
}


/** Read one Ashby application identity and stage. */
export class GetApplicationOperation extends AshbyQuery<models.GetApplicationInput, models.ApplicationSummary> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) {
    super(client, definitions.GetApplicationDefinition, '/application.info', () => ({ id: '', candidateId: '', jobId: '', interviewStageId: '', status: '', createdAt: '', updatedAt: '' }),
      input => idRequest('applicationId', input.applicationId),
      document => application(document.results), 'found');
  }
}


/** List a bounded page of Ashby job identities. */
export class ListJobsOperation extends AshbyQuery<models.ListJobsInput, models.JobPage> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) {
    super(client, definitions.ListJobsDefinition, '/job.list', () => ({ jobs: [], moreDataAvailable: false }),
      input => pageRequest(input.cursor, input.limit),
      document => {
      const result = page(document, job);
      return { jobs: result.items, ...result.fields };
    }, 'listed');
  }
}


/** Read one Ashby job identity and status. */
export class GetJobOperation extends AshbyQuery<models.GetJobInput, models.JobSummary> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) {
    super(client, definitions.GetJobDefinition, '/job.info', () => ({ id: '', title: '', status: '', createdAt: '', updatedAt: '' }),
      input => idRequest('id', input.jobId),
      document => job(document.results), 'found');
  }
}


/** Search Ashby jobs by title or requisition ID. */
export class SearchJobsOperation extends AshbyQuery<models.SearchJobsInput, models.JobSearchResults> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) {
    super(client, definitions.SearchJobsDefinition, '/job.search', () => ({ jobs: [] }),
      jobSearchRequest,
      document => ({ jobs: page(document, job).items }), 'found');
  }
}


/** List note identities for a candidate without exposing content or author details. */
export class ListCandidateNotesOperation extends AshbyQuery<models.ListCandidateNotesInput, models.CandidateNotePage> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) {
    super(client, definitions.ListCandidateNotesDefinition, '/candidate.listNotes', () => ({ notes: [], moreDataAvailable: false }),
      input => ({ ...idRequest('candidateId', input.candidateId), ...pageRequest(input.cursor, input.limit, 100) }),
      document => {
      const result = page(document, note);
      return { notes: result.items, ...result.fields };
    }, 'listed');
  }
}


/** List a bounded page of projects associated with one candidate. */
export class ListCandidateProjectsOperation extends AshbyQuery<models.ListCandidateProjectsInput, models.CandidateProjectPage> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) {
    super(client, definitions.ListCandidateProjectsDefinition, '/candidate.listProjects', () => ({ projects: [], moreDataAvailable: false }),
      input => ({ ...idRequest('candidateId', input.candidateId), ...pageRequest(input.cursor, input.limit) }),
      document => {
      const result = page(document, project);
      return { projects: result.items, ...result.fields };
    }, 'listed');
  }
}


/** Search candidate identities by name or email, omitting contact information from results. */
export class SearchCandidatesOperation extends AshbyQuery<models.SearchCandidatesInput, models.CandidateSearchResults> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) {
    super(client, definitions.SearchCandidatesDefinition, '/candidate.search', () => ({ candidates: [] }),
      candidateSearchRequest,
      document => ({ candidates: records(document, raw => candidate(raw, true)) }), 'found');
  }
}


/** List a bounded page of candidate identities without contact information. */
export class ListCandidatesOperation extends AshbyQuery<models.ListCandidatesInput, models.CandidatePage> {
  /** Bind the provider client. */
  constructor(client: AshbyClient) {
    super(client, definitions.ListCandidatesDefinition, '/candidate.list', () => ({ candidates: [], moreDataAvailable: false }),
      input => pageRequest(input.cursor, input.limit),
      document => {
      const result = page(document, candidate);
      const syncToken = text(document, 'syncToken');
      return { candidates: result.items, ...result.fields, ...(syncToken ? { syncToken } : {}) };
    }, 'listed');
  }
}
