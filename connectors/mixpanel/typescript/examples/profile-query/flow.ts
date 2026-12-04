// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, StepRef, goTo, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { newQueryProfilesStep, type Connection, type Operations, type QueriedProfiles } from '@superdurable/connector-mixpanel';

/** Input for the Mixpanel profile query Flow. */
export interface ProfileRequest {
  /** Distinct ID from the Mixpanel user profile. */
  distinctID: string;
}

/** Run the profile query with the named Mixpanel connection. */
export class ProfileQueryFlow implements Flow<ProfileRequest> {
  private readonly start = new PrepareRequest();
  private readonly complete = new CompleteQuery();
  private readonly query;

  /** Bind this query to the project's mixpanel connection. */
  constructor(connection: Connection<Pick<Operations, 'queryProfiles'>>) {
    this.query = newQueryProfilesStep<ProfileRequest>({
      stepType: 'QueryProfilesInMixpanel',
      annotations: { groupId: 'profile-query', groupLabel: 'Profile query', explanation: 'Read one profile identity without private profile properties.' },
      connection, connectionName: 'mixpanel', mapToOperationInput: request => request,
      queried: this.complete,
    });
  }

  /** Return the stable Flow identity. */
  getFlowType(): string { return 'MixpanelProfileQuery'; }

  /** Register the input, query, and completion Steps. */
  getSteps(): StepList<ProfileRequest> {
    return StepList.startStep(this.start).otherSteps(this.query, this.complete);
  }
}

// dex:group group-id:profile-query group-label:"Profile query"
// dex:explanation text:"Forward the request to the configured Mixpanel query."
class PrepareRequest implements Step<ProfileRequest> {
  getStepType(): string { return 'StartMixpanelProfileQuery'; }
  execute(_context: Context, input: ProfileRequest): StepDecision {
    return goTo(new StepRef('QueryProfilesInMixpanel'), input);
  }
}

// dex:group group-id:profile-query group-label:"Profile query"
// dex:explanation text:"Complete with the projected Mixpanel metadata."
class CompleteQuery implements Step<QueryResult<QueriedProfiles>> {
  getStepType(): string { return 'CompleteMixpanelProfileQuery'; }
  execute(_context: Context, input: QueryResult<QueriedProfiles>): StepDecision {
    return gracefulComplete(input.value);
  }
}
