// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { definiteRefusalStatuses, hasRefusalDetail, type SentryClient, type SentryResponse } from './client.js';
import * as definitions from './generated/definitions.js';
import { decodeSignedInteger, type SignedInteger } from './generated/models.js';
import type * as models from './generated/models.js';
import { decodeIssue, pathEscape, queryEscape, queryExchange } from './operations.js';

type Document = Record<string, unknown>;
const emptyNamedResource = { id: '', slug: '', name: '' };
const emptyEvent = { id: '', title: '', message: '' };
const emptyIssue = { id: '', shortId: '', title: '', status: '' };
const emptyRelease = { version: '', status: '' };
const malformed = 'provider response is incomplete or malformed';

abstract class Operation<Output> {
  protected abstract readonly operation: string;
  protected abstract readonly empty: Output;

  /** Bind a Sentry client. */
  constructor(protected readonly client: SentryClient) {
    if (!client) throw new TypeError('Sentry client is required');
  }

  protected failure(kind: Failure['kind'], message: string): Failure {
    return { kind, provider: 'sentry', operation: this.operation, message };
  }
}

abstract class SentryQuery<Input, Output> extends Operation<Output> implements Query<Input, Output> {
  protected abstract readonly contract: QueryDefinition;
  /** Return the generated Query contract. */
  definition(): QueryDefinition { return this.contract; }
  /** Execute one Query inside a Dex Step. */
  abstract invoke(call: Call, input: Input): Promise<QueryAttempt<Output>>;

  protected defect(): QueryAttempt<Output> {
    return newQueryBranch('defect', this.empty, {}, this.failure('VALIDATION', 'invalid input'));
  }

  protected async read(call: Call, path: string, branch: string, decode: (value: unknown) => Output): Promise<QueryAttempt<Output>> {
    const outcome = await this.client.exchange(call, this.operation, 'GET', path, undefined, branch === 'found');
    if ('branch' in outcome) return queryExchange(outcome, this.empty);
    try { return newQueryBranch(branch, decode(jsonValue(outcome.body)), {}); }
    catch { return newQueryBranch('invalidResponse', this.empty, {}, this.failure('PROTOCOL', malformed)); }
  }
}

abstract class SentryMutation<Input, Output> extends Operation<Output> implements Mutation<Input, Output> {
  protected abstract readonly contract: MutationDefinition;
  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return this.contract; }
  /** Correlate Dex retries without a Sentry idempotency header. */
  idempotencyKey(callId: string): string { return callId; }
  /** Execute one Mutation inside a Dex Step. */
  abstract invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;

  protected defect(): MutationAttempt<Output> {
    return newMutationBranch('defect', this.empty, {}, this.failure('VALIDATION', 'invalid input'));
  }

  protected retry(kind: Failure['kind'], message: string, retryAfterMs = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), retryAfterMs);
  }

  protected async write(call: Call, method: 'PUT' | 'DELETE', path: string, branch: string,
    decode: (body: Uint8Array) => Output, fields?: Document): Promise<MutationAttempt<Output>> {
    const outcome = await this.client.exchange(call, this.operation, method, path, jsonBody(fields), true);
    if ('branch' in outcome) {
      return outcome.branch === 'retry' ? newMutationRetry(outcome.failure, outcome.retryAfterMs)
        : newMutationBranch(outcome.branch, this.empty, {}, outcome.failure);
    }
    try { return newMutationBranch(branch, decode(outcome.body), {}); }
    catch { return this.retry('PROTOCOL', malformed); }
  }
}

