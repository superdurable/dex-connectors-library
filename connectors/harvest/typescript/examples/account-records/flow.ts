// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
import { StepList, StepRef, forceFail, goTo, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import * as harvest from '@superdurable/connector-harvest';

/** Static project connection name. */
export const ConnectionName = 'harvest';

/** Select a Harvest query and supply its record ID or page filters. */
export interface AccountRead {
  /** Manifest operation name. */
  operation: string;
  /** Positive decimal Harvest ID for a single record. */
  id?: string;
  /** Continuation cursor returned by Harvest. */
  cursor?: string;
  /** Number of records per page. Zero uses the connector default. */
  perPage?: number;
  /** Optional decimal client ID filter for contacts, invoices and estimates. */
  clientId?: string;
  /** Optional decimal project ID filter for expenses. */
  projectId?: string;
  /** Optional invoice or estimate state filter. */
  state?: string;
  /** Optional active-state filter for tasks. */
  isActive?: boolean;
}

function identifier(text: string | undefined): harvest.SignedInteger {
  if (!text) return 0;
  if (!/^[0-9]{1,19}$/.test(text)) throw new TypeError('Harvest IDs must be decimal integers');
  return harvest.decodeSignedInteger(harvest.parseExactIntegerJSON(text));
}

// dex:group group-id:harvest-read group-label:"Harvest account"
// dex:explanation text:"Select the requested record or page."
class SelectHarvestRead implements Step<AccountRead> {
  readonly inputCodec = harvest.exactIntegerJSONCodec<AccountRead>();
  getStepType(): string { return 'SelectHarvestRead'; }
  execute(_context: Context, input: AccountRead): StepDecision {
    switch (input.operation) {
      case 'listProjects': return goTo(new StepRef('ListProjects'), input);
      case 'listTimeEntries': return goTo(new StepRef('ListTimeEntries'), input);
      case 'listClients': return goTo(new StepRef('ListClients'), input);
      case 'getClient': return goTo(new StepRef('GetClient'), input);
      case 'getProject': return goTo(new StepRef('GetProject'), input);
      case 'getTimeEntry': return goTo(new StepRef('GetTimeEntry'), input);
      case 'listUsers': return goTo(new StepRef('ListUsers'), input);
      case 'getUser': return goTo(new StepRef('GetUser'), input);
      case 'getCurrentUser': return goTo(new StepRef('GetCurrentUser'), input);
      case 'listContacts': return goTo(new StepRef('ListContacts'), input);
      case 'getContact': return goTo(new StepRef('GetContact'), input);
      case 'getCompany': return goTo(new StepRef('GetCompany'), input);
      case 'listTasks': return goTo(new StepRef('ListTasks'), input);
      case 'getTask': return goTo(new StepRef('GetTask'), input);
      case 'listInvoices': return goTo(new StepRef('ListInvoices'), input);
      case 'getInvoice': return goTo(new StepRef('GetInvoice'), input);
      case 'listExpenses': return goTo(new StepRef('ListExpenses'), input);
      case 'getExpense': return goTo(new StepRef('GetExpense'), input);
      case 'listEstimates': return goTo(new StepRef('ListEstimates'), input);
      case 'getEstimate': return goTo(new StepRef('GetEstimate'), input);
      default: return forceFail('Unknown Harvest query');
    }
  }
}

// dex:group group-id:harvest-read group-label:"Harvest account"
// dex:explanation text:"Return the selected record or page."
class ReturnHarvestRead implements Step<QueryResult<unknown>> {
  readonly inputCodec = harvest.exactIntegerJSONCodec<QueryResult<unknown>>();
  getStepType(): string { return 'ReturnHarvestRead'; }
  execute(_context: Context, input: QueryResult<unknown>): StepDecision { return gracefulComplete(input.value); }
}

/** Read one resource using the project's harvest connection. */
export class HarvestAccountReadFlow implements Flow<AccountRead> {
  constructor(private readonly connection: harvest.Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('the example requires the harvest connection');
  }
  getFlowType(): string { return 'HarvestAccountReadTypeScript'; }
  getSteps(): StepList<AccountRead> {
    const complete = new ReturnHarvestRead();
    return StepList.startStep(new SelectHarvestRead()).otherSteps(
      harvest.newListProjectsStep<AccountRead>({
        stepType: 'ListProjects', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read a page of projects.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({cursor: input.cursor, perPage: input.perPage}), listed: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newListTimeEntriesStep<AccountRead>({
        stepType: 'ListTimeEntries', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read a page of time entries.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({cursor: input.cursor, perPage: input.perPage}), listed: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newListClientsStep<AccountRead>({
        stepType: 'ListClients', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read a page of clients.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({cursor: input.cursor, perPage: input.perPage}), listed: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newGetClientStep<AccountRead>({
        stepType: 'GetClient', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read the client.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({id: identifier(input.id)}), found: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newGetProjectStep<AccountRead>({
        stepType: 'GetProject', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read the project.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({id: identifier(input.id)}), found: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newGetTimeEntryStep<AccountRead>({
        stepType: 'GetTimeEntry', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read the time entry.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({id: identifier(input.id)}), found: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newListUsersStep<AccountRead>({
        stepType: 'ListUsers', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read a page of users.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({cursor: input.cursor, perPage: input.perPage}), listed: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newGetUserStep<AccountRead>({
        stepType: 'GetUser', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read the user.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({id: identifier(input.id)}), found: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newGetCurrentUserStep<AccountRead>({
        stepType: 'GetCurrentUser', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read the current user.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: () => ({}), found: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newListContactsStep<AccountRead>({
        stepType: 'ListContacts', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read a page of contacts.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({clientId: identifier(input.clientId), cursor: input.cursor, perPage: input.perPage}), listed: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newGetContactStep<AccountRead>({
        stepType: 'GetContact', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read the contact.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({id: identifier(input.id)}), found: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newGetCompanyStep<AccountRead>({
        stepType: 'GetCompany', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read the company.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: () => ({}), found: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newListTasksStep<AccountRead>({
        stepType: 'ListTasks', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read a page of tasks.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({cursor: input.cursor, perPage: input.perPage, isActive: input.isActive}), listed: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newGetTaskStep<AccountRead>({
        stepType: 'GetTask', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read the task.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({id: identifier(input.id)}), found: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newListInvoicesStep<AccountRead>({
        stepType: 'ListInvoices', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read a page of invoices.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({cursor: input.cursor, perPage: input.perPage, clientId: identifier(input.clientId), state: input.state}), listed: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newGetInvoiceStep<AccountRead>({
        stepType: 'GetInvoice', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read the invoice.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({id: identifier(input.id)}), found: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newListExpensesStep<AccountRead>({
        stepType: 'ListExpenses', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read a page of expenses.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({cursor: input.cursor, perPage: input.perPage, projectId: identifier(input.projectId)}), listed: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newGetExpenseStep<AccountRead>({
        stepType: 'GetExpense', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read the expense.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({id: identifier(input.id)}), found: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newListEstimatesStep<AccountRead>({
        stepType: 'ListEstimates', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read a page of estimates.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({cursor: input.cursor, perPage: input.perPage, clientId: identifier(input.clientId), state: input.state}), listed: new StepRef("ReturnHarvestRead"),
      }),
      harvest.newGetEstimateStep<AccountRead>({
        stepType: 'GetEstimate', inputCodec: harvest.exactIntegerJSONCodec<AccountRead>(), annotations: {groupId:'harvest-read', groupLabel:'Harvest account', explanation:'Read the estimate.'},
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => ({id: identifier(input.id)}), found: new StepRef("ReturnHarvestRead"),
      }),
      complete,
    );
  }
}
