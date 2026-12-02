// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCopyObjectStep,
  newCreateBucketStep,
  newCreateFolderStep,
  newDeleteBucketStep,
  newDeleteFolderStep,
  newDeleteObjectStep,
  newGetObjectBytesStep,
  newListBucketsStep,
  newListFoldersStep,
  type Connection,
  type CopiedObject,
  type CopyObjectInput,
  type CreateBucketInput,
  type CreateFolderInput,
  type CreatedBucket,
  type CreatedFolder,
  type DeleteBucketInput,
  type DeleteFolderInput,
  type DeleteObjectInput,
  type DeletedBucket,
  type DeletedFolder,
  type DeletedObject,
  type GetObjectBytesInput,
  type ListBucketsInput,
  type ListBucketsOutput,
  type ListFoldersInput,
  type ListFoldersOutput,
  type ObjectBytes,
} from '@superdurable/connector-amazon-s3';

const ConnectionName = 'amazon-s3-report-archive';


/** List one bounded page of buckets owned by the signing account. */
export class ListBucketsFlow implements Flow<ListBucketsInput> {
  private readonly completed = new ListBucketsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonS3ListBucketsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListBucketsInput> {
    const operation = newListBucketsStep<ListBucketsInput>({
      stepType: 'AmazonS3ListBuckets',
      inputCodec: exactIntegerJSONCodec<ListBucketsInput>(),
      annotations: { groupId: 's3', groupLabel: 'Amazon S3',
        explanation: "List one bounded page of buckets owned by the signing account." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:s3 group-label:"Amazon S3"
// dex:explanation text:"Return the listed result."
class ListBucketsCompleted implements Step<QueryResult<ListBucketsOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ListBucketsOutput>>();
  getStepType(): string { return 'AmazonS3ListBucketsCompleted'; }
  execute(_context: Context, result: QueryResult<ListBucketsOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete an empty bucket. An already absent bucket is considered deleted. */
export class DeleteBucketFlow implements Flow<DeleteBucketInput> {
  private readonly completed = new DeleteBucketCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonS3DeleteBucketTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteBucketInput> {
    const operation = newDeleteBucketStep<DeleteBucketInput>({
      stepType: 'AmazonS3DeleteBucket',
      inputCodec: exactIntegerJSONCodec<DeleteBucketInput>(),
      annotations: { groupId: 's3', groupLabel: 'Amazon S3',
        explanation: 'Delete an empty bucket. An already absent bucket is considered deleted.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:s3 group-label:"Amazon S3"
// dex:explanation text:"Return the deleted result."
class DeleteBucketCompleted implements Step<MutationResult<DeletedBucket>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedBucket>>();
  getStepType(): string { return 'AmazonS3DeleteBucketCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedBucket>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create or replace a zero-byte folder marker at a key ending in a slash. */
export class CreateFolderFlow implements Flow<CreateFolderInput> {
  private readonly completed = new CreateFolderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonS3CreateFolderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateFolderInput> {
    const operation = newCreateFolderStep<CreateFolderInput>({
      stepType: 'AmazonS3CreateFolder',
      inputCodec: exactIntegerJSONCodec<CreateFolderInput>(),
      annotations: { groupId: 's3', groupLabel: 'Amazon S3',
        explanation: "Create or replace a zero-byte folder marker at a key ending in a slash." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:s3 group-label:"Amazon S3"
// dex:explanation text:"Return the created result."
class CreateFolderCompleted implements Step<MutationResult<CreatedFolder>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CreatedFolder>>();
  getStepType(): string { return 'AmazonS3CreateFolderCompleted'; }
  execute(_context: Context, result: MutationResult<CreatedFolder>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete current objects beneath one folder prefix in bounded pages. */
export class DeleteFolderFlow implements Flow<DeleteFolderInput> {
  private readonly completed = new DeleteFolderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonS3DeleteFolderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteFolderInput> {
    const operation = newDeleteFolderStep<DeleteFolderInput>({
      stepType: 'AmazonS3DeleteFolder',
      inputCodec: exactIntegerJSONCodec<DeleteFolderInput>(),
      annotations: { groupId: 's3', groupLabel: 'Amazon S3',
        explanation: "Delete current objects beneath one folder prefix in bounded pages." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:s3 group-label:"Amazon S3"
// dex:explanation text:"Return the deleted result."
class DeleteFolderCompleted implements Step<MutationResult<DeletedFolder>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedFolder>>();
  getStepType(): string { return 'AmazonS3DeleteFolderCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedFolder>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of immediate child folders. */
export class ListFoldersFlow implements Flow<ListFoldersInput> {
  private readonly completed = new ListFoldersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonS3ListFoldersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListFoldersInput> {
    const operation = newListFoldersStep<ListFoldersInput>({
      stepType: 'AmazonS3ListFolders',
      inputCodec: exactIntegerJSONCodec<ListFoldersInput>(),
      annotations: { groupId: 's3', groupLabel: 'Amazon S3',
        explanation: "List one page of immediate child folders." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:s3 group-label:"Amazon S3"
// dex:explanation text:"Return the listed result."
class ListFoldersCompleted implements Step<QueryResult<ListFoldersOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ListFoldersOutput>>();
  getStepType(): string { return 'AmazonS3ListFoldersCompleted'; }
  execute(_context: Context, result: QueryResult<ListFoldersOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one bounded object as base64-encoded bytes. */
export class GetObjectBytesFlow implements Flow<GetObjectBytesInput> {
  private readonly completed = new GetObjectBytesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonS3GetObjectBytesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetObjectBytesInput> {
    const operation = newGetObjectBytesStep<GetObjectBytesInput>({
      stepType: 'AmazonS3GetObjectBytes',
      inputCodec: exactIntegerJSONCodec<GetObjectBytesInput>(),
      annotations: { groupId: 's3', groupLabel: 'Amazon S3',
        explanation: "Read one bounded object as base64-encoded bytes." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      read: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:s3 group-label:"Amazon S3"
// dex:explanation text:"Return the read result."
class GetObjectBytesCompleted implements Step<QueryResult<ObjectBytes>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ObjectBytes>>();
  getStepType(): string { return 'AmazonS3GetObjectBytesCompleted'; }
  execute(_context: Context, result: QueryResult<ObjectBytes>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete the current object at one key. */
export class DeleteObjectFlow implements Flow<DeleteObjectInput> {
  private readonly completed = new DeleteObjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonS3DeleteObjectTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteObjectInput> {
    const operation = newDeleteObjectStep<DeleteObjectInput>({
      stepType: 'AmazonS3DeleteObject',
      inputCodec: exactIntegerJSONCodec<DeleteObjectInput>(),
      annotations: { groupId: 's3', groupLabel: 'Amazon S3',
        explanation: 'Delete the current object at one key.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:s3 group-label:"Amazon S3"
// dex:explanation text:"Return the deleted result."
class DeleteObjectCompleted implements Step<MutationResult<DeletedObject>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedObject>>();
  getStepType(): string { return 'AmazonS3DeleteObjectCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedObject>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a bucket in the connection Region with bounded sends. */
export class CreateBucketFlow implements Flow<CreateBucketInput> {
  private readonly completed = new CreateBucketCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonS3CreateBucketTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateBucketInput> {
    const operation = newCreateBucketStep<CreateBucketInput>({
      stepType: 'AmazonS3CreateBucket',
      inputCodec: exactIntegerJSONCodec<CreateBucketInput>(),
      annotations: { groupId: 's3', groupLabel: 'Amazon S3',
        explanation: "Create a bucket in the connection Region with bounded sends." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:s3 group-label:"Amazon S3"
// dex:explanation text:"Return the created result."
class CreateBucketCompleted implements Step<MutationResult<CreatedBucket>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CreatedBucket>>();
  getStepType(): string { return 'AmazonS3CreateBucketCompleted'; }
  execute(_context: Context, result: MutationResult<CreatedBucket>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Copy an object and confirm an ambiguous result at the destination. */
export class CopyObjectFlow implements Flow<CopyObjectInput> {
  private readonly completed = new CopyObjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonS3CopyObjectTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CopyObjectInput> {
    const operation = newCopyObjectStep<CopyObjectInput>({
      stepType: 'AmazonS3CopyObject',
      inputCodec: exactIntegerJSONCodec<CopyObjectInput>(),
      annotations: { groupId: 's3', groupLabel: 'Amazon S3',
        explanation: "Copy an object and confirm an ambiguous result at the destination." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      copied: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:s3 group-label:"Amazon S3"
// dex:explanation text:"Return the copied result."
class CopyObjectCompleted implements Step<MutationResult<CopiedObject>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CopiedObject>>();
  getStepType(): string { return 'AmazonS3CopyObjectCompleted'; }
  execute(_context: Context, result: MutationResult<CopiedObject>): StepDecision {
    return gracefulComplete(result.value);
  }
}
