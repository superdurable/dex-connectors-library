// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, type Call, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import type { CopperClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';

abstract class ResourceQuery<Input, Output> implements Query<Input, Output> {
  constructor(private readonly client: CopperClient, private readonly contract: QueryDefinition,
    private readonly empty: () => Output, private readonly branch: 'found' | 'listed') {}

  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition { return this.contract; }

  abstract invoke(call: Call, input: Input): Promise<QueryAttempt<Output>>;

  protected async read(call: Call, path: string, decode: (value: unknown) => Output,
    payload?: Record<string, unknown>): Promise<QueryAttempt<Output>> {
    const operation = this.contract.operation.operationId;
    const outcome = await this.client.exchange(call, operation, path, this.branch === 'found', payload);
    if (outcome.failure) return outcome.retry ? newQueryRetry(outcome.failure, outcome.retryAfterMs)
      : newQueryBranch(outcome.branch!, this.empty(), {}, outcome.failure);
    try {
      return newQueryBranch(this.branch, decode(JSON.parse(Buffer.from(outcome.body!).toString('utf8'))));
    } catch {
      return newQueryBranch('invalidResponse', this.empty(), {},
        { provider: 'copper', operation, kind: 'PROTOCOL', message: 'Copper returned invalid JSON' });
    }
  }

  protected defect(): QueryAttempt<Output> {
    return newQueryBranch('defect', this.empty(), {}, { provider: 'copper', operation: this.contract.operation.operationId,
      kind: 'VALIDATION', message: 'Copper query input is invalid' });
  }
}

/** Decode or validate the Copper provider wire format for object. */
export function object(raw: unknown): Record<string, unknown> {
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) throw new TypeError('Copper returned a non-object');
  return raw as Record<string, unknown>;
}

/** Decode or validate the Copper provider wire format for text. */
export function text(item: Record<string, unknown>, key: string): string {
  const value = item[key];
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('Copper returned a non-string field');
  return value;
}

/** Decode or validate the Copper provider wire format for id. */
export function id(item: Record<string, unknown>): number {
  const value = item.id;
  if (typeof value !== 'number' || !Number.isSafeInteger(value) || value < 1) throw new TypeError('Copper returned an invalid ID');
  return value;
}

function workEmail(item: Record<string, unknown>): string {
  if (item.emails == null) return '';
  if (!Array.isArray(item.emails)) throw new TypeError('Copper returned an invalid email list');
  const addresses = item.emails.map((entry: unknown) => {
    const address = object(entry ?? {});
    return { category: text(address, 'category'), email: text(address, 'email') };
  });
  return addresses.find(address => address.category === 'work')?.email ?? '';
}

function decodeList<Item>(raw: unknown, decode: (entry: unknown) => Item): Item[] {
  if (!Array.isArray(raw)) throw new TypeError('Copper returned a non-array search response');
  return raw.map(entry => decode(entry));
}

function pagePayload(pageNumber: number, pageSize: number): Record<string, unknown> | undefined {
  if (!Number.isInteger(pageNumber) || pageNumber < 0 || pageNumber > 5000
    || !Number.isInteger(pageSize) || pageSize < 0 || pageSize > 200) return undefined;
  const payload: Record<string, unknown> = {};
  if (pageNumber) payload.page_number = pageNumber;
  if (pageSize) payload.page_size = pageSize;
  return payload;
}

function isValidName(value: string): boolean { return Buffer.byteLength(value) <= 255 && !/[\r\n]/.test(value); }
/** Decode or validate the Copper provider wire format for isValidDomain. */
export function isValidDomain(value: string): boolean {
  return Buffer.byteLength(value) <= 253 && value.includes('.') && !'@ /\\\r\n\t'.split('').some(c => value.includes(c))
    && value.trim() === value;
}
/** Decode or validate the Copper provider wire format for isValidEmail. */
export function isValidEmail(value: string): boolean {
  const parts = value.split('@');
  return Buffer.byteLength(value) <= 254 && parts.length === 2 && !!parts[0] && !!parts[1]?.includes('.')
    && !' /\\\r\n\t'.split('').some(c => value.includes(c)) && value.trim() === value;
}
/** Decode or validate the Copper provider wire format for isValidID. */
export function isValidID(value: string): boolean {
  if (typeof value !== 'string' || /[^0-9]/.test(value)) return false;
  const digits = value.replace(/^0+/, '');
  return digits.length > 0 && digits.length <= 19 && BigInt(digits) <= 9223372036854775807n;
}

