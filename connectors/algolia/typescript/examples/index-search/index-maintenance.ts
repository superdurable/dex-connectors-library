// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, StepRef, forceFail, goTo, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newDeleteObjectStep, newGetObjectStep, newListIndicesStep, newPartialUpdateObjectStep,
  type Connection, type IndexPage, type ListIndicesInput, type ObjectInput, type ObjectRecord,
  type SavedObject,
} from '@superdurable/connector-algolia';

const ConnectionName = 'algolia';
/** A disposable record and the new display name to set before deletion. */
export interface RecordMaintenanceRequest { indexName: string; objectID: string; name: string }

const maintenanceRequest = new Attribute('algolia-maintenance-request', jsonCodec<RecordMaintenanceRequest>());

/** List one page of indices through the static Algolia connection. */
export class IndexListingFlow implements Flow<ListIndicesInput> {
  private readonly complete = new CompleteIndexListing();
  /** Keep the named connection outside Flow state. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable index listing Flow identity. */
  getFlowType(): string { return 'AlgoliaIndexListing'; }
  /** Register the index listing and completion Steps. */
  getSteps(): StepList<ListIndicesInput> {
    const listIndices = newListIndicesStep<ListIndicesInput>({
      stepType: 'ListAlgoliaExampleIndices',
      annotations: { groupId: 'algolia', groupLabel: 'Algolia', explanation: 'List a page of Algolia indices.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: request => request,
      listed: this.complete,
    });
    return StepList.startStep(listIndices).otherSteps(this.complete);
  }
}

/** Look up, update, and then queue deletion of a disposable record. */
export class RecordMaintenanceFlow implements Flow<RecordMaintenanceRequest> {
  private readonly start = new StartMaintenance();
  private readonly found = new RecordFound();
  private readonly updated = new UpdateQueued();
  private readonly complete = new DeletionQueued();
  /** Keep the named connection outside Flow state. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable maintenance Flow identity. */
  getFlowType(): string { return 'AlgoliaTestRecordMaintenance'; }
  /** Register the lookup, update, and deletion paths. */
  getSteps(): StepList<RecordMaintenanceRequest> {
    const getRecord = newGetObjectStep<ObjectInput>({
      stepType: 'GetAlgoliaExampleRecord',
      annotations: { groupId: 'algolia', groupLabel: 'Algolia', explanation: 'Confirm the disposable record exists before requesting an update.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: request => request,
      found: this.found,
    });
    const update = newPartialUpdateObjectStep<RecordMaintenanceRequest>({
      stepType: 'UpdateAlgoliaExampleRecord',
      annotations: { groupId: 'algolia', groupLabel: 'Algolia', explanation: 'Set absolute attributes on the disposable record.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: request => ({ indexName: request.indexName, objectID: request.objectID, attributes: { name: request.name } }),
      updated: this.updated,
    });
    const deleteRecord = newDeleteObjectStep<ObjectInput>({
      stepType: 'DeleteAlgoliaExampleRecord',
      annotations: { groupId: 'algolia', groupLabel: 'Algolia', explanation: 'Request deletion of the same disposable record.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: request => request,
      deleted: this.complete,
    });
    return StepList.startStep(this.start).otherSteps(getRecord, this.found, update, this.updated, deleteRecord, this.complete);
  }
  /** Register the original record target and attributes. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [maintenanceRequest] }; }
}

// dex:group group-id:algolia group-label:"Algolia"
// dex:explanation text:"Return the page of index names and counts."
class CompleteIndexListing implements Step<QueryResult<IndexPage>> {
  readonly inputCodec = jsonCodec<QueryResult<IndexPage>>();
  getStepType(): string { return 'CompleteAlgoliaIndexListing'; }
  execute(_context: Context, result: QueryResult<IndexPage>): StepDecision { return gracefulComplete(result.value); }
}

// dex:group group-id:algolia group-label:"Algolia"
// dex:explanation text:"Save the disposable record target and look up the record by ID."
class StartMaintenance implements Step<RecordMaintenanceRequest> {
  readonly inputCodec = jsonCodec<RecordMaintenanceRequest>();
  getStepType(): string { return 'StartAlgoliaExampleRecordMaintenance'; }
  execute(context: Context, request: RecordMaintenanceRequest): StepDecision {
    maintenanceRequest.set(context, request);
    return goTo(new StepRef('GetAlgoliaExampleRecord'), { indexName: request.indexName, objectID: request.objectID });
  }
}

// dex:group group-id:algolia group-label:"Algolia"
// dex:explanation text:"Pass the requested absolute attributes to the update Step after lookup."
class RecordFound implements Step<QueryResult<ObjectRecord>> {
  readonly inputCodec = jsonCodec<QueryResult<ObjectRecord>>();
  getStepType(): string { return 'AlgoliaExampleRecordFound'; }
  execute(context: Context, result: QueryResult<ObjectRecord>): StepDecision {
    const request = maintenanceRequest.get(context);
    if (!request) return forceFail('record maintenance request is missing');
    return goTo(new StepRef('UpdateAlgoliaExampleRecord'), { ...request, objectID: result.value.objectID });
  }
}

// dex:group group-id:algolia group-label:"Algolia"
// dex:explanation text:"Queue removal of the disposable record after Algolia accepts the update."
class UpdateQueued implements Step<MutationResult<SavedObject>> {
  readonly inputCodec = jsonCodec<MutationResult<SavedObject>>();
  getStepType(): string { return 'AlgoliaExampleRecordUpdateQueued'; }
  execute(context: Context, result: MutationResult<SavedObject>): StepDecision {
    const request = maintenanceRequest.get(context);
    if (!request) return forceFail('record maintenance request is missing');
    return goTo(new StepRef('DeleteAlgoliaExampleRecord'), { indexName: request.indexName, objectID: result.value.objectID });
  }
}

// dex:group group-id:algolia group-label:"Algolia"
// dex:explanation text:"Return the accepted deletion task and record ID."
class DeletionQueued implements Step<MutationResult<SavedObject>> {
  readonly inputCodec = jsonCodec<MutationResult<SavedObject>>();
  getStepType(): string { return 'CompleteAlgoliaExampleRecordMaintenance'; }
  execute(_context: Context, result: MutationResult<SavedObject>): StepDecision { return gracefulComplete(result.value); }
}
