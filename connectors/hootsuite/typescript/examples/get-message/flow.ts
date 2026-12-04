// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { newGetMessageStep, type Connection, type GetMessageInput, type OutboundMessage } from '@superdurable/connector-hootsuite';

/** Static Dex Web connection for the Hootsuite example. */
export const ConnectionName = 'hootsuite';
const resultAttribute = new Attribute<OutboundMessage>('hootsuite-get-message-page', jsonCodec<OutboundMessage>());

/** Read one outbound message by its Hootsuite ID. */
export class GetMessageFlow implements Flow<GetMessageInput> {
  private readonly complete = new CompleteGetMessage();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Hootsuite connection name differs');
    this.read = newGetMessageStep<GetMessageInput>({
      stepType: 'CallGetMessage',
      annotations: { groupId: 'provider', groupLabel: 'Hootsuite', explanation: 'Read one outbound message by its Hootsuite ID.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => input, found: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string { return 'HootsuiteGetMessageTypeScript'; }
  /** Register the provider and completion Steps. */ getSteps(): StepList<GetMessageInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the message result and complete the Flow."
class CompleteGetMessage implements Step<QueryResult<OutboundMessage>> {
  readonly inputCodec = jsonCodec<QueryResult<OutboundMessage>>();
  getStepType(): string { return 'CompleteGetMessage'; }
  execute(context: Context, result: QueryResult<OutboundMessage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
