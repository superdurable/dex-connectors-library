// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute,
  StepList,
  StepRef,
  gracefulComplete,
  jsonCodec,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetItemStep,
  type Connection,
  type ItemSummary,
  type GetItemInput,
} from '@superdurable/connector-plaid';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'plaid';
const itemAttribute = new Attribute<ItemSummary>(
  'plaid-item-inspection',
  jsonCodec<ItemSummary>(),
);

/** Read the linked Plaid Item and its enabled products through its typed Step. */
export class ItemInspectionFlow implements Flow<GetItemInput> {
  private readonly complete = new CompleteItemInspection();
  private readonly operation;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('Plaid connection name differs');
    this.operation = newGetItemStep<GetItemInput>({
      stepType: 'CallGetItem',
      annotations: {
        groupId: 'provider',
        groupLabel: 'Plaid',
        explanation: 'Read the linked Plaid Item and its enabled products.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('CompletePlaidGetItem'),
    });
  }

  /** Return the stable example Flow identity. */ getFlowType(): string {
    return 'PlaidItemInspectionTypeScript';
  }
  /** Register the provider and completion Steps. */
  getSteps(): StepList<GetItemInput> {
    return StepList.startStep(this.operation).otherSteps(this.complete);
  }
  /** Persist the Item result result. */
  getPersistenceSchema(): PersistenceSchema {
    return { attributes: [itemAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the Item result and complete the Flow."
class CompleteItemInspection implements Step<QueryResult<ItemSummary>> {
  /** Return the stable Step identity. */ getStepType(): string {
    return 'CompletePlaidGetItem';
  }
  /** Persist and return the Item result. */
  execute(context: Context, result: QueryResult<ItemSummary>): StepDecision {
    itemAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
