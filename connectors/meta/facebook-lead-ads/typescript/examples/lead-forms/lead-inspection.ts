// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetLeadStep,
  type GetLeadInput,
  type LeadMetadata,
  type Connection,
} from '../../src/index.js';

// dex:group group-id:facebook-lead-ads group-label:"Facebook Lead Ads"
// dex:explanation text:"Return the lead identity and creation time."
class ReturnLead implements Step<QueryResult<LeadMetadata>> {
  getStepType() { return 'ReturnFacebookLeadTS'; }
  execute(_context: Context, result: QueryResult<LeadMetadata>) { return gracefulComplete(result.value); }
}

/** Read one lead on the facebook-lead-ads connection. */
export class FacebookLeadInspectionFlow implements Flow<GetLeadInput> {
  private readonly complete = new ReturnLead();
  private readonly read;

  /** Bind the provider during Worker registration. */
  constructor(connection: Connection) {
    this.read = newGetLeadStep<GetLeadInput>({
      stepType: 'GetFacebookLeadTS',
      annotations: {
        groupId: 'facebook-lead-ads',
        groupLabel: 'Facebook Lead Ads',
        explanation: 'Fetch the lead identity without requesting form answers.',
      },
      connection,
      connectionName: 'facebook-lead-ads',
      mapToOperationInput: (request) => request,
      found: this.complete,
    });
  }

  getFlowType() { return 'FacebookLeadInspectionTS'; }
  getSteps() { return StepList.startStep<GetLeadInput>(this.read).otherSteps(this.complete); }
}
