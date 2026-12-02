// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newListBucketsStep,
  type ListBucketsInput,
  type BucketsPage,
  newGetBucketStep,
  type GetBucketInput,
  type Bucket,
  newCreateBucketStep,
  type CreateBucketInput,
  newUpdateBucketLabelsStep,
  type UpdateBucketLabelsInput,
  newDeleteBucketStep,
  type DeleteBucketInput,
  type DeletedBucket,
  newUpdateObjectMetadataStep,
  type UpdateObjectMetadataInput,
  type Object,
  newDeleteObjectStep,
  type DeleteObjectInput,
  type DeletedObject,
} from '@superdurable/connector-google-cloud-storage';

const ConnectionName = 'google-cloud-storage';


/** List storage buckets in one project. */
export class ListBucketsFlow implements Flow<ListBucketsInput> {
  private readonly completed = new ListBucketsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CloudStorageListBucketsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListBucketsInput> {
    const operation = newListBucketsStep<ListBucketsInput>({
      stepType: 'CloudStorageListBuckets',
      annotations: { groupId: 'google-cloud-storage', groupLabel: 'Google Cloud Storage',
        explanation: 'List storage buckets in one project.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-cloud-storage group-label:"Google Cloud Storage"
// dex:explanation text:"Return the listed result."
class ListBucketsCompleted implements Step<QueryResult<BucketsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<BucketsPage>>();
  getStepType(): string { return 'CloudStorageListBucketsCompleted'; }
  execute(_context: Context, result: QueryResult<BucketsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one bucket's identity and location. */
export class GetBucketFlow implements Flow<GetBucketInput> {
  private readonly completed = new GetBucketCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CloudStorageGetBucketTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetBucketInput> {
    const operation = newGetBucketStep<GetBucketInput>({
      stepType: 'CloudStorageGetBucket',
      annotations: { groupId: 'google-cloud-storage', groupLabel: 'Google Cloud Storage',
        explanation: "Read one bucket's identity and location." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-cloud-storage group-label:"Google Cloud Storage"
// dex:explanation text:"Return the found result."
class GetBucketCompleted implements Step<QueryResult<Bucket>> {
  readonly inputCodec = jsonCodec<QueryResult<Bucket>>();
  getStepType(): string { return 'CloudStorageGetBucketCompleted'; }
  execute(_context: Context, result: QueryResult<Bucket>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a uniquely named bucket. */
export class CreateBucketFlow implements Flow<CreateBucketInput> {
  private readonly completed = new CreateBucketCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CloudStorageCreateBucketTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateBucketInput> {
    const operation = newCreateBucketStep<CreateBucketInput>({
      stepType: 'CloudStorageCreateBucket',
      annotations: { groupId: 'google-cloud-storage', groupLabel: 'Google Cloud Storage',
        explanation: 'Create a uniquely named bucket.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-cloud-storage group-label:"Google Cloud Storage"
// dex:explanation text:"Return the created result."
class CreateBucketCompleted implements Step<MutationResult<Bucket>> {
  readonly inputCodec = jsonCodec<MutationResult<Bucket>>();
  getStepType(): string { return 'CloudStorageCreateBucketCompleted'; }
  execute(_context: Context, result: MutationResult<Bucket>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Update the labels on a bucket. */
export class UpdateBucketLabelsFlow implements Flow<UpdateBucketLabelsInput> {
  private readonly completed = new UpdateBucketLabelsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CloudStorageUpdateBucketLabelsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateBucketLabelsInput> {
    const operation = newUpdateBucketLabelsStep<UpdateBucketLabelsInput>({
      stepType: 'CloudStorageUpdateBucketLabels',
      annotations: { groupId: 'google-cloud-storage', groupLabel: 'Google Cloud Storage',
        explanation: 'Update the labels on a bucket.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-cloud-storage group-label:"Google Cloud Storage"
// dex:explanation text:"Return the updated result."
class UpdateBucketLabelsCompleted implements Step<MutationResult<Bucket>> {
  readonly inputCodec = jsonCodec<MutationResult<Bucket>>();
  getStepType(): string { return 'CloudStorageUpdateBucketLabelsCompleted'; }
  execute(_context: Context, result: MutationResult<Bucket>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete an empty bucket. */
export class DeleteBucketFlow implements Flow<DeleteBucketInput> {
  private readonly completed = new DeleteBucketCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CloudStorageDeleteBucketTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteBucketInput> {
    const operation = newDeleteBucketStep<DeleteBucketInput>({
      stepType: 'CloudStorageDeleteBucket',
      annotations: { groupId: 'google-cloud-storage', groupLabel: 'Google Cloud Storage',
        explanation: 'Delete an empty bucket.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-cloud-storage group-label:"Google Cloud Storage"
// dex:explanation text:"Return the deleted result."
class DeleteBucketCompleted implements Step<MutationResult<DeletedBucket>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedBucket>>();
  getStepType(): string { return 'CloudStorageDeleteBucketCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedBucket>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Update an object's content type or metadata. */
export class UpdateObjectMetadataFlow implements Flow<UpdateObjectMetadataInput> {
  private readonly completed = new UpdateObjectMetadataCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CloudStorageUpdateObjectMetadataTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateObjectMetadataInput> {
    const operation = newUpdateObjectMetadataStep<UpdateObjectMetadataInput>({
      stepType: 'CloudStorageUpdateObjectMetadata',
      annotations: { groupId: 'google-cloud-storage', groupLabel: 'Google Cloud Storage',
        explanation: "Update an object's content type or metadata." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-cloud-storage group-label:"Google Cloud Storage"
// dex:explanation text:"Return the updated result."
class UpdateObjectMetadataCompleted implements Step<MutationResult<Object>> {
  readonly inputCodec = jsonCodec<MutationResult<Object>>();
  getStepType(): string { return 'CloudStorageUpdateObjectMetadataCompleted'; }
  execute(_context: Context, result: MutationResult<Object>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete an object or the selected generation. */
export class DeleteObjectFlow implements Flow<DeleteObjectInput> {
  private readonly completed = new DeleteObjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CloudStorageDeleteObjectTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteObjectInput> {
    const operation = newDeleteObjectStep<DeleteObjectInput>({
      stepType: 'CloudStorageDeleteObject',
      annotations: { groupId: 'google-cloud-storage', groupLabel: 'Google Cloud Storage',
        explanation: 'Delete an object or the selected generation.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-cloud-storage group-label:"Google Cloud Storage"
// dex:explanation text:"Return the deleted result."
class DeleteObjectCompleted implements Step<MutationResult<DeletedObject>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedObject>>();
  getStepType(): string { return 'CloudStorageDeleteObjectCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedObject>): StepDecision {
    return gracefulComplete(result.value);
  }
}
