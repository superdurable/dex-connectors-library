// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { CancelDeploymentDefinition, DeleteDeploymentDefinition, ListProjectsDefinition, GetProjectDefinition, CreateProjectDefinition, UpdateProjectDefinition, DeleteProjectDefinition, ListProjectDomainsDefinition, GetProjectDomainDefinition, AddProjectDomainDefinition, UpdateProjectDomainDefinition, RemoveProjectDomainDefinition, VerifyProjectDomainDefinition } from './generated/definitions.js';
import { decodeSignedInteger, type CancelDeploymentInput, type CreateProjectInput, type DeleteDeploymentInput, type DeleteProjectInput, type DeletedDeployment, type DeletedProject, type Deployment, type GetProjectInput, type ListProjectDomainsInput, type ListProjectsInput, type Project, type ProjectDomain, type ProjectDomainInput, type ProjectDomainsPage, type ProjectsPage, type RemovedProjectDomain, type UpdateProjectDomainInput, type UpdateProjectInput } from './generated/models.js';
import { decodeDeployment, goPathEscape, goQueryEscape, object, parseBody, stringField,
  type Exchange, type VercelClient } from './client.js';

interface Request {
  method: 'GET' | 'POST' | 'PATCH' | 'DELETE';
  path: string;
  payload?: Record<string, string>;
}

class ResourceQuery<Input, Output> implements Query<Input, Output> {
  constructor(private readonly client: VercelClient, private readonly contract: QueryDefinition,
    private readonly success: string, private readonly empty: () => Output,
    private readonly request: (input: Input) => Request, private readonly decode: (body: Uint8Array) => Output,
    private readonly hasNotFound = false) {
    if (!client) throw new TypeError('Vercel client is required');
  }

  /** Return the generated Query contract. */
  definition(): QueryDefinition { return this.contract; }

  /** Validate the selected resource and classify one provider response. */
  async invoke(call: Call, input: Input): Promise<QueryAttempt<Output>> {
    const operation = this.contract.operation.operationId;
    let request: Request;
    try { request = this.request(input); }
    catch { return newQueryBranch('defect', this.empty(), {}, failure(operation, 'VALIDATION')); }
    return this.client.execute(call, operation, request.path, this.empty(), this.success,
      this.hasNotFound ? 'notFound' : undefined, this.decode);
  }
}

class ResourceMutation<Input, Output> implements Mutation<Input, Output> {
  constructor(private readonly client: VercelClient, private readonly contract: MutationDefinition,
    private readonly success: string, private readonly empty: () => Output,
    private readonly request: (input: Input) => Request, private readonly decode: (body: unknown, input: Input) => Output,
    private readonly hasNotFound = false, private readonly limited = false) {
    if (!client) throw new TypeError('Vercel client is required');
  }

  /** Return the generated Mutation contract and retry policy. */
  definition(): MutationDefinition { return this.contract; }

  /** Return the stable Dex receipt identity. */
  idempotencyKey(callId: string): string { return callId; }

