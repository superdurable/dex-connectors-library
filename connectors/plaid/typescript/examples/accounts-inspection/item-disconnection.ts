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
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  newRemoveItemStep,
  type Connection,
  type ItemRemoval,
  type RemoveItemInput,
} from '@superdurable/connector-plaid';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'plaid';
const itemAttribute = new Attribute<ItemRemoval>(
  'plaid-item-disconnection',
  jsonCodec<ItemRemoval>(),
);

/** Disconnect the linked Plaid Item through its typed Step. */
export class ItemDisconnectionFlow implements Flow<RemoveItemInput> {
  private readonly complete = new CompleteItemDisconnection();
  private readonly operation;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('Plaid connection name differs');
    this.operation = newRemoveItemStep<RemoveItemInput>({
      stepType: 'CallRemoveItem',
      annotations: {
        groupId: 'provider',
        groupLabel: 'Plaid',
        explanation: 'Disconnect the linked Plaid Item.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      removed: new StepRef('CompletePlaidRemoveItem'),
    });
  }

  /** Return the stable example Flow identity. */ getFlowType(): string {
    return 'PlaidItemDisconnectionTypeScript';
  }
  /** Register the provider and completion Steps. */
  getSteps(): StepList<RemoveItemInput> {
    return StepList.startStep(this.operation).otherSteps(this.complete);
  }
  /** Persist the Item result result. */
  getPersistenceSchema(): PersistenceSchema {
    return { attributes: [itemAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the Item result and complete the Flow."
class CompleteItemDisconnection implements Step<MutationResult<ItemRemoval>> {
  /** Return the stable Step identity. */ getStepType(): string {
    return 'CompletePlaidRemoveItem';
  }
  /** Persist and return the Item result. */
  execute(context: Context, result: MutationResult<ItemRemoval>): StepDecision {
    itemAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
