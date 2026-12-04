// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec,
  type Context, type Flow, type PersistenceSchema, type Step, type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetInsightsStep, type Connection, type InsightsPage,
} from '@superdurable/connector-meta-ads-insights';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'meta-ads-insights';

/** Non-secret inputs for the getInsights Flow. */
export interface GetInsightsRequest {
  objectId: string;
  datePreset?: string;
  limit?: number;
  after?: string;
}

const resultAttribute = new Attribute<InsightsPage>('meta-ads-insights-get-insights', jsonCodec<InsightsPage>());

/** Read one cursor page of an ad object’s performance metrics. */
export class GetInsightsFlow implements Flow<GetInsightsRequest> {
  private readonly start = new StartRequest();
  private readonly complete = new CompleteRequest();
  private readonly read;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Meta Ads Insights connection name differs');
    this.read = newGetInsightsStep<GetInsightsRequest>({
      stepType: 'CallGetInsights',
      annotations: { groupId: 'meta-ads-insights', groupLabel: 'Meta Ads Insights', explanation: 'Read one cursor page of an ad object’s performance metrics.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => ({ ...input, datePreset: input.datePreset ?? '', limit: input.limit ?? 0, after: input.after ?? '' }),
      listed: new StepRef('CompleteGetInsights'),
    });
  }

  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MetaAdsInsightsGetInsightsTypeScript'; }

  /** Register the start, provider read, and completion Steps. */
  getSteps(): StepList<GetInsightsRequest> {
    return StepList.startStep(this.start).otherSteps(this.read, this.complete);
  }

  /** Persist the provider result. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:meta-ads-insights group-label:"Meta Ads Insights"
// dex:explanation text:"Start the Meta Ads Insights request."
class StartRequest implements Step<GetInsightsRequest> {
  getStepType(): string { return 'StartGetInsights'; }

  execute(_context: Context, input: GetInsightsRequest): StepDecision {
    return goTo(new StepRef('CallGetInsights'), input);
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Record the provider result and complete the Flow."
class CompleteRequest implements Step<QueryResult<InsightsPage>> {
  getStepType(): string { return 'CompleteGetInsights'; }

  execute(context: Context, result: QueryResult<InsightsPage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
