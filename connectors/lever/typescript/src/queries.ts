// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { isIP } from 'node:net';
import { newQueryBranch, newQueryRetry, type Call, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import * as definitions from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';
import type * as models from './generated/models.js';
import { isValidOpportunityID, type LeverClient } from './client.js';

interface ReadSpecification<Input, Output> {
  definition: QueryDefinition;
  success: 'found' | 'listed';
  invalidInput: string;
  empty: () => Output;
  path: (input: Input) => string | undefined;
  decode: (body: Record<string, unknown>) => Output;
}

class ReadOperation<Input, Output> implements Query<Input, Output> {
  constructor(private readonly client: LeverClient, private readonly specification: ReadSpecification<Input, Output>) {}

  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition { return this.specification.definition; }

  /** Validate input, read the bounded response, and classify the provider outcome. */
  async invoke(call: Call, input: Input): Promise<QueryAttempt<Output>> {
    const { success, invalidInput, empty, decode } = this.specification;
    const failure = (kind: Failure['kind'], message: string): Failure =>
      ({ provider: 'lever', operation: this.specification.definition.operation.operationId, kind, message });
    const branch = (id: string, kind: Failure['kind'], message: string): QueryAttempt<Output> =>
      newQueryBranch(id, empty(), {}, failure(kind, message));
    const retry = (kind: Failure['kind'], message: string, delay = 0): QueryAttempt<Output> =>
      newQueryRetry(failure(kind, message), delay);
    const path = this.specification.path(input);
    if (!path) return branch('defect', 'VALIDATION', invalidInput);
    const response = await this.client.request(call, 'GET', path);
    if (response.error === 'credential') return branch('defect', 'AUTHENTICATION', 'Lever credentials are unavailable');
    if (response.error === 'request') return retry('TRANSPORT', 'Lever request failed');
    if (response.status === 429) return retry('RATE_LIMIT', 'Lever rate limited the request', response.retryAfterMs);
    if (response.status === 408 || response.status >= 500) return retry('AVAILABILITY', 'Lever is temporarily unavailable', response.retryAfterMs);
    if (response.status === 404 && success === 'found') return branch('notFound', 'NOT_FOUND', 'Lever did not find the resource');
    if (response.status !== 200) return branch('providerRejected', 'PROVIDER_REJECTION', `Lever rejected HTTP ${response.status}`);
    if (response.error === 'tooLarge') return branch('invalidResponse', 'RESPONSE_TOO_LARGE', 'Lever response exceeded the configured limit');
    if (response.error) return retry('TRANSPORT', 'Lever response was interrupted');
    try {
      return newQueryBranch(success, decode(object(parseJSONNumberTokens(Buffer.from(response.body).toString('utf8')))));
    } catch {
      return branch('invalidResponse', 'PROTOCOL', 'Lever returned invalid resource JSON');
    }
  }
}

/** List one filtered page of candidate opportunities. */
export class ListOpportunitiesOperation extends ReadOperation<models.ListOpportunitiesInput, models.OpportunitiesPage> {
  /** Bind the provider client. */
  constructor(client: LeverClient) {
    super(client, {
      definition: definitions.ListOpportunitiesDefinition, success: 'listed', invalidInput: 'opportunity filter is invalid',
      empty: () => ({ opportunities: [], nextOffset: '' }),
      path: input => {
        const { offset = '', email = '', stageId = '', limit = 0 } = input;
        if (!Number.isInteger(limit) || limit < 0 || limit > 100 || !isValidCursor(offset) ||
          (email !== '' && !isValidEmail(email)) || (stageId !== '' && !isValidOpportunityID(stageId))) return undefined;
        return withQuery('/opportunities', { email, limit: limit > 0 ? String(limit) : '', offset, stage_id: stageId });
      },
      decode: body => {
        const nextOffset = body.next ?? '';
        if (!isValidCursor(nextOffset) || body.hasNext !== (nextOffset !== '')) throw new TypeError('invalid opportunity cursor');
        return { opportunities: array(body.data).map(opportunity), nextOffset };
      },
    });
  }
}

/** Read one posting's title and state. */
export class GetPostingOperation extends ReadOperation<models.GetPostingInput, models.Posting> {
  /** Bind the provider client. */
  constructor(client: LeverClient) {
    super(client, {
      definition: definitions.GetPostingDefinition, success: 'found', invalidInput: 'posting ID is invalid',
      empty: () => ({ id: '', title: '', state: '' }),
      path: input => isValidOpportunityID(input.id) ? `/postings/${input.id}` : undefined,
      decode: body => posting(body.data),
    });
  }
}

/** List visible postings with an optional state filter. */
export class ListPostingsOperation extends ReadOperation<models.ListPostingsInput, models.PostingsPage> {
  /** Bind the provider client. */
  constructor(client: LeverClient) {
    super(client, {
      definition: definitions.ListPostingsDefinition, success: 'listed', invalidInput: 'posting state is invalid',
      empty: () => ({ postings: [] }),
      path: ({ state = '' }) => state === '' || isValidPostingState(state) ? withQuery('/postings', { state }) : undefined,
      decode: body => ({ postings: array(body.data).map(posting) }),
    });
  }
}

/** Read one note's metadata without exposing candidate note text. */
export class GetNoteOperation extends ReadOperation<models.GetNoteInput, models.NoteSummary> {
  /** Bind the provider client. */
  constructor(client: LeverClient) {
    super(client, {
      definition: definitions.GetNoteDefinition, success: 'found', invalidInput: 'note or opportunity ID is invalid',
      empty: () => ({ id: '', createdAt: 0, commentCount: 0 }),
      path: input => isValidOpportunityID(input.opportunityId) && isValidOpportunityID(input.noteId)
        ? `/opportunities/${input.opportunityId}/notes/${input.noteId}` : undefined,
      decode: body => note(body.data),
    });
  }
}

/** List note metadata for one opportunity. */
export class ListNotesOperation extends ReadOperation<models.ListNotesInput, models.NotesPage> {
  /** Bind the provider client. */
  constructor(client: LeverClient) {
    super(client, {
      definition: definitions.ListNotesDefinition, success: 'listed', invalidInput: 'opportunity ID is invalid',
      empty: () => ({ notes: [] }),
      path: input => isValidOpportunityID(input.opportunityId) ? `/opportunities/${input.opportunityId}/notes` : undefined,
      decode: body => ({ notes: array(body.data).map(note) }),
    });
  }
}

/** Read one interview's non-content scheduling metadata. */
export class GetInterviewOperation extends ReadOperation<models.GetInterviewInput, models.InterviewSummary> {
  /** Bind the provider client. */
  constructor(client: LeverClient) {
    super(client, {
      definition: definitions.GetInterviewDefinition, success: 'found', invalidInput: 'opportunity or interview ID is invalid',
      empty: () => ({ id: '', panelId: '', date: 0, durationMinutes: 0 }),
      path: input => isValidOpportunityID(input.opportunityId) && isValidOpportunityID(input.interviewId)
        ? `/opportunities/${input.opportunityId}/interviews/${input.interviewId}` : undefined,
      decode: body => interview(body.data),
    });
  }
}

/** List scheduling metadata for one opportunity. */
export class ListInterviewsOperation extends ReadOperation<models.ListInterviewsInput, models.InterviewsPage> {
  /** Bind the provider client. */
  constructor(client: LeverClient) {
    super(client, {
      definition: definitions.ListInterviewsDefinition, success: 'listed', invalidInput: 'opportunity ID is invalid',
      empty: () => ({ interviews: [] }),
      path: input => isValidOpportunityID(input.opportunityId) ? `/opportunities/${input.opportunityId}/interviews` : undefined,
      decode: body => ({ interviews: array(body.data).map(interview) }),
    });
  }
}

/** Read one user's role and activation state. */
export class GetUserOperation extends ReadOperation<models.GetUserInput, models.UserSummary> {
  /** Bind the provider client. */
  constructor(client: LeverClient) {
    super(client, {
      definition: definitions.GetUserDefinition, success: 'found', invalidInput: 'user ID is invalid',
      empty: () => ({ id: '', accessRole: '', active: false }),
      path: input => isValidOpportunityID(input.id) ? `/users/${input.id}` : undefined,
      decode: body => user(body.data),
    });
  }
}

/** List users' roles and activation states with optional filters. */
export class ListUsersOperation extends ReadOperation<models.ListUsersInput, models.UsersPage> {
  /** Bind the provider client. */
  constructor(client: LeverClient) {
    super(client, {
      definition: definitions.ListUsersDefinition, success: 'listed', invalidInput: 'email filter is invalid',
      empty: () => ({ users: [] }),
      path: ({ email = '', includeDeactivated }) => email === '' || isValidEmail(email)
        ? withQuery('/users', { email, includeDeactivated: includeDeactivated ? 'true' : '' }) : undefined,
      decode: body => ({ users: array(body.data).map(user) }),
    });
  }
}

function opportunity(value: unknown): models.OpportunityStage {
  const data = object(value);
  return { id: id(data.id), name: nonblank(data.name), stage: id(data.stage) };
}

/** Shared by the Lever read and write operations. @internal */
export function posting(value: unknown): models.Posting {
  const data = object(value);
  if (!isValidPostingState(data.state)) throw new TypeError('invalid posting state');
  return { id: id(data.id), title: nonblank(data.text), state: data.state };
}

/** Shared by the Lever note reads and creation read-back. @internal */
export function note(value: unknown): models.NoteSummary {
  const data = object(value);
  return { id: id(data.id), createdAt: positiveInteger(data.createdAt), commentCount: array(data.fields).length };
}

/** Shared by the Lever read and write operations. @internal */
export function interview(value: unknown): models.InterviewSummary {
  const data = object(value);
  return { id: id(data.id), panelId: id(data.panel), date: positiveInteger(data.date), durationMinutes: positiveInteger(data.duration) };
}

/** Shared by the Lever read and write operations. @internal */
export function user(value: unknown): models.UserSummary {
  const data = object(value);
  if (data.deactivatedAt != null) decodeSignedInteger(data.deactivatedAt);
  return { id: id(data.id), accessRole: nonblank(data.accessRole), active: data.deactivatedAt == null };
}

/** Shared by the Lever read and write operations. @internal */
export function object(value: unknown): Record<string, unknown> {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) throw new TypeError('expected a Lever object');
  return value as Record<string, unknown>;
}

