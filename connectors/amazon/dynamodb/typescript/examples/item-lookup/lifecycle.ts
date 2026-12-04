// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newPutItemStep, newDeleteItemStep, newScanItemsStep, newUpdateItemStep,
  type Connection, type DeleteItemInput, type ScanItemsInput,
  type ItemPage, type ItemWriteResult, type UpdateItemInput,
} from '@superdurable/connector-amazon-dynamodb';

const ConnectionName = 'amazon-dynamodb';

/** A test table and an unused string partition key. */
export interface ItemLifecycleRequest {
  /** Test table in the configured Region. */
  tableName: string;
  /** String partition key attribute of the test table. */
  partitionKeyName: string;
  /** Unused value in the test table. */
  partitionKeyValue: string;
}

function primaryKey(request: ItemLifecycleRequest): Record<string, { S: string }> {
  return { [request.partitionKeyName]: { S: request.partitionKeyValue } };
}

const itemRequest = new Attribute('amazon-dynamodb-test-item-request', jsonCodec<ItemLifecycleRequest>());

/** Read one page of DynamoDB items. */
export class ItemScanFlow implements Flow<ScanItemsInput> {
  private readonly complete = new Scanned();
  /** Keep the connection outside Flow state. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable scan Flow identity. */
  getFlowType(): string { return 'DynamoDBItemScanTypeScript'; }
  /** Register the scan and its completion Step. */
  getSteps(): StepList<ScanItemsInput> {
    const scan = newScanItemsStep<ScanItemsInput>({
      stepType: 'ScanDynamoDBItems',
      annotations: { groupId: 'amazon-dynamodb-item', groupLabel: 'DynamoDB Item', explanation: 'Read one page of DynamoDB items.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      scanned: this.complete,
    });
    return StepList.startStep(scan).otherSteps(this.complete);
  }
}

/** Write, update, and remove a disposable item. */
export class ItemLifecycleFlow implements Flow<ItemLifecycleRequest> {
  private readonly start = new StartLifecycle();
  private readonly written = new Written();
  private readonly updated = new Updated();
  private readonly deleted = new Deleted();
  /** Keep the connection outside Flow state. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable lifecycle Flow identity. */
  getFlowType(): string { return 'DynamoDBTestItemLifecycleTypeScript'; }
  /** Register the put, update, and delete Steps. */
  getSteps(): StepList<ItemLifecycleRequest> {
    const put = newPutItemStep<ItemLifecycleRequest>({
      stepType: 'PutDynamoDBTestItem',
      annotations: { groupId: 'amazon-dynamodb-item', groupLabel: 'DynamoDB Item', explanation: 'Put a disposable item at the supplied test key.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => ({ tableName: input.tableName, item: { ...primaryKey(input), dex_example_status: { S: 'initial' } } }),
      written: this.written,
    });
    const update = newUpdateItemStep<UpdateItemInput>({
      stepType: 'UpdateDynamoDBTestItem',
      annotations: { groupId: 'amazon-dynamodb-item', groupLabel: 'DynamoDB Item', explanation: 'Set an absolute status on the disposable item.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.updated,
    });
    const remove = newDeleteItemStep<DeleteItemInput>({
      stepType: 'DeleteDynamoDBTestItem',
      annotations: { groupId: 'amazon-dynamodb-item', groupLabel: 'DynamoDB Item', explanation: 'Delete the disposable item by its original key.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.deleted,
    });
    return StepList.startStep(this.start).otherSteps(put, this.written, update, this.updated, remove, this.deleted);
  }
  /** Register the primary key used by the later writes. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [itemRequest] }; }
}

// dex:group group-id:amazon-dynamodb-item group-label:"DynamoDB Item"
// dex:explanation text:"Return the item values from this page."
class Scanned implements Step<QueryResult<ItemPage>> {
  readonly inputCodec = jsonCodec<QueryResult<ItemPage>>();
  getStepType(): string { return 'DynamoDBScanCompleted'; }
  execute(_context: Context, result: QueryResult<ItemPage>): StepDecision { return gracefulComplete(result.value); }
}

// dex:group group-id:amazon-dynamodb-item group-label:"DynamoDB Item"
// dex:explanation text:"Persist the primary key before writing the test item."
class StartLifecycle implements Step<ItemLifecycleRequest> {
  readonly inputCodec = jsonCodec<ItemLifecycleRequest>();
  getStepType(): string { return 'StartDynamoDBTestItemLifecycle'; }
  execute(context: Context, request: ItemLifecycleRequest): StepDecision {
    itemRequest.set(context, request);
    return goTo(new StepRef('PutDynamoDBTestItem'), request);
  }
}

// dex:group group-id:amazon-dynamodb-item group-label:"DynamoDB Item"
// dex:explanation text:"Set an absolute status on the disposable item."
class Written implements Step<MutationResult<ItemWriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<ItemWriteResult>>();
  getStepType(): string { return 'DynamoDBTestItemWritten'; }
  execute(context: Context): StepDecision {
    const request = itemRequest.get(context);
    return goTo(new StepRef('UpdateDynamoDBTestItem'), {
      tableName: request.tableName, key: primaryKey(request), attributes: { dex_example_status: { S: 'updated' } },
    });
  }
}

// dex:group group-id:amazon-dynamodb-item group-label:"DynamoDB Item"
// dex:explanation text:"Remove the disposable item by its original key."
class Updated implements Step<MutationResult<ItemWriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<ItemWriteResult>>();
  getStepType(): string { return 'DynamoDBTestItemUpdated'; }
  execute(context: Context): StepDecision {
    const request = itemRequest.get(context);
    return goTo(new StepRef('DeleteDynamoDBTestItem'), { tableName: request.tableName, key: primaryKey(request) });
  }
}

// dex:group group-id:amazon-dynamodb-item group-label:"DynamoDB Item"
// dex:explanation text:"Confirm deletion of the disposable item."
class Deleted implements Step<MutationResult<ItemWriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<ItemWriteResult>>();
  getStepType(): string { return 'DynamoDBTestItemDeleted'; }
  execute(_context: Context, result: MutationResult<ItemWriteResult>): StepDecision { return gracefulComplete(result.value); }
}
