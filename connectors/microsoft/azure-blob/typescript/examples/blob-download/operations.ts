// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newListContainersStep,
  type ListContainersInput,
  type ContainersPage,
  newGetContainerStep,
  type GetContainerInput,
  type ContainerProperties,
  newCreateContainerStep,
  type CreateContainerInput,
  type ContainerWriteResult,
  newDeleteContainerStep,
  type DeleteContainerInput,
  type ContainerDeleteResult,
  newListBlobsStep,
  type ListBlobsInput,
  type BlobsPage,
  newPutBlobStep,
  type PutBlobInput,
  type BlobWriteResult,
  newDeleteBlobStep,
  type DeleteBlobInput,
  type BlobDeleteResult,
} from '@superdurable/connector-microsoft-azure-blob';

const ConnectionName = 'microsoft-azure-blob';


/** List one bounded page of Azure Blob containers. */
export class ListContainersFlow implements Flow<ListContainersInput> {
  private readonly completed = new ListContainersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AzureBlobListContainersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListContainersInput> {
    const operation = newListContainersStep<ListContainersInput>({
      stepType: 'AzureBlobListContainers',
      annotations: { groupId: 'microsoft-azure-blob', groupLabel: 'Azure Blob Storage',
        explanation: 'List one bounded page of Azure Blob containers.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-azure-blob group-label:"Azure Blob Storage"
// dex:explanation text:"Return the listed result."
class ListContainersCompleted implements Step<QueryResult<ContainersPage>> {
  readonly inputCodec = jsonCodec<QueryResult<ContainersPage>>();
  getStepType(): string { return 'AzureBlobListContainersCompleted'; }
  execute(_context: Context, result: QueryResult<ContainersPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read ETag and modification time for an Azure Blob container. */
export class GetContainerFlow implements Flow<GetContainerInput> {
  private readonly completed = new GetContainerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AzureBlobGetContainerTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetContainerInput> {
    const operation = newGetContainerStep<GetContainerInput>({
      stepType: 'AzureBlobGetContainer',
      annotations: { groupId: 'microsoft-azure-blob', groupLabel: 'Azure Blob Storage',
        explanation: 'Read ETag and modification time for an Azure Blob container.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-azure-blob group-label:"Azure Blob Storage"
// dex:explanation text:"Return the found result."
class GetContainerCompleted implements Step<QueryResult<ContainerProperties>> {
  readonly inputCodec = jsonCodec<QueryResult<ContainerProperties>>();
  getStepType(): string { return 'AzureBlobGetContainerCompleted'; }
  execute(_context: Context, result: QueryResult<ContainerProperties>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a uniquely named Azure Blob container. */
export class CreateContainerFlow implements Flow<CreateContainerInput> {
  private readonly completed = new CreateContainerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AzureBlobCreateContainerTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateContainerInput> {
    const operation = newCreateContainerStep<CreateContainerInput>({
      stepType: 'AzureBlobCreateContainer',
      annotations: { groupId: 'microsoft-azure-blob', groupLabel: 'Azure Blob Storage',
        explanation: 'Create a uniquely named Azure Blob container.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-azure-blob group-label:"Azure Blob Storage"
// dex:explanation text:"Return the created result."
class CreateContainerCompleted implements Step<MutationResult<ContainerWriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<ContainerWriteResult>>();
  getStepType(): string { return 'AzureBlobCreateContainerCompleted'; }
  execute(_context: Context, result: MutationResult<ContainerWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete an Azure Blob container and its contents. */
export class DeleteContainerFlow implements Flow<DeleteContainerInput> {
  private readonly completed = new DeleteContainerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AzureBlobDeleteContainerTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteContainerInput> {
    const operation = newDeleteContainerStep<DeleteContainerInput>({
      stepType: 'AzureBlobDeleteContainer',
      annotations: { groupId: 'microsoft-azure-blob', groupLabel: 'Azure Blob Storage',
        explanation: 'Delete an Azure Blob container and its contents.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-azure-blob group-label:"Azure Blob Storage"
// dex:explanation text:"Return the deleted result."
class DeleteContainerCompleted implements Step<MutationResult<ContainerDeleteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<ContainerDeleteResult>>();
  getStepType(): string { return 'AzureBlobDeleteContainerCompleted'; }
  execute(_context: Context, result: MutationResult<ContainerDeleteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one bounded page of blobs in an Azure container. */
export class ListBlobsFlow implements Flow<ListBlobsInput> {
  private readonly completed = new ListBlobsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AzureBlobListBlobsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListBlobsInput> {
    const operation = newListBlobsStep<ListBlobsInput>({
      stepType: 'AzureBlobListBlobs',
      annotations: { groupId: 'microsoft-azure-blob', groupLabel: 'Azure Blob Storage',
        explanation: 'List one bounded page of blobs in an Azure container.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-azure-blob group-label:"Azure Blob Storage"
// dex:explanation text:"Return the listed result."
class ListBlobsCompleted implements Step<QueryResult<BlobsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<BlobsPage>>();
  getStepType(): string { return 'AzureBlobListBlobsCompleted'; }
  execute(_context: Context, result: QueryResult<BlobsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a block blob with the supplied base64 content. */
export class PutBlobFlow implements Flow<PutBlobInput> {
  private readonly completed = new PutBlobCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AzureBlobPutBlobTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PutBlobInput> {
    const operation = newPutBlobStep<PutBlobInput>({
      stepType: 'AzureBlobPutBlob',
      annotations: { groupId: 'microsoft-azure-blob', groupLabel: 'Azure Blob Storage',
        explanation: 'Replace a block blob with the supplied base64 content.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      stored: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-azure-blob group-label:"Azure Blob Storage"
// dex:explanation text:"Return the stored result."
class PutBlobCompleted implements Step<MutationResult<BlobWriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<BlobWriteResult>>();
  getStepType(): string { return 'AzureBlobPutBlobCompleted'; }
  execute(_context: Context, result: MutationResult<BlobWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete an Azure blob and its snapshots. */
export class DeleteBlobFlow implements Flow<DeleteBlobInput> {
  private readonly completed = new DeleteBlobCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AzureBlobDeleteBlobTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteBlobInput> {
    const operation = newDeleteBlobStep<DeleteBlobInput>({
      stepType: 'AzureBlobDeleteBlob',
      annotations: { groupId: 'microsoft-azure-blob', groupLabel: 'Azure Blob Storage',
        explanation: 'Delete an Azure blob and its snapshots.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-azure-blob group-label:"Azure Blob Storage"
// dex:explanation text:"Return the deleted result."
class DeleteBlobCompleted implements Step<MutationResult<BlobDeleteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<BlobDeleteResult>>();
  getStepType(): string { return 'AzureBlobDeleteBlobCompleted'; }
  execute(_context: Context, result: MutationResult<BlobDeleteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}