function array(value: unknown): unknown[] {
  if (!Array.isArray(value)) throw new TypeError('expected a Lever list');
  return value;
}

/** Shared by the Lever read and write operations. @internal */
export function id(value: unknown): string {
  if (!isValidOpportunityID(value)) throw new TypeError('invalid Lever ID');
  return value;
}

function nonblank(value: unknown): string {
  if (typeof value !== 'string' || !value.trim()) throw new TypeError('missing Lever string');
  return value;
}

/** Shared by the Lever read and write operations. @internal */
export function positiveInteger(value: unknown): models.SignedInteger {
  const parsed = decodeSignedInteger(value);
  if (typeof parsed === 'number' ? parsed <= 0 : BigInt(parsed.rawJSON) <= 0n) throw new TypeError('invalid positive Lever integer');
  return parsed;
}

const postingStates = new Set(['published', 'internal', 'closed', 'draft', 'pending', 'rejected']);
/** Shared by the Lever read and write operations. @internal */
export function isValidPostingState(value: unknown): value is string {
  return typeof value === 'string' && postingStates.has(value);
}

function isValidCursor(value: unknown): value is string {
  return typeof value === 'string' && !/\p{Cs}/u.test(value) && !/\p{Cc}/u.test(value) && Buffer.byteLength(value) <= 2048;
}

