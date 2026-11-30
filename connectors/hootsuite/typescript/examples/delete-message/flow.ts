// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import { newDeleteMessageStep, type Connection, type DeleteMessageInput, type DeletedMessage } from '@superdurable/connector-hootsuite';

/** Static Dex Web connection for the Hootsuite example. */
export const ConnectionName = 'hootsuite';
const resultAttribute = new Attribute<DeletedMessage>('hootsuite-delete-message-page', jsonCodec<DeletedMessage>());

/** Delete one outbound message by its Hootsuite ID. */
export class DeleteMessageFlow implements Flow<DeleteMessageInput> {
  private readonly complete = new CompleteDeleteMessage();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Hootsuite connection name differs');
    this.read = newDeleteMessageStep<DeleteMessageInput>({
      stepType: 'CallDeleteMessage',
      annotations: { groupId: 'provider', groupLabel: 'Hootsuite', explanation: 'Delete one outbound message by its Hootsuite ID.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => input, deleted: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string { return 'HootsuiteDeleteMessageTypeScript'; }
  /** Register the provider and completion Steps. */ getSteps(): StepList<DeleteMessageInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the message result and complete the Flow."
class CompleteDeleteMessage implements Step<MutationResult<DeletedMessage>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedMessage>>();
  getStepType(): string { return 'CompleteDeleteMessage'; }
  execute(context: Context, result: MutationResult<DeletedMessage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
