// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import { newDeleteIndexStep, type Connection, type Operations, type IndexResult } from '@superdurable/connector-elasticsearch';

/** Input accepted by the deleteIndex example Flow. */
export interface Request {
  /** Concrete index name. */
  index: string;
}

export const ConnectionName = 'elasticsearch';
const resultAttribute = new Attribute<IndexResult>('elasticsearch-typescript-delete-index-result', jsonCodec<IndexResult>());

/** Remove one concrete Elasticsearch index. */
export class DeleteIndexFlow implements Flow<Request> {
  private readonly complete = new CompleteElasticsearchDeleteIndex();
  /** Bind the required static connection. */ constructor(private readonly connection: Connection<Pick<Operations, "deleteIndex">>) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Elasticsearch connection name differs');
  }
  /** Stable Flow identity. */ getFlowType(): string { return 'ElasticsearchTypeScriptDeleteIndexFlow'; }
  /** Register the provider and completion Steps. */ getSteps(): StepList<Request> {
    return StepList.startStep(newDeleteIndexStep<Request>({
      stepType: 'CallElasticsearchDeleteIndex',
      annotations: { groupId: 'delete-index', groupLabel: 'DeleteIndex',
        explanation: 'Remove one concrete Elasticsearch index.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input, absent: this.complete,
    })).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:delete-index group-label:"DeleteIndex"
// dex:explanation text:"Persist the confirmed Elasticsearch result and complete the Flow."
export class CompleteElasticsearchDeleteIndex implements Step<MutationResult<IndexResult>> {
  readonly inputCodec = jsonCodec<MutationResult<IndexResult>>();
  getStepType(): string { return 'CompleteElasticsearchDeleteIndex'; }
  execute(context: Context, result: MutationResult<IndexResult>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
