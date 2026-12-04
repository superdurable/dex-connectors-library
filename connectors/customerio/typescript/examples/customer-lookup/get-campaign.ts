// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  gracefulComplete,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetCampaignStep,
  type Connection,
  type CampaignSummary,
} from '@superdurable/connector-customerio';
import { ConnectionName } from './flow.js';

/** Fields accepted when starting this Customer.io read. */
export interface GetCampaignRequest {
  /** campaignId supplied at Flow start. */ campaignId: number;
}

/** Read the selected campaign. */
export class GetCampaignFlow implements Flow<GetCampaignRequest> {
  private readonly complete = new ReturnGetCampaign();
  private readonly query;
  /** Bind the example's named connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('Customer.io query requires its static connection');
    this.query = newGetCampaignStep<GetCampaignRequest>({
      stepType: 'CallGetCampaign',
      annotations: {
        groupId: 'customerio',
        groupLabel: 'Customer.io',
        explanation: 'Read the selected campaign.',
      },
      connection,
      connectionName: 'customerio',
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetCampaign'),
    });
  }
  /** Return the stable example Flow identity. */ getFlowType(): string {
    return 'TypeScriptCustomerioGetCampaign';
  }
  /** Register the query and completion Step. */ getSteps(): StepList<GetCampaignRequest> {
    return StepList.startStep(this.query).otherSteps(this.complete);
  }
  /** Declare the Flow persistence schema. */ getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}

// dex:group group-id:customerio group-label:"Customer.io"
// dex:explanation text:"Return the query result."
class ReturnGetCampaign implements Step<QueryResult<CampaignSummary>> {
  getStepType(): string {
    return 'ReturnGetCampaign';
  }
  execute(context: Context, result: QueryResult<CampaignSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}
