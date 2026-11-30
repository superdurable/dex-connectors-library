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
  newListCampaignsStep,
  type Connection,
  type CampaignsPage,
} from '@superdurable/connector-customerio';
import { ConnectionName } from './flow.js';

/** Fields accepted when starting this Customer.io read. */
export type ListCampaignsRequest = Record<string, never>;

/** List workspace campaigns. */
export class ListCampaignsFlow implements Flow<ListCampaignsRequest> {
  private readonly complete = new ReturnListCampaigns();
  private readonly query;
  /** Bind the example's named connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('Customer.io query requires its static connection');
    this.query = newListCampaignsStep<ListCampaignsRequest>({
      stepType: 'CallListCampaigns',
      annotations: {
        groupId: 'customerio',
        groupLabel: 'Customer.io',
        explanation: 'List workspace campaigns.',
      },
      connection,
      connectionName: 'customerio',
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListCampaigns'),
    });
  }
  /** Return the stable example Flow identity. */ getFlowType(): string {
    return 'TypeScriptCustomerioListCampaigns';
  }
  /** Register the query and completion Step. */ getSteps(): StepList<ListCampaignsRequest> {
    return StepList.startStep(this.query).otherSteps(this.complete);
  }
  /** Declare the Flow persistence schema. */ getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}

// dex:group group-id:customerio group-label:"Customer.io"
// dex:explanation text:"Return the query result."
class ReturnListCampaigns implements Step<QueryResult<CampaignsPage>> {
  getStepType(): string {
    return 'ReturnListCampaigns';
  }
  execute(context: Context, result: QueryResult<CampaignsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
