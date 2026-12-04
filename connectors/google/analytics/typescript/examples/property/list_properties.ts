// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { newListPropertiesStep, type Connection, type ListPropertiesInput, type PropertiesPage } from '@superdurable/connector-google-analytics';

/** Static Dex Web connection for the Analytics 4 example. */
export const ConnectionName = 'google-analytics-4';
const resultAttribute = new Attribute<PropertiesPage>('google-analytics-4-properties-page', jsonCodec<PropertiesPage>());

/** List properties visible to the connected Analytics 4 user. */
export class PropertiesFlow implements Flow<ListPropertiesInput> {
  private readonly complete = new CompleteProperties();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Analytics 4 connection name differs');
    this.read = newListPropertiesStep<ListPropertiesInput>({
      stepType: 'CallListProperties',
      annotations: { groupId: 'provider', groupLabel: 'Analytics 4', explanation: 'Read one page of properties using Google OAuth.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => input, listed: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string { return 'GoogleAnalytics4PropertiesTypeScript'; }
  /** Register the provider and completion Steps. */ getSteps(): StepList<ListPropertiesInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the page and complete the Flow."
class CompleteProperties implements Step<QueryResult<PropertiesPage>> {
  readonly inputCodec = jsonCodec<QueryResult<PropertiesPage>>();
  getStepType(): string { return 'CompleteProperties'; }
  execute(context: Context, result: QueryResult<PropertiesPage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
