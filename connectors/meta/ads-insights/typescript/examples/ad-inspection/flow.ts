// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec,
  type Context, type Flow, type PersistenceSchema, type Step, type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetAdStep, type Connection, type AdMetadata,
} from '@superdurable/connector-meta-ads-insights';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'meta-ads-insights';

/** Non-secret inputs for the getAd Flow. */
export interface AdInspectionRequest {
  adId: string;
}

const resultAttribute = new Attribute<AdMetadata>('meta-ads-insights-ad-metadata', jsonCodec<AdMetadata>());

/** Read one ad’s identity and delivery status. */
export class AdInspectionFlow implements Flow<AdInspectionRequest> {
  private readonly start = new StartRequest();
  private readonly complete = new CompleteRequest();
  private readonly read;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Meta Ads Insights connection name differs');
    this.read = newGetAdStep<AdInspectionRequest>({
      stepType: 'CallGetAd',
      annotations: { groupId: 'provider', groupLabel: 'Meta Ads Insights', explanation: 'Read one ad’s identity and delivery status.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: new StepRef('CompleteGetAd'),
    });
  }

  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MetaAdsInsightsAdInspectionTypeScript'; }

  /** Register the start, provider read, and completion Steps. */
  getSteps(): StepList<AdInspectionRequest> {
    return StepList.startStep(this.start).otherSteps(this.read, this.complete);
  }

  /** Persist the provider result. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:meta-ads-insights group-label:"Meta Ads Insights"
// dex:explanation text:"Start the Meta Ads Insights request."
class StartRequest implements Step<AdInspectionRequest> {
  getStepType(): string { return 'StartAdInspection'; }

  execute(_context: Context, input: AdInspectionRequest): StepDecision {
    return goTo(new StepRef('CallGetAd'), input);
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Record the provider result and complete the Flow."
class CompleteRequest implements Step<QueryResult<AdMetadata>> {
  getStepType(): string { return 'CompleteGetAd'; }

  execute(context: Context, result: QueryResult<AdMetadata>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
