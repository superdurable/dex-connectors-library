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
  newInspectURLStep,
  type Connection,
  type InspectURLInput,
  type URLInspectionResult,
} from '@superdurable/connector-google-search-console';

/** Static Dex Web connection for the Search Console example. */
export const ConnectionName = 'google-search-console';
const resultAttribute = new Attribute<URLInspectionResult>(
  'google-search-console-inspectURL',
  jsonCodec<URLInspectionResult>(),
);

/** Read the indexing status of a page. */
export class InspectURLFlow implements Flow<InspectURLInput> {
  private readonly complete = new CompleteInspectURL();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('Search Console connection name differs');
    this.read = newInspectURLStep<InspectURLInput>({
      stepType: 'CallInspectURL',
      annotations: {
        groupId: 'provider',
        groupLabel: 'Search Console',
        explanation: 'Read the indexing status of a page.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      inspected: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string {
    return 'GoogleSearchConsoleInspectURLTypeScript';
  }
  /** Register the provider and completion Steps. */ getSteps(): StepList<InspectURLInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the query result and complete the Flow."
class CompleteInspectURL implements Step<QueryResult<URLInspectionResult>> {
  readonly inputCodec = jsonCodec<QueryResult<URLInspectionResult>>();
  getStepType(): string {
    return 'CompleteInspectURL';
  }
  execute(context: Context, result: QueryResult<URLInspectionResult>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