abstract class SentryLimitedWrite<Input, Output> extends SentryMutation<Input, Output> {
  protected async create(call: Call, path: string, fields: Document, decode: (value: unknown) => Output,
    lookup: string, matches: (entity: Output) => boolean, lookupDecode = decode): Promise<MutationAttempt<Output>> {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
    catch { return newMutationBranch('defect', this.empty, {}, this.failure('LOCAL_DEFECT', 'dispatch fence is unavailable')); }
    const decision = await fence.decide();
    if (decision.kind === 'failClosed') return this.retry('AVAILABILITY', 'create checkpoint cannot be trusted');
    if (decision.kind === 'readBackRequired' || decision.kind === 'readBackThenResendAllowed') {
      const state = await this.lookup(call, lookup, lookupDecode, matches);
      if (state === 'retry') return this.retry('AVAILABILITY', 'provider read-back is temporarily unavailable');
      if (decision.kind === 'readBackRequired') return this.uncertain();
    }
    const prior = decision.priorSendUpperBound ?? 0;
    const token = await this.client.resolveToken(call, this.operation);
    if (typeof token !== 'string') {
      if (prior) return this.retry('AVAILABILITY', 'connection unavailable after a possible create');
      try { await fence.recordNotSent(); }
      catch { return this.retry('AVAILABILITY', 'no-send checkpoint unavailable'); }
      return newMutationBranch('defect', this.empty, {}, this.failure('AUTHENTICATION', 'connection credentials or request are invalid'));
    }
    let response: SentryResponse;
    try {
      response = await fence.dispatch(signal => this.client.sendResolved(signal, token, 'POST', path, jsonBody(fields)));
    } catch { return this.retry('AVAILABILITY', 'create dispatch did not start'); }

    const { status, body, failure } = response;
    let delay = response.retryAfterMs;
    if (status === 429 || status === 503) {
      try { await fence.recordCanResend(); }
      catch { return this.retry('AVAILABILITY', 'retry checkpoint unavailable'); }
      return this.retry(status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'provider did not process create', delay);
    }
    if (!failure) {
      if (status === 200 || status === 201) {
        try { return newMutationBranch('created', decode(jsonValue(body)), {}); }
        catch { delay = 0; }
      } else if (!prior && definiteRefusalStatuses.has(status) && hasRefusalDetail(body)) {
        try { await fence.recordCanResend(); }
        catch { return this.retry('AVAILABILITY', 'refusal checkpoint unavailable'); }
        return newMutationBranch('providerRejected', this.empty, {},
          this.failure('PROVIDER_REJECTION', `provider rejected the request with HTTP ${status}`));
      } else if (status !== 408 && status < 500) {
        delay = 0;
      }
    }
    if (prior + 1 < maxSends) return this.retry('AVAILABILITY', 'create outcome is unknown', delay);
    if (await this.lookup(call, lookup, lookupDecode, matches) === 'retry') {
      return this.retry('AVAILABILITY', 'provider read-back is unavailable', delay);
    }
    return this.uncertain();
  }

  private async lookup(call: Call, path: string, decode: (value: unknown) => Output,
    matches: (entity: Output) => boolean): Promise<'matched' | 'absent' | 'conflicted' | 'retry'> {
    const result = await this.client.exchange(call, this.operation, 'GET', path, undefined, true);
    if ('branch' in result) return result.branch === 'notFound' ? 'absent' : 'retry';
    try { return matches(decode(jsonValue(result.body))) ? 'matched' : 'conflicted'; }
    catch { return 'retry'; }
  }

  private uncertain(): MutationAttempt<Output> {
    return newMutationUncertain(this.empty, this.failure('TRANSPORT', 'send cap reached without a request-unique confirmation'), {});
  }
}

function jsonBody(fields: Document | undefined): Uint8Array | undefined {
  return fields === undefined ? undefined : Buffer.from(JSON.stringify(fields), 'utf8');
}

function jsonValue(body: Uint8Array): unknown {
  return JSON.parse(Buffer.from(body).toString('utf8')) as unknown;
}

function record(value: unknown): Document {
  if (value === null) return {};
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error('invalid Sentry resource');
  return value as Document;
}

function string(row: Document, name: string): string {
  const value = row[name] ?? Object.entries(row).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  if (value == null) return '';
  if (typeof value !== 'string') throw new Error('invalid Sentry string');
  return value;
}

function event(value: unknown, requireId = false): models.IssueEvent {
  const row = record(value);
  const resource = { id: string(row, 'id'), title: string(row, 'title'), message: string(row, 'message') };
  if (requireId && !resource.id) throw new Error('event ID is missing');
  return resource;
}

