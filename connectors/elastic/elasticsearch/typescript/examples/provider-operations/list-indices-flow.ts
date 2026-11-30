// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { newListIndicesStep, type Connection, type Operations, type IndexList } from '@superdurable/connector-elasticsearch';

/** Input accepted by the listIndices example Flow. */
export type Request = Record<string, never>;

export const ConnectionName = 'elasticsearch';
const resultAttribute = new Attribute<IndexList>('elasticsearch-typescript-list-indices-result', jsonCodec<IndexList>());

/** List accessible Elasticsearch indices and their metadata. */
export class ListIndicesFlow implements Flow<Request> {
  private readonly complete = new CompleteElasticsearchListIndices();
  /** Bind the required static connection. */ constructor(private readonly connection: Connection<Pick<Operations, "listIndices">>) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Elasticsearch connection name differs');
  }
  /** Stable Flow identity. */ getFlowType(): string { return 'ElasticsearchTypeScriptListIndicesFlow'; }
  /** Register the provider and completion Steps. */ getSteps(): StepList<Request> {
    return StepList.startStep(newListIndicesStep<Request>({
      stepType: 'CallElasticsearchListIndices',
      annotations: { groupId: 'list-indices', groupLabel: 'ListIndices',
        explanation: 'List accessible Elasticsearch indices and their metadata.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input, found: this.complete,
    })).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:list-indices group-label:"ListIndices"
// dex:explanation text:"Persist the confirmed Elasticsearch result and complete the Flow."
export class CompleteElasticsearchListIndices implements Step<QueryResult<IndexList>> {
  readonly inputCodec = jsonCodec<QueryResult<IndexList>>();
  getStepType(): string { return 'CompleteElasticsearchListIndices'; }
  execute(context: Context, result: QueryResult<IndexList>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
