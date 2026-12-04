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

/** Select a deletion and enter the resource's signed 64-bit ID in decimal. */
export interface AccountDeletion {
  /** Harvest deletion operation name. */
  operation: string;
  /** Positive decimal ID. */
  id: string;
}

function identifier(text: string | undefined): harvest.SignedInteger {
  if (!text) return 0;
  if (!/^[0-9]{1,19}$/.test(text)) throw new TypeError('Harvest IDs must be decimal integers');
  return harvest.decodeSignedInteger(harvest.parseExactIntegerJSON(text));
}

// dex:group group-id:harvest-delete group-label:"Harvest account"
// dex:explanation text:"Select the requested deletion."
class SelectHarvestDeletion implements Step<AccountDeletion> {
  readonly inputCodec = harvest.exactIntegerJSONCodec<AccountDeletion>();
  getStepType(): string {
    return 'SelectHarvestDeletion';
  }
  execute(_context: Context, input: AccountDeletion): StepDecision {
    switch (input.operation) {
      case 'deleteClient':
        return goTo(new StepRef('DeleteClient'), input);
      case 'deleteProject':
        return goTo(new StepRef('DeleteProject'), input);
      case 'deleteTimeEntry':
        return goTo(new StepRef('DeleteTimeEntry'), input);
      case 'deleteTimeEntryExternalReference':
        return goTo(new StepRef('DeleteTimeEntryExternalReference'), input);
      case 'deleteUser':
        return goTo(new StepRef('DeleteUser'), input);
      case 'deleteContact':
        return goTo(new StepRef('DeleteContact'), input);
      case 'deleteTask':
        return goTo(new StepRef('DeleteTask'), input);
      case 'deleteInvoice':
        return goTo(new StepRef('DeleteInvoice'), input);
      case 'deleteExpense':
        return goTo(new StepRef('DeleteExpense'), input);
      case 'deleteEstimate':
        return goTo(new StepRef('DeleteEstimate'), input);
      default:
        return forceFail('Unknown Harvest deletion');
    }
  }
}

// dex:group group-id:harvest-delete group-label:"Harvest account"
// dex:explanation text:"Return the deleted resource ID."
class ReturnHarvestDeletion implements Step<MutationResult<unknown>> {
  readonly inputCodec = harvest.exactIntegerJSONCodec<MutationResult<unknown>>();
  getStepType(): string {
    return 'ReturnHarvestDeletion';
  }
  execute(_context: Context, input: MutationResult<unknown>): StepDecision {
    return gracefulComplete(input.value);
  }
}

/** Delete one resource using the project's harvest connection. */
export class HarvestAccountDeletionFlow implements Flow<AccountDeletion> {
  constructor(private readonly connection: harvest.Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('the example requires the harvest connection');
  }
  getFlowType(): string {
    return 'HarvestAccountDeletionTypeScript';
  }
  getSteps(): StepList<AccountDeletion> {
    const complete = new ReturnHarvestDeletion();
    return StepList.startStep(new SelectHarvestDeletion()).otherSteps(
      harvest.newDeleteClientStep<AccountDeletion>({
        stepType: 'DeleteClient',
        inputCodec: harvest.exactIntegerJSONCodec<AccountDeletion>(),
        annotations: {
          groupId: 'harvest-delete',
          groupLabel: 'Harvest account',
          explanation: 'Delete the selected client.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({ id: identifier(input.id) }),
        deleted: new StepRef('ReturnHarvestDeletion'),
      }),
      harvest.newDeleteProjectStep<AccountDeletion>({
        stepType: 'DeleteProject',
        inputCodec: harvest.exactIntegerJSONCodec<AccountDeletion>(),
        annotations: {
          groupId: 'harvest-delete',
          groupLabel: 'Harvest account',
          explanation: 'Delete the selected project.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({ id: identifier(input.id) }),
        deleted: new StepRef('ReturnHarvestDeletion'),
      }),
      harvest.newDeleteTimeEntryStep<AccountDeletion>({
        stepType: 'DeleteTimeEntry',
        inputCodec: harvest.exactIntegerJSONCodec<AccountDeletion>(),
        annotations: {
          groupId: 'harvest-delete',
          groupLabel: 'Harvest account',
          explanation: 'Delete the selected time entry.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({ id: identifier(input.id) }),
        deleted: new StepRef('ReturnHarvestDeletion'),
      }),
      harvest.newDeleteTimeEntryExternalReferenceStep<AccountDeletion>({
        stepType: 'DeleteTimeEntryExternalReference',
        inputCodec: harvest.exactIntegerJSONCodec<AccountDeletion>(),
        annotations: {
          groupId: 'harvest-delete',
          groupLabel: 'Harvest account',
          explanation: 'Delete the selected time entry external reference.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({ id: identifier(input.id) }),
        deleted: new StepRef('ReturnHarvestDeletion'),
      }),
      harvest.newDeleteUserStep<AccountDeletion>({
        stepType: 'DeleteUser',
        inputCodec: harvest.exactIntegerJSONCodec<AccountDeletion>(),
        annotations: {
          groupId: 'harvest-delete',
          groupLabel: 'Harvest account',
          explanation: 'Delete the selected user.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({ id: identifier(input.id) }),
        deleted: new StepRef('ReturnHarvestDeletion'),
      }),
      harvest.newDeleteContactStep<AccountDeletion>({
        stepType: 'DeleteContact',
        inputCodec: harvest.exactIntegerJSONCodec<AccountDeletion>(),
        annotations: {
          groupId: 'harvest-delete',
          groupLabel: 'Harvest account',
          explanation: 'Delete the selected contact.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({ id: identifier(input.id) }),
        deleted: new StepRef('ReturnHarvestDeletion'),
      }),
      harvest.newDeleteTaskStep<AccountDeletion>({
        stepType: 'DeleteTask',
        inputCodec: harvest.exactIntegerJSONCodec<AccountDeletion>(),
        annotations: {
          groupId: 'harvest-delete',
          groupLabel: 'Harvest account',
          explanation: 'Delete the selected task.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({ id: identifier(input.id) }),
        deleted: new StepRef('ReturnHarvestDeletion'),
      }),
      harvest.newDeleteInvoiceStep<AccountDeletion>({
        stepType: 'DeleteInvoice',
        inputCodec: harvest.exactIntegerJSONCodec<AccountDeletion>(),
        annotations: {
          groupId: 'harvest-delete',
          groupLabel: 'Harvest account',
          explanation: 'Delete the selected invoice.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({ id: identifier(input.id) }),
        deleted: new StepRef('ReturnHarvestDeletion'),
      }),
      harvest.newDeleteExpenseStep<AccountDeletion>({
        stepType: 'DeleteExpense',
        inputCodec: harvest.exactIntegerJSONCodec<AccountDeletion>(),
        annotations: {
          groupId: 'harvest-delete',
          groupLabel: 'Harvest account',
          explanation: 'Delete the selected expense.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({ id: identifier(input.id) }),
        deleted: new StepRef('ReturnHarvestDeletion'),
      }),
      harvest.newDeleteEstimateStep<AccountDeletion>({
        stepType: 'DeleteEstimate',
        inputCodec: harvest.exactIntegerJSONCodec<AccountDeletion>(),
        annotations: {
          groupId: 'harvest-delete',
          groupLabel: 'Harvest account',
          explanation: 'Delete the selected estimate.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => ({ id: identifier(input.id) }),
        deleted: new StepRef('ReturnHarvestDeletion'),
      }),
      complete,
    );
  }
}
