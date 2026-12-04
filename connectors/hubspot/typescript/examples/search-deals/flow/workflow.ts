// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, StepRef, forceFail, goTo, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import { newCreateObjectStep, newDeleteObjectStep, newSearchObjectsStep, type Connection, type CRMObject, type CreateObjectInput, type DeletedObject, type ObjectPage, type SearchObjectsInput } from '@superdurable/connector-hubspot';

/** Static HubSpot connection selected in Dex Web. */
export const ConnectionName = 'hubspot-crm';
/** Persisted nonsecret search page. */
export const searchPage = new Attribute<ObjectPage>('hubspot-search-page', jsonCodec<ObjectPage>());

/** Search one bounded page of HubSpot deals. */
export class SearchDealsFlow implements Flow<SearchObjectsInput> {
  private readonly prepare = new PrepareSearchDeals();
  private readonly complete = new CompleteSearchDeals();
  /** Bind the static project connection. */ constructor(private readonly connection: Connection) {}
  /** Stable Flow identity. */ getFlowType(): string { return 'HubSpotSearchDealsFlow'; }
  /** Register the query and completion Steps. */
  getSteps(): StepList<SearchObjectsInput> {
    return StepList.startStep(this.prepare).otherSteps(
      newSearchObjectsStep({
        stepType: 'SearchHubSpotDeals',
        annotations: { groupId: 'hubspot-crm', groupLabel: 'HubSpot CRM', explanation: 'Search one bounded page of deals.' },
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => input,
        searched: this.complete,
      }),
      this.complete,
    );
  }
  /** Register persisted provider output. */ getPersistenceSchema(): PersistenceSchema { return { attributes: [searchPage] }; }
}

// dex:group group-id:hubspot-crm group-label:"HubSpot CRM"
// dex:explanation text:"Validate the deal search before invoking HubSpot."
/** Reject non-deal input before dispatch. */
export class PrepareSearchDeals implements Step<SearchObjectsInput> {
  /** Stable Step identity. */ getStepType(): string { return 'PrepareHubSpotSearchDeals'; }
  /** Start the provider query. */ execute(_context: Context, input: SearchObjectsInput): StepDecision {
    if (input.objectType !== 'deals') return forceFail('Expected a HubSpot deals search');
    return goTo(new StepRef('SearchHubSpotDeals'), input);
  }
}

// dex:group group-id:hubspot-crm group-label:"HubSpot CRM"
// dex:explanation text:"Persist the bounded deal page and complete the Flow."
/** Complete with the safe search page. */
export class CompleteSearchDeals implements Step<QueryResult<ObjectPage>> {
  /** Stable Step identity. */ getStepType(): string { return 'CompleteHubSpotSearchDeals'; }
  /** Persist the provider result. */ execute(context: Context, result: QueryResult<ObjectPage>): StepDecision {
    searchPage.set(context, result.value);
    return gracefulComplete(result.value);
  }
}

/** Create and then archive a disposable CRM record. */
export class CreateAndArchiveFlow implements Flow<CreateObjectInput> {
  private readonly complete = new CompleteArchive();
  /** Bind both operation-specific Steps to the static HubSpot connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable record lifecycle Flow identity. */
  getFlowType(): string { return 'HubSpotCreateAndArchiveTypeScript'; }
  /** Register create, archive, and completion in order. */
  getSteps(): StepList<CreateObjectInput> {
    const archive = newDeleteObjectStep<MutationResult<CRMObject>>({
      stepType: 'ArchiveHubSpotExampleRecord',
      annotations: { groupId: 'hubspot-lifecycle', groupLabel: 'HubSpot Record Lifecycle', explanation: 'Archive the record created by this Flow.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: result => ({ objectType: result.value.objectType, objectId: result.value.id }),
      deleted: this.complete,
    });
    return StepList.startStep(newCreateObjectStep<CreateObjectInput>({
      stepType: 'CreateHubSpotExampleRecord',
      annotations: { groupId: 'hubspot-lifecycle', groupLabel: 'HubSpot Record Lifecycle', explanation: 'Create a disposable CRM record.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: archive,
    })).otherSteps(archive, this.complete);
  }
  /** The Flow returns the archive result directly. */
  getPersistenceSchema(): PersistenceSchema { return {}; }
}

/** Return the archive result. */
// dex:group group-id:hubspot-lifecycle group-label:"HubSpot Record Lifecycle"
// dex:explanation text:"Return the provider identity of the archived record."
export class CompleteArchive implements Step<MutationResult<DeletedObject>> {
  /** Return the stable completion Step identity. */
  getStepType(): string { return 'CompleteHubSpotArchive'; }
  /** Complete the Flow with the archived record identity. */
  execute(_context: Context, result: MutationResult<DeletedObject>): StepDecision {
    return gracefulComplete(result.value);
  }
}
