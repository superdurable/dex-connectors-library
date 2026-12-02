// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newFetchVectorsStep,
  type FetchVectorsInput,
  type FetchedVectors,
  newListVectorIDsStep,
  type ListVectorIDsInput,
  type VectorIDPage,
  newDescribeIndexStatsStep,
  type DescribeIndexStatsInput,
  type IndexStats,
  newUpdateVectorStep,
  type UpdateVectorInput,
  type VectorAction,
  newDeleteVectorsStep,
  type DeleteVectorsInput,
  newClearNamespaceStep,
  type ClearNamespaceInput,
} from '@superdurable/connector-pinecone';

const ConnectionName = 'pinecone';


/** Read selected vector IDs and coordinates. */
export class FetchVectorsFlow implements Flow<FetchVectorsInput> {
  private readonly completed = new FetchVectorsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PineconeFetchVectorsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<FetchVectorsInput> {
    const operation = newFetchVectorsStep<FetchVectorsInput>({
      stepType: 'PineconeFetchVectors',
      annotations: { groupId: 'pinecone', groupLabel: 'Pinecone',
        explanation: 'Read selected vector IDs and coordinates.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      fetched: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pinecone group-label:"Pinecone"
// dex:explanation text:"Return the fetched result."
class FetchVectorsCompleted implements Step<QueryResult<FetchedVectors>> {
  readonly inputCodec = jsonCodec<QueryResult<FetchedVectors>>();
  getStepType(): string { return 'PineconeFetchVectorsCompleted'; }
  execute(_context: Context, result: QueryResult<FetchedVectors>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a serverless index ID page. */
export class ListVectorIDsFlow implements Flow<ListVectorIDsInput> {
  private readonly completed = new ListVectorIDsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PineconeListVectorIDsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListVectorIDsInput> {
    const operation = newListVectorIDsStep<ListVectorIDsInput>({
      stepType: 'PineconeListVectorIDs',
      annotations: { groupId: 'pinecone', groupLabel: 'Pinecone',
        explanation: 'Read a serverless index ID page.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pinecone group-label:"Pinecone"
// dex:explanation text:"Return the listed result."
class ListVectorIDsCompleted implements Step<QueryResult<VectorIDPage>> {
  readonly inputCodec = jsonCodec<QueryResult<VectorIDPage>>();
  getStepType(): string { return 'PineconeListVectorIDsCompleted'; }
  execute(_context: Context, result: QueryResult<VectorIDPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read the index dimension and vector count. */
export class DescribeIndexStatsFlow implements Flow<DescribeIndexStatsInput> {
  private readonly completed = new DescribeIndexStatsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PineconeDescribeIndexStatsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DescribeIndexStatsInput> {
    const operation = newDescribeIndexStatsStep<DescribeIndexStatsInput>({
      stepType: 'PineconeDescribeIndexStats',
      annotations: { groupId: 'pinecone', groupLabel: 'Pinecone',
        explanation: 'Read the index dimension and vector count.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      described: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pinecone group-label:"Pinecone"
// dex:explanation text:"Return the described result."
class DescribeIndexStatsCompleted implements Step<QueryResult<IndexStats>> {
  readonly inputCodec = jsonCodec<QueryResult<IndexStats>>();
  getStepType(): string { return 'PineconeDescribeIndexStatsCompleted'; }
  execute(_context: Context, result: QueryResult<IndexStats>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set vector values or selected metadata. */
export class UpdateVectorFlow implements Flow<UpdateVectorInput> {
  private readonly completed = new UpdateVectorCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PineconeUpdateVectorTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateVectorInput> {
    const operation = newUpdateVectorStep<UpdateVectorInput>({
      stepType: 'PineconeUpdateVector',
      annotations: { groupId: 'pinecone', groupLabel: 'Pinecone',
        explanation: 'Set vector values or selected metadata.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pinecone group-label:"Pinecone"
// dex:explanation text:"Return the updated result."
class UpdateVectorCompleted implements Step<MutationResult<VectorAction>> {
  readonly inputCodec = jsonCodec<MutationResult<VectorAction>>();
  getStepType(): string { return 'PineconeUpdateVectorCompleted'; }
  execute(_context: Context, result: MutationResult<VectorAction>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete selected IDs in a namespace. */
export class DeleteVectorsFlow implements Flow<DeleteVectorsInput> {
  private readonly completed = new DeleteVectorsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PineconeDeleteVectorsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteVectorsInput> {
    const operation = newDeleteVectorsStep<DeleteVectorsInput>({
      stepType: 'PineconeDeleteVectors',
      annotations: { groupId: 'pinecone', groupLabel: 'Pinecone',
        explanation: 'Delete selected IDs in a namespace.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pinecone group-label:"Pinecone"
// dex:explanation text:"Return the deleted result."
class DeleteVectorsCompleted implements Step<MutationResult<VectorAction>> {
  readonly inputCodec = jsonCodec<MutationResult<VectorAction>>();
  getStepType(): string { return 'PineconeDeleteVectorsCompleted'; }
  execute(_context: Context, result: MutationResult<VectorAction>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete all vectors in an explicitly named namespace. */
export class ClearNamespaceFlow implements Flow<ClearNamespaceInput> {
  private readonly completed = new ClearNamespaceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PineconeClearNamespaceTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ClearNamespaceInput> {
    const operation = newClearNamespaceStep<ClearNamespaceInput>({
      stepType: 'PineconeClearNamespace',
      annotations: { groupId: 'pinecone', groupLabel: 'Pinecone',
        explanation: 'Delete all vectors in an explicitly named namespace.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      cleared: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pinecone group-label:"Pinecone"
// dex:explanation text:"Return the cleared result."
class ClearNamespaceCompleted implements Step<MutationResult<VectorAction>> {
  readonly inputCodec = jsonCodec<MutationResult<VectorAction>>();
  getStepType(): string { return 'PineconeClearNamespaceCompleted'; }
  execute(_context: Context, result: MutationResult<VectorAction>): StepDecision {
    return gracefulComplete(result.value);
  }
}
