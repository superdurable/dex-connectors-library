// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec,
  type Context, type Flow, type PersistenceSchema, type Step, type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListAdSetsStep, type Connection, type MarketingObjectsPage,
} from '@superdurable/connector-meta-ads-insights';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'meta-ads-insights';

/** Non-secret inputs for the listAdSets Flow. */
export interface ListAdSetsRequest {
  accountId: string;
  limit?: number;
  after?: string;
}

const resultAttribute = new Attribute<MarketingObjectsPage>('meta-ads-insights-list-ad-sets', jsonCodec<MarketingObjectsPage>());

/** Read one cursor page of ad sets in an ad account. */
export class ListAdSetsFlow implements Flow<ListAdSetsRequest> {
  private readonly start = new StartRequest();
  private readonly complete = new CompleteRequest();
  private readonly read;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Meta Ads Insights connection name differs');
    this.read = newListAdSetsStep<ListAdSetsRequest>({
      stepType: 'CallListAdSets',
      annotations: { groupId: 'meta-ads-insights', groupLabel: 'Meta Ads Insights', explanation: 'Read one cursor page of ad sets in an ad account.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => ({ ...input, limit: input.limit ?? 0, after: input.after ?? '' }),
      listed: new StepRef('CompleteListAdSets'),
    });
  }

  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MetaAdsInsightsListAdSetsTypeScript'; }

  /** Register the start, provider read, and completion Steps. */
  getSteps(): StepList<ListAdSetsRequest> {
    return StepList.startStep(this.start).otherSteps(this.read, this.complete);
  }

  /** Persist the provider result. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:meta-ads-insights group-label:"Meta Ads Insights"
// dex:explanation text:"Start the Meta Ads Insights request."
class StartRequest implements Step<ListAdSetsRequest> {
  getStepType(): string { return 'StartListAdSets'; }

  execute(_context: Context, input: ListAdSetsRequest): StepDecision {
    return goTo(new StepRef('CallListAdSets'), input);
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Record the provider result and complete the Flow."
class CompleteRequest implements Step<QueryResult<MarketingObjectsPage>> {
  getStepType(): string { return 'CompleteListAdSets'; }

  execute(context: Context, result: QueryResult<MarketingObjectsPage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
