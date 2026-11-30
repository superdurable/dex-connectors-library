// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import { newCreateIndexStep, type Connection, type Operations, type IndexResult } from '@superdurable/connector-elasticsearch';

/** Input accepted by the createIndex example Flow. */
export interface Request {
  /** Concrete index name. */
  index: string;
}

export const ConnectionName = 'elasticsearch';
const resultAttribute = new Attribute<IndexResult>('elasticsearch-typescript-create-index-result', jsonCodec<IndexResult>());

/** Ensure a concrete Elasticsearch index exists. */
export class CreateIndexFlow implements Flow<Request> {
  private readonly complete = new CompleteElasticsearchCreateIndex();
  /** Bind the required static connection. */ constructor(private readonly connection: Connection<Pick<Operations, "createIndex">>) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Elasticsearch connection name differs');
  }
  /** Stable Flow identity. */ getFlowType(): string { return 'ElasticsearchTypeScriptCreateIndexFlow'; }
  /** Register the provider and completion Steps. */ getSteps(): StepList<Request> {
    return StepList.startStep(newCreateIndexStep<Request>({
      stepType: 'CallElasticsearchCreateIndex',
      annotations: { groupId: 'create-index', groupLabel: 'CreateIndex',
        explanation: 'Ensure a concrete Elasticsearch index exists.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input, present: this.complete,
    })).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:create-index group-label:"CreateIndex"
// dex:explanation text:"Persist the confirmed Elasticsearch result and complete the Flow."
export class CompleteElasticsearchCreateIndex implements Step<MutationResult<IndexResult>> {
  readonly inputCodec = jsonCodec<MutationResult<IndexResult>>();
  getStepType(): string { return 'CompleteElasticsearchCreateIndex'; }
  execute(context: Context, result: MutationResult<IndexResult>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
