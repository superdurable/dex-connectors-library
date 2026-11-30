// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, ReauthorizationRequiredError, resolveCredential, type Call, type CredentialProvider, type CredentialRefreshDriver } from '@superdurable/connectors-sdk';
import { ManifestCredentialRefreshDriver } from '@superdurable/connectors-sdk/oauthtoken';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { Authorization, CredentialFields } from './generated/refresh.js';
import type { Config, Credentials } from './generated/models.js';
import * as changes from './resource-changes.js';
import * as creations from './creations.js';
import * as actions from './resource-actions.js';
import * as resources from './resource-queries.js';
import { ListAccountsOperation } from './operations.js';

/** Injectable Basecamp transport and OAuth refresh dependencies. */
export interface BasecampClientOptions {
  /** Provider sender; omitted uses the SDK HTTP transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Refresh driver; omitted uses the manifest declaration. */ refreshDriver?: CredentialRefreshDriver<Credentials>;
  /** Clock used for Retry-After dates. */ now?: () => Date;
}

/** One bounded provider response or a classified local failure. */
export interface BasecampExchange {
  /** HTTP status, or zero before response headers. */ status: number;
  /** Response bytes retained only during this call. */ body: Uint8Array;
  /** Retry-After delay in milliseconds. */ retryAfterMs: number;
  /** Safe local failure class. */ error?: 'credential' | 'refresh' | 'request' | 'tooLarge';
}

