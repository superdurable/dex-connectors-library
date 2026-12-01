// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newCreateSourceStep, newDeleteSourceStep, newListSourcesStep, newUpdateSourceStep,
  type Connection, type DeleteSourceInput, type DeletedSource, type ListSourcesInput,
  type SourcePage, type SourceProfile, type UpdateSourceInput,
} from '@superdurable/connector-twilio-segment';

const ConnectionName = 'segment';

/** New disabled test Source and its display name. */
export interface SourceLifecycleRequest { slug: string; metadataId: string; name: string }

const sourceRequest = new Attribute('segment-test-source-request', jsonCodec<SourceLifecycleRequest>());

/** Read a page of public Source identities. */
export class SourceListingFlow implements Flow<ListSourcesInput> {
  private readonly complete = new Listed();
  /** Keep the connection outside Flow state. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable listing Flow identity. */
  getFlowType(): string { return 'SegmentSourceListing'; }
  /** Register the listing and its completion Step. */
  getSteps(): StepList<ListSourcesInput> {
    const list = newListSourcesStep<ListSourcesInput>({
      stepType: 'ListSegmentExampleSources',
      annotations: { groupId: 'segment-source', groupLabel: 'Segment Source', explanation: 'Read one page of Source identities.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.complete,
    });
    return StepList.startStep(list).otherSteps(this.complete);
  }
}

/** Create, rename, and remove a disposable Source. */
export class SourceLifecycleFlow implements Flow<SourceLifecycleRequest> {
  private readonly start = new StartLifecycle();
  private readonly created = new Created();
  private readonly updated = new Updated();
  private readonly deleted = new Deleted();
  /** Keep the connection outside Flow state. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable lifecycle Flow identity. */
  getFlowType(): string { return 'SegmentTestSourceLifecycle'; }
  /** Register the create, update, and delete Steps. */
  getSteps(): StepList<SourceLifecycleRequest> {
    const create = newCreateSourceStep<SourceLifecycleRequest>({
      stepType: 'CreateSegmentTestSource',
      annotations: { groupId: 'segment-source', groupLabel: 'Segment Source', explanation: 'Create a disabled test Source for the supplied catalog ID.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => ({ slug: input.slug, metadataId: input.metadataId, enabled: false }),
      created: this.created,
    });
    const update = newUpdateSourceStep<UpdateSourceInput>({
      stepType: 'UpdateSegmentTestSource',
      annotations: { groupId: 'segment-source', groupLabel: 'Segment Source', explanation: 'Set the display name on the newly created Source.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.updated,
    });
    const remove = newDeleteSourceStep<DeleteSourceInput>({
      stepType: 'DeleteSegmentTestSource',
      annotations: { groupId: 'segment-source', groupLabel: 'Segment Source', explanation: 'Delete the disposable Source by ID.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.deleted,
    });
    return StepList.startStep(this.start).otherSteps(create, this.created, update, this.updated, remove, this.deleted);
  }
  /** Register the request used to rename the Source after creation. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [sourceRequest] }; }
}

// dex:group group-id:segment-source group-label:"Segment Source"
// dex:explanation text:"Return the public Source identities on this page."
class Listed implements Step<QueryResult<SourcePage>> {
  readonly inputCodec = jsonCodec<QueryResult<SourcePage>>();
  getStepType(): string { return 'ListSegmentSourcesCompleted'; }
  execute(_context: Context, result: QueryResult<SourcePage>): StepDecision { return gracefulComplete(result.value); }
}

// dex:group group-id:segment-source group-label:"Segment Source"
// dex:explanation text:"Persist the display name and begin creating a disabled test Source."
class StartLifecycle implements Step<SourceLifecycleRequest> {
  readonly inputCodec = jsonCodec<SourceLifecycleRequest>();
  getStepType(): string { return 'StartSegmentTestSourceLifecycle'; }
  execute(context: Context, request: SourceLifecycleRequest): StepDecision {
    sourceRequest.set(context, request);
    return goTo(new StepRef('CreateSegmentTestSource'), request);
  }
}

// dex:group group-id:segment-source group-label:"Segment Source"
// dex:explanation text:"Rename the newly created Source by its provider ID."
class Created implements Step<MutationResult<SourceProfile>> {
  readonly inputCodec = jsonCodec<MutationResult<SourceProfile>>();
  getStepType(): string { return 'SegmentTestSourceCreated'; }
  execute(context: Context, result: MutationResult<SourceProfile>): StepDecision {
    return goTo(new StepRef('UpdateSegmentTestSource'), { sourceId: result.value.id, name: sourceRequest.get(context).name });
  }
}

// dex:group group-id:segment-source group-label:"Segment Source"
// dex:explanation text:"Remove the same test Source after its display name is changed."
class Updated implements Step<MutationResult<SourceProfile>> {
  readonly inputCodec = jsonCodec<MutationResult<SourceProfile>>();
  getStepType(): string { return 'SegmentTestSourceUpdated'; }
  execute(_context: Context, result: MutationResult<SourceProfile>): StepDecision {
    return goTo(new StepRef('DeleteSegmentTestSource'), { sourceId: result.value.id });
  }
}

// dex:group group-id:segment-source group-label:"Segment Source"
// dex:explanation text:"Return the ID of the test Source that was removed."
class Deleted implements Step<MutationResult<DeletedSource>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedSource>>();
  getStepType(): string { return 'SegmentTestSourceDeleted'; }
  execute(_context: Context, result: MutationResult<DeletedSource>): StepDecision { return gracefulComplete(result.value); }
}
