// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  goTo,
  gracefulComplete,
  jsonCodec,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newUpdateAccountStep,
  type UpdateAccountInput,
  newUpdateAccountContactStep,
  type UpdateAccountContactInput,
  newUpdateConnectionStep,
  type UpdateConnectionInput,
  newUpdateContactStep,
  type UpdateContactInput,
  newSyncContactStep,
  type SyncContactInput,
  newUpdateDealStep,
  type UpdateDealInput,
  newUpdateDealNoteStep,
  type UpdateDealNoteInput,
  newUpdateEcommerceCustomerStep,
  type UpdateEcommerceCustomerInput,
  newUpdateTagStep,
  type UpdateTagInput,
} from '@superdurable/connector-activecampaign';

interface UpdateSelection {
  resource: string;
  replacement: string;
  resourceId?: string;
  noteId?: string;
  tagDescription?: string;
}
const ConnectionName = 'activecampaign';

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Choose the operation that owns the selected CRM field."
class SelectUpdate implements Step<UpdateSelection> {
  readonly inputCodec = jsonCodec<UpdateSelection>();
  getStepType(): string {
    return 'SelectUpdate';
  }
  execute(_context: Context, input: UpdateSelection): StepDecision {
    if (input.resource === 'account')
      return goTo(new StepRef('UpdateAccount'), { accountId: input.resourceId, name: input.replacement });
    if (input.resource === 'accountContact')
      return goTo(new StepRef('UpdateAccountContact'), {
        associationId: input.resourceId,
        jobTitle: input.replacement,
      });
    if (input.resource === 'connection')
      return goTo(new StepRef('UpdateConnection'), {
        connectionId: input.resourceId,
        name: input.replacement,
      });
    if (input.resource === 'contact')
      return goTo(new StepRef('UpdateContact'), {
        contactId: input.resourceId,
        firstName: input.replacement,
      });
    if (input.resource === 'contactByEmail')
      return goTo(new StepRef('SyncContact'), { email: input.replacement });
    if (input.resource === 'deal')
      return goTo(new StepRef('UpdateDeal'), { dealId: input.resourceId, title: input.replacement });
    if (input.resource === 'dealNote')
      return goTo(new StepRef('UpdateDealNote'), {
        dealId: input.resourceId,
        text: input.replacement,
        noteId: input.noteId,
      });
    if (input.resource === 'ecommerceCustomer')
      return goTo(new StepRef('UpdateEcommerceCustomer'), {
        customerId: input.resourceId,
        externalId: input.replacement,
      });
    if (input.resource === 'tag')
      return goTo(new StepRef('UpdateTag'), {
        tagId: input.resourceId,
        name: input.replacement,
        description: input.tagDescription ?? '',
      });
    throw new Error('unknown ActiveCampaign resource kind');
  }
}

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Return the provider-confirmed resource ID and Dex call identity."
class ReturnUpdateReceipt implements Step<MutationResult<{ id: string }>> {
  readonly inputCodec = jsonCodec<MutationResult<{ id: string }>>();
  getStepType(): string {
    return 'ReturnUpdateReceipt';
  }
  execute(_context: Context, result: MutationResult<{ id: string }>): StepDecision {
    return gracefulComplete(result.receipt);
  }
}

/** Write a selected CRM field and return the confirmed mutation receipt. */
export class ResourceUpdateFlow implements Flow<UpdateSelection> {
  private readonly start = new SelectUpdate();
  private readonly complete = new ReturnUpdateReceipt();
  private readonly updateAccount;
  private readonly updateAccountContact;
  private readonly updateConnection;
  private readonly updateContact;
  private readonly syncContact;
  private readonly updateDeal;
  private readonly updateDealNote;
  private readonly updateEcommerceCustomer;
  private readonly updateTag;
  /** Bind each operation to the project's ActiveCampaign connection. */
  constructor(connection: Connection) {
    this.updateAccount = newUpdateAccountStep<UpdateAccountInput>({
      stepType: 'UpdateAccount',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      updated: new StepRef('ReturnUpdateReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Replace the name field of the selected account.',
      },
    });
    this.updateAccountContact = newUpdateAccountContactStep<UpdateAccountContactInput>({
      stepType: 'UpdateAccountContact',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      updated: new StepRef('ReturnUpdateReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Replace the jobTitle field of the selected accountContact.',
      },
    });
    this.updateConnection = newUpdateConnectionStep<UpdateConnectionInput>({
      stepType: 'UpdateConnection',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      updated: new StepRef('ReturnUpdateReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Replace the name field of the selected connection.',
      },
    });
    this.updateContact = newUpdateContactStep<UpdateContactInput>({
      stepType: 'UpdateContact',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      updated: new StepRef('ReturnUpdateReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Replace the firstName field of the selected contact.',
      },
    });
    this.syncContact = newSyncContactStep<SyncContactInput>({
      stepType: 'SyncContact',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      synced: new StepRef('ReturnUpdateReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Upsert the contact by email.',
      },
    });
    this.updateDeal = newUpdateDealStep<UpdateDealInput>({
      stepType: 'UpdateDeal',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      updated: new StepRef('ReturnUpdateReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Replace the title field of the selected deal.',
      },
    });
    this.updateDealNote = newUpdateDealNoteStep<UpdateDealNoteInput>({
      stepType: 'UpdateDealNote',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      updated: new StepRef('ReturnUpdateReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Replace the text field of the selected dealNote.',
      },
    });
    this.updateEcommerceCustomer = newUpdateEcommerceCustomerStep<UpdateEcommerceCustomerInput>({
      stepType: 'UpdateEcommerceCustomer',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      updated: new StepRef('ReturnUpdateReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Replace the externalId field of the selected ecommerceCustomer.',
      },
    });
    this.updateTag = newUpdateTagStep<UpdateTagInput>({
      stepType: 'UpdateTag',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      updated: new StepRef('ReturnUpdateReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Replace the name field of the selected tag.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'ActiveCampaignResourceUpdateTypeScript';
  }
  /** Register the operation routes and receipt Step. */
  getSteps(): StepList<UpdateSelection> {
    return StepList.startStep(this.start).otherSteps(
      this.updateAccount,
      this.updateAccountContact,
      this.updateConnection,
      this.updateContact,
      this.syncContact,
      this.updateDeal,
      this.updateDealNote,
      this.updateEcommerceCustomer,
      this.updateTag,
      this.complete,
    );
  }
  /** Step inputs carry the selected resource and replacement field. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