const mailAtom = String.raw`[^\x00-\x20\x7f()<>\[\]:;@\\,."]+`;
const mailDotAtom = new RegExp(`^${mailAtom}(?:\\.${mailAtom})*$`, 'u');
/** Shared by the Lever read and write operations. @internal */
export function isValidEmail(value: unknown): value is string {
  if (typeof value !== 'string' || /^\p{White_Space}|\p{White_Space}$/u.test(value) ||
    /\p{Cs}/u.test(value) || Buffer.byteLength(value) > 320) return false;
  const separator = value.indexOf('@');
  if (separator < 0 || !mailDotAtom.test(value.slice(0, separator))) return false;
  const domain = value.slice(separator + 1);
  return mailDotAtom.test(domain) || (domain.startsWith('[') && domain.endsWith(']') &&
    !domain.includes('%') && isIP(domain.slice(1, -1)) !== 0);
}


/** Shared by the Lever read and write operations. @internal */
export function withQuery(path: string, params: Record<string, string>): string {
  const encode = (value: string) => encodeURIComponent(value).replace(/%20/g, '+').replace(/[!'()*]/g,
    character => '%' + character.charCodeAt(0).toString(16).toUpperCase());
  const query = Object.keys(params).sort().flatMap(key => params[key] ? [`${encode(key)}=${encode(params[key])}`] : []).join('&');
  return query ? `${path}?${query}` : path;
}
