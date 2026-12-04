// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { newQueryWorkItemsStep, type Connection, type Operations, type QueryWorkItemsInput, type WorkItemIDs } from '@superdurable/connector-microsoft-azure-devops';

/** Static Dex Web connection for the Azure DevOps example. */
export const ConnectionName = 'azure-devops';
const resultAttribute = new Attribute<WorkItemIDs>('azure-devops-work-item-ids', jsonCodec<WorkItemIDs>());

/** Run a flat WIQL SELECT and return the matching work item IDs in provider order. */
export class WorkItemQueryFlow implements Flow<QueryWorkItemsInput> {
  private readonly complete = new CompleteWorkItemQuery();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection<Pick<Operations, 'queryWorkItems'>>) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Azure DevOps connection name differs');
    this.read = newQueryWorkItemsStep<QueryWorkItemsInput>({
      stepType: 'CallQueryWorkItems',
      annotations: { groupId: 'provider', groupLabel: 'AzureDevOps', explanation: 'Run a flat WIQL SELECT and return the matching work item IDs in provider order.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => input, listed: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string { return 'AzureDevOpsWorkItemQuery'; }
  /** Register the provider and completion Steps. */ getSteps(): StepList<QueryWorkItemsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the work item IDs and complete the Flow."
class CompleteWorkItemQuery implements Step<QueryResult<WorkItemIDs>> {
  readonly inputCodec = jsonCodec<QueryResult<WorkItemIDs>>();
  getStepType(): string { return 'CompleteQueryWorkItems'; }
  execute(context: Context, result: QueryResult<WorkItemIDs>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