function project(value: unknown, required = 0): models.Project {
  const row = record(value);
  const id = string(row, 'id'), slug = string(row, 'slug'), name = string(row, 'name');
  if (![id, slug, name].slice(0, required).every(Boolean)) throw new Error('project identity is missing');
  return { id, slug, name };
}

function organization(value: unknown, expectedSlug = ''): models.Organization {
  const resource = project(value);
  if (expectedSlug && (resource.slug !== expectedSlug || !valid(resource.id, resource.name))) {
    throw new Error('organization identity is missing');
  }
  return resource;
}

function team(value: unknown, expectedSlug = ''): models.Team {
  const resource = project(value);
  if (!valid(resource.id, resource.slug, resource.name) || (expectedSlug && resource.slug !== expectedSlug)) {
    throw new Error('team identity is missing');
  }
  return resource;
}

function release(value: unknown, expectedVersion = ''): models.Release {
  const row = record(value);
  const version = string(row, 'version');
  if (!version.trim() || (expectedVersion && expectedVersion !== version)) throw new Error('release version is missing');
  const status = string(row, 'status'), ref = string(row, 'ref'), url = string(row, 'url');
  const projects = list(row.projects ?? null, item => ({ slug: string(record(item), 'slug') }), true);
  return { version, status, ...(ref ? { ref } : {}), ...(url ? { url } : {}), ...(projects.length ? { projects } : {}) };
}

function list<Output>(value: unknown, decode: (record: unknown) => Output, nullable = false): Output[] {
  if (nullable && value === null) return [];
  if (!Array.isArray(value)) throw new Error('expected Sentry resource list');
  return value.map(decode);
}

function valid(...segments: string[]): boolean {
  return segments.every(segment => !!segment.trim());
}

function path(...segments: string[]): string {
  return '/' + segments.map(pathEscape).join('/') + '/';
}

function pagePath(base: string, fields: Record<string, string | undefined>): string {
  const query = Object.entries(fields).filter((entry): entry is [string, string] => !!entry[1])
    .sort(([left], [right]) => left < right ? -1 : left > right ? 1 : 0)
    .map(([name, value]) => `${queryEscape(name)}=${queryEscape(value)}`).join('&');
  return query ? base + '?' + query : base;
}

function integer(value: SignedInteger): bigint {
  const parsed = decodeSignedInteger(value);
  return BigInt(typeof parsed === 'number' ? parsed : parsed.rawJSON);
}

function replacement(fields: Document): Document {
  return Object.fromEntries(Object.entries(fields).filter(([, value]) => value !== undefined));
}

function deleted<Output>(body: Uint8Array, output: Output): Output {
  if (body.length) throw new Error('Sentry returned unexpected deletion content');
  return output;
}


/** Create a named team with an explicit slug in an organization. */
export class CreateTeamOperation extends SentryLimitedWrite<models.CreateTeamInput, models.Team> {
  protected readonly operation = 'createTeam';
  protected readonly contract = definitions.CreateTeamDefinition;
  protected readonly empty: models.Team = emptyNamedResource;

  /** Execute the create team operation inside a Dex Step. */
  async invoke(call: Call, input: models.CreateTeamInput): Promise<MutationAttempt<models.Team>> {
    if (!(valid(input.organization, input.slug, input.name))) return this.defect();
    return this.create(call, path('organizations', input.organization, 'teams'), { slug: input.slug, name: input.name },
      value => team(value, input.slug), path('teams', input.organization, input.slug), team => team.name === input.name);
  }
}


/** Retrieve a team by organization and slug. */
export class GetTeamOperation extends SentryQuery<models.GetTeamInput, models.Team> {
  protected readonly operation = 'getTeam';
  protected readonly contract = definitions.GetTeamDefinition;
  protected readonly empty: models.Team = emptyNamedResource;

  /** Execute the get team operation inside a Dex Step. */
  async invoke(call: Call, input: models.GetTeamInput): Promise<QueryAttempt<models.Team>> {
    if (!(valid(input.organization, input.slug))) return this.defect();
    return this.read(call, path('teams', input.organization, input.slug), 'found', value => team(value, input.slug));
  }
}


