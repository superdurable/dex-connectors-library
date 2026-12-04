// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { newGetIndexStep, type Connection, type Operations, type IndexDetails } from '@superdurable/connector-elasticsearch';

/** Input accepted by the getIndex example Flow. */
export interface Request {
  /** Concrete index name. */
  index: string;
}

export const ConnectionName = 'elasticsearch';
const resultAttribute = new Attribute<IndexDetails>('elasticsearch-typescript-get-index-result', jsonCodec<IndexDetails>());

/** Read settings, mappings and aliases for one index. */
export class GetIndexFlow implements Flow<Request> {
  private readonly complete = new CompleteElasticsearchGetIndex();
  /** Bind the required static connection. */ constructor(private readonly connection: Connection<Pick<Operations, "getIndex">>) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Elasticsearch connection name differs');
  }
  /** Stable Flow identity. */ getFlowType(): string { return 'ElasticsearchTypeScriptGetIndexFlow'; }
  /** Register the provider and completion Steps. */ getSteps(): StepList<Request> {
    return StepList.startStep(newGetIndexStep<Request>({
      stepType: 'CallElasticsearchGetIndex',
      annotations: { groupId: 'get-index', groupLabel: 'GetIndex',
        explanation: 'Read settings, mappings and aliases for one index.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input, found: this.complete,
    })).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:get-index group-label:"GetIndex"
// dex:explanation text:"Persist the confirmed Elasticsearch result and complete the Flow."
export class CompleteElasticsearchGetIndex implements Step<QueryResult<IndexDetails>> {
  readonly inputCodec = jsonCodec<QueryResult<IndexDetails>>();
  getStepType(): string { return 'CompleteElasticsearchGetIndex'; }
  execute(context: Context, result: QueryResult<IndexDetails>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
