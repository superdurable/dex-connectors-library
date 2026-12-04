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

/** Select a Harvest update and specify the fields to set. */
export interface AccountUpdate {
  /** Harvest update operation name. */
  operation: string;
  /** Positive decimal resource ID. Omit for company settings. */
  id?: string;
  address?: string;
  currency?: string;
  isActive?: boolean;
  name?: string;
  code?: string;
  notes?: string;
  hours?: number;
  projectId?: string;
  spentDate?: string;
  taskId?: string;
  firstName?: string;
  isContractor?: boolean;
  lastName?: string;
  email?: string;
  wantsTimestampTimers?: boolean;
  weeklyCapacitySeconds?: number;
  billableByDefault?: boolean;
  defaultHourlyRate?: number;
  isDefault?: boolean;
  dueDate?: string;
  number?: string;
  paymentTerm?: string;
  subject?: string;
  billable?: boolean;
  totalCost?: number;
}

function identifier(text: string | undefined): harvest.SignedInteger {
  if (!text) return 0;
  if (!/^[0-9]{1,19}$/.test(text)) throw new TypeError('Harvest IDs must be decimal integers');
  return harvest.decodeSignedInteger(harvest.parseExactIntegerJSON(text));
}

// dex:group group-id:harvest-update group-label:"Harvest account"
// dex:explanation text:"Select the requested update."
class SelectHarvestUpdate implements Step<AccountUpdate> {
  readonly inputCodec = harvest.exactIntegerJSONCodec<AccountUpdate>();
  getStepType(): string {
    return 'SelectHarvestUpdate';
  }
  execute(_context: Context, input: AccountUpdate): StepDecision {
    switch (input.operation) {
      case 'updateClient':
        return goTo(new StepRef('UpdateClient'), input);
      case 'updateProject':
        return goTo(new StepRef('UpdateProject'), input);
      case 'stopTimeEntry':
        return goTo(new StepRef('StopTimeEntry'), input);
      case 'updateTimeEntry':
        return goTo(new StepRef('UpdateTimeEntry'), input);
      case 'updateCompany':
        return goTo(new StepRef('UpdateCompany'), input);
      case 'updateUser':
        return goTo(new StepRef('UpdateUser'), input);
      case 'updateContact':
        return goTo(new StepRef('UpdateContact'), input);
      case 'updateTask':
        return goTo(new StepRef('UpdateTask'), input);
      case 'updateInvoice':
        return goTo(new StepRef('UpdateInvoice'), input);
      case 'updateExpense':
        return goTo(new StepRef('UpdateExpense'), input);
      case 'updateEstimate':
        return goTo(new StepRef('UpdateEstimate'), input);
      default:
        return forceFail('Unknown Harvest update');
    }
  }
}

// dex:group group-id:harvest-update group-label:"Harvest account"
// dex:explanation text:"Return the updated record."
class ReturnHarvestUpdate implements Step<MutationResult<unknown>> {
  readonly inputCodec = harvest.exactIntegerJSONCodec<MutationResult<unknown>>();
  getStepType(): string {
    return 'ReturnHarvestUpdate';
  }
  execute(_context: Context, input: MutationResult<unknown>): StepDecision {
    return gracefulComplete(input.value);
  }
}

