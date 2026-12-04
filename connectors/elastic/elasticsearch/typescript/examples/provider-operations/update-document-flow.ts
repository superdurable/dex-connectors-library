// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import { newUpdateDocumentStep, type Connection, type Operations, type IndexedDocument } from '@superdurable/connector-elasticsearch';

/** Input accepted by the updateDocument example Flow. */
export interface Request {
  /** Concrete index name. */
  index: string;
  /** Stable document ID. */
  documentId: string;
  /** Title to store in the document source. */
  title: string;
}

export const ConnectionName = 'elasticsearch';
const resultAttribute = new Attribute<IndexedDocument>('elasticsearch-typescript-update-document-result', jsonCodec<IndexedDocument>());

/** Merge absolute field values into one Elasticsearch document. */
export class UpdateDocumentFlow implements Flow<Request> {
  private readonly complete = new CompleteElasticsearchUpdateDocument();
  /** Bind the required static connection. */ constructor(private readonly connection: Connection<Pick<Operations, "updateDocument">>) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Elasticsearch connection name differs');
  }
  /** Stable Flow identity. */ getFlowType(): string { return 'ElasticsearchTypeScriptUpdateDocumentFlow'; }
  /** Register the provider and completion Steps. */ getSteps(): StepList<Request> {
    return StepList.startStep(newUpdateDocumentStep<Request>({
      stepType: 'CallElasticsearchUpdateDocument',
      annotations: { groupId: 'update-document', groupLabel: 'UpdateDocument',
        explanation: 'Merge absolute field values into one Elasticsearch document.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => ({ index: input.index, documentId: input.documentId, fields: { title: input.title } }), updated: this.complete,
    })).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:update-document group-label:"UpdateDocument"
// dex:explanation text:"Persist the confirmed Elasticsearch result and complete the Flow."
export class CompleteElasticsearchUpdateDocument implements Step<MutationResult<IndexedDocument>> {
  readonly inputCodec = jsonCodec<MutationResult<IndexedDocument>>();
  getStepType(): string { return 'CompleteElasticsearchUpdateDocument'; }
  execute(context: Context, result: MutationResult<IndexedDocument>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
