// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { newListDataStreamsStep, type Connection, type ListDataStreamsInput, type DataStreamsPage } from '@superdurable/connector-google-analytics';

/** Static Dex Web connection for the Analytics 4 example. */
export const ConnectionName = 'google-analytics-4';
const resultAttribute = new Attribute<DataStreamsPage>('google-analytics-4-data_streams-page', jsonCodec<DataStreamsPage>());

/** List data streams visible to the connected Analytics 4 user. */
export class DataStreamsFlow implements Flow<ListDataStreamsInput> {
  private readonly complete = new CompleteDataStreams();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Analytics 4 connection name differs');
    this.read = newListDataStreamsStep<ListDataStreamsInput>({
      stepType: 'CallListDataStreams',
      annotations: { groupId: 'provider', groupLabel: 'Analytics 4', explanation: 'Read one page of data streams using Google OAuth.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => input, listed: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string { return 'GoogleAnalytics4DataStreamsTypeScript'; }
  /** Register the provider and completion Steps. */ getSteps(): StepList<ListDataStreamsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the page and complete the Flow."
class CompleteDataStreams implements Step<QueryResult<DataStreamsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<DataStreamsPage>>();
  getStepType(): string { return 'CompleteDataStreams'; }
  execute(context: Context, result: QueryResult<DataStreamsPage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