/** Update one resource using the project's harvest connection. */
export class HarvestAccountUpdateFlow implements Flow<AccountUpdate> {
  constructor(private readonly connection: harvest.Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('the example requires the harvest connection');
  }
  getFlowType(): string {
    return 'HarvestAccountUpdateTypeScript';
  }
  getSteps(): StepList<AccountUpdate> {
    const complete = new ReturnHarvestUpdate();
    return StepList.startStep(new SelectHarvestUpdate()).otherSteps(
      harvest.newUpdateClientStep<AccountUpdate>({
        stepType: 'UpdateClient',
        inputCodec: harvest.exactIntegerJSONCodec<AccountUpdate>(),
        annotations: {
          groupId: 'harvest-update',
          groupLabel: 'Harvest account',
          explanation: 'Update the selected client.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          id: identifier(input.id),
          ...(input.address === undefined ? {} : { address: input.address }),
          ...(input.currency === undefined ? {} : { currency: input.currency }),
          ...(input.isActive === undefined ? {} : { isActive: input.isActive }),
          ...(input.name === undefined ? {} : { name: input.name }),
        }),
        updated: new StepRef('ReturnHarvestUpdate'),
      }),
      harvest.newUpdateProjectStep<AccountUpdate>({
        stepType: 'UpdateProject',
        inputCodec: harvest.exactIntegerJSONCodec<AccountUpdate>(),
        annotations: {
          groupId: 'harvest-update',
          groupLabel: 'Harvest account',
          explanation: 'Update the selected project.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          id: identifier(input.id),
          ...(input.code === undefined ? {} : { code: input.code }),
          ...(input.isActive === undefined ? {} : { isActive: input.isActive }),
          ...(input.name === undefined ? {} : { name: input.name }),
          ...(input.notes === undefined ? {} : { notes: input.notes }),
        }),
        updated: new StepRef('ReturnHarvestUpdate'),
      }),
      harvest.newStopTimeEntryStep<AccountUpdate>({
        stepType: 'StopTimeEntry',
        inputCodec: harvest.exactIntegerJSONCodec<AccountUpdate>(),
        annotations: {
          groupId: 'harvest-update',
          groupLabel: 'Harvest account',
          explanation: 'Stop the selected Harvest timer.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({ id: identifier(input.id) }),
        stopped: new StepRef('ReturnHarvestUpdate'),
      }),
      harvest.newUpdateTimeEntryStep<AccountUpdate>({
        stepType: 'UpdateTimeEntry',
        inputCodec: harvest.exactIntegerJSONCodec<AccountUpdate>(),
        annotations: {
          groupId: 'harvest-update',
          groupLabel: 'Harvest account',
          explanation: 'Update the selected time entry.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          id: identifier(input.id),
          ...(input.hours === undefined ? {} : { hours: input.hours }),
          ...(input.notes === undefined ? {} : { notes: input.notes }),
          ...(input.projectId === undefined ? {} : { projectId: identifier(input.projectId) }),
          ...(input.spentDate === undefined ? {} : { spentDate: input.spentDate }),
          ...(input.taskId === undefined ? {} : { taskId: identifier(input.taskId) }),
        }),
        updated: new StepRef('ReturnHarvestUpdate'),
      }),
      harvest.newUpdateCompanyStep<AccountUpdate>({
        stepType: 'UpdateCompany',
        inputCodec: harvest.exactIntegerJSONCodec<AccountUpdate>(),
        annotations: {
          groupId: 'harvest-update',
          groupLabel: 'Harvest account',
          explanation: 'Update the selected company.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          ...(input.wantsTimestampTimers === undefined
            ? {}
            : { wantsTimestampTimers: input.wantsTimestampTimers }),
          ...(input.weeklyCapacitySeconds === undefined
            ? {}
            : { weeklyCapacitySeconds: input.weeklyCapacitySeconds }),
        }),
        updated: new StepRef('ReturnHarvestUpdate'),
      }),
      harvest.newUpdateUserStep<AccountUpdate>({
        stepType: 'UpdateUser',
        inputCodec: harvest.exactIntegerJSONCodec<AccountUpdate>(),
        annotations: {
          groupId: 'harvest-update',
          groupLabel: 'Harvest account',
          explanation: 'Update the selected user.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          id: identifier(input.id),
          ...(input.firstName === undefined ? {} : { firstName: input.firstName }),
          ...(input.isActive === undefined ? {} : { isActive: input.isActive }),
          ...(input.isContractor === undefined ? {} : { isContractor: input.isContractor }),
          ...(input.lastName === undefined ? {} : { lastName: input.lastName }),
        }),
        updated: new StepRef('ReturnHarvestUpdate'),
      }),
      harvest.newUpdateContactStep<AccountUpdate>({
        stepType: 'UpdateContact',
        inputCodec: harvest.exactIntegerJSONCodec<AccountUpdate>(),
        annotations: {
          groupId: 'harvest-update',
          groupLabel: 'Harvest account',
          explanation: 'Update the selected contact.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          id: identifier(input.id),
          ...(input.email === undefined ? {} : { email: input.email }),
          ...(input.firstName === undefined ? {} : { firstName: input.firstName }),
          ...(input.lastName === undefined ? {} : { lastName: input.lastName }),
        }),
        updated: new StepRef('ReturnHarvestUpdate'),
      }),
      harvest.newUpdateTaskStep<AccountUpdate>({
        stepType: 'UpdateTask',
        inputCodec: harvest.exactIntegerJSONCodec<AccountUpdate>(),
        annotations: {
          groupId: 'harvest-update',
          groupLabel: 'Harvest account',
          explanation: 'Update the selected task.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          id: identifier(input.id),
          ...(input.billableByDefault === undefined ? {} : { billableByDefault: input.billableByDefault }),
          ...(input.defaultHourlyRate === undefined ? {} : { defaultHourlyRate: input.defaultHourlyRate }),
          ...(input.isActive === undefined ? {} : { isActive: input.isActive }),
          ...(input.isDefault === undefined ? {} : { isDefault: input.isDefault }),
          ...(input.name === undefined ? {} : { name: input.name }),
        }),
        updated: new StepRef('ReturnHarvestUpdate'),
      }),
      harvest.newUpdateInvoiceStep<AccountUpdate>({
        stepType: 'UpdateInvoice',
        inputCodec: harvest.exactIntegerJSONCodec<AccountUpdate>(),
        annotations: {
          groupId: 'harvest-update',
          groupLabel: 'Harvest account',
          explanation: 'Update the selected invoice.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          id: identifier(input.id),
          ...(input.dueDate === undefined ? {} : { dueDate: input.dueDate }),
          ...(input.notes === undefined ? {} : { notes: input.notes }),
          ...(input.number === undefined ? {} : { number: input.number }),
          ...(input.paymentTerm === undefined ? {} : { paymentTerm: input.paymentTerm }),
          ...(input.subject === undefined ? {} : { subject: input.subject }),
        }),
        updated: new StepRef('ReturnHarvestUpdate'),
      }),
      harvest.newUpdateExpenseStep<AccountUpdate>({
        stepType: 'UpdateExpense',
        inputCodec: harvest.exactIntegerJSONCodec<AccountUpdate>(),
        annotations: {
          groupId: 'harvest-update',
          groupLabel: 'Harvest account',
          explanation: 'Update the selected expense.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          id: identifier(input.id),
          ...(input.billable === undefined ? {} : { billable: input.billable }),
          ...(input.notes === undefined ? {} : { notes: input.notes }),
          ...(input.spentDate === undefined ? {} : { spentDate: input.spentDate }),
          ...(input.totalCost === undefined ? {} : { totalCost: input.totalCost }),
        }),
        updated: new StepRef('ReturnHarvestUpdate'),
      }),
      harvest.newUpdateEstimateStep<AccountUpdate>({
        stepType: 'UpdateEstimate',
        inputCodec: harvest.exactIntegerJSONCodec<AccountUpdate>(),
        annotations: {
          groupId: 'harvest-update',
          groupLabel: 'Harvest account',
          explanation: 'Update the selected estimate.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({
          id: identifier(input.id),
          ...(input.notes === undefined ? {} : { notes: input.notes }),
          ...(input.number === undefined ? {} : { number: input.number }),
          ...(input.subject === undefined ? {} : { subject: input.subject }),
        }),
        updated: new StepRef('ReturnHarvestUpdate'),
      }),
      complete,
    );
  }
}
