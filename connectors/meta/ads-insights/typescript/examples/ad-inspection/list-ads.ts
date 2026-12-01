// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec,
  type Context, type Flow, type PersistenceSchema, type Step, type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListAdsStep, type Connection, type MarketingObjectsPage,
} from '@superdurable/connector-meta-ads-insights';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'meta-ads-insights';

/** Non-secret inputs for the listAds Flow. */
export interface ListAdsRequest {
  accountId: string;
  limit?: number;
  after?: string;
}

const resultAttribute = new Attribute<MarketingObjectsPage>('meta-ads-insights-list-ads', jsonCodec<MarketingObjectsPage>());

/** Read one cursor page of ads in an ad account. */
export class ListAdsFlow implements Flow<ListAdsRequest> {
  private readonly start = new StartRequest();
  private readonly complete = new CompleteRequest();
  private readonly read;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Meta Ads Insights connection name differs');
    this.read = newListAdsStep<ListAdsRequest>({
      stepType: 'CallListAds',
      annotations: { groupId: 'meta-ads-insights', groupLabel: 'Meta Ads Insights', explanation: 'Read one cursor page of ads in an ad account.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => ({ ...input, limit: input.limit ?? 0, after: input.after ?? '' }),
      listed: new StepRef('CompleteListAds'),
    });
  }

  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MetaAdsInsightsListAdsTypeScript'; }

  /** Register the start, provider read, and completion Steps. */
  getSteps(): StepList<ListAdsRequest> {
    return StepList.startStep(this.start).otherSteps(this.read, this.complete);
  }

  /** Persist the provider result. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:meta-ads-insights group-label:"Meta Ads Insights"
// dex:explanation text:"Start the Meta Ads Insights request."
class StartRequest implements Step<ListAdsRequest> {
  getStepType(): string { return 'StartListAds'; }

  execute(_context: Context, input: ListAdsRequest): StepDecision {
    return goTo(new StepRef('CallListAds'), input);
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Record the provider result and complete the Flow."
class CompleteRequest implements Step<QueryResult<MarketingObjectsPage>> {
  getStepType(): string { return 'CompleteListAds'; }

  execute(context: Context, result: QueryResult<MarketingObjectsPage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