/** Decode or validate the Copper provider wire format for decodeCompany. */
export function decodeCompany(raw: unknown): models.CompanyMetadata {
  const item = object(raw);
  const name = text(item, "name");
  const details = text(item, "details");
  const emailDomain = text(item, "email_domain");
  if (!name.trim()) throw new TypeError("Copper returned incomplete company metadata");
  return { id: id(item), name, ...(details ? { details } : {}), ...(emailDomain ? { emailDomain } : {}) };
}

/** Decode or validate the Copper provider wire format for decodePerson. */
export function decodePerson(raw: unknown): models.PersonMetadata {
  const item = object(raw);
  const name = text(item, "name");
  const details = text(item, "details");
  const email = workEmail(item);
  if (!name.trim()) throw new TypeError("Copper returned incomplete person metadata");
  return { id: id(item), name, ...(details ? { details } : {}), ...(email ? { email } : {}) };
}

/** Decode or validate the Copper provider wire format for decodeLead. */
export function decodeLead(raw: unknown): models.LeadMetadata {
  const item = object(raw);
  const name = text(item, "name");
  const status = text(item, "status");
  const companyName = text(item, "company_name");
  if (!name || !status) throw new TypeError("Copper returned incomplete lead metadata");
  return { id: id(item), name, status, companyName };
}

/** Decode or validate the Copper provider wire format for decodeTask. */
export function decodeTask(raw: unknown): models.TaskMetadata {
  const item = object(raw);
  const name = text(item, "name");
  const status = text(item, "status");
  if (!name.trim() || !status.trim()) throw new TypeError("Copper returned incomplete task metadata");
  return { id: id(item), name, status };
}

/** Decode or validate the Copper provider wire format for decodeProject. */
export function decodeProject(raw: unknown): models.ProjectMetadata {
  const item = object(raw);
  const name = text(item, "name");
  const status = text(item, "status");
  if (!name.trim() || !status.trim()) throw new TypeError("Copper returned incomplete project metadata");
  return { id: id(item), name, status };
}

/** Decode or validate the Copper provider wire format for decodeOpportunity. */
export function decodeOpportunity(raw: unknown): models.OpportunityMetadata {
  const item = object(raw);
  const name = text(item, "name");
  const status = text(item, "status");
  if (!name.trim() || !status.trim()) throw new TypeError("Copper returned incomplete opportunity metadata");
  return { id: id(item), name, status };
}

function decodeUser(raw: unknown): models.UserMetadata {
  const item = object(raw);
  const name = text(item, "name");
  const email = text(item, "email");
  if (!name.trim() || !email.trim()) throw new TypeError("Copper returned incomplete user metadata");
  return { id: id(item), name, email };
}

function decodeCustomerSource(raw: unknown): models.CustomerSourceMetadata {
  const item = object(raw);
  const name = text(item, "name");
  if (!name.trim()) throw new TypeError("Copper returned incomplete customer_source metadata");
  return { id: id(item), name };
}

/** Read Copper company. */
export class GetCompanyOperation extends ResourceQuery<models.GetCompanyInput, models.CompanyMetadata> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.GetCompanyDefinition, () => ({ id: 0, name: "" }), 'found');
  }

  /** Validate input and read a bounded provider response. */
  async invoke(call: Call, input: models.GetCompanyInput): Promise<QueryAttempt<models.CompanyMetadata>> {
    const identity = input.companyId;
    if (!isValidID(identity)) return this.defect();
    return this.read(call, `/companies/${identity}`, decodeCompany);
  }
}

