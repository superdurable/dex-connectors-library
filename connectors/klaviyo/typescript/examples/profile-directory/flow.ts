// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute, StepList, StepRef, gracefulComplete, jsonCodec,
  type Context, type Flow, type PersistenceSchema, type Step, type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListProfilesStep, type Connection, type ProfilesPage, type ListProfilesInput,
} from '@superdurable/connector-klaviyo';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'klaviyo';
export const profilesPageAttribute = new Attribute<ProfilesPage>('klaviyo-profiles-page', jsonCodec<ProfilesPage>());

/** Read one page through a typed Klaviyo Query. */
export class ProfileDirectoryFlow implements Flow<ListProfilesInput> {
  private readonly complete = new CompleteProfileDirectory();
  private readonly read;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Klaviyo connection name differs');
    this.read = newListProfilesStep<ListProfilesInput>({
      stepType: 'CallListProfiles',
      annotations: { groupId: 'provider', groupLabel: 'Klaviyo', explanation: 'Read one page from Klaviyo.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: new StepRef('CompleteKlaviyoDirectory'),
    });
  }

  /** Return the stable example Flow identity. */ getFlowType(): string { return 'KlaviyoProfileDirectoryTypeScript'; }
  /** Register the provider and completion Steps. */
  getSteps(): StepList<ListProfilesInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Persist the selected page result. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [profilesPageAttribute] }; }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the selected page and complete the Flow."
class CompleteProfileDirectory implements Step<QueryResult<ProfilesPage>> {
  /** Return the stable Step identity. */ getStepType(): string { return 'CompleteKlaviyoDirectory'; }
  /** Persist and return the selected page. */
  execute(context: Context, result: QueryResult<ProfilesPage>): StepDecision {
    profilesPageAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