/** List an organization's teams with cursor and search query. */
export class ListTeamsOperation extends SentryQuery<models.ListTeamsInput, models.TeamPage> {
  protected readonly operation = 'listTeams';
  protected readonly contract = definitions.ListTeamsDefinition;
  protected readonly empty: models.TeamPage = { teams: [] };

  /** Execute the list teams operation inside a Dex Step. */
  async invoke(call: Call, input: models.ListTeamsInput): Promise<QueryAttempt<models.TeamPage>> {
    if (!(valid(input.organization))) return this.defect();
    const endpoint = pagePath(path('organizations', input.organization, 'teams'), { cursor: input.cursor, query: input.query });
    return this.read(call, endpoint, 'listed', value => ({ teams: list(value, team, true) }));
  }
}


/** Replace a team's slug and name. */
export class UpdateTeamOperation extends SentryMutation<models.UpdateTeamInput, models.Team> {
  protected readonly operation = 'updateTeam';
  protected readonly contract = definitions.UpdateTeamDefinition;
  protected readonly empty: models.Team = emptyNamedResource;

  /** Execute the update team operation inside a Dex Step. */
  async invoke(call: Call, input: models.UpdateTeamInput): Promise<MutationAttempt<models.Team>> {
    if (!(valid(input.organization, input.slug, input.newSlug, input.name))) return this.defect();
    return this.write(call, 'PUT', path('teams', input.organization, input.slug), 'updated',
      response => team(jsonValue(response), input.newSlug), { slug: input.newSlug, name: input.name });
  }
}


/** Schedule a team for deletion. */
export class DeleteTeamOperation extends SentryMutation<models.DeleteTeamInput, models.DeletedTeam> {
  protected readonly operation = 'deleteTeam';
  protected readonly contract = definitions.DeleteTeamDefinition;
  protected readonly empty: models.DeletedTeam = { slug: '' };

  /** Execute the delete team operation inside a Dex Step. */
  async invoke(call: Call, input: models.DeleteTeamInput): Promise<MutationAttempt<models.DeletedTeam>> {
    if (!valid(input.organization, input.slug)) return this.defect();
    return this.write(call, 'DELETE', path('teams', input.organization, input.slug), 'deleted',
      response => deleted(response, { slug: input.slug }));
  }
}


/** Create a versioned release for one organization project. */
export class CreateReleaseOperation extends SentryLimitedWrite<models.CreateReleaseInput, models.Release> {
  protected readonly operation = 'createRelease';
  protected readonly contract = definitions.CreateReleaseDefinition;
  protected readonly empty: models.Release = emptyRelease;

  /** Execute the create release operation inside a Dex Step. */
  async invoke(call: Call, input: models.CreateReleaseInput): Promise<MutationAttempt<models.Release>> {
    if (!(valid(input.organization, input.project, input.version))) return this.defect();
    return this.create(call, path('organizations', input.organization, 'releases'), { version: input.version, projects: [input.project] },
      value => release(value, input.version), path('organizations', input.organization, 'releases', input.version), release => release.version === input.version && !!release.projects?.some(project => project.slug === input.project), release);
  }
}


/** Retrieve one organization release by version. */
export class GetReleaseOperation extends SentryQuery<models.GetReleaseInput, models.Release> {
  protected readonly operation = 'getRelease';
  protected readonly contract = definitions.GetReleaseDefinition;
  protected readonly empty: models.Release = emptyRelease;

  /** Execute the get release operation inside a Dex Step. */
  async invoke(call: Call, input: models.GetReleaseInput): Promise<QueryAttempt<models.Release>> {
    if (!(valid(input.organization, input.version))) return this.defect();
    return this.read(call, path('organizations', input.organization, 'releases', input.version), 'found', value => release(value, input.version));
  }
}


