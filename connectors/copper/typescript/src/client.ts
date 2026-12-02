// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { GetLeadDefinition, ListLeadStatusesDefinition } from './generated/definitions.js';
import type { Config, Credentials, GetLeadInput, LeadMetadata, LeadStatusMetadata, LeadStatusesList, ListLeadStatusesInput } from './generated/models.js';

import * as limited from './limited.js';
import * as mutations from './mutations.js';
import * as queries from './queries.js';

const emptyStatuses = (): LeadStatusesList => ({ statuses: [] });
const emptyLead = (): LeadMetadata => ({ id: 0, name: '', status: '', companyName: '' });
const userAgent = 'Dex Connector (https://superdurable.io)';

/** Optional transport dependency for provider tests and local Dex examples. */
export interface CopperClientOptions {
  /** One bounded provider request sender. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface ProviderOutcome {
  body?: Uint8Array;
  branch?: string;
  failure?: Failure;
  retry?: boolean;
  retryAfterMs?: number;
}

interface RawResponse {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'interrupted' | 'tooLarge';
}

/** Requests accepted by the Copper transport. */
export type ProviderMethod = 'GET' | 'POST' | 'PUT' | 'DELETE';

/** Authenticated Copper Developer API v1 client with call-time credential resolution. */
export class CopperClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate connection configuration without contacting Copper. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: CopperClientOptions = {}) {
    if (!credentials) throw new TypeError('Copper credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://api.copper.com/developer_api/v1');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('Copper timeout is invalid');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Copper response limit is invalid');
    this.sendRequest = options.send ?? sendProviderRequest;
  }

  /** Bind the lead status discovery Query. */ listLeadStatuses(): ListLeadStatusesOperation { return new ListLeadStatusesOperation(this); }
  /** Bind the lead metadata Query. */ getLead(): GetLeadOperation { return new GetLeadOperation(this); }

  /** Bind the getCompany Query. */ getCompany(): queries.GetCompanyOperation { return new queries.GetCompanyOperation(this); }
  /** Bind the listCompanies Query. */ listCompanies(): queries.ListCompaniesOperation { return new queries.ListCompaniesOperation(this); }
  /** Bind the getPerson Query. */ getPerson(): queries.GetPersonOperation { return new queries.GetPersonOperation(this); }
  /** Bind the listPeople Query. */ listPeople(): queries.ListPeopleOperation { return new queries.ListPeopleOperation(this); }
  /** Bind the listCustomerSources Query. */ listCustomerSources(): queries.ListCustomerSourcesOperation { return new queries.ListCustomerSourcesOperation(this); }
  /** Bind the listUsers Query. */ listUsers(): queries.ListUsersOperation { return new queries.ListUsersOperation(this); }
  /** Bind the listTasks Query. */ listTasks(): queries.ListTasksOperation { return new queries.ListTasksOperation(this); }
  /** Bind the getTask Query. */ getTask(): queries.GetTaskOperation { return new queries.GetTaskOperation(this); }
  /** Bind the listProjects Query. */ listProjects(): queries.ListProjectsOperation { return new queries.ListProjectsOperation(this); }
  /** Bind the getProject Query. */ getProject(): queries.GetProjectOperation { return new queries.GetProjectOperation(this); }
  /** Bind the listOpportunities Query. */ listOpportunities(): queries.ListOpportunitiesOperation { return new queries.ListOpportunitiesOperation(this); }
  /** Bind the getOpportunity Query. */ getOpportunity(): queries.GetOpportunityOperation { return new queries.GetOpportunityOperation(this); }
  /** Bind the listLeads Query. */ listLeads(): queries.ListLeadsOperation { return new queries.ListLeadsOperation(this); }

  /** Bind the updateCompany Mutation. */ updateCompany(): mutations.UpdateCompanyOperation { return new mutations.UpdateCompanyOperation(this); }
  /** Bind the deleteCompany Mutation. */ deleteCompany(): mutations.DeleteCompanyOperation { return new mutations.DeleteCompanyOperation(this); }
  /** Bind the updatePerson Mutation. */ updatePerson(): mutations.UpdatePersonOperation { return new mutations.UpdatePersonOperation(this); }
  /** Bind the deletePerson Mutation. */ deletePerson(): mutations.DeletePersonOperation { return new mutations.DeletePersonOperation(this); }
  /** Bind the updateTask Mutation. */ updateTask(): mutations.UpdateTaskOperation { return new mutations.UpdateTaskOperation(this); }
  /** Bind the deleteTask Mutation. */ deleteTask(): mutations.DeleteTaskOperation { return new mutations.DeleteTaskOperation(this); }
  /** Bind the updateProject Mutation. */ updateProject(): mutations.UpdateProjectOperation { return new mutations.UpdateProjectOperation(this); }
  /** Bind the deleteProject Mutation. */ deleteProject(): mutations.DeleteProjectOperation { return new mutations.DeleteProjectOperation(this); }
  /** Bind the updateOpportunity Mutation. */ updateOpportunity(): mutations.UpdateOpportunityOperation { return new mutations.UpdateOpportunityOperation(this); }
  /** Bind the deleteOpportunity Mutation. */ deleteOpportunity(): mutations.DeleteOpportunityOperation { return new mutations.DeleteOpportunityOperation(this); }
  /** Bind the updateLead Mutation. */ updateLead(): mutations.UpdateLeadOperation { return new mutations.UpdateLeadOperation(this); }
  /** Bind the deleteLead Mutation. */ deleteLead(): mutations.DeleteLeadOperation { return new mutations.DeleteLeadOperation(this); }

  /** Bind the createCompany Mutation. */ createCompany(): limited.CreateCompanyOperation { return new limited.CreateCompanyOperation(this); }
  /** Bind the createPerson Mutation. */ createPerson(): limited.CreatePersonOperation { return new limited.CreatePersonOperation(this); }
  /** Bind the createTask Mutation. */ createTask(): limited.CreateTaskOperation { return new limited.CreateTaskOperation(this); }
  /** Bind the createProject Mutation. */ createProject(): limited.CreateProjectOperation { return new limited.CreateProjectOperation(this); }
  /** Bind the createOpportunity Mutation. */ createOpportunity(): limited.CreateOpportunityOperation { return new limited.CreateOpportunityOperation(this); }
  /** Bind the createLead Mutation. */ createLead(): limited.CreateLeadOperation { return new limited.CreateLeadOperation(this); }

  /** Send one read and classify transport, HTTP, and response-size outcomes. */
  async exchange(call: Call, operation: string, path: string, hasNotFound: boolean, payload?: Record<string, unknown>): Promise<ProviderOutcome> {
    const isSearch = payload !== undefined;
    const response = await this.request(call, isSearch ? 'POST' : 'GET', path, payload);
    const { status, retryAfterMs, error } = response;
    if (error === 'credential') return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'Copper credentials are invalid') };
    if (error === 'request') return { retry: true, failure: failure(operation, isSearch ? 'AVAILABILITY' : 'TRANSPORT', 'Copper request failed') };
    if (status === 429) return { retry: true, retryAfterMs, failure: failure(operation, 'RATE_LIMIT', 'Copper rate limited the request') };
    if ((!isSearch && status === 408) || status >= 500) return { retry: true, retryAfterMs, failure: failure(operation, 'AVAILABILITY', 'Copper is temporarily unavailable') };
    if (status === 404 && hasNotFound) return { branch: 'notFound', failure: failure(operation, 'NOT_FOUND', 'Copper did not find the resource') };
    if (isSearch || status === 200) {
      if (error === 'interrupted') return { retry: true, failure: failure(operation, 'TRANSPORT', 'Copper response was interrupted') };
      if (error === 'tooLarge') return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'Copper response exceeded the configured limit') };
    }
    if (status !== 200) return { branch: 'providerRejected', failure: failure(operation, 'PROVIDER_REJECTION', `Copper rejected HTTP ${status}`) };
    return { body: response.body };
  }

  /** Send a bounded request to a connector-owned endpoint. */
  async request(call: Call, method: ProviderMethod, path: string, payload?: Record<string, unknown>,
    signal = call.context.cancellationSignal, writeCredentials = false): Promise<RawResponse> {
    if (!path.startsWith('/')) return emptyResponse('request');
    let apiKey: string;
    let userEmail: string;
    try {
      const credentials = await this.credentials.resolve(call, signal);
      apiKey = credentials.apiKey instanceof SecretString ? credentials.apiKey.reveal() : '';
      userEmail = credentials.userEmail instanceof SecretString ? credentials.userEmail.reveal() : '';
    } catch { return emptyResponse('credential'); }
    if (!isHeaderSafeCredential(apiKey) || !isHeaderSafeCredential(userEmail) || !userEmail.includes('@')
      || (method === 'GET' && !writeCredentials && userEmail.trim() !== userEmail)) return emptyResponse('credential');
    const request: ProviderRequest = {
      url: `${this.baseUrl}${path}`, method,
      ...(payload === undefined ? {} : { body: Buffer.from(JSON.stringify(payload)) }),
      headers: { Accept: 'application/json', 'Content-Type': 'application/json', 'X-PW-AccessToken': apiKey, 'X-PW-Application': 'developer_api', 'X-PW-UserEmail': userEmail, 'User-Agent': userAgent },
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseUrl.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal,
    };
    let response: ProviderResponse;
    try { response = await this.sendRequest(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined)
        return { status: error.status, body: new Uint8Array(), retryAfterMs: copperRetryAfter(error.headers ?? {}), error: 'tooLarge' };
      if (error instanceof ProviderTransportError && error.status !== undefined)
        return { status: error.status, body: new Uint8Array(), retryAfterMs: copperRetryAfter(error.headers ?? {}), error: 'interrupted' };
      return emptyResponse('request');
    }
    const retryAfterMs = copperRetryAfter(response.headers);
    if (response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    return { status: response.status, body: response.body, retryAfterMs };
  }

}