  /** Validate and execute one resource mutation. */
  async invoke(call: Call, input: Input): Promise<MutationAttempt<Output>> {
    const operation = this.contract.operation.operationId;
    let request: Request;
    try { request = this.request(input); }
    catch { return branch(operation, 'defect', this.empty(), 'VALIDATION'); }
    let body: Uint8Array | undefined;
    try { body = request.payload === undefined ? undefined : Buffer.from(JSON.stringify(request.payload)); }
    catch { return branch(operation, 'defect', this.empty(), 'LOCAL_DEFECT'); }
    if (this.limited) return this.create(call, operation, request, body, input);
    const response = await this.client.request(call, request.method, request.path, call.context.cancellationSignal, body);
    if (response.localFailure) return branch(operation, 'defect', this.empty(), response.localFailure.kind);
    if (response.error === 'request') return retry(operation, 'TRANSPORT');
    const { status } = response;
    if (status === 408 || status === 409 || status === 429 || status >= 500)
      return retry(operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', response.retryAfterMs);
    const deleting = request.method === 'DELETE';
    if (status !== 200 && !(deleting && status === 204)) {
      if (response.error || !definiteRefusal(response)) return retry(operation, 'AVAILABILITY');
      if (status === 404 && this.hasNotFound) return branch(operation, 'notFound', this.empty(), 'NOT_FOUND');
      return branch(operation, 'providerRejected', this.empty(), 'PROVIDER_REJECTION');
    }
    if (deleting) {
      if (status === 200 && !confirmedDeletion(response)) return retry(operation, 'PROTOCOL');
      return newMutationBranch(this.success, this.decode(undefined, input), {});
    }
    if (response.error) return retry(operation, response.error === 'tooLarge' ? 'RESPONSE_TOO_LARGE' : 'TRANSPORT');
    try { return newMutationBranch(this.success, this.decode(parseBody(response.body), input), {}); }
    catch { return retry(operation, 'PROTOCOL'); }
  }

  private async create(call: Call, operation: string, request: Request, body: Uint8Array | undefined, input: Input): Promise<MutationAttempt<Output>> {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
    catch { return branch(operation, 'defect', this.empty(), 'LOCAL_DEFECT'); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return retry(operation, 'AVAILABILITY');
    if (decision.kind === 'readBackRequired') return newMutationUncertain(this.empty(), failure(operation, 'TRANSPORT'), {});

    let response: Exchange;
    try { response = await fence.dispatch(signal => this.client.request(call, request.method, request.path, signal, body)); }
    catch { return retry(operation, 'AVAILABILITY'); }
    const prior = decision.priorSendUpperBound ?? 0;
    if (response.localFailure) {
      // The dispatch fence has already claimed this attempt.
      return retry(operation, prior ? response.localFailure.kind : 'AVAILABILITY');
    }
    const { status } = response;
    if (!status) return retry(operation, 'TRANSPORT');
    if (status === 429 || status === 503) {
      if (!await recordCanResend(fence)) return retry(operation, 'AVAILABILITY');
      return retry(operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', response.retryAfterMs);
    }
    if (response.error || status === 408 || status >= 500) return retry(operation, 'AVAILABILITY');
    if (status !== 200 && status !== 201) {
      if (prior || !definiteRefusal(response) || !await recordCanResend(fence)) return retry(operation, 'AVAILABILITY');
      return branch(operation, 'providerRejected', this.empty(), 'PROVIDER_REJECTION');
    }
    try { return newMutationBranch(this.success, this.decode(parseBody(response.body), input), {}); }
    catch { return retry(operation, 'PROTOCOL'); }
  }
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function confirmedDeletion(response: Exchange): boolean {
  if (response.error) return false;
  try {
    const document = object(parseBody(response.body));
    return !Object.hasOwn(document, 'error') && (!Object.hasOwn(document, 'success') || document.success === true)
      && document.deleted !== false && document.removed !== false;
  } catch { return false; }
}

function definiteRefusal(response: Exchange): boolean {
  if (!refusalStatuses.has(response.status)) return false;
  try {
    const data = object(parseBody(response.body));
    if (['id', 'project', 'domain'].some(key => Object.hasOwn(data, key))) return false;
    const error = object(data.error);
    const code = stringField(error.code), message = stringField(error.message);
    return !!(code || message);
  } catch { return false; }
}

async function recordCanResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); } catch { return false; }
  return true;
}

function failure(operation: string, kind: Failure['kind']): Failure {
  return { operation, provider: 'vercel', kind, message: 'Vercel ' + kind.toLowerCase().replaceAll('_', ' ') };
}

function branch<Output>(operation: string, name: string, empty: Output, kind: Failure['kind']): MutationAttempt<Output> {
  return newMutationBranch(name, empty, {}, failure(operation, kind));
}

function retry<Output>(operation: string, kind: Failure['kind'], after = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind), after);
}