/** List one organization's releases with a cursor and query filter. */
export class ListReleasesOperation extends SentryQuery<models.ListReleasesInput, models.ReleasePage> {
  protected readonly operation = 'listReleases';
  protected readonly contract = definitions.ListReleasesDefinition;
  protected readonly empty: models.ReleasePage = { releases: [] };

  /** Execute the list releases operation inside a Dex Step. */
  async invoke(call: Call, input: models.ListReleasesInput): Promise<QueryAttempt<models.ReleasePage>> {
    if (!(valid(input.organization))) return this.defect();
    const endpoint = pagePath(path('organizations', input.organization, 'releases'), { cursor: input.cursor, query: input.query });
    return this.read(call, endpoint, 'listed', value => ({ releases: list(value, release, true) }));
  }
}


/** Replace selected release metadata and status by version. */
export class UpdateReleaseOperation extends SentryMutation<models.UpdateReleaseInput, models.Release> {
  protected readonly operation = 'updateRelease';
  protected readonly contract = definitions.UpdateReleaseDefinition;
  protected readonly empty: models.Release = emptyRelease;

  /** Execute the update release operation inside a Dex Step. */
  async invoke(call: Call, input: models.UpdateReleaseInput): Promise<MutationAttempt<models.Release>> {
    if (!(valid(input.organization, input.version) && ['open', 'archived'].includes(input.status))) return this.defect();
    return this.write(call, 'PUT', path('organizations', input.organization, 'releases', input.version), 'updated',
      response => release(jsonValue(response), input.version), replacement({ status: input.status, ref: input.ref || undefined, url: input.url || undefined }));
  }
}


/** Permanently delete one release by version. */
export class DeleteReleaseOperation extends SentryMutation<models.DeleteReleaseInput, models.DeletedRelease> {
  protected readonly operation = 'deleteRelease';
  protected readonly contract = definitions.DeleteReleaseDefinition;
  protected readonly empty: models.DeletedRelease = { version: '' };

  /** Execute the delete release operation inside a Dex Step. */
  async invoke(call: Call, input: models.DeleteReleaseInput): Promise<MutationAttempt<models.DeletedRelease>> {
    if (!valid(input.organization, input.version)) return this.defect();
    return this.write(call, 'DELETE', path('organizations', input.organization, 'releases', input.version), 'deleted',
      response => deleted(response, { version: input.version }));
  }
}


/** Create a project under one Sentry team with a stable slug. */
export class CreateProjectOperation extends SentryLimitedWrite<models.CreateProjectInput, models.Project> {
  protected readonly operation = 'createProject';
  protected readonly contract = definitions.CreateProjectDefinition;
  protected readonly empty: models.Project = emptyNamedResource;

  /** Execute the create project operation inside a Dex Step. */
  async invoke(call: Call, input: models.CreateProjectInput): Promise<MutationAttempt<models.Project>> {
    if (!(valid(input.organization, input.team, input.name, input.slug))) return this.defect();
    return this.create(call, path('teams', input.organization, input.team, 'projects'), { name: input.name, slug: input.slug },
      value => project(value, 3), path('projects', input.organization, input.slug), project => project.slug === input.slug && project.name === input.name);
  }
}


/** Set an issue's assignee to a Sentry user or team. */
export class AssignIssueOperation extends SentryMutation<models.AssignIssueInput, models.Issue> {
  protected readonly operation = 'assignIssue';
  protected readonly contract = definitions.AssignIssueDefinition;
  protected readonly empty: models.Issue = emptyIssue;

  /** Execute the assign issue operation inside a Dex Step. */
  async invoke(call: Call, input: models.AssignIssueInput): Promise<MutationAttempt<models.Issue>> {
    if (!(valid(input.organization, input.id, input.assignedTo))) return this.defect();
    return this.write(call, 'PUT', path('organizations', input.organization, 'issues', input.id), 'assigned',
      response => decodeIssue(jsonValue(response)), { assignedTo: input.assignedTo });
  }
}


/** Queue a Sentry issue for deletion. */
export class DeleteIssueOperation extends SentryMutation<models.DeleteIssueInput, models.DeletedIssue> {
  protected readonly operation = 'deleteIssue';
  protected readonly contract = definitions.DeleteIssueDefinition;
  protected readonly empty: models.DeletedIssue = { id: '' };

