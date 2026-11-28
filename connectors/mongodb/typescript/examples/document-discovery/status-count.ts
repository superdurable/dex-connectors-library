// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { newAggregateDocumentsStep, type Connection, type DocumentSet } from '@superdurable/connector-mongodb';

/** Select a collection and the document status to count. */
export interface StatusCountRequest {
  /** Collection in the configured database. */
  collection: string;
  /** Exact status value to include in the count. */
  status: string;
}

/** Static Dex Web connection for the document discovery example. */
export const ConnectionName = 'mongodb';
/** Persisted status counts in canonical Extended JSON. */
export const statusCountsAttribute = new Attribute<DocumentSet>('mongodb-typescript-status-count', jsonCodec<DocumentSet>());

/** Group matching documents by status and persist their counts. */
export class StatusCountFlow implements Flow<StatusCountRequest> {
  private readonly start = new PrepareStatusCount();
  private readonly complete = new CompleteDocuments();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('MongoDB connection name differs');
    this.read = newAggregateDocumentsStep<StatusCountRequest>({
      stepType: 'CallAggregateDocuments',
      annotations: { groupId: 'provider', groupLabel: 'MongoDB', explanation: 'Count matching documents by status.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => ({
        collection: input.collection,
        pipeline: [
          { $match: { status: input.status } },
          { $group: { _id: '$status', count: { $sum: 1 } } },
          { $project: { _id: 0, status: '$_id', count: 1 } },
        ],
      }),
      aggregated: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string { return 'MongoDBTypeScriptStatusCount'; }
  /** Register the provider and completion Steps. */ getSteps(): StepList<StatusCountRequest> {
    return StepList.startStep(this.start).otherSteps(this.read, this.complete);
  }
  /** Register the persisted result. */ getPersistenceSchema(): PersistenceSchema { return { attributes: [statusCountsAttribute] }; }
}

// dex:group group-id:provider group-label:"MongoDB"
// dex:explanation text:"Select the collection and status to count."
class PrepareStatusCount implements Step<StatusCountRequest> {
  readonly inputCodec = jsonCodec<StatusCountRequest>();
  getStepType(): string { return 'StartAggregateDocuments'; }
  execute(_context: Context, input: StatusCountRequest): StepDecision {
    return goTo(new StepRef('CallAggregateDocuments'), input);
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the document set and complete the Flow."
class CompleteDocuments implements Step<QueryResult<DocumentSet>> {
  readonly inputCodec = jsonCodec<QueryResult<DocumentSet>>();
  getStepType(): string { return 'CompleteAggregateDocuments'; }
  execute(context: Context, result: QueryResult<DocumentSet>): StepDecision {
    statusCountsAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
