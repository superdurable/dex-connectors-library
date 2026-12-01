// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newDeleteContactStep, newGetContactRevisionStep, newUpdateContactStep,
  type Connection, type Contact, type ContactRevision, type DeletedContact, type GetContactInput,
} from '@superdurable/connector-google-contacts';

const ConnectionName = 'google-contacts';

/** Replace and delete a disposable contact selected by resource name. */
export class ContactMaintenanceFlow implements Flow<GetContactInput> {
  private readonly complete = new CompleteContactDeletion();
  /** Bind all three operations to the saved Google Contacts connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable contact maintenance Flow identity. */
  getFlowType(): string { return 'GoogleContactMaintenanceTypeScript'; }
  /** Register revision lookup, update, and deletion in order. */
  getSteps(): StepList<GetContactInput> {
    const deleteContact = newDeleteContactStep<MutationResult<Contact>>({
      stepType: 'DeleteGoogleExampleContact',
      annotations: { groupId: 'contact-maintenance', groupLabel: 'Contact Maintenance', explanation: 'Delete the confirmed updated contact.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: result => ({ resourceName: result.value.resourceName }),
      deleted: this.complete,
    });
    const update = newUpdateContactStep<QueryResult<ContactRevision>>({
      stepType: 'UpdateGoogleExampleContact',
      annotations: { groupId: 'contact-maintenance', groupLabel: 'Contact Maintenance', explanation: 'Replace the contact name at the source revision.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: result => ({
        resourceName: result.value.resourceName, etag: result.value.etag,
        givenName: 'Dex Example', familyName: 'Updated',
      }),
      updated: deleteContact,
    });
    return StepList.startStep(newGetContactRevisionStep<GetContactInput>({
      stepType: 'ReadGoogleExampleContactRevision',
      annotations: { groupId: 'contact-maintenance', groupLabel: 'Contact Maintenance', explanation: 'Read the current CONTACT source etag.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: update,
    })).otherSteps(update, deleteContact, this.complete);
  }
}

// dex:group group-id:contact-maintenance group-label:"Contact Maintenance"
// dex:explanation text:"Return the resource name of the deleted contact."
class CompleteContactDeletion implements Step<MutationResult<DeletedContact>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedContact>>();
  getStepType(): string { return 'CompleteGoogleContactDeletion'; }
  execute(_context: Context, result: MutationResult<DeletedContact>): StepDecision {
    return gracefulComplete(result.value);
  }
}
