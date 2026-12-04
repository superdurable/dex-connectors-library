// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  newCreateRecordStep, newDeleteRecordStep, type Connection, type CreateRecordOutput, type DeleteRecordOutput,
} from '@superdurable/connector-salesforce';

const ConnectionName = 'salesforce-crm';

/** Input for a disposable Salesforce Contact. */
export interface ContactLifecycleInput {
  /** LastName for the new Contact. */
  lastName: string;
}

/** Create one Contact and delete the ID confirmed by Salesforce. */
export class ContactLifecycleFlow implements Flow<ContactLifecycleInput> {
  private readonly complete = new CompleteContactDeletion();
  /** Bind both operations to the configured Salesforce connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable Contact lifecycle Flow identity. */
  getFlowType(): string { return 'SalesforceContactLifecycleTypeScript'; }
  /** Register create, delete, and completion in order. */
  getSteps(): StepList<ContactLifecycleInput> {
    const deleteRecord = newDeleteRecordStep<MutationResult<CreateRecordOutput>>({
      stepType: 'DeleteSalesforceExampleContact',
      annotations: { groupId: 'salesforce-contact', groupLabel: 'Salesforce Contact', explanation: 'Delete the Contact created by this Flow.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: result => ({ sObjectType: 'Contact', recordId: result.value.id ?? '' }),
      deleted: this.complete,
    });
    return StepList.startStep(newCreateRecordStep<ContactLifecycleInput>({
      stepType: 'CreateSalesforceExampleContact',
      annotations: { groupId: 'salesforce-contact', groupLabel: 'Salesforce Contact', explanation: 'Create a disposable Contact with this last name.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => ({ sObjectType: 'Contact', fields: { LastName: input.lastName } }),
      created: deleteRecord,
    })).otherSteps(deleteRecord, this.complete);
  }
}

// dex:group group-id:salesforce-contact group-label:"Salesforce Contact"
// dex:explanation text:"Return the ID of the deleted Contact."
class CompleteContactDeletion implements Step<MutationResult<DeleteRecordOutput>> {
  readonly inputCodec = jsonCodec<MutationResult<DeleteRecordOutput>>();
  getStepType(): string { return 'CompleteSalesforceContactDeletion'; }
  execute(_context: Context, result: MutationResult<DeleteRecordOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}
