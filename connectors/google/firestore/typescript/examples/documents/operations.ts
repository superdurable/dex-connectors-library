// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newGetDocumentStep,
  type GetDocumentInput,
  type FirestoreDocument,
  newListDocumentDetailsStep,
  type ListDocumentsInput,
  type DocumentDetailsPage,
  newCreateDocumentStep,
  type WriteDocumentInput,
  newPutDocumentStep,
  newDeleteDocumentStep,
  newRunDocumentQueryStep,
  type RunDocumentQueryInput,
  type QueriedDocuments,
  newListRootCollectionsStep,
  type ListRootCollectionsInput,
  type CollectionsPage,
} from '@superdurable/connector-google-firestore';

const ConnectionName = 'google-firestore';


/** Read one document and its Firestore fields. */
export class GetDocumentFlow implements Flow<GetDocumentInput> {
  private readonly completed = new GetDocumentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'FirestoreGetDocumentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetDocumentInput> {
    const operation = newGetDocumentStep<GetDocumentInput>({
      stepType: 'FirestoreGetDocument',
      annotations: { groupId: 'google-firestore', groupLabel: 'Firestore',
        explanation: 'Read one document and its Firestore fields.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-firestore group-label:"Firestore"
// dex:explanation text:"Return the found result."
class GetDocumentCompleted implements Step<QueryResult<FirestoreDocument>> {
  readonly inputCodec = jsonCodec<QueryResult<FirestoreDocument>>();
  getStepType(): string { return 'FirestoreGetDocumentCompleted'; }
  execute(_context: Context, result: QueryResult<FirestoreDocument>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one page of full documents. */
export class ListDocumentDetailsFlow implements Flow<ListDocumentsInput> {
  private readonly completed = new ListDocumentDetailsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'FirestoreListDocumentDetailsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListDocumentsInput> {
    const operation = newListDocumentDetailsStep<ListDocumentsInput>({
      stepType: 'FirestoreListDocumentDetails',
      annotations: { groupId: 'google-firestore', groupLabel: 'Firestore',
        explanation: 'Read one page of full documents.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-firestore group-label:"Firestore"
// dex:explanation text:"Return the listed result."
class ListDocumentDetailsCompleted implements Step<QueryResult<DocumentDetailsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<DocumentDetailsPage>>();
  getStepType(): string { return 'FirestoreListDocumentDetailsCompleted'; }
  execute(_context: Context, result: QueryResult<DocumentDetailsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a document at a new ID. */
export class CreateDocumentFlow implements Flow<WriteDocumentInput> {
  private readonly completed = new CreateDocumentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'FirestoreCreateDocumentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<WriteDocumentInput> {
    const operation = newCreateDocumentStep<WriteDocumentInput>({
      stepType: 'FirestoreCreateDocument',
      annotations: { groupId: 'google-firestore', groupLabel: 'Firestore',
        explanation: 'Create a document at a new ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-firestore group-label:"Firestore"
// dex:explanation text:"Return the created result."
class CreateDocumentCompleted implements Step<MutationResult<FirestoreDocument>> {
  readonly inputCodec = jsonCodec<MutationResult<FirestoreDocument>>();
  getStepType(): string { return 'FirestoreCreateDocumentCompleted'; }
  execute(_context: Context, result: MutationResult<FirestoreDocument>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the fields at a document ID. */
export class PutDocumentFlow implements Flow<WriteDocumentInput> {
  private readonly completed = new PutDocumentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'FirestorePutDocumentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<WriteDocumentInput> {
    const operation = newPutDocumentStep<WriteDocumentInput>({
      stepType: 'FirestorePutDocument',
      annotations: { groupId: 'google-firestore', groupLabel: 'Firestore',
        explanation: 'Replace the fields at a document ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      written: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-firestore group-label:"Firestore"
// dex:explanation text:"Return the written result."
class PutDocumentCompleted implements Step<MutationResult<FirestoreDocument>> {
  readonly inputCodec = jsonCodec<MutationResult<FirestoreDocument>>();
  getStepType(): string { return 'FirestorePutDocumentCompleted'; }
  execute(_context: Context, result: MutationResult<FirestoreDocument>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a document at a known ID. */
export class DeleteDocumentFlow implements Flow<GetDocumentInput> {
  private readonly completed = new DeleteDocumentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'FirestoreDeleteDocumentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetDocumentInput> {
    const operation = newDeleteDocumentStep<GetDocumentInput>({
      stepType: 'FirestoreDeleteDocument',
      annotations: { groupId: 'google-firestore', groupLabel: 'Firestore',
        explanation: 'Delete a document at a known ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-firestore group-label:"Firestore"
// dex:explanation text:"Return the deleted result."
class DeleteDocumentCompleted implements Step<MutationResult<FirestoreDocument>> {
  readonly inputCodec = jsonCodec<MutationResult<FirestoreDocument>>();
  getStepType(): string { return 'FirestoreDeleteDocumentCompleted'; }
  execute(_context: Context, result: MutationResult<FirestoreDocument>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Run a structured query with a bounded result limit. */
export class RunDocumentQueryFlow implements Flow<RunDocumentQueryInput> {
  private readonly completed = new RunDocumentQueryCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'FirestoreRunDocumentQueryTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<RunDocumentQueryInput> {
    const operation = newRunDocumentQueryStep<RunDocumentQueryInput>({
      stepType: 'FirestoreRunDocumentQuery',
      annotations: { groupId: 'google-firestore', groupLabel: 'Firestore',
        explanation: 'Run a structured query with a bounded result limit.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      queried: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-firestore group-label:"Firestore"
// dex:explanation text:"Return the queried result."
class RunDocumentQueryCompleted implements Step<QueryResult<QueriedDocuments>> {
  readonly inputCodec = jsonCodec<QueryResult<QueriedDocuments>>();
  getStepType(): string { return 'FirestoreRunDocumentQueryCompleted'; }
  execute(_context: Context, result: QueryResult<QueriedDocuments>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List a page of top-level collection IDs. */
export class ListRootCollectionsFlow implements Flow<ListRootCollectionsInput> {
  private readonly completed = new ListRootCollectionsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'FirestoreListRootCollectionsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListRootCollectionsInput> {
    const operation = newListRootCollectionsStep<ListRootCollectionsInput>({
      stepType: 'FirestoreListRootCollections',
      annotations: { groupId: 'google-firestore', groupLabel: 'Firestore',
        explanation: 'List a page of top-level collection IDs.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-firestore group-label:"Firestore"
// dex:explanation text:"Return the listed result."
class ListRootCollectionsCompleted implements Step<QueryResult<CollectionsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<CollectionsPage>>();
  getStepType(): string { return 'FirestoreListRootCollectionsCompleted'; }
  execute(_context: Context, result: QueryResult<CollectionsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
