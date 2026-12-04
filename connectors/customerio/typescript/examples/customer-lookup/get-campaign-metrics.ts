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
  newGetCampaignMetricsStep,
  type Connection,
  type CampaignMetrics,
} from '@superdurable/connector-customerio';
import { ConnectionName } from './flow.js';

/** Fields accepted when starting this Customer.io read. */
export interface GetCampaignMetricsRequest {
  /** campaignId supplied at Flow start. */ campaignId: number;
  /** startUnix supplied at Flow start. */ startUnix: number;
  /** endUnix supplied at Flow start. */ endUnix: number;
  /** resolution supplied at Flow start. */ resolution: string;
}

/** Read campaign metrics for a UTC window. */
export class GetCampaignMetricsFlow implements Flow<GetCampaignMetricsRequest> {
  private readonly complete = new ReturnGetCampaignMetrics();
  private readonly query;
  /** Bind the example's named connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('Customer.io query requires its static connection');
    this.query = newGetCampaignMetricsStep<GetCampaignMetricsRequest>({
      stepType: 'CallGetCampaignMetrics',
      annotations: {
        groupId: 'customerio',
        groupLabel: 'Customer.io',
        explanation: 'Read campaign metrics for a UTC window.',
      },
      connection,
      connectionName: 'customerio',
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetCampaignMetrics'),
    });
  }
  /** Return the stable example Flow identity. */ getFlowType(): string {
    return 'TypeScriptCustomerioGetCampaignMetrics';
  }
  /** Register the query and completion Step. */ getSteps(): StepList<GetCampaignMetricsRequest> {
    return StepList.startStep(this.query).otherSteps(this.complete);
  }
  /** Declare the Flow persistence schema. */ getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}

// dex:group group-id:customerio group-label:"Customer.io"
// dex:explanation text:"Return the query result."
class ReturnGetCampaignMetrics implements Step<QueryResult<CampaignMetrics>> {
  getStepType(): string {
    return 'ReturnGetCampaignMetrics';
  }
  execute(context: Context, result: QueryResult<CampaignMetrics>): StepDecision {
    return gracefulComplete(result.value);
  }
}