function emptyResponse(error: 'credential' | 'request'): RawResponse {
  return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error };
}

function copperRetryAfter(headers: ProviderResponse['headers']): number {
  return parseRetryAfter(headerValue(Object.entries(headers).find(([key]) => key.toLowerCase() === 'retry-after')?.[1]));
}

/** List Copper lead status IDs and names without private fields. */
export class ListLeadStatusesOperation implements Query<ListLeadStatusesInput, LeadStatusesList> {
  /** Bind the provider client. */ constructor(private readonly client: CopperClient) {}
  /** Return the manifest-generated operation definition. */ definition(): QueryDefinition { return ListLeadStatusesDefinition; }
  /** Read visible lead status identities. */
  async invoke(call: Call, input: ListLeadStatusesInput): Promise<QueryAttempt<LeadStatusesList>> {
    if (!input || typeof input !== 'object') return terminal('listLeadStatuses', 'defect', 'VALIDATION', 'lead status list input is invalid', emptyStatuses());
    const result = await this.client.exchange(call, 'listLeadStatuses', '/lead_statuses', false);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyStatuses(), {}, result.failure);
    const document = parseJSON(result.body!);
    if (!Array.isArray(document)) return invalid('listLeadStatuses', emptyStatuses());
    const statuses: LeadStatusMetadata[] = [];
    for (const item of document) {
      if (!isObject(item) || !isPositiveSafeInteger(item.id) || typeof item.name !== 'string' || !item.name) return invalid('listLeadStatuses', emptyStatuses());
      statuses.push({ id: item.id, name: item.name });
    }
    return newQueryBranch('listed', { statuses });
  }
}