function team(value = ''): string {
  if (value && (!value.startsWith('team_') || value.length <= 5 || /[/?# ]/.test(value))) throw new Error('invalid team ID');
  return value ? '?teamId=' + goQueryEscape(value) : '';
}

function projectIdentity(value: string): string {
  if (!value || Buffer.byteLength(value) > 128 || /[/?# ]/.test(value)) throw new Error('invalid project identifier');
  return value;
}

function deploymentIdentity(value: string): string {
  if (!value.startsWith('dpl_') || value.length <= 4) throw new Error('invalid deployment ID');
  return projectIdentity(value);
}

function projectsPath(identity: string): string {
  return '/v9/projects/' + goPathEscape(projectIdentity(identity));
}

function domainsPath(identity: string): string { return projectsPath(identity) + '/domains'; }

function domainName(value: string): string {
  if (!value.includes('.') || Buffer.byteLength(value) > 253 || /[/?# ]/.test(value)) throw new Error('invalid domain');
  return value;
}

function domainPath(identity: string, domain: string): string {
  return domainsPath(identity) + '/' + goPathEscape(domainName(domain));
}

function updateDomain(input: UpdateProjectDomainInput): Request {
  const { gitBranch } = input;
  if (!gitBranch || Buffer.byteLength(gitBranch) > 128 || /[?# ]/.test(gitBranch)) throw new Error('invalid Git branch');
  return { method: 'PATCH', path: domainPath(input.projectId, input.domain) + team(input.teamId), payload: { gitBranch } };
}

function project(value: unknown): Project {
  const data = object(value);
  const id = stringField(data.id), name = stringField(data.name);
  if (!id || !name) throw new Error('project identity is missing');
  return { id, name, framework: stringField(data.framework) };
}

function namedProject(value: unknown, input: CreateProjectInput | UpdateProjectInput): Project {
  const result = project(value);
  if (result.name !== input.name) throw new Error('project name differs');
  return result;
}

function projectDomain(value: unknown): ProjectDomain {
  const data = object(value);
  const name = stringField(data.name), projectId = stringField(data.projectId), verified = data.verified ?? false;
  if (!name || !projectId || typeof verified !== 'boolean') throw new Error('domain identity is missing or invalid');
  return { name, projectId, gitBranch: stringField(data.gitBranch), verified };
}

function namedDomain(value: unknown, input: ProjectDomainInput): ProjectDomain {
  const domain = projectDomain(value);
  if (domain.name !== input.domain) throw new Error('domain name differs');
  return domain;
}

function branchDomain(value: unknown, input: UpdateProjectDomainInput): ProjectDomain {
  const domain = projectDomain(value);
  if (domain.gitBranch !== input.gitBranch) throw new Error('domain Git branch differs');
  return domain;
}

function page(value: unknown, key: string) {
  const data = object(value);
  const entries = data[key];
  if (!Array.isArray(entries)) throw new Error('expected a resource list');
  const pagination = object(data.pagination ?? {});
  return { entries: entries as unknown[], next: pagination.next == null ? null : decodeSignedInteger(pagination.next) };
}

function projects(body: Uint8Array): ProjectsPage {
  const { entries, next } = page(parseBody(body), 'projects');
  return { projects: entries.map(project), pagination: { next } };
}

function domains(body: Uint8Array): ProjectDomainsPage {
  const { entries, next } = page(parseBody(body), 'domains');
  return { domains: entries.map(projectDomain), pagination: { next } };
}

/** Cancel one pending deployment. */
export class CancelDeploymentOperation extends ResourceMutation<CancelDeploymentInput, Deployment> {
  /** Bind an authenticated provider client. */
  constructor(client: VercelClient) {
    super(client, CancelDeploymentDefinition, 'canceled', () => ({ uid: '', id: '', name: '', url: '', state: '', readyState: '', created: 0 }),
      input => ({ method: 'PATCH', path: '/v12/deployments/' + goPathEscape(deploymentIdentity(input.deploymentId)) + '/cancel' + team(input.teamId) }), decodeDeployment, true);
  }
}

/** Delete one deployment. */
export class DeleteDeploymentOperation extends ResourceMutation<DeleteDeploymentInput, DeletedDeployment> {
  /** Bind an authenticated provider client. */
  constructor(client: VercelClient) {
    super(client, DeleteDeploymentDefinition, 'deleted', () => ({ deploymentId: '' }),
      input => ({ method: 'DELETE', path: '/v13/deployments/' + goPathEscape(deploymentIdentity(input.deploymentId)) + team(input.teamId) }), (_body, input) => ({ deploymentId: input.deploymentId }));
  }
}

/** Read one page of projects. */
export class ListProjectsOperation extends ResourceQuery<ListProjectsInput, ProjectsPage> {
  /** Bind an authenticated provider client. */
  constructor(client: VercelClient) {
    super(client, ListProjectsDefinition, 'listed', () => ({ projects: [], pagination: { next: null } }),
      input => ({ method: 'GET', path: '/v9/projects' + team(input.teamId) }), projects);
  }
}

/** Read a project by ID or name. */
export class GetProjectOperation extends ResourceQuery<GetProjectInput, Project> {
  /** Bind an authenticated provider client. */
  constructor(client: VercelClient) {
    super(client, GetProjectDefinition, 'found', () => ({ id: '', name: '', framework: '' }),
      input => ({ method: 'GET', path: projectsPath(input.projectId) + team(input.teamId) }), body => project(parseBody(body)), true);
  }
}

/** Create one named project. */
export class CreateProjectOperation extends ResourceMutation<CreateProjectInput, Project> {
  /** Bind an authenticated provider client. */
  constructor(client: VercelClient) {
    super(client, CreateProjectDefinition, 'created', () => ({ id: '', name: '', framework: '' }),
      input => ({ method: 'POST', path: '/v9/projects' + team(input.teamId), payload: { name: projectIdentity(input.name) } }), namedProject, false, true);
  }
}

/** Replace a project name. */
export class UpdateProjectOperation extends ResourceMutation<UpdateProjectInput, Project> {
  /** Bind an authenticated provider client. */
  constructor(client: VercelClient) {
    super(client, UpdateProjectDefinition, 'updated', () => ({ id: '', name: '', framework: '' }),
      input => ({ method: 'PATCH', path: projectsPath(input.projectId) + team(input.teamId), payload: { name: projectIdentity(input.name) } }), namedProject, true);
  }
}

/** Delete one project. */
export class DeleteProjectOperation extends ResourceMutation<DeleteProjectInput, DeletedProject> {
  /** Bind an authenticated provider client. */
  constructor(client: VercelClient) {
    super(client, DeleteProjectDefinition, 'deleted', () => ({ projectId: '' }),
      input => ({ method: 'DELETE', path: projectsPath(input.projectId) + team(input.teamId) }), (_body, input) => ({ projectId: input.projectId }));
  }
}

/** Read a page of project domain assignments. */
export class ListProjectDomainsOperation extends ResourceQuery<ListProjectDomainsInput, ProjectDomainsPage> {
  /** Bind an authenticated provider client. */
  constructor(client: VercelClient) {
    super(client, ListProjectDomainsDefinition, 'listed', () => ({ domains: [], pagination: { next: null } }),
      input => ({ method: 'GET', path: domainsPath(input.projectId) + team(input.teamId) }), domains, true);
  }
}

/** Read one project's domain assignment. */
export class GetProjectDomainOperation extends ResourceQuery<ProjectDomainInput, ProjectDomain> {
  /** Bind an authenticated provider client. */
  constructor(client: VercelClient) {
    super(client, GetProjectDomainDefinition, 'found', () => ({ name: '', projectId: '', gitBranch: '', verified: false }),
      input => ({ method: 'GET', path: domainPath(input.projectId, input.domain) + team(input.teamId) }), body => projectDomain(parseBody(body)), true);
  }
}

/** Assign a domain to a project. */
export class AddProjectDomainOperation extends ResourceMutation<ProjectDomainInput, ProjectDomain> {
  /** Bind an authenticated provider client. */
  constructor(client: VercelClient) {
    super(client, AddProjectDomainDefinition, 'added', () => ({ name: '', projectId: '', gitBranch: '', verified: false }),
      input => ({ method: 'POST', path: '/v10/projects/' + goPathEscape(projectIdentity(input.projectId)) + '/domains' + team(input.teamId), payload: { name: domainName(input.domain) } }), namedDomain, false, true);
  }
}

/** Replace the Git branch assigned to a domain. */
export class UpdateProjectDomainOperation extends ResourceMutation<UpdateProjectDomainInput, ProjectDomain> {
  /** Bind an authenticated provider client. */
  constructor(client: VercelClient) {
    super(client, UpdateProjectDomainDefinition, 'updated', () => ({ name: '', projectId: '', gitBranch: '', verified: false }),
      updateDomain, branchDomain, true);
  }
}

/** Remove a domain assignment from a project. */
export class RemoveProjectDomainOperation extends ResourceMutation<ProjectDomainInput, RemovedProjectDomain> {
  /** Bind an authenticated provider client. */
  constructor(client: VercelClient) {
    super(client, RemoveProjectDomainDefinition, 'removed', () => ({ projectId: '', name: '' }),
      input => ({ method: 'DELETE', path: domainPath(input.projectId, input.domain) + team(input.teamId) }), (_body, input) => ({ projectId: input.projectId, name: input.domain }));
  }
}

/** Verify the project domain DNS challenge. */
export class VerifyProjectDomainOperation extends ResourceMutation<ProjectDomainInput, ProjectDomain> {
  /** Bind an authenticated provider client. */
  constructor(client: VercelClient) {
    super(client, VerifyProjectDomainDefinition, 'verified', () => ({ name: '', projectId: '', gitBranch: '', verified: false }),
      input => ({ method: 'POST', path: domainPath(input.projectId, input.domain) + '/verify' + team(input.teamId) }), projectDomain, true);
  }
}
