// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec,
  type Context, type Flow, type PersistenceSchema, type Step, type StepDecision,
} from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  newPublishMessageStep, type Connection, type PublishedMessage,
} from '@superdurable/connector-rabbitmq';

/** Route one UTF-8 payload in the selected virtual host. */
export interface PublishRequest {
  /** Exact RabbitMQ virtual host. */ virtualHost: string;
  /** Exchange name, or empty for the default exchange. */ exchange: string;
  /** Binding key, or the queue name for the default exchange. */ routingKey: string;
  /** UTF-8 text of up to one MiB. */ payload: string;
}

/** Static Dex Web connection for this example. */
export const ConnectionName = 'rabbitmq';
const publicationAttribute = new Attribute<PublishedMessage>('rabbitmq-published-message', jsonCodec<PublishedMessage>());

/** Publish a UTF-8 payload and persist the routing confirmation. */
export class PublishMessageFlow implements Flow<PublishRequest> {
  private readonly start = new StartPublication();
  private readonly complete = new CompletePublishMessage();
  private readonly publish;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('RabbitMQ connection name differs');
    this.publish = newPublishMessageStep<PublishRequest>({
      stepType: 'CallPublishMessage',
      annotations: { groupId: 'provider', groupLabel: 'RabbitMQ', explanation: 'Publish one UTF-8 message to the exchange.' },
      connection, connectionName: ConnectionName,
      maxSends: 2,
      mapToOperationInput: input => input,
      published: new StepRef('CompleteRabbitMQPublish'),
    });
  }

  /** Return the stable example Flow identity. */ getFlowType(): string { return 'RabbitMQPublishMessageTypeScript'; }
  /** Register the provider and completion Steps. */
  getSteps(): StepList<PublishRequest> {
    return StepList.startStep(this.start).otherSteps(this.publish, this.complete);
  }
  /** Persist the routing confirmation. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [publicationAttribute] }; }
}

// dex:group group-id:provider group-label:"RabbitMQ"
// dex:explanation text:"Select the exchange, routing key, and message."
class StartPublication implements Step<PublishRequest> {
  readonly inputCodec = jsonCodec<PublishRequest>();
  getStepType(): string { return 'StartRabbitMQPublish'; }
  execute(_context: Context, request: PublishRequest): StepDecision {
    return goTo(new StepRef('CallPublishMessage'), request);
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the routing confirmation and complete the Flow."
class CompletePublishMessage implements Step<MutationResult<PublishedMessage>> {
  /** Return the stable Step identity. */ getStepType(): string { return 'CompleteRabbitMQPublish'; }
  /** Persist and return the current routing confirmation. */
  execute(context: Context, result: MutationResult<PublishedMessage>): StepDecision {
    publicationAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
