// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  newCreateContactStep, newDeleteContactStep, newUpdateContactStep, type Connection, type ContactMetadata,
  type CreateContactInput, type CreateContactOutput, type DeleteContactOutput, type UpdateContactInput,
} from '@superdurable/connector-getresponse';

const ConnectionName = 'getresponse';

/** Queue one contact for a test list. */
export class QueueContactFlow implements Flow<CreateContactInput> {
  private readonly complete = new CompleteContactCreation();
  /** Bind the Create Contact Step to the static connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable queue Flow identity. */
  getFlowType(): string { return 'GetResponseQueueContactTypeScript'; }
  /** Register the create and completion Steps. */
  getSteps(): StepList<CreateContactInput> {
    return StepList.startStep(newCreateContactStep<CreateContactInput>({
      stepType: 'QueueGetResponseExampleContact',
      annotations: { groupId: 'getresponse-contact', groupLabel: 'GetResponse Contact', explanation: 'Queue the email for the selected test list.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      accepted: this.complete,
    })).otherSteps(this.complete);
  }
}

/** Update and delete a disposable contact with a known GetResponse ID. */
export class ContactMaintenanceFlow implements Flow<UpdateContactInput> {
  private readonly complete = new CompleteContactDeletion();
  /** Bind the update and delete Steps to the static connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable maintenance Flow identity. */
  getFlowType(): string { return 'GetResponseContactMaintenanceTypeScript'; }
  /** Register the update, delete, and completion Steps. */
  getSteps(): StepList<UpdateContactInput> {
    const deleteContact = newDeleteContactStep<MutationResult<ContactMetadata>>({
      stepType: 'DeleteGetResponseExampleContact',
      annotations: { groupId: 'getresponse-contact', groupLabel: 'GetResponse Contact', explanation: 'Delete the contact after GetResponse confirms the update.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: result => ({ contactId: result.value.contactId }),
      deleted: this.complete,
    });
    return StepList.startStep(newUpdateContactStep<UpdateContactInput>({
      stepType: 'UpdateGetResponseExampleContact',
      annotations: { groupId: 'getresponse-contact', groupLabel: 'GetResponse Contact', explanation: 'Replace the supplied fields of a disposable contact.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: deleteContact,
    })).otherSteps(deleteContact, this.complete);
  }
}

// dex:group group-id:getresponse-contact group-label:"GetResponse Contact"
// dex:explanation text:"Return the email and list accepted for processing."
class CompleteContactCreation implements Step<MutationResult<CreateContactOutput>> {
  readonly inputCodec = jsonCodec<MutationResult<CreateContactOutput>>();
  getStepType(): string { return 'CompleteGetResponseContactCreation'; }
  execute(_context: Context, result: MutationResult<CreateContactOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}

// dex:group group-id:getresponse-contact group-label:"GetResponse Contact"
// dex:explanation text:"Return the ID of the deleted contact."
class CompleteContactDeletion implements Step<MutationResult<DeleteContactOutput>> {
  readonly inputCodec = jsonCodec<MutationResult<DeleteContactOutput>>();
  getStepType(): string { return 'CompleteGetResponseContactDeletion'; }
  execute(_context: Context, result: MutationResult<DeleteContactOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}
