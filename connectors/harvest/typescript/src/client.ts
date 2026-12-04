// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { isIP } from 'node:net';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence } from "@superdurable/connectors-sdk/singledispatch";
import { definitionMaxSends, newMutationUncertain, SecretString, newMutationBranch, newMutationRetry, type Mutation, type MutationDefinition, type MutationAttempt, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { ProviderTransportError, BodyTooLargeError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import type * as models from './generated/models.js';
import * as schemas from './generated/models.js';
import { decodeSignedInteger, parseJSONNumberTokens, type SignedInteger } from './generated/models.js';
import * as definitions from './generated/definitions.js';
import { ListProjectsDefinition, ListTimeEntriesDefinition } from './generated/definitions.js';
import type { Config, Credentials, ListProjectsInput, ListTimeEntriesInput, ProjectPage, TimeEntryPage } from './generated/models.js';

const safeCursor = /^[A-Za-z0-9_-]{1,128}$/;
const accountIdPattern = /^[1-9][0-9]{0,18}$/;
const defaultBaseUrl = 'https://api.harvestapp.com/v2';
const defaultTimeoutMs = 30_000;
const defaultMaxResponseBytes = 4_194_304;
type Sender = (request: ProviderRequest) => Promise<ProviderResponse>;

/** Harvest client with call-time credentials. */
export class Client {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly accountId: string;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: Sender;

  /** Validate configuration and bind a credential source and optional HTTP sender without a provider call. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, send: Sender = sendProviderRequest) {
    if (!credentials) throw new TypeError('Harvest credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || defaultBaseUrl);
    this.timeoutMs = config.timeoutMs || defaultTimeoutMs;
    this.maxResponseBytes = config.maxResponseBytes || defaultMaxResponseBytes;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs < 0) throw new TypeError('Harvest timeout must be positive');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes < 0) throw new TypeError('Harvest maxResponseBytes must be positive');
    if (!accountIdPattern.test(config.accountId)) throw new TypeError('Harvest accountId must be a decimal ID');
    this.accountId = config.accountId;
    this.credentials = credentials;
    this.send = send;
  }

  /** Bind the project page Query. */
  listProjects(): ListProjectsOperation { return new ListProjectsOperation(this); }
  /** Bind the time entry page Query. */
  listTimeEntries(): ListTimeEntriesOperation { return new ListTimeEntriesOperation(this); }

  /** Bind the listClients Query for this Harvest account. */
  listClients(): Query<models.ListClientsInput, models.ClientPage> {
    return this.readQuery<models.ListClientsInput, models.ClientPage>(definitions.ListClientsDefinition, input => listPath('/clients', input),
      () => ({ clients: [] }), document => decodeClientPage(document), 'listed', false);
  }

  /** Bind the getClient Query for this Harvest account. */
  getClient(): Query<models.GetClientInput, models.ClientRecord> {
    return this.readQuery<models.GetClientInput, models.ClientRecord>(definitions.GetClientDefinition, input => recordPath('/clients', input.id),
      () => ({ id: 0, name: '', isActive: false }), decodeClientRecord, 'found', true);
  }

  /** Bind the getProject Query for this Harvest account. */
  getProject(): Query<models.GetProjectInput, models.Project> {
    return this.readQuery<models.GetProjectInput, models.Project>(definitions.GetProjectDefinition, input => recordPath('/projects', input.id),
      () => ({ id: 0, name: '', isActive: false }), decodeProject, 'found', true);
  }

  /** Bind the getTimeEntry Query for this Harvest account. */
  getTimeEntry(): Query<models.GetTimeEntryInput, models.TimeEntry> {
    return this.readQuery<models.GetTimeEntryInput, models.TimeEntry>(definitions.GetTimeEntryDefinition, input => recordPath('/time_entries', input.id),
      () => ({ id: 0, project: {id: 0}, hours: 0, spentDate: '' }), decodeTimeEntry, 'found', true);
  }

  /** Bind the listUsers Query for this Harvest account. */
  listUsers(): Query<models.ListUsersInput, models.UserPage> {
    return this.readQuery<models.ListUsersInput, models.UserPage>(definitions.ListUsersDefinition, input => listPath('/users', input),
      () => ({ users: [] }), document => decodeUserPage(document), 'listed', false);
  }

  /** Bind the getUser Query for this Harvest account. */
  getUser(): Query<models.GetUserInput, models.UserRecord> {
    return this.readQuery<models.GetUserInput, models.UserRecord>(definitions.GetUserDefinition, input => recordPath('/users', input.id),
      () => ({ id: 0, firstName: '', lastName: '', email: '', isActive: false }), decodeUserRecord, 'found', true);
  }

  /** Bind the getCurrentUser Query for this Harvest account. */
  getCurrentUser(): Query<models.GetCurrentUserInput, models.UserRecord> {
    return this.readQuery<models.GetCurrentUserInput, models.UserRecord>(definitions.GetCurrentUserDefinition, () => '/users/me',
      () => ({ id: 0, firstName: '', lastName: '', email: '', isActive: false }), decodeUserRecord, 'found', false);
  }

  /** Bind the listContacts Query for this Harvest account. */
  listContacts(): Query<models.ListContactsInput, models.ContactPage> {
    return this.readQuery<models.ListContactsInput, models.ContactPage>(definitions.ListContactsDefinition, input => listPath('/contacts', input),
      () => ({ contacts: [] }), document => decodeContactPage(document), 'listed', false);
  }

  /** Bind the getContact Query for this Harvest account. */
  getContact(): Query<models.GetContactInput, models.ContactRecord> {
    return this.readQuery<models.GetContactInput, models.ContactRecord>(definitions.GetContactDefinition, input => recordPath('/contacts', input.id),
      () => ({ id: 0, clientId: 0, firstName: '', lastName: '' }), decodeContactRecord, 'found', true);
  }

  /** Bind the getCompany Query for this Harvest account. */
  getCompany(): Query<models.GetCompanyInput, models.CompanyRecord> {
    return this.readQuery<models.GetCompanyInput, models.CompanyRecord>(definitions.GetCompanyDefinition, () => '/company',
      () => ({ name: '', fullDomain: '', isActive: false, wantsTimestampTimers: false, weeklyCapacitySeconds: 0 }), decodeCompanyRecord, 'found', false);
  }

  /** Bind the listTasks Query for this Harvest account. */
  listTasks(): Query<models.ListTasksInput, models.TaskPage> {
    return this.readQuery<models.ListTasksInput, models.TaskPage>(definitions.ListTasksDefinition, input => listPath('/tasks', input),
      () => ({ tasks: [] }), document => decodeTaskPage(document), 'listed', false);
  }

  /** Bind the getTask Query for this Harvest account. */
  getTask(): Query<models.GetTaskInput, models.TaskRecord> {
    return this.readQuery<models.GetTaskInput, models.TaskRecord>(definitions.GetTaskDefinition, input => recordPath('/tasks', input.id),
      () => ({ id: 0, name: '', billableByDefault: false, defaultHourlyRate: 0, isDefault: false, isActive: false }), decodeTaskRecord, 'found', true);
  }

  /** Bind the listInvoices Query for this Harvest account. */
  listInvoices(): Query<models.ListInvoicesInput, models.InvoicePage> {
    return this.readQuery<models.ListInvoicesInput, models.InvoicePage>(definitions.ListInvoicesDefinition, input => listPath('/invoices', input),
      () => ({ invoices: [] }), document => decodeInvoicePage(document), 'listed', false);
  }

  /** Bind the getInvoice Query for this Harvest account. */
  getInvoice(): Query<models.GetInvoiceInput, models.InvoiceRecord> {
    return this.readQuery<models.GetInvoiceInput, models.InvoiceRecord>(definitions.GetInvoiceDefinition, input => recordPath('/invoices', input.id),
      () => ({ id: 0, clientId: 0, number: '', subject: '', state: '', amount: 0, dueAmount: 0, issueDate: '', dueDate: '' }), decodeInvoiceRecord, 'found', true);
  }

  /** Bind the listExpenses Query for this Harvest account. */
  listExpenses(): Query<models.ListExpensesInput, models.ExpensePage> {
    return this.readQuery<models.ListExpensesInput, models.ExpensePage>(definitions.ListExpensesDefinition, input => listPath('/expenses', input),
      () => ({ expenses: [] }), document => decodeExpensePage(document), 'listed', false);
  }

  /** Bind the getExpense Query for this Harvest account. */
  getExpense(): Query<models.GetExpenseInput, models.ExpenseRecord> {
    return this.readQuery<models.GetExpenseInput, models.ExpenseRecord>(definitions.GetExpenseDefinition, input => recordPath('/expenses', input.id),
      () => ({ id: 0, projectId: 0, categoryId: 0, notes: '', totalCost: 0, spentDate: '', billable: false }), decodeExpenseRecord, 'found', true);
  }

  /** Bind the listEstimates Query for this Harvest account. */
  listEstimates(): Query<models.ListEstimatesInput, models.EstimatePage> {
    return this.readQuery<models.ListEstimatesInput, models.EstimatePage>(definitions.ListEstimatesDefinition, input => listPath('/estimates', input),
      () => ({ estimates: [] }), document => decodeEstimatePage(document), 'listed', false);
  }

  /** Bind the getEstimate Query for this Harvest account. */
  getEstimate(): Query<models.GetEstimateInput, models.EstimateRecord> {
    return this.readQuery<models.GetEstimateInput, models.EstimateRecord>(definitions.GetEstimateDefinition, input => recordPath('/estimates', input.id),
      () => ({ id: 0, clientId: 0, number: '', subject: '', state: '', amount: 0, issueDate: '' }), decodeEstimateRecord, 'found', true);
  }

  private readQuery<Input, Output>(definition: QueryDefinition, path: (input: Input) => string,
    zero: () => Output, decode: (document: unknown) => Output, success: string, hasNotFound: boolean): Query<Input, Output> {
    return {
      definition: () => definition,
      invoke: async (call, input) => {
        const operation = definition.operation.operationId;
        const empty = zero();
        let route: string;
        try { route = path(input); }
        catch { return failed(operation, 'defect', empty, 'VALIDATION', 'invalid Harvest query input'); }
        return this.invokeGet(call, operation, route, empty, body => decode(parseResponse(body)), success, hasNotFound);
      },
    };
  }

  /** Create a Harvest client within the Step's send budget. */
  createClient(): Mutation<models.CreateClientInput, models.ClientRecord> {
    return this.creation<models.CreateClientInput, models.ClientRecord>(
      definitions.CreateClientDefinition,
      '/clients',
      schemas.CreateClientInputSchema,
      () => ({ id: 0, name: '', isActive: false }),
      decodeClientRecord,
    );
  }

  /** Create a Harvest contact within the Step's send budget. */
  createContact(): Mutation<models.CreateContactInput, models.ContactRecord> {
    return this.creation<models.CreateContactInput, models.ContactRecord>(
      definitions.CreateContactDefinition,
      '/contacts',
      schemas.CreateContactInputSchema,
      () => ({ id: 0, clientId: 0, firstName: '', lastName: '' }),
      decodeContactRecord,
    );
  }

  /** Create a Harvest estimate within the Step's send budget. */
  createEstimate(): Mutation<models.CreateEstimateInput, models.EstimateRecord> {
    return this.creation<models.CreateEstimateInput, models.EstimateRecord>(
      definitions.CreateEstimateDefinition,
      '/estimates',
      schemas.CreateEstimateInputSchema,
      () => ({ id: 0, clientId: 0, number: '', subject: '', state: '', amount: 0, issueDate: '' }),
      decodeEstimateRecord,
    );
  }

  /** Create a Harvest expense within the Step's send budget. */
  createExpense(): Mutation<models.CreateExpenseInput, models.ExpenseRecord> {
    return this.creation<models.CreateExpenseInput, models.ExpenseRecord>(
      definitions.CreateExpenseDefinition,
      '/expenses',
      schemas.CreateExpenseInputSchema,
      () => ({ id: 0, projectId: 0, categoryId: 0, notes: '', totalCost: 0, spentDate: '', billable: false }),
      decodeExpenseRecord,
    );
  }

  /** Create a Harvest invoice within the Step's send budget. */
  createInvoice(): Mutation<models.CreateInvoiceInput, models.InvoiceRecord> {
    return this.creation<models.CreateInvoiceInput, models.InvoiceRecord>(
      definitions.CreateInvoiceDefinition,
      '/invoices',
      schemas.CreateInvoiceInputSchema,
      () => ({
        id: 0,
        clientId: 0,
        number: '',
        subject: '',
        state: '',
        amount: 0,
        dueAmount: 0,
        issueDate: '',
        dueDate: '',
      }),
      decodeInvoiceRecord,
    );
  }

  /** Create a Harvest project within the Step's send budget. */
  createProject(): Mutation<models.CreateProjectInput, models.Project> {
    return this.creation<models.CreateProjectInput, models.Project>(
      definitions.CreateProjectDefinition,
      '/projects',
      schemas.CreateProjectInputSchema,
      () => ({ id: 0, name: '', isActive: false }),
      decodeProject,
    );
  }

  /** Create a Harvest task within the Step's send budget. */
  createTask(): Mutation<models.CreateTaskInput, models.TaskRecord> {
    return this.creation<models.CreateTaskInput, models.TaskRecord>(
      definitions.CreateTaskDefinition,
      '/tasks',
      schemas.CreateTaskInputSchema,
      () => ({
        id: 0,
        name: '',
        billableByDefault: false,
        defaultHourlyRate: 0,
        isDefault: false,
        isActive: false,
      }),
      decodeTaskRecord,
    );
  }

  /** Create a Harvest time entry by duration within the Step's send budget. */
  createTimeEntryByDuration(): Mutation<models.CreateTimeEntryByDurationInput, models.TimeEntry> {
    return this.creation<models.CreateTimeEntryByDurationInput, models.TimeEntry>(
      definitions.CreateTimeEntryByDurationDefinition,
      '/time_entries',
      schemas.CreateTimeEntryByDurationInputSchema,
      () => ({ id: 0, project: { id: 0 }, hours: 0, spentDate: '' }),
      decodeTimeEntry,
    );
  }

  /** Create a Harvest time entry by start end within the Step's send budget. */
  createTimeEntryByStartEnd(): Mutation<models.CreateTimeEntryByStartEndInput, models.TimeEntry> {
    return this.creation<models.CreateTimeEntryByStartEndInput, models.TimeEntry>(
      definitions.CreateTimeEntryByStartEndDefinition,
      '/time_entries',
      schemas.CreateTimeEntryByStartEndInputSchema,
      () => ({ id: 0, project: { id: 0 }, hours: 0, spentDate: '' }),
      decodeTimeEntry,
    );
  }

  /** Create a Harvest user within the Step's send budget. */
  createUser(): Mutation<models.CreateUserInput, models.UserRecord> {
    return this.creation<models.CreateUserInput, models.UserRecord>(
      definitions.CreateUserDefinition,
      '/users',
      schemas.CreateUserInputSchema,
      () => ({ id: 0, firstName: '', lastName: '', email: '', isActive: false }),
      decodeUserRecord,
    );
  }

  /** Stop a time entry, checking the running state before resending on a later attempt. */
  stopTimeEntry(): Mutation<models.TimeEntryActionInput, models.TimeEntry> {
    const empty = (): models.TimeEntry => ({ id: 0, project: { id: 0 }, hours: 0, spentDate: '' });
    const operation = definitions.StopTimeEntryDefinition.operation.operationId;
    return {
      definition: () => definitions.StopTimeEntryDefinition,
      idempotencyKey: (callId) => callId,
      invoke: async (call, input) => {
        let path: string;
        try {
          path = recordPath('/time_entries', input.id);
        } catch {
          return newMutationBranch(
            'defect',
            empty(),
            {},
            { kind: 'VALIDATION', provider: 'harvest', operation, message: 'Invalid Harvest time entry ID' },
          );
        }
        if (call.context.attempt > 1) {
          const confirmation = await this.readTimerState(call, path, empty);
          if (confirmation) return confirmation;
        }
        return this.dispatchPatch(
          call,
          operation,
          path + '/stop',
          undefined,
          'stopped',
          empty,
          decodeTimeEntry,
        );
      },
    };
  }

  private async readTimerState(
    call: Call,
    path: string,
    empty: () => models.TimeEntry,
  ): Promise<MutationAttempt<models.TimeEntry> | undefined> {
    const failure = (kind: Failure['kind'], message: string): Failure => ({
      kind,
      message,
      provider: 'harvest',
      operation: 'stopTimeEntry',
    });
    let key: string;
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      key = credentials.apiKey.reveal();
      if (!isHeaderSafeCredential(key)) throw new TypeError('Invalid Harvest credentials');
    } catch {
      return newMutationRetry(failure('AUTHENTICATION', 'Cannot confirm the earlier stop'));
    }
    let response: ProviderResponse;
    try {
      response = await this.request('GET', path, key, call);
    } catch (error) {
      if (!(error instanceof BodyTooLargeError) || error.status === undefined || error.status === 200)
        return newMutationRetry(failure('TRANSPORT', 'Cannot read the timer state'));
      response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
    }
    if (response.status === 404)
      return newMutationBranch(
        'notFound',
        empty(),
        {},
        failure('NOT_FOUND', 'Harvest time entry was not found'),
      );
    if (response.status !== 200)
      return newMutationRetry(failure('AVAILABILITY', 'Timer read-back is unavailable'));
    if (response.body.length > this.maxResponseBytes)
      return newMutationRetry(failure('TRANSPORT', 'Timer read-back exceeded the limit'));
    try {
      const document = parseResponse(response.body);
      const fields = objectFields(document);
      if (typeof fields.is_running !== 'boolean') throw new TypeError('Missing Harvest timer state');
      if (fields.is_running) return undefined;
      return newMutationBranch('stopped', decodeTimeEntry(document));
    } catch {
      return newMutationRetry(failure('PROTOCOL', 'Invalid Harvest timer state'));
    }
  }

  /** Apply the supplied absolute fields to the selected Harvest client. */
  updateClient(): Mutation<models.UpdateClientInput, models.ClientRecord> {
    return this.update<models.UpdateClientInput, models.ClientRecord>(
      definitions.UpdateClientDefinition,
      '/clients',
      schemas.UpdateClientInputSchema,
      () => ({ id: 0, name: '', isActive: false }),
      decodeClientRecord,
    );
  }

  /** Apply the supplied absolute fields to the selected Harvest project. */
  updateProject(): Mutation<models.UpdateProjectInput, models.Project> {
    return this.update<models.UpdateProjectInput, models.Project>(
      definitions.UpdateProjectDefinition,
      '/projects',
      schemas.UpdateProjectInputSchema,
      () => ({ id: 0, name: '', isActive: false }),
      decodeProject,
    );
  }

  /** Apply the supplied absolute fields to the selected Harvest time entry. */
  updateTimeEntry(): Mutation<models.UpdateTimeEntryInput, models.TimeEntry> {
    return this.update<models.UpdateTimeEntryInput, models.TimeEntry>(
      definitions.UpdateTimeEntryDefinition,
      '/time_entries',
      schemas.UpdateTimeEntryInputSchema,
      () => ({ id: 0, project: { id: 0 }, hours: 0, spentDate: '' }),
      decodeTimeEntry,
    );
  }

  /** Apply the supplied absolute fields to the selected Harvest user. */
  updateUser(): Mutation<models.UpdateUserInput, models.UserRecord> {
    return this.update<models.UpdateUserInput, models.UserRecord>(
      definitions.UpdateUserDefinition,
      '/users',
      schemas.UpdateUserInputSchema,
      () => ({ id: 0, firstName: '', lastName: '', email: '', isActive: false }),
      decodeUserRecord,
    );
  }

  /** Apply the supplied absolute fields to the selected Harvest contact. */
  updateContact(): Mutation<models.UpdateContactInput, models.ContactRecord> {
    return this.update<models.UpdateContactInput, models.ContactRecord>(
      definitions.UpdateContactDefinition,
      '/contacts',
      schemas.UpdateContactInputSchema,
      () => ({ id: 0, clientId: 0, firstName: '', lastName: '' }),
      decodeContactRecord,
    );
  }

  /** Apply the supplied absolute fields to the selected Harvest company. */
  updateCompany(): Mutation<models.UpdateCompanyInput, models.CompanyRecord> {
    return this.update<models.UpdateCompanyInput, models.CompanyRecord>(
      definitions.UpdateCompanyDefinition,
      '/company',
      schemas.UpdateCompanyInputSchema,
      () => ({
        name: '',
        fullDomain: '',
        isActive: false,
        wantsTimestampTimers: false,
        weeklyCapacitySeconds: 0,
      }),
      decodeCompanyRecord,
    );
  }

  /** Apply the supplied absolute fields to the selected Harvest task. */
  updateTask(): Mutation<models.UpdateTaskInput, models.TaskRecord> {
    return this.update<models.UpdateTaskInput, models.TaskRecord>(
      definitions.UpdateTaskDefinition,
      '/tasks',
      schemas.UpdateTaskInputSchema,
      () => ({
        id: 0,
        name: '',
        billableByDefault: false,
        defaultHourlyRate: 0,
        isDefault: false,
        isActive: false,
      }),
      decodeTaskRecord,
    );
  }

  /** Apply the supplied absolute fields to the selected Harvest invoice. */
  updateInvoice(): Mutation<models.UpdateInvoiceInput, models.InvoiceRecord> {
    return this.update<models.UpdateInvoiceInput, models.InvoiceRecord>(
      definitions.UpdateInvoiceDefinition,
      '/invoices',
      schemas.UpdateInvoiceInputSchema,
      () => ({
        id: 0,
        clientId: 0,
        number: '',
        subject: '',
        state: '',
        amount: 0,
        dueAmount: 0,
        issueDate: '',
        dueDate: '',
      }),
      decodeInvoiceRecord,
    );
  }

  /** Apply the supplied absolute fields to the selected Harvest expense. */
  updateExpense(): Mutation<models.UpdateExpenseInput, models.ExpenseRecord> {
    return this.update<models.UpdateExpenseInput, models.ExpenseRecord>(
      definitions.UpdateExpenseDefinition,
      '/expenses',
      schemas.UpdateExpenseInputSchema,
      () => ({ id: 0, projectId: 0, categoryId: 0, notes: '', totalCost: 0, spentDate: '', billable: false }),
      decodeExpenseRecord,
    );
  }

  /** Apply the supplied absolute fields to the selected Harvest estimate. */
  updateEstimate(): Mutation<models.UpdateEstimateInput, models.EstimateRecord> {
    return this.update<models.UpdateEstimateInput, models.EstimateRecord>(
      definitions.UpdateEstimateDefinition,
      '/estimates',
      schemas.UpdateEstimateInputSchema,
      () => ({ id: 0, clientId: 0, number: '', subject: '', state: '', amount: 0, issueDate: '' }),
      decodeEstimateRecord,
    );
  }

  /** Delete the selected Harvest client. */
  deleteClient(): Mutation<models.DeleteClientInput, models.DeletedClient> {
    return this.deletion(definitions.DeleteClientDefinition, '/clients', '');
  }
  /** Delete the selected Harvest project. */
  deleteProject(): Mutation<models.DeleteProjectInput, models.DeletedProject> {
    return this.deletion(definitions.DeleteProjectDefinition, '/projects', '');
  }
  /** Delete the selected Harvest time entry. */
  deleteTimeEntry(): Mutation<models.DeleteTimeEntryInput, models.DeletedTimeEntry> {
    return this.deletion(definitions.DeleteTimeEntryDefinition, '/time_entries', '');
  }
  /** Delete the selected Harvest time entry external reference. */
  deleteTimeEntryExternalReference(): Mutation<
    models.DeleteTimeEntryInput,
    models.DeletedTimeEntryExternalReference
  > {
    return this.deletion(
      definitions.DeleteTimeEntryExternalReferenceDefinition,
      '/time_entries',
      '/external_reference',
    );
  }
  /** Delete the selected Harvest user. */
  deleteUser(): Mutation<models.DeleteUserInput, models.DeletedUser> {
    return this.deletion(definitions.DeleteUserDefinition, '/users', '');
  }
  /** Delete the selected Harvest contact. */
  deleteContact(): Mutation<models.DeleteContactInput, models.DeletedContact> {
    return this.deletion(definitions.DeleteContactDefinition, '/contacts', '');
  }
  /** Delete the selected Harvest task. */
  deleteTask(): Mutation<models.DeleteTaskInput, models.DeletedTask> {
    return this.deletion(definitions.DeleteTaskDefinition, '/tasks', '');
  }
  /** Delete the selected Harvest invoice. */
  deleteInvoice(): Mutation<models.DeleteInvoiceInput, models.DeletedInvoice> {
    return this.deletion(definitions.DeleteInvoiceDefinition, '/invoices', '');
  }
  /** Delete the selected Harvest expense. */
  deleteExpense(): Mutation<models.DeleteExpenseInput, models.DeletedExpense> {
    return this.deletion(definitions.DeleteExpenseDefinition, '/expenses', '');
  }
  /** Delete the selected Harvest estimate. */
  deleteEstimate(): Mutation<models.DeleteEstimateInput, models.DeletedEstimate> {
    return this.deletion(definitions.DeleteEstimateDefinition, '/estimates', '');
  }

  private request(
    method: 'DELETE' | 'GET' | 'PATCH' | 'POST',
    path: string,
    key: string,
    call: Call,
    body?: Uint8Array,
    signal = call.context.cancellationSignal,
  ): Promise<ProviderResponse> {
    return this.send({
      url: this.baseUrl + path,
      method,
      ...(body === undefined ? {} : { body }),
      headers: {
        Accept: 'application/json',
        ...(body === undefined ? {} : { 'Content-Type': 'application/json' }),
        Authorization: `Bearer ${key}`,
        'Harvest-Account-Id': this.accountId,
        'User-Agent': 'superdurable-harvest-connector',
      },
      maxResponseBytes: this.maxResponseBytes,
      timeoutMs: this.timeoutMs,
      addressPolicy: this.baseUrl === defaultBaseUrl ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal,
    });
  }

  private async apiKey(call: Call): Promise<string> {
    const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
    if (!(credentials.apiKey instanceof SecretString) || !isHeaderSafeCredential(credentials.apiKey.reveal()))
      throw new TypeError('Invalid Harvest credentials');
    return credentials.apiKey.reveal();
  }

  private async recoverCreation<Output>(
    call: Call,
    path: string,
    id: string,
    decode: (document: unknown) => Output,
  ): Promise<Output | undefined> {
    if (!/^[1-9][0-9]{0,18}$/.test(id) || BigInt(id) > 9223372036854775807n) return undefined;
    try {
      const response = await this.request('GET', path + '/' + id, await this.apiKey(call), call);
      if (response.status !== 200 || response.body.length > this.maxResponseBytes) return undefined;
      return decode(parseResponse(response.body));
    } catch {
      return undefined;
    }
  }

  private creation<Input extends object, Output extends { id: SignedInteger }>(
    definition: MutationDefinition,
    path: string,
    schema: { parse(value: unknown): Input },
    empty: () => Output,
    decode: (document: unknown) => Output,
  ): Mutation<Input, Output> {
    const operation = definition.operation.operationId;
    const failure = (kind: Failure['kind'], message: string): Failure => ({
      kind,
      provider: 'harvest',
      operation,
      message,
    });
    return {
      definition: () => definition,
      idempotencyKey: (callId) => callId,
      invoke: async (call, input) => {
        const defect = (kind: Failure['kind'], message: string): MutationAttempt<Output> =>
          newMutationBranch('defect', empty(), {}, failure(kind, message));
        let body: Uint8Array;
        try {
          body = Buffer.from(JSON.stringify(createFields(schema.parse(input), operation)));
        } catch {
          return defect('VALIDATION', 'Invalid Harvest creation fields');
        }
        const defaultCap = definitionMaxSends(definition);
        let fence;
        try {
          fence = newFence(call, definition.stepDefaults?.executeMethodTimeoutMs ?? 0, {
            maxSends: defaultCap,
          });
        } catch {
          return defect('LOCAL_DEFECT', 'Harvest dispatch checkpoint is unavailable');
        }
        try {
          const checkpoint = call.context.hasLastHeartbeatValue()
            ? call.context.getLastHeartbeatValue()
            : undefined;
          if (
            isObject(checkpoint) &&
            'state' in checkpoint &&
            'callId' in checkpoint &&
            checkpoint.callId !== call.id
          )
            return newMutationRetry(failure('TRANSPORT', 'Legacy checkpoint belongs to another creation'));
        } catch {
          return newMutationRetry(failure('TRANSPORT', 'Cannot read the creation checkpoint'));
        }
        const decision = fence.decide();
        if (decision.kind === 'failClosed')
          return newMutationRetry(failure('TRANSPORT', 'Cannot trust the prior creation checkpoint'));
        const identifier = decision.marker?.providerId;
        if (identifier) {
          const result = await this.recoverCreation(call, path, identifier, decode);
          if (result !== undefined) return newMutationBranch('created', result);
        }
        if (decision.kind === 'readBackRequired')
          return newMutationUncertain(
            empty(),
            failure('TRANSPORT', 'Earlier Harvest creation cannot be confirmed'),
            {},
          );
        if (identifier)
          return newMutationRetry(failure('TRANSPORT', 'Created Harvest record is not visible'));
        const prior = decision.priorSendUpperBound ?? 0;
        const unknown = (kind: Failure['kind'], message: string): MutationAttempt<Output> =>
          prior + 1 < (call.maxSendsOverride ?? defaultCap)
            ? newMutationRetry(failure(kind, message))
            : newMutationUncertain(empty(), failure(kind, message), {});
        let key: string;
        try {
          key = await this.apiKey(call);
        } catch {
          return prior
            ? newMutationRetry(failure('AUTHENTICATION', 'Cannot authenticate an unconfirmed create'))
            : defect('AUTHENTICATION', 'Invalid Harvest credentials');
        }
        let response: ProviderResponse;
        try {
          response = await fence.dispatch((signal) => this.request('POST', path, key, call, body, signal));
        } catch (error) {
          if (
            error instanceof CheckpointError ||
            error instanceof InsufficientTimeError ||
            error instanceof DispatchNotAllowedError
          )
            return newMutationRetry(failure('AVAILABILITY', 'Harvest dispatch did not start'));
          if (error instanceof ProviderTransportError && error.isProvablyNotSent) {
            try {
              await fence.recordCanResend();
              return newMutationRetry(failure('TRANSPORT', 'Harvest request was not sent'));
            } catch {
              return unknown('TRANSPORT', 'Cannot checkpoint the unsent request');
            }
          }
          if (
            (error instanceof BodyTooLargeError || error instanceof ProviderTransportError) &&
            error.status !== undefined &&
            error.status !== 201
          )
            response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
          else return unknown('TRANSPORT', 'Harvest creation outcome is unknown');
        }
        const { status } = response;
        if (status === 429 || status === 503) {
          try {
            await fence.recordCanResend();
          } catch {
            return newMutationRetry(failure('AVAILABILITY', 'Cannot checkpoint deferred creation'));
          }
          const header = retryHeader(response.headers);
          return newMutationRetry(
            failure(status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Harvest deferred creation'),
            parseRetryAfter(Array.isArray(header) ? (header[0] ?? '') : (header ?? '')),
          );
        }
        if (status >= 400) {
          if (
            !prior &&
            [400, 401, 403, 404, 411, 413, 414, 415, 422].includes(status) &&
            isDefiniteRefusal(response, this.maxResponseBytes)
          ) {
            try {
              await fence.recordCanResend();
            } catch {
              return newMutationRetry(failure('AVAILABILITY', 'Cannot checkpoint provider rejection'));
            }
            return newMutationBranch(
              'providerRejected',
              empty(),
              {},
              failure('PROVIDER_REJECTION', 'Harvest rejected the creation'),
            );
          }
          return unknown('AVAILABILITY', 'Harvest creation outcome is unknown');
        }
        if (status !== 201) return unknown('PROTOCOL', 'Unexpected Harvest creation status');
        if (response.body.length > this.maxResponseBytes)
          return unknown('TRANSPORT', 'Harvest creation response exceeded the limit');
        let record: Output;
        try {
          record = decode(parseResponse(response.body));
        } catch {
          return unknown('PROTOCOL', 'Invalid Harvest creation confirmation');
        }
        try {
          await fence.recordProviderId(integerText(record.id));
        } catch {
          /* The response already confirms acceptance. */
        }
        return newMutationBranch('created', record);
      },
    };
  }

  private update<Input extends object, Output>(
    definition: MutationDefinition,
    collection: string,
    schema: { parse(value: unknown): Input },
    empty: () => Output,
    decode: (document: unknown) => Output,
  ): Mutation<Input, Output> {
    return {
      definition: () => definition,
      idempotencyKey: (callId) => callId,
      invoke: async (call, input) => {
        let path = collection;
        let body: Uint8Array;
        try {
          const parsed = schema.parse(input);
          if (collection !== '/company')
            path = recordPath(collection, decodeSignedInteger('id' in parsed ? parsed.id : undefined));
          body = patchBody(parsed);
        } catch {
          return newMutationBranch(
            'defect',
            empty(),
            {},
            {
              kind: 'VALIDATION',
              provider: 'harvest',
              operation: definition.operation.operationId,
              message: 'Invalid Harvest update fields',
            },
          );
        }
        return this.dispatchPatch(
          call,
          definition.operation.operationId,
          path,
          body,
          'updated',
          empty,
          decode,
        );
      },
    };
  }

  private async dispatchPatch<Output>(
    call: Call,
    operation: string,
    path: string,
    body: Uint8Array | undefined,
    success: string,
    empty: () => Output,
    decode: (document: unknown) => Output,
  ): Promise<MutationAttempt<Output>> {
    const failure = (kind: Failure['kind'], message: string): Failure => ({
      kind,
      provider: 'harvest',
      operation: operation,
      message,
    });
    const terminal = (branch: string, kind: Failure['kind'], message: string): MutationAttempt<Output> =>
      newMutationBranch(branch, empty(), {}, failure(kind, message));
    let credentials: Credentials;
    try {
      credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
    } catch {
      return terminal('defect', 'AUTHENTICATION', 'Harvest credentials are unavailable');
    }
    if (!(credentials.apiKey instanceof SecretString) || !isHeaderSafeCredential(credentials.apiKey.reveal()))
      return terminal('defect', 'AUTHENTICATION', 'Invalid Harvest credentials');
    let response: ProviderResponse;
    try {
      response = await this.request('PATCH', path, credentials.apiKey.reveal(), call, body);
    } catch (error) {
      if (
        !(error instanceof BodyTooLargeError) ||
        error.status === undefined ||
        [200, 204].includes(error.status)
      )
        return newMutationRetry(failure('TRANSPORT', 'Harvest request failed'));
      response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
    }
    const { status } = response;
    if (status === 200 || status === 204) {
      if (response.body.length > this.maxResponseBytes)
        return newMutationRetry(failure('TRANSPORT', 'Harvest response exceeded the limit'));
      try {
        return newMutationBranch(success, decode(parseResponse(response.body)));
      } catch {
        return newMutationRetry(failure('PROTOCOL', 'Invalid Harvest update confirmation'));
      }
    }
    if (status === 429 || status === 503) {
      const header = retryHeader(response.headers);
      return newMutationRetry(
        failure(status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Harvest deferred the update'),
        parseRetryAfter(Array.isArray(header) ? (header[0] ?? '') : (header ?? '')),
      );
    }
    if (status < 400) return newMutationRetry(failure('PROTOCOL', 'Unexpected Harvest update status'));
    if (
      [400, 401, 403, 404, 411, 413, 414, 415, 422].includes(status) &&
      isDefiniteRefusal(response, this.maxResponseBytes)
    ) {
      if (status === 404)
        return terminal(
          path === '/company' ? 'providerRejected' : 'notFound',
          'NOT_FOUND',
          'Harvest record was not found',
        );
      return terminal('providerRejected', 'PROVIDER_REJECTION', 'Harvest rejected the update');
    }
    return newMutationRetry(failure('AVAILABILITY', 'Harvest update outcome is unknown'));
  }

  private deletion(
    definition: MutationDefinition,
    collection: string,
    suffix: string,
  ): Mutation<{ id: SignedInteger }, { id: SignedInteger }> {
    return {
      definition: () => definition,
      idempotencyKey: (callId) => callId,
      invoke: async (call, input) => {
        const operation = definition.operation.operationId;
        const failure = (kind: Failure['kind'], message: string): Failure => ({
          kind,
          provider: 'harvest',
          operation,
          message,
        });
        const terminal = (
          branch: string,
          kind: Failure['kind'],
          message: string,
        ): MutationAttempt<{ id: SignedInteger }> =>
          newMutationBranch(branch, { id: 0 }, {}, failure(kind, message));
        let path: string;
        try {
          path = recordPath(collection, input.id) + suffix;
        } catch {
          return terminal('defect', 'VALIDATION', 'Harvest ID must be positive');
        }
        let credentials: Credentials;
        try {
          credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
        } catch {
          return terminal('defect', 'AUTHENTICATION', 'Harvest credentials are unavailable');
        }
        if (
          !(credentials.apiKey instanceof SecretString) ||
          !isHeaderSafeCredential(credentials.apiKey.reveal())
        )
          return terminal('defect', 'AUTHENTICATION', 'Invalid Harvest credentials');
        let response: ProviderResponse;
        try {
          response = await this.request('DELETE', path, credentials.apiKey.reveal(), call);
        } catch (error) {
          if (!(error instanceof BodyTooLargeError) || error.status === undefined)
            return newMutationRetry(failure('TRANSPORT', 'Harvest request failed'));
          response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        }
        const { status } = response;
        if (status === 200 || status === 204) return newMutationBranch('deleted', { id: input.id });
        if (status === 429 || status === 503) {
          const header = retryHeader(response.headers);
          return newMutationRetry(
            failure(status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Harvest deferred the deletion'),
            parseRetryAfter(Array.isArray(header) ? (header[0] ?? '') : (header ?? '')),
          );
        }
        if (status < 400) return newMutationRetry(failure('PROTOCOL', 'Unexpected Harvest deletion status'));
        if (
          [400, 401, 403, 404, 411, 413, 414, 415, 422].includes(status) &&
          isDefiniteRefusal(response, this.maxResponseBytes)
        ) {
          if (status !== 404)
            return terminal('providerRejected', 'PROVIDER_REJECTION', 'Harvest rejected the deletion');
          if (call.context.attempt > 1) return newMutationBranch('deleted', { id: input.id });
          return terminal('notFound', 'NOT_FOUND', 'Harvest record was not found');
        }
        return newMutationRetry(failure('AVAILABILITY', 'Harvest deletion outcome is unknown'));
      },
    };
  }

  /** Send one GET and classify its provider result. */
  async invokeGet<Output>(call: Call, operation: string, path: string, zero: Output, decode: (body: Uint8Array) => Output, success = 'listed', hasNotFound = false): Promise<QueryAttempt<Output>> {
    let credentials: Credentials;
    try { credentials = await this.credentials.resolve(call, call.context.cancellationSignal); }
    catch { return failed(operation, 'defect', zero, 'AUTHENTICATION', 'connection credentials are unavailable'); }
    if (!(credentials.apiKey instanceof SecretString) || !isHeaderSafeCredential(credentials.apiKey.reveal())) {
      return failed(operation, 'defect', zero, 'AUTHENTICATION', 'connection credentials are invalid');
    }
    let response: ProviderResponse;
    try {
      response = await this.request('GET', path, credentials.apiKey.reveal(), call);
    } catch (error) {
      if (error instanceof BodyTooLargeError) {
        if (error.status !== undefined && error.status !== 200) return classifyStatus(operation, zero, error.status, retryHeader(error.headers ?? {}), hasNotFound);
        return failed(operation, 'invalidResponse', zero, 'RESPONSE_TOO_LARGE', 'provider response exceeded configured limit');
      }
      return retry(operation, 'AVAILABILITY', 'provider request failed');
    }
    if (response.status !== 200) return classifyStatus(operation, zero, response.status, retryHeader(response.headers), hasNotFound);
    if (response.body.length > this.maxResponseBytes) return failed(operation, 'invalidResponse', zero, 'RESPONSE_TOO_LARGE', 'provider response exceeded configured limit');
    try { return newQueryBranch(success, decode(response.body)); }
    catch { return failed(operation, 'invalidResponse', zero, 'PROTOCOL', 'provider returned unusable JSON'); }
  }
}

/** Query one Harvest project page. */
export class ListProjectsOperation implements Query<ListProjectsInput, ProjectPage> {
  /** Bind a configured client. */ constructor(private readonly client: Client) {}
  /** Return stable operation metadata. */ definition(): QueryDefinition { return ListProjectsDefinition; }
  /** Validate and read one project page. */
  invoke(call: Call, input: ListProjectsInput): Promise<QueryAttempt<ProjectPage>> {
    const zero: ProjectPage = { projects: [] };
    const problem = pageProblem(input);
    if (problem) return Promise.resolve(failed('listProjects', 'defect', zero, 'VALIDATION', problem));
    return this.client.invokeGet(call, 'listProjects', pagePath('/projects', input), zero, body => decodeProjectPage(parseResponse(body)));
  }
}

/** Query one Harvest time entry page. */
export class ListTimeEntriesOperation implements Query<ListTimeEntriesInput, TimeEntryPage> {
  /** Bind a configured client. */ constructor(private readonly client: Client) {}
  /** Return stable operation metadata. */ definition(): QueryDefinition { return ListTimeEntriesDefinition; }
  /** Validate and read one time entry page. */
  invoke(call: Call, input: ListTimeEntriesInput): Promise<QueryAttempt<TimeEntryPage>> {
    const zero: TimeEntryPage = { timeEntries: [] };
    const problem = pageProblem(input);
    if (problem) return Promise.resolve(failed('listTimeEntries', 'defect', zero, 'VALIDATION', problem));
    return this.client.invokeGet(call, 'listTimeEntries', pagePath('/time_entries', input), zero, body => decodeTimeEntryPage(parseResponse(body)));
  }
}

function failed<Output>(operation: string, branch: string, zero: Output, kind: Failure['kind'], message: string): QueryAttempt<Output> {
  return newQueryBranch(branch, zero, {}, { kind, provider: 'harvest', operation, message });
}
function retry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): QueryAttempt<Output> {
  return newQueryRetry({ kind, provider: 'harvest', operation, message }, delay);
}
function classifyStatus<Output>(operation: string, zero: Output, status: number, retryHeader: string | string[] | undefined, hasNotFound: boolean): QueryAttempt<Output> {
  const delay = parseRetryAfter(Array.isArray(retryHeader) ? retryHeader[0] ?? '' : retryHeader ?? '');
  if (status === 429) return retry(operation, 'RATE_LIMIT', 'provider rate limit', delay);
  if (status === 408 || status === 409 || status >= 500) return retry(operation, 'AVAILABILITY', 'provider temporarily unavailable', delay);
  if (status === 404 && hasNotFound) return failed(operation, 'notFound', zero, 'NOT_FOUND', 'provider resource was not found');
  if (status === 401) return failed(operation, 'providerRejected', zero, 'AUTHENTICATION', 'provider rejected the API key');
  if (status === 403) return failed(operation, 'providerRejected', zero, 'AUTHORIZATION', 'provider denied the request');
  return failed(operation, 'providerRejected', zero, 'PROVIDER_REJECTION', `provider rejected HTTP ${status}`);
}
function pageProblem(input: PageFilters): string {
  const size = input.perPage ?? 0;
  if (typeof size !== 'number' || !Number.isSafeInteger(size) || size < 0 || size > 2000) return 'perPage must be 1 to 2000 or zero';
  if (input.cursor && !safeCursor.test(input.cursor)) return 'cursor is invalid';
  return '';
}
function pagePath(path: string, input: PageFilters): string {
  const parameters = new URLSearchParams();
  if (input.cursor) parameters.set('cursor', input.cursor);
  parameters.set('per_page', String(input.perPage || 100));
  return `${path}?${parameters}`;
}
function retryHeader(headers: ProviderResponse['headers']): string | string[] | undefined {
  return Object.entries(headers).find(([name]) => name.toLowerCase() === 'retry-after')?.[1];
}

const invoiceStates = new Set(['draft', 'open', 'paid', 'closed']);
const estimateStates = new Set(['draft', 'sent', 'accepted', 'declined']);

interface PageFilters {
  cursor?: string | undefined;
  perPage?: SignedInteger | undefined;
  clientId?: SignedInteger | undefined;
  projectId?: SignedInteger | undefined;
  isActive?: boolean | undefined;
  state?: string | undefined;
}
function listPath(path: string, input: PageFilters): string {
  const problem = pageProblem(input);
  if (problem) throw new TypeError(problem);
  const parameters = new URLSearchParams();
  const filters = path === '/expenses' ? [['project_id', input.projectId] as const]
    : ['/contacts', '/invoices', '/estimates'].includes(path) ? [['client_id', input.clientId] as const] : [];
  for (const [name, id] of filters) {
    if (id === undefined || id === 0) continue;
    const token = integerText(id);
    if (token.startsWith('-')) throw new TypeError('invalid Harvest filter ID');
    if (token !== '0') parameters.set(name, token);
  }
  if ((path === '/invoices' || path === '/estimates') && input.state) {
    if (!(path === '/invoices' ? invoiceStates : estimateStates).has(input.state)) throw new TypeError('invalid state');
    parameters.set('state', input.state);
  }
  if (path === '/tasks' && input.isActive != null) {
    if (typeof input.isActive !== 'boolean') throw new TypeError('invalid activity filter');
    parameters.set('is_active', String(input.isActive));
  }
  return pagePath(path, input) + (parameters.size ? '&' + parameters.toString() : '');
}
function integerText(id: SignedInteger): string {
  const value = decodeSignedInteger(id);
  return typeof value === 'number' ? String(value) : value.rawJSON;
}
function positive(id: SignedInteger): boolean {
  const text = integerText(id);
  return text !== '0' && !text.startsWith('-');
}
function recordPath(path: string, id: SignedInteger): string {
  if (!positive(id)) throw new TypeError('invalid Harvest ID');
  return path + '/' + integerText(id);
}
function isHarvestDate(text: string): boolean {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(text)) return false;
  const date = new Date(text + 'T00:00:00.000Z');
  return Number.isFinite(date.valueOf()) && date.toISOString().slice(0, 10) === text;
}

function parseResponse(body: Uint8Array): unknown {
  return parseJSONNumberTokens(Buffer.from(body).toString('utf8'));
}
function pageRecords<Row>(document: unknown, field: string, decode: (row: unknown) => Row): [Row[], string] {
  const wire = objectFields(document);
  const records = wire[field];
  if (!Array.isArray(records)) throw new TypeError('missing Harvest page collection');
  const path = '/' + field;
  const links = wire.links;
  let cursor = '';
  if (links !== undefined && links !== null) {
    if (!isObject(links)) throw new TypeError('invalid links');
    const next = objectFields(links).next;
    if (next !== undefined && next !== null && next !== '') {
      if (typeof next !== 'string') throw new TypeError('invalid next URL');
      const parts = /^([a-z]+):\/\/([^/?#]+)([^?#]*)(?:\?([^#]*))?(?:#(.*))?$/i.exec(next);
      if (!parts || parts[1]?.toLowerCase() !== 'https' || parts[2] !== 'api.harvestapp.com'
        || decodeURIComponent(parts[3] ?? '') !== '/v2' + path || parts[5]) throw new TypeError('unexpected next URL');
      cursor = new URLSearchParams(parts[4]).get('cursor') ?? '';
      if (!safeCursor.test(cursor)) throw new TypeError('invalid cursor');
    }
  }
  return [records.map(decode), cursor];
}
function objectFields(value: unknown): Record<string, unknown> {
  if (value == null) return {};
  if (!isObject(value)) throw new TypeError('invalid Harvest record');
  return Object.fromEntries(Object.entries(value).map(([key, item]) => [key.toLowerCase().replace(/ſ/g, 's'), item]));

}

function decodeCompanyRecord(document: unknown): models.CompanyRecord {
  const row = objectFields(document);
  const value = {
    name: stringOrEmpty(row.name),
    fullDomain: stringOrEmpty(row.full_domain),
    isActive: booleanOrFalse(row.is_active),
    wantsTimestampTimers: booleanOrFalse(row.wants_timestamp_timers),
    weeklyCapacitySeconds: integerOrZero(row.weekly_capacity),
  };
  if (!(value.name !== '' && value.fullDomain !== '' && !integerText(value.weeklyCapacitySeconds).startsWith('-'))) throw new TypeError('invalid Harvest CompanyRecord');
  return value;
}
function decodeClientRecord(document: unknown, detail = true): models.ClientRecord {
  const row = objectFields(document);
  const address = stringOrEmpty(row.address);
  const currency = stringOrEmpty(row.currency);
  const value = {
    id: integerOrZero(row.id),
    name: stringOrEmpty(row.name),
    isActive: booleanOrFalse(row.is_active),
    ...(address ? {address} : {}),
    ...(currency ? {currency} : {}),
  };
  if (detail && !(positive(value.id) && value.name !== '')) throw new TypeError('invalid Harvest ClientRecord');
  return value;
}
function decodeClientPage(document: unknown): models.ClientPage {
  const [clients, nextCursor] = pageRecords(document, 'clients', row => decodeClientRecord(row, false));
  return {clients, ...(nextCursor ? {nextCursor} : {})};
}
function decodeContactRecord(document: unknown): models.ContactRecord {
  const row = objectFields(document);
  const email = stringOrEmpty(row.email);
  const value = {
    id: integerOrZero(row.id),
    clientId: integerOrZero(objectFields(row.client).id),
    firstName: stringOrEmpty(row.first_name),
    lastName: stringOrEmpty(row.last_name),
    ...(email ? {email} : {}),
  };
  if (!(positive(value.id) && positive(value.clientId) && value.firstName !== '' && value.lastName !== '')) throw new TypeError('invalid Harvest ContactRecord');
  return value;
}
function decodeContactPage(document: unknown): models.ContactPage {
  const [contacts, nextCursor] = pageRecords(document, 'contacts', decodeContactRecord);
  return {contacts, ...(nextCursor ? {nextCursor} : {})};
}
function decodeTaskRecord(document: unknown): models.TaskRecord {
  const row = objectFields(document);
  const value = {
    id: integerOrZero(row.id),
    name: stringOrEmpty(row.name),
    billableByDefault: booleanOrFalse(row.billable_by_default),
    defaultHourlyRate: numberOrZero(row.default_hourly_rate),
    isDefault: booleanOrFalse(row.is_default),
    isActive: booleanOrFalse(row.is_active),
  };
  if (!(positive(value.id) && value.name !== '' && value.defaultHourlyRate >= 0)) throw new TypeError('invalid Harvest TaskRecord');
  return value;
}
function decodeTaskPage(document: unknown): models.TaskPage {
  const [tasks, nextCursor] = pageRecords(document, 'tasks', decodeTaskRecord);
  return {tasks, ...(nextCursor ? {nextCursor} : {})};
}
function decodeInvoiceRecord(document: unknown): models.InvoiceRecord {
  const row = objectFields(document);
  const value = {
    id: integerOrZero(row.id),
    clientId: integerOrZero(objectFields(row.client).id),
    number: stringOrEmpty(row.number),
    subject: stringOrEmpty(row.subject),
    state: stringOrEmpty(row.state),
    amount: numberOrZero(row.amount),
    dueAmount: numberOrZero(row.due_amount),
    issueDate: stringOrEmpty(row.issue_date),
    dueDate: stringOrEmpty(row.due_date),
  };
  if (!(positive(value.id) && positive(value.clientId) && invoiceStates.has(value.state))) throw new TypeError('invalid Harvest InvoiceRecord');
  return value;
}
function decodeInvoicePage(document: unknown): models.InvoicePage {
  const [invoices, nextCursor] = pageRecords(document, 'invoices', decodeInvoiceRecord);
  return {invoices, ...(nextCursor ? {nextCursor} : {})};
}
function decodeExpenseRecord(document: unknown): models.ExpenseRecord {
  const row = objectFields(document);
  const value = {
    id: integerOrZero(row.id),
    projectId: integerOrZero(objectFields(row.project).id),
    categoryId: integerOrZero(objectFields(row.expense_category).id),
    notes: stringOrEmpty(row.notes),
    totalCost: numberOrZero(row.total_cost),
    spentDate: stringOrEmpty(row.spent_date),
    billable: booleanOrFalse(row.billable),
  };
  if (!(positive(value.id) && positive(value.projectId) && positive(value.categoryId) && isHarvestDate(value.spentDate))) throw new TypeError('invalid Harvest ExpenseRecord');
  return value;
}
function decodeExpensePage(document: unknown): models.ExpensePage {
  const [expenses, nextCursor] = pageRecords(document, 'expenses', decodeExpenseRecord);
  return {expenses, ...(nextCursor ? {nextCursor} : {})};
}
function decodeEstimateRecord(document: unknown): models.EstimateRecord {
  const row = objectFields(document);
  const value = {
    id: integerOrZero(row.id),
    clientId: integerOrZero(objectFields(row.client).id),
    number: stringOrEmpty(row.number),
    subject: stringOrEmpty(row.subject),
    state: stringOrEmpty(row.state),
    amount: numberOrZero(row.amount),
    issueDate: stringOrEmpty(row.issue_date),
  };
  if (!(positive(value.id) && positive(value.clientId) && estimateStates.has(value.state))) throw new TypeError('invalid Harvest EstimateRecord');
  return value;
}
function decodeEstimatePage(document: unknown): models.EstimatePage {
  const [estimates, nextCursor] = pageRecords(document, 'estimates', decodeEstimateRecord);
  return {estimates, ...(nextCursor ? {nextCursor} : {})};
}
function decodeUserRecord(document: unknown, detail = true): models.UserRecord {
  const row = objectFields(document);
  const value = {
    id: integerOrZero(row.id),
    firstName: stringOrEmpty(row.first_name),
    lastName: stringOrEmpty(row.last_name),
    email: stringOrEmpty(row.email),
    isActive: booleanOrFalse(row.is_active),
  };
  if (!positive(value.id)) throw new TypeError('missing user ID');
  if (detail && !(positive(value.id) && value.firstName !== '' && value.lastName !== '' && value.email !== '')) throw new TypeError('invalid Harvest UserRecord');
  return value;
}
function decodeUserPage(document: unknown): models.UserPage {
  const [users, nextCursor] = pageRecords(document, 'users', row => decodeUserRecord(row, false));
  return {users, ...(nextCursor ? {nextCursor} : {})};
}
function decodeProject(document: unknown, detail = true): models.Project {
  const row = objectFields(document);
  const value = {
    id: integerOrZero(row.id),
    name: stringOrEmpty(row.name),
    isActive: booleanOrFalse(row.is_active),
  };
  if (detail && !(positive(value.id) && value.name !== '')) throw new TypeError('invalid Harvest Project');
  return value;
}
function decodeProjectPage(document: unknown): models.ProjectPage {
  const [projects, nextCursor] = pageRecords(document, 'projects', row => decodeProject(row, false));
  return {projects, ...(nextCursor ? {nextCursor} : {})};
}
function decodeTimeEntry(document: unknown, detail = true): models.TimeEntry {
  const row = objectFields(document);
  const value = {
    id: integerOrZero(row.id),
    project: {id: integerOrZero(objectFields(row.project).id)},
    hours: numberOrZero(row.hours),
    spentDate: stringOrEmpty(row.spent_date),
  };
  if (detail && !(positive(value.id) && positive(value.project.id) && isHarvestDate(value.spentDate))) throw new TypeError('invalid Harvest TimeEntry');
  return value;
}
function decodeTimeEntryPage(document: unknown): models.TimeEntryPage {
  const [timeEntries, nextCursor] = pageRecords(document, 'time_entries', row => decodeTimeEntry(row, false));
  return {timeEntries, ...(nextCursor ? {nextCursor} : {})};
}
function isObject(value: unknown): value is Record<string, unknown> { return value !== null && typeof value === 'object' && !Array.isArray(value) && !isRawNumber(value); }
function isRawNumber(value: unknown): value is Readonly<{rawJSON: string}> {
  return (JSON as typeof JSON & {isRawJSON(field: unknown): boolean}).isRawJSON(value);
}
function integerOrZero(value: unknown): SignedInteger { return decodeSignedInteger(value ?? 0); }
function numberOrZero(value: unknown): number {
  if (value == null) return 0;
  const number = isRawNumber(value) ? Number(value.rawJSON) : value;
  if (typeof number !== 'number' || !Number.isFinite(number)) throw new TypeError('invalid number');
  return number;
}
function stringOrEmpty(value: unknown): string { if (value === undefined || value === null) return ''; if (typeof value !== 'string') throw new TypeError('invalid string'); return value; }
function booleanOrFalse(value: unknown): boolean { if (value === undefined || value === null) return false; if (typeof value !== 'boolean') throw new TypeError('invalid boolean'); return value; }

function isDefiniteRefusal(response: ProviderResponse, limit: number): boolean {
  if (response.body.length > Math.min(limit, 65536)) return false;
  try {
    const envelope = parseResponse(response.body);
    if (!isObject(envelope) || Object.keys(envelope).length !== 1) return false;
    const error = envelope.error;
    if (typeof error === 'string')
      return error.replace(/^\p{White_Space}+|\p{White_Space}+$/gu, '').length > 0;
    if (!isObject(error)) return false;
    const fields = Object.fromEntries(
      Object.entries(error).map(([key, value]) => [key.toLowerCase(), value]),
    );
    return (
      isRawNumber(fields.code) &&
      fields.code.rawJSON === String(response.status) &&
      typeof fields.status === 'string' &&
      fields.status.length > 0
    );
  } catch {
    return false;
  }
}

function patchBody(input: object): Uint8Array {
  const payload: Record<string, unknown> = {};
  for (const [field, value] of Object.entries(input)) {
    if (field === 'id' || value === undefined) continue;
    if (!validUpdateField(field, value)) throw new TypeError('invalid Harvest field');
    const key =
      field === 'weeklyCapacitySeconds'
        ? 'weekly_capacity'
        : field.replace(/[A-Z]/g, (letter) => '_' + letter.toLowerCase());
    payload[key] = value;
  }
  if (
    !Object.keys(payload).length ||
    (payload.due_date && payload.payment_term && payload.payment_term !== 'custom')
  )
    throw new TypeError('invalid Harvest update');
  return Buffer.from(JSON.stringify(payload));
}

function validUpdateField(field: string, value: unknown): boolean {
  switch (field) {
    case 'projectId':
    case 'taskId':
      return positive(decodeSignedInteger(value));
    case 'weeklyCapacitySeconds':
      return typeof value === 'number' && Number.isInteger(value) && value >= 1 && value <= 604800;
    case 'hours':
    case 'defaultHourlyRate':
    case 'totalCost':
      return (
        typeof value === 'number' &&
        Number.isFinite(value) &&
        value >= 0 &&
        (field !== 'totalCost' || value > 0)
      );
    case 'billable':
    case 'billableByDefault':
    case 'isDefault':
    case 'isActive':
    case 'isContractor':
    case 'wantsTimestampTimers':
      return typeof value === 'boolean';
  }
  if (typeof value !== 'string') return false;
  switch (field) {
    case 'name':
    case 'firstName':
    case 'lastName':
      return /[^\p{White_Space}]/u.test(value) && Buffer.byteLength(value) <= 255;
    case 'currency':
      return !value || (value.length === 3 && !/[^A-Z]/.test(value));
    case 'email':
      return validContactEmail(value);
    case 'dueDate':
    case 'spentDate':
      return (field === 'dueDate' && !value) || isHarvestDate(value);
    case 'paymentTerm':
      return ['', 'custom', 'upon receipt', 'net 15', 'net 30', 'net 45', 'net 60'].includes(value);
    case 'code':
      return Buffer.byteLength(value) <= 255;
    case 'address':
    case 'notes':
      return Buffer.byteLength(value) <= 10000;
    case 'number':
      return Buffer.byteLength(value) <= 100;
    case 'subject':
      return Buffer.byteLength(value) <= 500;
    default:
      return false;
  }
}

function validContactEmail(value: string): boolean {
  if (!value) return true;
  if (Buffer.byteLength(value) > 320) return false;
  const parts = value.split('@');
  if (parts.length !== 2) return false;
  const [local = '', domain = ''] = parts;
  const dotAtom = (text: string) =>
    text
      .split('.')
      .every(
        (part) =>
          !!part &&
          [...part].every(
            (char) =>
              char.charCodeAt(0) >= 128 || (char >= '!' && char <= '~' && !'()<>[]:;@\\,"'.includes(char)),
          ),
      );
  if (!dotAtom(local)) return false;
  if (domain.startsWith('[') && domain.endsWith(']'))
    return !domain.includes('%') && isIP(domain.slice(1, -1)) !== 0;
  return dotAtom(domain);
}

function clockMinutes(value: unknown): number {
  if (typeof value !== 'string' || !/^\d{1,2}:\d{2}$/.test(value))
    throw new TypeError('Invalid Harvest time');
  const [hour, minute] = value.split(':').map(Number);
  if (hour === undefined || minute === undefined || hour > 23 || minute > 59)
    throw new TypeError('Invalid Harvest time');
  return hour * 60 + minute;
}
function createFields(input: object, operation: string): Record<string, unknown> {
  const payload: Record<string, unknown> = {};
  for (const [field, value] of Object.entries(input)) {
    if (value === undefined) continue;
    if (field === 'lineItems') {
      if (!Array.isArray(value) || !value.length || value.length > 100)
        throw new TypeError('Invalid Harvest line items');
      payload.line_items = value.map((item) => createFields(item, operation));
      continue;
    }
    if (!validCreateField(field, value) || (field === 'email' && operation === 'createUser' && !value))
      throw new TypeError('Invalid Harvest field');
    if (value === '') continue;
    const key =
      field === 'categoryId' ? 'expense_category_id' : field.replace(/[A-Z]/g, (c) => '_' + c.toLowerCase());
    payload[key] = value;
  }
  if (payload.due_date && payload.payment_term && payload.payment_term !== 'custom')
    throw new TypeError('Invalid Harvest payment term');
  if (payload.started_time && clockMinutes(payload.started_time) >= clockMinutes(payload.ended_time))
    throw new TypeError('Invalid Harvest clock interval');
  return payload;
}
function validCreateField(field: string, value: unknown): boolean {
  switch (field) {
    case 'clientId':
    case 'categoryId':
      return positive(decodeSignedInteger(value));
    case 'isBillable':
    case 'taxed':
      return typeof value === 'boolean';
    case 'billBy':
      return typeof value === 'string' && ['Project', 'Tasks', 'People', 'none'].includes(value);
    case 'budgetBy':
      return (
        typeof value === 'string' &&
        ['project', 'project_cost', 'task', 'task_fees', 'person', 'none'].includes(value)
      );
    case 'startedTime':
    case 'endedTime':
      return clockMinutes(value) >= 0;
    case 'kind':
      return validUpdateField('name', value);
    case 'description':
      return typeof value === 'string' && Buffer.byteLength(value) <= 5000;
    case 'quantity':
    case 'hours':
      return validUpdateField('totalCost', value);
    case 'unitPrice':
      return validUpdateField('defaultHourlyRate', value);
    default:
      return validUpdateField(field, value);
  }
}