/** List Copper companies. */
export class ListCompaniesOperation extends ResourceQuery<models.ListCompaniesInput, models.CompaniesPage> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.ListCompaniesDefinition, () => ({"companies": []}), 'listed');
  }

  /** Validate input and read a bounded provider response. */
  async invoke(call: Call, input: models.ListCompaniesInput): Promise<QueryAttempt<models.CompaniesPage>> {
    const payload = pagePayload(input.pageNumber ?? 0, input.pageSize ?? 0);
    if (!payload) return this.defect();
    if (input.name) {
      const value = input.name;
      if (!(isValidName(value))) return this.defect();
      payload.name = value;
    }
    if (input.emailDomain) {
      const value = input.emailDomain;
      if (!(isValidDomain(value))) return this.defect();
      payload.email_domains = value;
    }
    return this.read(call, "/companies/search", value => ({ companies: decodeList(value, decodeCompany) }), payload);
  }
}

/** Read Copper person. */
export class GetPersonOperation extends ResourceQuery<models.GetPersonInput, models.PersonMetadata> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.GetPersonDefinition, () => ({ id: 0, name: "" }), 'found');
  }

  /** Validate input and read a bounded provider response. */
  async invoke(call: Call, input: models.GetPersonInput): Promise<QueryAttempt<models.PersonMetadata>> {
    const identity = input.personId;
    if (!isValidID(identity)) return this.defect();
    return this.read(call, `/people/${identity}`, decodePerson);
  }
}

/** List Copper people. */
export class ListPeopleOperation extends ResourceQuery<models.ListPeopleInput, models.PeoplePage> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.ListPeopleDefinition, () => ({"people": []}), 'listed');
  }

  /** Validate input and read a bounded provider response. */
  async invoke(call: Call, input: models.ListPeopleInput): Promise<QueryAttempt<models.PeoplePage>> {
    const payload = pagePayload(input.pageNumber ?? 0, input.pageSize ?? 0);
    if (!payload) return this.defect();
    if (input.name) {
      const value = input.name;
      if (!(isValidName(value))) return this.defect();
      payload.name = value;
    }
    if (input.email) {
      const value = input.email;
      if (!(Buffer.byteLength(value) <= 254 && !/[\r\n]/.test(value))) return this.defect();
      payload.emails = [value];
    }
    return this.read(call, "/people/search", value => ({ people: decodeList(value, decodePerson) }), payload);
  }
}

/** List Copper sources. */
export class ListCustomerSourcesOperation extends ResourceQuery<models.ListCustomerSourcesInput, models.CustomerSourcesList> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.ListCustomerSourcesDefinition, () => ({"sources": []}), 'listed');
  }

  /** Validate input and read a bounded provider response. */
  async invoke(call: Call, input: models.ListCustomerSourcesInput): Promise<QueryAttempt<models.CustomerSourcesList>> {
    void input;
    return this.read(call, "/customer_sources", value => ({ sources: decodeList(value, decodeCustomerSource) }));
  }
}

/** List Copper users. */
export class ListUsersOperation extends ResourceQuery<models.ListUsersInput, models.UsersPage> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.ListUsersDefinition, () => ({"users": []}), 'listed');
  }

  /** Validate input and read a bounded provider response. */
  async invoke(call: Call, input: models.ListUsersInput): Promise<QueryAttempt<models.UsersPage>> {
    const payload = pagePayload(input.pageNumber ?? 0, input.pageSize ?? 0);
    if (!payload) return this.defect();
    return this.read(call, "/users/search", value => ({ users: decodeList(value, decodeUser) }), payload);
  }
}

/** List Copper tasks. */
export class ListTasksOperation extends ResourceQuery<models.ListTasksInput, models.TasksPage> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.ListTasksDefinition, () => ({"tasks": []}), 'listed');
  }

  /** Validate input and read a bounded provider response. */
  async invoke(call: Call, input: models.ListTasksInput): Promise<QueryAttempt<models.TasksPage>> {
    const payload = pagePayload(input.pageNumber ?? 0, input.pageSize ?? 0);
    if (!payload) return this.defect();
    if (input.status) {
      const value = input.status;
      if (!(["Open", "Completed"].includes(value))) return this.defect();
      payload.statuses = [value];
    }
    return this.read(call, "/tasks/search", value => ({ tasks: decodeList(value, decodeTask) }), payload);
  }
}

