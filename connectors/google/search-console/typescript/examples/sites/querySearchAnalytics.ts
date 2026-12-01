// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute,
  StepList,
  gracefulComplete,
  jsonCodec,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newQuerySearchAnalyticsStep,
  type Connection,
  type QuerySearchAnalyticsInput,
  type SearchAnalyticsResult,
} from '@superdurable/connector-google-search-console';

/** Static Dex Web connection for the Search Console example. */
export const ConnectionName = 'google-search-console';
const resultAttribute = new Attribute<SearchAnalyticsResult>(
  'google-search-console-querySearchAnalytics',
  jsonCodec<SearchAnalyticsResult>(),
);

/** Read search traffic grouped by the requested dimensions. */
export class QuerySearchAnalyticsFlow implements Flow<QuerySearchAnalyticsInput> {
  private readonly complete = new CompleteQuerySearchAnalytics();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('Search Console connection name differs');
    this.read = newQuerySearchAnalyticsStep<QuerySearchAnalyticsInput>({
      stepType: 'CallQuerySearchAnalytics',
      annotations: {
        groupId: 'provider',
        groupLabel: 'Search Console',
        explanation: 'Read search traffic grouped by the requested dimensions.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      queried: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string {
    return 'GoogleSearchConsoleQuerySearchAnalyticsTypeScript';
  }
  /** Register the provider and completion Steps. */ getSteps(): StepList<QuerySearchAnalyticsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the query result and complete the Flow."
class CompleteQuerySearchAnalytics implements Step<QueryResult<SearchAnalyticsResult>> {
  readonly inputCodec = jsonCodec<QueryResult<SearchAnalyticsResult>>();
  getStepType(): string {
    return 'CompleteQuerySearchAnalytics';
  }
  execute(context: Context, result: QueryResult<SearchAnalyticsResult>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
