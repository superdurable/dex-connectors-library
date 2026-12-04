// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute,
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
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListContactListMembershipsStep,
  newListContactTagsStep,
  type Connection,
  type ListContactTagsInput,
  type ContactTagAssociations,
  type ContactListMembershipsPage,
} from '@superdurable/connector-activecampaign';

interface AudienceSelection {
  contactId: string;
  offset?: number;
  limit?: number;
}
const ConnectionName = 'activecampaign';
const membershipsAttribute = new Attribute<ContactListMembershipsPage>(
  'contact-audience-memberships',
  jsonCodec<ContactListMembershipsPage>(),
);

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Save the membership page before looking up the contact's tags."
class ReadAudienceTags implements Step<QueryResult<ContactListMembershipsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<ContactListMembershipsPage>>();
  getStepType(): string {
    return 'ReadAudienceTags';
  }
  execute(context: Context, result: QueryResult<ContactListMembershipsPage>): StepDecision {
    membershipsAttribute.set(context, result.value);
    return goTo(new StepRef('ListContactTags'), { contactId: result.value.contactId });
  }
}

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Return the contact's tags with its saved membership page."
class CompleteAudience implements Step<QueryResult<ContactTagAssociations>> {
  readonly inputCodec = jsonCodec<QueryResult<ContactTagAssociations>>();
  getStepType(): string {
    return 'CompleteContactAudience';
  }
  execute(context: Context, result: QueryResult<ContactTagAssociations>): StepDecision {
    return gracefulComplete({ memberships: membershipsAttribute.get(context), tags: result.value });
  }
}

/** Read the selected contact's membership page and tag associations. */
export class ContactAudienceFlow implements Flow<AudienceSelection> {
  private readonly memberships;
  private readonly tags;
  private readonly readTags = new ReadAudienceTags();
  private readonly complete = new CompleteAudience();
  /** Bind both reads to the same static connection. */
  constructor(connection: Connection) {
    this.memberships = newListContactListMembershipsStep<AudienceSelection>({
      stepType: 'ListContactListMemberships',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReadAudienceTags'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Read the selected membership page.',
      },
    });
    this.tags = newListContactTagsStep<ListContactTagsInput>({
      stepType: 'ListContactTags',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('CompleteContactAudience'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Read the selected contact tags.',
      },
    });
  }
  /** Return the stable Flow identity for this Worker. */
  getFlowType(): string {
    return 'ActiveCampaignContactAudienceTypeScript';
  }
  /** Register each read and result handler. */
  getSteps(): StepList<AudienceSelection> {
    return StepList.startStep(this.memberships).otherSteps(this.readTags, this.tags, this.complete);
  }
  /** Store the membership result across the tag lookup. */
  getPersistenceSchema(): PersistenceSchema {
    return { attributes: [membershipsAttribute] };
  }
}
