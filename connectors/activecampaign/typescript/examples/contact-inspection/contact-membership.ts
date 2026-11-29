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
  type ApplyTagToContactInput,
  type RemoveTagFromContactInput,
  type SetContactListMembershipInput,
  newApplyTagToContactStep,
  newRemoveTagFromContactStep,
  newSubscribeContactToListStep,
  newUnsubscribeContactFromListStep,
} from '@superdurable/connector-activecampaign';

interface MembershipSelection {
  action: string;
  contactId: string;
  targetId: string;
}
const ConnectionName = 'activecampaign';

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Route the contact to the requested tag or list operation."
class SelectMembershipChange implements Step<MembershipSelection> {
  readonly inputCodec = jsonCodec<MembershipSelection>();
  getStepType(): string {
    return 'SelectMembershipChange';
  }
  execute(_context: Context, input: MembershipSelection): StepDecision {
    if (input.action === 'applyTagToContact')
      return goTo(new StepRef('ApplyTagToContact'), { contactId: input.contactId, tagId: input.targetId });
    if (input.action === 'removeTagFromContact')
      return goTo(new StepRef('RemoveTagFromContact'), {
        contactId: input.contactId,
        tagId: input.targetId,
      });
    if (input.action === 'subscribeContactToList')
      return goTo(new StepRef('SubscribeContactToList'), {
        contactId: input.contactId,
        listId: input.targetId,
      });
    if (input.action === 'unsubscribeContactFromList')
      return goTo(new StepRef('UnsubscribeContactFromList'), {
        contactId: input.contactId,
        listId: input.targetId,
      });
    throw new Error('unknown contact membership action');
  }
}

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Return the provider-confirmed resource ID and Dex call identity."
class ReturnMembershipReceipt implements Step<MutationResult<unknown>> {
  readonly inputCodec = jsonCodec<MutationResult<unknown>>();
  getStepType(): string {
    return 'ReturnMembershipReceipt';
  }
  execute(_context: Context, result: MutationResult<unknown>): StepDecision {
    return gracefulComplete(result.receipt);
  }
}

/** Change a contact tag or list membership and return the provider receipt. */
export class ContactMembershipFlow implements Flow<MembershipSelection> {
  private readonly start = new SelectMembershipChange();
  private readonly complete = new ReturnMembershipReceipt();
  private readonly applyTagToContact;
  private readonly removeTagFromContact;
  private readonly subscribeContactToList;
  private readonly unsubscribeContactFromList;
  /** Bind each operation to the project's ActiveCampaign connection. */
  constructor(connection: Connection) {
    this.applyTagToContact = newApplyTagToContactStep<ApplyTagToContactInput>({
      stepType: 'ApplyTagToContact',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      applied: new StepRef('ReturnMembershipReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Apply an existing tag to a contact.',
      },
    });
    this.removeTagFromContact = newRemoveTagFromContactStep<RemoveTagFromContactInput>({
      stepType: 'RemoveTagFromContact',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      removed: new StepRef('ReturnMembershipReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Remove a tag association or confirm its absence.',
      },
    });
    this.subscribeContactToList = newSubscribeContactToListStep<SetContactListMembershipInput>({
      stepType: 'SubscribeContactToList',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      subscribed: new StepRef('ReturnMembershipReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Subscribe a contact after checking its current list membership.',
      },
    });
    this.unsubscribeContactFromList = newUnsubscribeContactFromListStep<SetContactListMembershipInput>({
      stepType: 'UnsubscribeContactFromList',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      unsubscribed: new StepRef('ReturnMembershipReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Unsubscribe a contact after checking its current list membership.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'ActiveCampaignContactMembershipTypeScript';
  }
  /** Register the operation routes and receipt Step. */
  getSteps(): StepList<MembershipSelection> {
    return StepList.startStep(this.start).otherSteps(
      this.applyTagToContact,
      this.removeTagFromContact,
      this.subscribeContactToList,
      this.unsubscribeContactFromList,
      this.complete,
    );
  }
  /** Step inputs identify the contact and its tag or list. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
