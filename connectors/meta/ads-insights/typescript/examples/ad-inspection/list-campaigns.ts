// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec,
  type Context, type Flow, type PersistenceSchema, type Step, type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListCampaignsStep, type Connection, type MarketingObjectsPage,
} from '@superdurable/connector-meta-ads-insights';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'meta-ads-insights';

/** Non-secret inputs for the listCampaigns Flow. */
export interface ListCampaignsRequest {
  accountId: string;
  limit?: number;
  after?: string;
}

const resultAttribute = new Attribute<MarketingObjectsPage>('meta-ads-insights-list-campaigns', jsonCodec<MarketingObjectsPage>());

/** Read one cursor page of campaigns in an ad account. */
export class ListCampaignsFlow implements Flow<ListCampaignsRequest> {
  private readonly start = new StartRequest();
  private readonly complete = new CompleteRequest();
  private readonly read;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Meta Ads Insights connection name differs');
    this.read = newListCampaignsStep<ListCampaignsRequest>({
      stepType: 'CallListCampaigns',
      annotations: { groupId: 'meta-ads-insights', groupLabel: 'Meta Ads Insights', explanation: 'Read one cursor page of campaigns in an ad account.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => ({ ...input, limit: input.limit ?? 0, after: input.after ?? '' }),
      listed: new StepRef('CompleteListCampaigns'),
    });
  }

  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MetaAdsInsightsListCampaignsTypeScript'; }

  /** Register the start, provider read, and completion Steps. */
  getSteps(): StepList<ListCampaignsRequest> {
    return StepList.startStep(this.start).otherSteps(this.read, this.complete);
  }

  /** Persist the provider result. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:meta-ads-insights group-label:"Meta Ads Insights"
// dex:explanation text:"Start the Meta Ads Insights request."
class StartRequest implements Step<ListCampaignsRequest> {
  getStepType(): string { return 'StartListCampaigns'; }

  execute(_context: Context, input: ListCampaignsRequest): StepDecision {
    return goTo(new StepRef('CallListCampaigns'), input);
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Record the provider result and complete the Flow."
class CompleteRequest implements Step<QueryResult<MarketingObjectsPage>> {
  getStepType(): string { return 'CompleteListCampaigns'; }

  execute(context: Context, result: QueryResult<MarketingObjectsPage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