/** Basecamp client resolving renewable OAuth credentials for each call. */
export class BasecampClient {
  private readonly baseURL: string;
  private readonly apiBaseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly refreshDriver: CredentialRefreshDriver<Credentials>;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate settings without contacting Basecamp. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: BasecampClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Basecamp configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || 'https://launchpad.37signals.com');
    this.apiBaseURL = validateBaseURL(config.apiBaseUrl || 'https://3.basecampapi.com');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Basecamp request limits are invalid');
    this.refreshDriver = options.refreshDriver ?? new ManifestCredentialRefreshDriver<Credentials>({
      providerName: 'Basecamp', auth: Authorization, credentialFields: CredentialFields,
    });
    this.sendRequest = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the account page Query. */ listAccounts(): ListAccountsOperation { return new ListAccountsOperation(this); }

  /** Bind the listProjects Query. */
  listProjects() { return resources.listProjects(this); }
  /** Bind the getProject Query. */
  getProject() { return resources.getProject(this); }
  /** Bind the listTodos Query. */
  listTodos() { return resources.listTodos(this); }
  /** Bind the getTodo Query. */
  getTodo() { return resources.getTodo(this); }
  /** Bind the listPeople Query. */
  listPeople() { return resources.listPeople(this); }
  /** Bind the listProjectPeople Query. */
  listProjectPeople() { return resources.listProjectPeople(this); }
  /** Bind the getPerson Query. */
  getPerson() { return resources.getPerson(this); }
  /** Bind the listTodoLists Query. */
  listTodoLists() { return resources.listTodoLists(this); }
  /** Bind the getTodoList Query. */
  getTodoList() { return resources.getTodoList(this); }
  /** Bind the listMessages Query. */
  listMessages() { return resources.listMessages(this); }
  /** Bind the getMessage Query. */
  getMessage() { return resources.getMessage(this); }
  /** Bind the listScheduleEntries Query. */
  listScheduleEntries() { return resources.listScheduleEntries(this); }
  /** Bind the getScheduleEntry Query. */
  getScheduleEntry() { return resources.getScheduleEntry(this); }

  /** Bind the archiveProject account Mutation. */
  archiveProject() { return actions.archiveProject(this); }
  /** Bind the unarchiveProject account Mutation. */
  unarchiveProject() { return actions.unarchiveProject(this); }
  /** Bind the trashProject account Mutation. */
  trashProject() { return actions.trashProject(this); }
  /** Bind the pinMessage account Mutation. */
  pinMessage() { return actions.pinMessage(this); }
  /** Bind the unpinMessage account Mutation. */
  unpinMessage() { return actions.unpinMessage(this); }
  /** Bind the trashMessage account Mutation. */
  trashMessage() { return actions.trashMessage(this); }
  /** Bind the completeTodo account Mutation. */
  completeTodo() { return actions.completeTodo(this); }
  /** Bind the uncompleteTodo account Mutation. */
  uncompleteTodo() { return actions.uncompleteTodo(this); }
  /** Bind the trashTodo account Mutation. */
  trashTodo() { return actions.trashTodo(this); }
  /** Bind the trashTodoList account Mutation. */
  trashTodoList() { return actions.trashTodoList(this); }
  /** Bind the trashScheduleEntry account Mutation. */
  trashScheduleEntry() { return actions.trashScheduleEntry(this); }
  /** Bind the repositionTodo account Mutation. */
  repositionTodo() { return actions.repositionTodo(this); }
  /** Bind the repositionTodoList account Mutation. */
  repositionTodoList() { return actions.repositionTodoList(this); }

  /** Bind the updateProject account Mutation. */
  updateProject() { return changes.updateProject(this); }
  /** Bind the updateTodoList account Mutation. */
  updateTodoList() { return changes.updateTodoList(this); }
  /** Bind the updateMessage account Mutation. */
  updateMessage() { return changes.updateMessage(this); }
  /** Bind the publishMessage account Mutation. */
  publishMessage() { return changes.publishMessage(this); }
  /** Bind the grantProjectAccess account Mutation. */
  grantProjectAccess() { return changes.grantProjectAccess(this); }
  /** Bind the revokeProjectAccess account Mutation. */
  revokeProjectAccess() { return changes.revokeProjectAccess(this); }

  /** Bind the updateTodo account Mutation. */
  updateTodo() { return changes.updateTodo(this); }
  /** Bind the updateScheduleEntry account Mutation. */
  updateScheduleEntry() { return changes.updateScheduleEntry(this); }

  /** Bind the createProject account Mutation. */
  createProject() { return creations.createProject(this); }
  /** Bind the createTodoList account Mutation. */
  createTodoList() { return creations.createTodoList(this); }
  /** Bind the createTodo account Mutation. */
  createTodo() { return creations.createTodo(this); }
  /** Bind the createMessage account Mutation. */
  createMessage() { return creations.createMessage(this); }
  /** Bind the createScheduleEntry account Mutation. */
  createScheduleEntry() { return creations.createScheduleEntry(this); }
  /** Bind the enrollPerson account Mutation. */
  enrollPerson() { return creations.enrollPerson(this); }

  /** Send one bounded GET with a bearer token held outside Flow state. */
  async get(call: Call, path: string): Promise<BasecampExchange> {
    return this.sendToOrigin(call, 'GET', this.baseURL, path);
  }

  /** Read a resource below the configured account API origin. */
  async getAccountResource(call: Call, path: string): Promise<BasecampExchange> {
    return this.sendToOrigin(call, 'GET', this.apiBaseURL, path);
  }

  /** Send one account mutation with credentials resolved for this attempt. */
  changeAccountResource(call: Call, method: string, path: string, body?: object, signal?: AbortSignal): Promise<BasecampExchange> {
    return this.sendToOrigin(call, method, this.apiBaseURL, path, body, signal);
  }

  private async sendToOrigin(call: Call, method: string, origin: string, path: string, body?: object, signal = call.context.cancellationSignal): Promise<BasecampExchange> {
    if (!path.startsWith('/')) throw new TypeError('Basecamp request path must begin with a slash');
    let token: string;
    try {
      const resolved = await resolveCredential(this.credentials, call, this.refreshDriver, signal);
      token = resolved.accessToken instanceof SecretString ? resolved.accessToken.reveal() : '';
      if (!isHeaderSafeCredential(token) || (method !== 'GET' && (!resolved.oauthClientId || !resolved.oauthClientSecret?.reveal() || !resolved.refreshToken?.reveal()))) return failedExchange('credential');
    } catch (error) {
      return failedExchange(error instanceof ReauthorizationRequiredError ? 'credential' : 'refresh');
    }
    const request: ProviderRequest = {
      url: origin + path, method, ...(body === undefined ? {} : {body: Buffer.from(JSON.stringify(body))}), headers: { ...(body === undefined ? {} : {'Content-Type':'application/json'}), Accept: 'application/json', Authorization: `Bearer ${token}`, 'User-Agent': 'Dex Connector (support@superdurable.io)' },
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: origin.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal,
    };
    let response: ProviderResponse;
    try { response = await this.sendRequest(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined)
        return { ...failedExchange('tooLarge'), status: error.status, retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after'), this.now()) };
      if (error instanceof ProviderTransportError && error.status !== undefined) {
        return { ...failedExchange('request'), status: error.status, retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after'), this.now()) };
      }
      return failedExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'), this.now());
    if (response.body.length > this.maxResponseBytes) return { ...failedExchange("tooLarge"), status:response.status,retryAfterMs };
    if (Buffer.from(response.body).includes(token)) return { ...failedExchange('credential'), status: response.status, retryAfterMs };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

function failedExchange(error: NonNullable<BasecampExchange['error']>): BasecampExchange {
  return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error };
}
function header(headers: ProviderResponse['headers'], name: string): string {
  const value = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(value) ? value[0] ?? '' : value ?? '';
}