/** Read Copper task. */
export class GetTaskOperation extends ResourceQuery<models.GetTaskInput, models.TaskMetadata> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.GetTaskDefinition, () => ({"id": 0, "name": "", "status": ""}), 'found');
  }

  /** Validate input and read a bounded provider response. */
  async invoke(call: Call, input: models.GetTaskInput): Promise<QueryAttempt<models.TaskMetadata>> {
    const identity = input.taskId;
    if (!isValidID(identity)) return this.defect();
    return this.read(call, `/tasks/${identity}`, decodeTask);
  }
}

/** List Copper projects. */
export class ListProjectsOperation extends ResourceQuery<models.ListProjectsInput, models.ProjectsPage> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.ListProjectsDefinition, () => ({"projects": []}), 'listed');
  }

  /** Validate input and read a bounded provider response. */
  async invoke(call: Call, input: models.ListProjectsInput): Promise<QueryAttempt<models.ProjectsPage>> {
    const payload = pagePayload(input.pageNumber ?? 0, input.pageSize ?? 0);
    if (!payload) return this.defect();
    if (input.name) {
      const value = input.name;
      if (!(isValidName(value))) return this.defect();
      payload.name = value;
    }
    return this.read(call, "/projects/search", value => ({ projects: decodeList(value, decodeProject) }), payload);
  }
}

/** Read Copper project. */
export class GetProjectOperation extends ResourceQuery<models.GetProjectInput, models.ProjectMetadata> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.GetProjectDefinition, () => ({"id": 0, "name": "", "status": ""}), 'found');
  }

  /** Validate input and read a bounded provider response. */
  async invoke(call: Call, input: models.GetProjectInput): Promise<QueryAttempt<models.ProjectMetadata>> {
    const identity = input.projectId;
    if (!isValidID(identity)) return this.defect();
    return this.read(call, `/projects/${identity}`, decodeProject);
  }
}

/** List Copper opportunities. */
export class ListOpportunitiesOperation extends ResourceQuery<models.ListOpportunitiesInput, models.OpportunitiesPage> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.ListOpportunitiesDefinition, () => ({"opportunities": []}), 'listed');
  }

  /** Validate input and read a bounded provider response. */
  async invoke(call: Call, input: models.ListOpportunitiesInput): Promise<QueryAttempt<models.OpportunitiesPage>> {
    const payload = pagePayload(input.pageNumber ?? 0, input.pageSize ?? 0);
    if (!payload) return this.defect();
    if (input.name) {
      const value = input.name;
      if (!(isValidName(value))) return this.defect();
      payload.name = value;
    }
    return this.read(call, "/opportunities/search", value => ({ opportunities: decodeList(value, decodeOpportunity) }), payload);
  }
}

/** Read Copper opportunity. */
export class GetOpportunityOperation extends ResourceQuery<models.GetOpportunityInput, models.OpportunityMetadata> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.GetOpportunityDefinition, () => ({"id": 0, "name": "", "status": ""}), 'found');
  }

  /** Validate input and read a bounded provider response. */
  async invoke(call: Call, input: models.GetOpportunityInput): Promise<QueryAttempt<models.OpportunityMetadata>> {
    const identity = input.opportunityId;
    if (!isValidID(identity)) return this.defect();
    return this.read(call, `/opportunities/${identity}`, decodeOpportunity);
  }
}

/** List Copper leads. */
export class ListLeadsOperation extends ResourceQuery<models.ListLeadsInput, models.LeadsPage> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.ListLeadsDefinition, () => ({"leads": []}), 'listed');
  }

  /** Validate input and read a bounded provider response. */
  async invoke(call: Call, input: models.ListLeadsInput): Promise<QueryAttempt<models.LeadsPage>> {
    const payload = pagePayload(input.pageNumber ?? 0, input.pageSize ?? 0);
    if (!payload) return this.defect();
    if (input.name) {
      const value = input.name;
      if (!(isValidName(value))) return this.defect();
      payload.name = value;
    }
    if (input.email) {
      const value = input.email;
      if (!(isValidEmail(value))) return this.defect();
      payload.emails = value;
    }
    return this.read(call, "/leads/search", value => ({ leads: decodeList(value, decodeLead) }), payload);
  }
}
