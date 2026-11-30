// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { newGetDocumentStep, type Connection, type Operations, type RetrievedDocument } from '@superdurable/connector-elasticsearch';

/** Input accepted by the getDocument example Flow. */
export interface Request {
  /** Concrete index name. */
  index: string;
  /** Stable document ID. */
  documentId: string;
}

export const ConnectionName = 'elasticsearch';
const resultAttribute = new Attribute<RetrievedDocument>('elasticsearch-typescript-get-document-result', jsonCodec<RetrievedDocument>());

/** Retrieve the source of one document by its stable ID. */
export class GetDocumentFlow implements Flow<Request> {
  private readonly complete = new CompleteElasticsearchGetDocument();
  /** Bind the required static connection. */ constructor(private readonly connection: Connection<Pick<Operations, "getDocument">>) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Elasticsearch connection name differs');
  }
  /** Stable Flow identity. */ getFlowType(): string { return 'ElasticsearchTypeScriptGetDocumentFlow'; }
  /** Register the provider and completion Steps. */ getSteps(): StepList<Request> {
    return StepList.startStep(newGetDocumentStep<Request>({
      stepType: 'CallElasticsearchGetDocument',
      annotations: { groupId: 'get-document', groupLabel: 'GetDocument',
        explanation: 'Retrieve the source of one document by its stable ID.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input, found: this.complete,
    })).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:get-document group-label:"GetDocument"
// dex:explanation text:"Persist the confirmed Elasticsearch result and complete the Flow."
export class CompleteElasticsearchGetDocument implements Step<QueryResult<RetrievedDocument>> {
  readonly inputCodec = jsonCodec<QueryResult<RetrievedDocument>>();
  getStepType(): string { return 'CompleteElasticsearchGetDocument'; }
  execute(context: Context, result: QueryResult<RetrievedDocument>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