  /** Execute the delete issue operation inside a Dex Step. */
  async invoke(call: Call, input: models.DeleteIssueInput): Promise<MutationAttempt<models.DeletedIssue>> {
    if (!valid(input.organization, input.id)) return this.defect();
    return this.write(call, 'DELETE', path('organizations', input.organization, 'issues', input.id), 'deleted',
      response => deleted(response, { id: input.id }));
  }
}


/** Replace a Sentry project's display name. */
export class RenameProjectOperation extends SentryMutation<models.RenameProjectInput, models.Project> {
  protected readonly operation = 'renameProject';
  protected readonly contract = definitions.RenameProjectDefinition;
  protected readonly empty: models.Project = emptyNamedResource;

  /** Execute the rename project operation inside a Dex Step. */
  async invoke(call: Call, input: models.RenameProjectInput): Promise<MutationAttempt<models.Project>> {
    if (!(valid(input.organization, input.slug, input.name))) return this.defect();
    return this.write(call, 'PUT', path('projects', input.organization, input.slug), 'renamed',
      response => project(jsonValue(response), 2), { name: input.name });
  }
}


/** Queue a Sentry project for deletion. */
export class DeleteProjectOperation extends SentryMutation<models.DeleteProjectInput, models.DeletedProject> {
  protected readonly operation = 'deleteProject';
  protected readonly contract = definitions.DeleteProjectDefinition;
  protected readonly empty: models.DeletedProject = { slug: '' };

  /** Execute the delete project operation inside a Dex Step. */
  async invoke(call: Call, input: models.DeleteProjectInput): Promise<MutationAttempt<models.DeletedProject>> {
    if (!valid(input.organization, input.slug)) return this.defect();
    return this.write(call, 'DELETE', path('projects', input.organization, input.slug), 'deleted',
      response => deleted(response, { slug: input.slug }));
  }
}


/** List recorded events for one issue. */
export class ListIssueEventsOperation extends SentryQuery<models.ListIssueEventsInput, models.IssueEventPage> {
  protected readonly operation = 'listIssueEvents';
  protected readonly contract = definitions.ListIssueEventsDefinition;
  protected readonly empty: models.IssueEventPage = { events: [] };

  /** Execute the list issue events operation inside a Dex Step. */
  async invoke(call: Call, input: models.ListIssueEventsInput): Promise<QueryAttempt<models.IssueEventPage>> {
    if (!(input.organization && input.issueId)) return this.defect();
    const endpoint = pagePath(path('organizations', input.organization, 'issues', input.issueId, 'events'), { cursor: input.cursor });
    return this.read(call, endpoint, 'listed', value => ({ events: list(value, event) }));
  }
}


/** Retrieve a recorded issue event by ID or latest selector. */
export class GetIssueEventOperation extends SentryQuery<models.GetIssueEventInput, models.IssueEvent> {
  protected readonly operation = 'getIssueEvent';
  protected readonly contract = definitions.GetIssueEventDefinition;
  protected readonly empty: models.IssueEvent = emptyEvent;

  /** Execute the get issue event operation inside a Dex Step. */
  async invoke(call: Call, input: models.GetIssueEventInput): Promise<QueryAttempt<models.IssueEvent>> {
    if (!(input.organization && input.issueId && input.eventId)) return this.defect();
    return this.read(call, path('organizations', input.organization, 'issues', input.issueId, 'events', input.eventId), 'found', value => event(value, true));
  }
}


/** List projects in one organization. */
export class ListProjectsOperation extends SentryQuery<models.ListProjectsInput, models.ProjectPage> {
  protected readonly operation = 'listProjects';
  protected readonly contract = definitions.ListProjectsDefinition;
  protected readonly empty: models.ProjectPage = { projects: [] };

  /** Execute the list projects operation inside a Dex Step. */
  async invoke(call: Call, input: models.ListProjectsInput): Promise<QueryAttempt<models.ProjectPage>> {
    if (!(input.organization)) return this.defect();
    const endpoint = pagePath(path('organizations', input.organization, 'projects'), { cursor: input.cursor, query: input.query });
    return this.read(call, endpoint, 'listed', value => ({ projects: list(value, project) }));
  }
}


