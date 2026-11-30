// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, StepRef, goTo, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { exactIntegerJSONCodec, newListSavedCohortsStep, type Connection, type Operations, type SavedCohorts } from '@superdurable/connector-mixpanel';

/** Input for the Mixpanel saved cohorts Flow. */
export interface CohortRequest {
  /** Number of cohorts to return, between 1 and 1000. */
  limit: number;
}

/** Run the saved cohorts with the named Mixpanel connection. */
export class SavedCohortsFlow implements Flow<CohortRequest> {
  private readonly start = new PrepareRequest();
  private readonly complete = new CompleteQuery();
  private readonly query;

  /** Bind this query to the project's mixpanel connection. */
  constructor(connection: Connection<Pick<Operations, 'listSavedCohorts'>>) {
    this.query = newListSavedCohortsStep<CohortRequest>({
      stepType: 'ListSavedCohortsInMixpanel',
      annotations: { groupId: 'saved-cohorts', groupLabel: 'Saved cohorts', explanation: 'Read saved cohort IDs, names, and member counts.' },
      connection, connectionName: 'mixpanel', mapToOperationInput: request => request,
      listed: this.complete,
    });
  }

  /** Return the stable Flow identity. */
  getFlowType(): string { return 'MixpanelSavedCohorts'; }

  /** Register the input, query, and completion Steps. */
  getSteps(): StepList<CohortRequest> {
    return StepList.startStep(this.start).otherSteps(this.query, this.complete);
  }
}

// dex:group group-id:saved-cohorts group-label:"Saved cohorts"
// dex:explanation text:"Forward the request to the configured Mixpanel query."
class PrepareRequest implements Step<CohortRequest> {
  getStepType(): string { return 'StartMixpanelSavedCohorts'; }
  execute(_context: Context, input: CohortRequest): StepDecision {
    return goTo(new StepRef('ListSavedCohortsInMixpanel'), input);
  }
}

// dex:group group-id:saved-cohorts group-label:"Saved cohorts"
// dex:explanation text:"Complete with the projected Mixpanel metadata."
class CompleteQuery implements Step<QueryResult<SavedCohorts>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SavedCohorts>>();
  getStepType(): string { return 'CompleteMixpanelSavedCohorts'; }
  execute(_context: Context, input: QueryResult<SavedCohorts>): StepDecision {
    return gracefulComplete(input.value);
  }
}
