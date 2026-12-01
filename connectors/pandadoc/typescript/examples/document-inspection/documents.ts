// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newListDocumentsStep,
  type ListDocumentsInput,
  type DocumentPage,
  newCreateDocumentStep,
  type CreateDocumentInput,
  type DocumentStatus,
  newUpdateDocumentStep,
  type UpdateDocumentInput,
  type DocumentAction,
  newSendDocumentStep,
  type SendDocumentInput,
  newDeleteDocumentStep,
  type DeleteDocumentInput,
} from '@superdurable/connector-pandadoc';

const ConnectionName = 'pandadoc';


/** Search a bounded page of documents. */
export class ListDocumentsFlow implements Flow<ListDocumentsInput> {
  private readonly completed = new ListDocumentsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PandaDocListDocumentsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListDocumentsInput> {
    const operation = newListDocumentsStep<ListDocumentsInput>({
      stepType: 'PandaDocListDocuments',
      annotations: { groupId: 'pandadoc-documents', groupLabel: 'PandaDoc documents',
        explanation: 'Search a bounded page of documents.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pandadoc-documents group-label:"PandaDoc documents"
// dex:explanation text:"Return the listed result."
class ListDocumentsCompleted implements Step<QueryResult<DocumentPage>> {
  readonly inputCodec = jsonCodec<QueryResult<DocumentPage>>();
  getStepType(): string { return 'PandaDocListDocumentsCompleted'; }
  execute(_context: Context, result: QueryResult<DocumentPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a document from a template and assigned recipients. */
export class CreateDocumentFlow implements Flow<CreateDocumentInput> {
  private readonly completed = new CreateDocumentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PandaDocCreateDocumentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateDocumentInput> {
    const operation = newCreateDocumentStep<CreateDocumentInput>({
      stepType: 'PandaDocCreateDocument',
      annotations: { groupId: 'pandadoc-documents', groupLabel: 'PandaDoc documents',
        explanation: 'Create a document from a template and assigned recipients.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pandadoc-documents group-label:"PandaDoc documents"
// dex:explanation text:"Return the created result."
class CreateDocumentCompleted implements Step<MutationResult<DocumentStatus>> {
  readonly inputCodec = jsonCodec<MutationResult<DocumentStatus>>();
  getStepType(): string { return 'PandaDocCreateDocumentCompleted'; }
  execute(_context: Context, result: MutationResult<DocumentStatus>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set the name of an existing draft. */
export class UpdateDocumentFlow implements Flow<UpdateDocumentInput> {
  private readonly completed = new UpdateDocumentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PandaDocUpdateDocumentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateDocumentInput> {
    const operation = newUpdateDocumentStep<UpdateDocumentInput>({
      stepType: 'PandaDocUpdateDocument',
      annotations: { groupId: 'pandadoc-documents', groupLabel: 'PandaDoc documents',
        explanation: 'Set the name of an existing draft.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pandadoc-documents group-label:"PandaDoc documents"
// dex:explanation text:"Return the updated result."
class UpdateDocumentCompleted implements Step<MutationResult<DocumentAction>> {
  readonly inputCodec = jsonCodec<MutationResult<DocumentAction>>();
  getStepType(): string { return 'PandaDocUpdateDocumentCompleted'; }
  execute(_context: Context, result: MutationResult<DocumentAction>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Send the selected draft to its assigned recipients. */
export class SendDocumentFlow implements Flow<SendDocumentInput> {
  private readonly completed = new SendDocumentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PandaDocSendDocumentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SendDocumentInput> {
    const operation = newSendDocumentStep<SendDocumentInput>({
      stepType: 'PandaDocSendDocument',
      annotations: { groupId: 'pandadoc-documents', groupLabel: 'PandaDoc documents',
        explanation: 'Send the selected draft to its assigned recipients.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pandadoc-documents group-label:"PandaDoc documents"
// dex:explanation text:"Return the sent result."
class SendDocumentCompleted implements Step<MutationResult<DocumentAction>> {
  readonly inputCodec = jsonCodec<MutationResult<DocumentAction>>();
  getStepType(): string { return 'PandaDocSendDocumentCompleted'; }
  execute(_context: Context, result: MutationResult<DocumentAction>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Remove the selected document if present. */
export class DeleteDocumentFlow implements Flow<DeleteDocumentInput> {
  private readonly completed = new DeleteDocumentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PandaDocDeleteDocumentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteDocumentInput> {
    const operation = newDeleteDocumentStep<DeleteDocumentInput>({
      stepType: 'PandaDocDeleteDocument',
      annotations: { groupId: 'pandadoc-documents', groupLabel: 'PandaDoc documents',
        explanation: 'Remove the selected document if present.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pandadoc-documents group-label:"PandaDoc documents"
// dex:explanation text:"Return the deleted result."
class DeleteDocumentCompleted implements Step<MutationResult<DocumentAction>> {
  readonly inputCodec = jsonCodec<MutationResult<DocumentAction>>();
  getStepType(): string { return 'PandaDocDeleteDocumentCompleted'; }
  execute(_context: Context, result: MutationResult<DocumentAction>): StepDecision {
    return gracefulComplete(result.value);
  }
}