/** Read one Copper lead's identity and status without custom fields. */
export class GetLeadOperation implements Query<GetLeadInput, LeadMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: CopperClient) {}
  /** Return the manifest-generated operation definition. */ definition(): QueryDefinition { return GetLeadDefinition; }
  /** Validate the lead ID and read its metadata. */
  async invoke(call: Call, input: GetLeadInput): Promise<QueryAttempt<LeadMetadata>> {
    if (!isValidLeadID(input)) return terminal('getLead', 'defect', 'VALIDATION', 'lead ID must be a positive decimal identifier', emptyLead());
    const result = await this.client.exchange(call, 'getLead', `/leads/${input.leadId}`, true);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyLead(), {}, result.failure);
    const document = parseJSON(result.body!);
    if (!isObject(document) || !isPositiveSafeInteger(document.id) || typeof document.name !== 'string' || !document.name || typeof document.status !== 'string' || !document.status || (document.company_name !== undefined && document.company_name !== null && typeof document.company_name !== 'string')) return invalid('getLead', emptyLead());
    return newQueryBranch('found', { id: document.id, name: document.name, status: document.status, companyName: (document.company_name as string | null | undefined) ?? '' });
  }
}

function isValidLeadID(input: GetLeadInput): boolean {
  if (!input || typeof input.leadId !== 'string' || !/^[0-9]+$/.test(input.leadId)) return false;
  const significantDigits = input.leadId.replace(/^0+/, '');
  return significantDigits.length > 0 && significantDigits.length <= 19 && BigInt(significantDigits) <= 9223372036854775807n;
}
function isPositiveSafeInteger(value: unknown): value is number { return typeof value === 'number' && Number.isSafeInteger(value) && value > 0; }
function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider: 'copper', operation, kind, message }; }
function terminal<Output>(operation: string, branch: string, kind: Failure['kind'], message: string, empty: Output): QueryAttempt<Output> { return newQueryBranch(branch, empty, {}, failure(operation, kind, message)); }
function invalid<Output>(operation: string, empty: Output): QueryAttempt<Output> { return terminal(operation, 'invalidResponse', 'PROTOCOL', 'Copper returned invalid JSON', empty); }
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function parseJSON(body: Uint8Array): unknown { try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; } }
function headerValue(value: string | string[] | undefined): string { return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }
