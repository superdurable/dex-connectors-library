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
  newDeleteAccountStep,
  type DeleteAccountInput,
  newDeleteAccountContactStep,
  type DeleteAccountContactInput,
  newDeleteConnectionStep,
  type DeleteConnectionInput,
  newDeleteDealStep,
  type DeleteDealInput,
  newDeleteEcommerceCustomerStep,
  type DeleteEcommerceCustomerInput,
  newDeleteTagStep,
  type DeleteTagInput,
} from '@superdurable/connector-activecampaign';

interface DeletionSelection {
  resource: string;
  resourceId: string;
}

const ConnectionName = 'activecampaign';

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Route the supplied ID to the selected resource's deletion Step."
class SelectDeletion implements Step<DeletionSelection> {
  readonly inputCodec = jsonCodec<DeletionSelection>();
  getStepType(): string {
    return 'SelectDeletion';
  }
  execute(_context: Context, input: DeletionSelection): StepDecision {
    if (input.resource === 'account')
      return goTo(new StepRef('DeleteAccount'), { accountId: input.resourceId });
    if (input.resource === 'accountContact')
      return goTo(new StepRef('DeleteAccountContact'), { associationId: input.resourceId });
    if (input.resource === 'connection')
      return goTo(new StepRef('DeleteConnection'), { connectionId: input.resourceId });
    if (input.resource === 'deal') return goTo(new StepRef('DeleteDeal'), { dealId: input.resourceId });
    if (input.resource === 'ecommerceCustomer')
      return goTo(new StepRef('DeleteEcommerceCustomer'), { customerId: input.resourceId });
    if (input.resource === 'tag') return goTo(new StepRef('DeleteTag'), { tagId: input.resourceId });
    throw new Error('unknown ActiveCampaign resource kind');
  }
}

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Return the resource ID from the confirmed deletion receipt."
class ReturnDeletion implements Step<MutationResult<{ deleted: boolean }>> {
  readonly inputCodec = jsonCodec<MutationResult<{ deleted: boolean }>>();
  getStepType(): string {
    return 'ReturnDeletion';
  }
  execute(_context: Context, result: MutationResult<{ deleted: boolean }>): StepDecision {
    return gracefulComplete(result.receipt.providerObjectId);
  }
}

/** Delete exactly one resource using the configured ActiveCampaign connection. */
export class ResourceDeletionFlow implements Flow<DeletionSelection> {
  private readonly start = new SelectDeletion();
  private readonly complete = new ReturnDeletion();
  private readonly deleteAccount;
  private readonly deleteAccountContact;
  private readonly deleteConnection;
  private readonly deleteDeal;
  private readonly deleteEcommerceCustomer;
  private readonly deleteTag;
  /** Bind all deletion Steps to the static project connection. */
  constructor(connection: Connection) {
    this.deleteAccount = newDeleteAccountStep<DeleteAccountInput>({
      stepType: 'DeleteAccount',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      deleted: new StepRef('ReturnDeletion'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Delete the selected account by its numeric provider ID.',
      },
    });
    this.deleteAccountContact = newDeleteAccountContactStep<DeleteAccountContactInput>({
      stepType: 'DeleteAccountContact',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      deleted: new StepRef('ReturnDeletion'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Delete the selected link by its numeric provider ID.',
      },
    });
    this.deleteConnection = newDeleteConnectionStep<DeleteConnectionInput>({
      stepType: 'DeleteConnection',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      deleted: new StepRef('ReturnDeletion'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Delete the selected connection by its numeric provider ID.',
      },
    });
    this.deleteDeal = newDeleteDealStep<DeleteDealInput>({
      stepType: 'DeleteDeal',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      deleted: new StepRef('ReturnDeletion'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Delete the selected deal by its numeric provider ID.',
      },
    });
    this.deleteEcommerceCustomer = newDeleteEcommerceCustomerStep<DeleteEcommerceCustomerInput>({
      stepType: 'DeleteEcommerceCustomer',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      deleted: new StepRef('ReturnDeletion'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Delete the selected customer by its numeric provider ID.',
      },
    });
    this.deleteTag = newDeleteTagStep<DeleteTagInput>({
      stepType: 'DeleteTag',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      deleted: new StepRef('ReturnDeletion'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Delete the selected tag by its numeric provider ID.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'ActiveCampaignResourceDeletionTypeScript';
  }
  /** Register dispatch, provider operations and receipt handling. */
  getSteps(): StepList<DeletionSelection> {
    return StepList.startStep(this.start).otherSteps(
      this.deleteAccount,
      this.deleteAccountContact,
      this.deleteConnection,
      this.deleteDeal,
      this.deleteEcommerceCustomer,
      this.deleteTag,
      this.complete,
    );
  }
  /** The resource selection travels in Step inputs. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
