// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import { newCreateDocumentStep, type Connection, type Operations, type IndexedDocument } from '@superdurable/connector-elasticsearch';

/** Input accepted by the createDocument example Flow. */
export interface Request {
  /** Concrete index name. */
  index: string;
  /** Title to store in the document source. */
  title: string;
}

export const ConnectionName = 'elasticsearch';
const resultAttribute = new Attribute<IndexedDocument>('elasticsearch-typescript-create-document-result', jsonCodec<IndexedDocument>());

/** Create one document with a provider-generated ID and bounded retries. */
export class CreateDocumentFlow implements Flow<Request> {
  private readonly complete = new CompleteElasticsearchCreateDocument();
  /** Bind the required static connection. */ constructor(private readonly connection: Connection<Pick<Operations, "createDocument">>) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Elasticsearch connection name differs');
  }
  /** Stable Flow identity. */ getFlowType(): string { return 'ElasticsearchTypeScriptCreateDocumentFlow'; }
  /** Register the provider and completion Steps. */ getSteps(): StepList<Request> {
    return StepList.startStep(newCreateDocumentStep<Request>({
      stepType: 'CallElasticsearchCreateDocument',
      annotations: { groupId: 'create-document', groupLabel: 'CreateDocument',
        explanation: 'Create one document with a provider-generated ID and bounded retries.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => ({ index: input.index, source: { title: input.title } }), created: this.complete,
    })).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:create-document group-label:"CreateDocument"
// dex:explanation text:"Persist the confirmed Elasticsearch result and complete the Flow."
export class CompleteElasticsearchCreateDocument implements Step<MutationResult<IndexedDocument>> {
  readonly inputCodec = jsonCodec<MutationResult<IndexedDocument>>();
  getStepType(): string { return 'CompleteElasticsearchCreateDocument'; }
  execute(context: Context, result: MutationResult<IndexedDocument>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