/** Retrieve one organization project. */
export class GetProjectOperation extends SentryQuery<models.GetProjectInput, models.Project> {
  protected readonly operation = 'getProject';
  protected readonly contract = definitions.GetProjectDefinition;
  protected readonly empty: models.Project = emptyNamedResource;

  /** Execute the get project operation inside a Dex Step. */
  async invoke(call: Call, input: models.GetProjectInput): Promise<QueryAttempt<models.Project>> {
    if (!(input.organization && input.slug)) return this.defect();
    return this.read(call, path('projects', input.organization, input.slug), 'found', value => project(value, 2));
  }
}


/** List organizations available to the token. */
export class ListOrganizationsOperation extends SentryQuery<models.ListOrganizationsInput, models.OrganizationPage> {
  protected readonly operation = 'listOrganizations';
  protected readonly contract = definitions.ListOrganizationsDefinition;
  protected readonly empty: models.OrganizationPage = { organizations: [] };

  /** Execute the list organizations operation inside a Dex Step. */
  async invoke(call: Call, input: models.ListOrganizationsInput): Promise<QueryAttempt<models.OrganizationPage>> {
    const endpoint = pagePath('/organizations/', { cursor: input.cursor });
    return this.read(call, endpoint, 'listed', value => ({ organizations: list(value, organization) }));
  }
}


/** Create an organization owned by the token's Sentry user. */
export class CreateOrganizationOperation extends SentryLimitedWrite<models.CreateOrganizationInput, models.Organization> {
  protected readonly operation = 'createOrganization';
  protected readonly contract = definitions.CreateOrganizationDefinition;
  protected readonly empty: models.Organization = emptyNamedResource;

  /** Execute the create organization operation inside a Dex Step. */
  async invoke(call: Call, input: models.CreateOrganizationInput): Promise<MutationAttempt<models.Organization>> {
    if (!(valid(input.slug, input.name) && input.agreeTerms)) return this.defect();
    return this.create(call, '/organizations/', { slug: input.slug, name: input.name, agreeTerms: input.agreeTerms },
      value => organization(value, input.slug), path('organizations', input.slug), organization => organization.name === input.name);
  }
}


/** Retrieve one organization visible to the token. */
export class GetOrganizationOperation extends SentryQuery<models.GetOrganizationInput, models.Organization> {
  protected readonly operation = 'getOrganization';
  protected readonly contract = definitions.GetOrganizationDefinition;
  protected readonly empty: models.Organization = emptyNamedResource;

  /** Execute the get organization operation inside a Dex Step. */
  async invoke(call: Call, input: models.GetOrganizationInput): Promise<QueryAttempt<models.Organization>> {
    if (!(valid(input.slug))) return this.defect();
    return this.read(call, path('organizations', input.slug), 'found', value => organization(value, input.slug));
  }
}


/** Replace an organization's slug and display name. */
export class UpdateOrganizationOperation extends SentryMutation<models.UpdateOrganizationInput, models.Organization> {
  protected readonly operation = 'updateOrganization';
  protected readonly contract = definitions.UpdateOrganizationDefinition;
  protected readonly empty: models.Organization = emptyNamedResource;

  /** Execute the update organization operation inside a Dex Step. */
  async invoke(call: Call, input: models.UpdateOrganizationInput): Promise<MutationAttempt<models.Organization>> {
    if (!(valid(input.slug, input.newSlug, input.name))) return this.defect();
    return this.write(call, 'PUT', path('organizations', input.slug), 'updated',
      response => organization(jsonValue(response), input.newSlug), { slug: input.newSlug, name: input.name });
  }
}


/** Set selected absolute Sentry issue fields. */
export class UpdateIssueOperation extends SentryMutation<models.UpdateIssueInput, models.Issue> {
  protected readonly operation = 'updateIssue';
  protected readonly contract = definitions.UpdateIssueDefinition;
  protected readonly empty: models.Issue = emptyIssue;

