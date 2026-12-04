// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
import {
  StepList,
  StepRef,
  forceFail,
  goTo,
  gracefulComplete,
  type Context,
  type Flow,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import * as harvest from '@superdurable/connector-harvest';

/** Static project connection name. */
export const ConnectionName = 'harvest';

/** One invoice or estimate line, priced in the account currency. */
export interface LineItem {
  kind: string;
  quantity: number;
  unitPrice: number;
  taxed: boolean;
  description?: string;
}

/** Select the operation and supply its fields. Resource IDs use decimal strings. */
export interface AccountCreation {
  operation: string;
  name?: string;
  isActive?: boolean;
  address?: string;
  currency?: string;
  clientId?: string;
  firstName?: string;
  lastName?: string;
  email?: string;
  number?: string;
  subject?: string;
  notes?: string;
  lineItems?: LineItem[];
  projectId?: string;
  categoryId?: string;
  spentDate?: string;
  totalCost?: number;
  billable?: boolean;
  dueDate?: string;
  paymentTerm?: string;
  isBillable?: boolean;
  billBy?: string;
  budgetBy?: string;
  code?: string;
  billableByDefault?: boolean;
  defaultHourlyRate?: number;
  isDefault?: boolean;
  taskId?: string;
  hours?: number;
  startedTime?: string;
  endedTime?: string;
  isContractor?: boolean;
}

function identifier(text: string | undefined): harvest.SignedInteger {
  if (!text) return 0;
  if (!/^[0-9]{1,19}$/.test(text)) throw new TypeError('Harvest IDs must be decimal integers');
  return harvest.decodeSignedInteger(harvest.parseExactIntegerJSON(text));
}

// dex:group group-id:harvest-creation group-label:"Harvest account"
// dex:explanation text:"Select the requested creation."
class SelectHarvestCreation implements Step<AccountCreation> {
  readonly inputCodec = harvest.exactIntegerJSONCodec<AccountCreation>();
  getStepType(): string {
    return 'SelectHarvestCreation';
  }
  execute(_context: Context, input: AccountCreation): StepDecision {
    switch (input.operation) {
      case 'createClient':
        return goTo(new StepRef('CreateClient'), input);
      case 'createContact':
        return goTo(new StepRef('CreateContact'), input);
      case 'createEstimate':
        return goTo(new StepRef('CreateEstimate'), input);
      case 'createExpense':
        return goTo(new StepRef('CreateExpense'), input);
      case 'createInvoice':
        return goTo(new StepRef('CreateInvoice'), input);
      case 'createProject':
        return goTo(new StepRef('CreateProject'), input);
      case 'createTask':
        return goTo(new StepRef('CreateTask'), input);
      case 'createTimeEntryByDuration':
        return goTo(new StepRef('CreateTimeEntryByDuration'), input);
      case 'createTimeEntryByStartEnd':
        return goTo(new StepRef('CreateTimeEntryByStartEnd'), input);
      case 'createUser':
        return goTo(new StepRef('CreateUser'), input);
      default:
        return forceFail('Unknown Harvest creation');
    }
  }
}

// dex:group group-id:harvest-creation group-label:"Harvest account"
// dex:explanation text:"Return the created record."
class ReturnHarvestCreation implements Step<MutationResult<unknown>> {
  readonly inputCodec = harvest.exactIntegerJSONCodec<MutationResult<unknown>>();
  getStepType(): string {
    return 'ReturnHarvestCreation';
  }
  execute(_context: Context, input: MutationResult<unknown>): StepDecision {
    return gracefulComplete(input.value);
  }
}

/** Create one resource using the project's harvest connection. */
export class HarvestAccountCreationFlow implements Flow<AccountCreation> {
  constructor(private readonly connection: harvest.Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('the example requires the harvest connection');
  }
  getFlowType(): string {
    return 'HarvestAccountCreationTypeScript';
  }
  getSteps(): StepList<AccountCreation> {
    const complete = new ReturnHarvestCreation();
    return StepList.startStep(new SelectHarvestCreation()).otherSteps(
      harvest.newCreateClientStep<AccountCreation>({
        stepType: 'CreateClient',
        inputCodec: harvest.exactIntegerJSONCodec<AccountCreation>(),
        annotations: {
          groupId: 'harvest-creation',
          groupLabel: 'Harvest account',
          explanation: 'Create client in Harvest.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          name: input.name ?? '',
          ...(input.isActive === undefined ? {} : { isActive: input.isActive }),
          ...(input.address === undefined ? {} : { address: input.address }),
          ...(input.currency === undefined ? {} : { currency: input.currency }),
        }),
        created: new StepRef('ReturnHarvestCreation'),
      }),
      harvest.newCreateContactStep<AccountCreation>({
        stepType: 'CreateContact',
        inputCodec: harvest.exactIntegerJSONCodec<AccountCreation>(),
        annotations: {
          groupId: 'harvest-creation',
          groupLabel: 'Harvest account',
          explanation: 'Create contact in Harvest.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          clientId: identifier(input.clientId),
          firstName: input.firstName ?? '',
          lastName: input.lastName ?? '',
          ...(input.email === undefined ? {} : { email: input.email }),
        }),
        created: new StepRef('ReturnHarvestCreation'),
      }),
      harvest.newCreateEstimateStep<AccountCreation>({
        stepType: 'CreateEstimate',
        inputCodec: harvest.exactIntegerJSONCodec<AccountCreation>(),
        annotations: {
          groupId: 'harvest-creation',
          groupLabel: 'Harvest account',
          explanation: 'Create estimate in Harvest.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          clientId: identifier(input.clientId),
          ...(input.number === undefined ? {} : { number: input.number }),
          ...(input.subject === undefined ? {} : { subject: input.subject }),
          ...(input.notes === undefined ? {} : { notes: input.notes }),
          lineItems: input.lineItems ?? [],
        }),
        created: new StepRef('ReturnHarvestCreation'),
      }),
      harvest.newCreateExpenseStep<AccountCreation>({
        stepType: 'CreateExpense',
        inputCodec: harvest.exactIntegerJSONCodec<AccountCreation>(),
        annotations: {
          groupId: 'harvest-creation',
          groupLabel: 'Harvest account',
          explanation: 'Create expense in Harvest.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          projectId: identifier(input.projectId),
          categoryId: identifier(input.categoryId),
          spentDate: input.spentDate ?? '',
          totalCost: input.totalCost ?? 0,
          ...(input.notes === undefined ? {} : { notes: input.notes }),
          ...(input.billable === undefined ? {} : { billable: input.billable }),
        }),
        created: new StepRef('ReturnHarvestCreation'),
      }),
      harvest.newCreateInvoiceStep<AccountCreation>({
        stepType: 'CreateInvoice',
        inputCodec: harvest.exactIntegerJSONCodec<AccountCreation>(),
        annotations: {
          groupId: 'harvest-creation',
          groupLabel: 'Harvest account',
          explanation: 'Create invoice in Harvest.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          clientId: identifier(input.clientId),
          ...(input.number === undefined ? {} : { number: input.number }),
          ...(input.subject === undefined ? {} : { subject: input.subject }),
          ...(input.notes === undefined ? {} : { notes: input.notes }),
          ...(input.dueDate === undefined ? {} : { dueDate: input.dueDate }),
          ...(input.paymentTerm === undefined ? {} : { paymentTerm: input.paymentTerm }),
          lineItems: input.lineItems ?? [],
        }),
        created: new StepRef('ReturnHarvestCreation'),
      }),
      harvest.newCreateProjectStep<AccountCreation>({
        stepType: 'CreateProject',
        inputCodec: harvest.exactIntegerJSONCodec<AccountCreation>(),
        annotations: {
          groupId: 'harvest-creation',
          groupLabel: 'Harvest account',
          explanation: 'Create project in Harvest.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          clientId: identifier(input.clientId),
          name: input.name ?? '',
          isBillable: input.isBillable ?? false,
          billBy: input.billBy ?? '',
          budgetBy: input.budgetBy ?? '',
          ...(input.code === undefined ? {} : { code: input.code }),
          ...(input.notes === undefined ? {} : { notes: input.notes }),
        }),
        created: new StepRef('ReturnHarvestCreation'),
      }),
      harvest.newCreateTaskStep<AccountCreation>({
        stepType: 'CreateTask',
        inputCodec: harvest.exactIntegerJSONCodec<AccountCreation>(),
        annotations: {
          groupId: 'harvest-creation',
          groupLabel: 'Harvest account',
          explanation: 'Create task in Harvest.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          name: input.name ?? '',
          ...(input.billableByDefault === undefined ? {} : { billableByDefault: input.billableByDefault }),
          ...(input.defaultHourlyRate === undefined ? {} : { defaultHourlyRate: input.defaultHourlyRate }),
          ...(input.isDefault === undefined ? {} : { isDefault: input.isDefault }),
          ...(input.isActive === undefined ? {} : { isActive: input.isActive }),
        }),
        created: new StepRef('ReturnHarvestCreation'),
      }),
      harvest.newCreateTimeEntryByDurationStep<AccountCreation>({
        stepType: 'CreateTimeEntryByDuration',
        inputCodec: harvest.exactIntegerJSONCodec<AccountCreation>(),
        annotations: {
          groupId: 'harvest-creation',
          groupLabel: 'Harvest account',
          explanation: 'Create time entry by duration in Harvest.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          projectId: identifier(input.projectId),
          taskId: identifier(input.taskId),
          spentDate: input.spentDate ?? '',
          hours: input.hours ?? 0,
          ...(input.notes === undefined ? {} : { notes: input.notes }),
        }),
        created: new StepRef('ReturnHarvestCreation'),
      }),
      harvest.newCreateTimeEntryByStartEndStep<AccountCreation>({
        stepType: 'CreateTimeEntryByStartEnd',
        inputCodec: harvest.exactIntegerJSONCodec<AccountCreation>(),
        annotations: {
          groupId: 'harvest-creation',
          groupLabel: 'Harvest account',
          explanation: 'Create time entry by start end in Harvest.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          projectId: identifier(input.projectId),
          taskId: identifier(input.taskId),
          spentDate: input.spentDate ?? '',
          startedTime: input.startedTime ?? '',
          endedTime: input.endedTime ?? '',
          ...(input.notes === undefined ? {} : { notes: input.notes }),
        }),
        created: new StepRef('ReturnHarvestCreation'),
      }),
      harvest.newCreateUserStep<AccountCreation>({
        stepType: 'CreateUser',
        inputCodec: harvest.exactIntegerJSONCodec<AccountCreation>(),
        annotations: {
          groupId: 'harvest-creation',
          groupLabel: 'Harvest account',
          explanation: 'Create user in Harvest.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          firstName: input.firstName ?? '',
          lastName: input.lastName ?? '',
          email: input.email ?? '',
          ...(input.isContractor === undefined ? {} : { isContractor: input.isContractor }),
        }),
        created: new StepRef('ReturnHarvestCreation'),
      }),
      complete,
    );
  }
}