  /** Execute the update issue operation inside a Dex Step. */
  async invoke(call: Call, input: models.UpdateIssueInput): Promise<MutationAttempt<models.Issue>> {
    const fields = replacement({ status: input.status, assignedTo: input.assignedTo, hasSeen: input.hasSeen,
      isBookmarked: input.isBookmarked, isPublic: input.isPublic, isSubscribed: input.isSubscribed });
    if (!valid(input.organization, input.id) || !Object.keys(fields).length
      || (input.status !== undefined && !['resolved', 'unresolved', 'ignored', 'resolvedInNextRelease'].includes(input.status))) return this.defect();
    return this.write(call, 'PUT', path('organizations', input.organization, 'issues', input.id), 'updated',
      response => decodeIssue(jsonValue(response)), fields);
  }
}


/** Set selected absolute Sentry project fields. */
export class UpdateProjectOperation extends SentryMutation<models.UpdateProjectInput, models.Project> {
  protected readonly operation = 'updateProject';
  protected readonly contract = definitions.UpdateProjectDefinition;
  protected readonly empty: models.Project = emptyNamedResource;

  /** Execute the update project operation inside a Dex Step. */
  async invoke(call: Call, input: models.UpdateProjectInput): Promise<MutationAttempt<models.Project>> {
    const fields = replacement({ slug: input.newSlug, name: input.name, team: input.team, platform: input.platform,
      isBookmarked: input.isBookmarked, digestsMinDelay: input.digestsMinDelay, digestsMaxDelay: input.digestsMaxDelay });
    let minimum: bigint | undefined, maximum: bigint | undefined;
    try {
      minimum = input.digestsMinDelay === undefined ? undefined : integer(input.digestsMinDelay);
      maximum = input.digestsMaxDelay === undefined ? undefined : integer(input.digestsMaxDelay);
    } catch { return this.defect(); }
    if (!valid(input.organization, input.slug) || !Object.keys(fields).length
      || [input.newSlug, input.name, input.team, input.platform].some(text => text !== undefined && !text.trim())
      || (minimum !== undefined && minimum < 0n)
      || (maximum !== undefined && maximum < 0n)
      || (minimum !== undefined && maximum !== undefined && minimum > maximum)) return this.defect();
    return this.write(call, 'PUT', path('projects', input.organization, input.slug), 'updated',
      response => project(jsonValue(response), 3), fields);
  }
}


/** List one project page of Sentry error events. */
export class ListProjectEventsOperation extends SentryQuery<models.ListProjectEventsInput, models.IssueEventPage> {
  protected readonly operation = 'listProjectEvents';
  protected readonly contract = definitions.ListProjectEventsDefinition;
  protected readonly empty: models.IssueEventPage = { events: [] };

  /** Execute the list project events operation inside a Dex Step. */
  async invoke(call: Call, input: models.ListProjectEventsInput): Promise<QueryAttempt<models.IssueEventPage>> {
    if (!(valid(input.organization, input.project))) return this.defect();
    const endpoint = pagePath(path('projects', input.organization, input.project, 'events'), { cursor: input.cursor });
    return this.read(call, endpoint, 'listed', value => ({ events: list(value, item => event(item, true)) }));
  }
}


/** Retrieve one event by its project and event ID. */
export class GetProjectEventOperation extends SentryQuery<models.GetProjectEventInput, models.IssueEvent> {
  protected readonly operation = 'getProjectEvent';
  protected readonly contract = definitions.GetProjectEventDefinition;
  protected readonly empty: models.IssueEvent = emptyEvent;

  /** Execute the get project event operation inside a Dex Step. */
  async invoke(call: Call, input: models.GetProjectEventInput): Promise<QueryAttempt<models.IssueEvent>> {
    if (!(valid(input.organization, input.project) && /^[0-9a-fA-F]{32}$/u.test(input.eventId))) return this.defect();
    return this.read(call, path('projects', input.organization, input.project, 'events', input.eventId), 'found', value => event(value, true));
  }
}
