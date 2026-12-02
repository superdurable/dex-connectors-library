// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newSendMessageStep,
  type SendMessageInput,
  type SentMessage,
  newListQueuesStep,
  type ListQueuesInput,
  type QueuePage,
  newCreateQueueStep,
  type CreateQueueInput,
  type QueueIdentity,
  newGetQueueURLStep,
  type QueueNameInput,
  newGetQueueAttributesStep,
  type QueueURLInput,
  type QueueAttributes,
  newSetQueueAttributeStep,
  type SetQueueAttributeInput,
  newDeleteQueueStep,
} from '@superdurable/connector-amazon-sqs';

const ConnectionName = 'amazon-sqs-orders';


/** Send one message to an Amazon SQS queue. */
export class SendMessageFlow implements Flow<SendMessageInput> {
  private readonly completed = new SendMessageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSQSSendMessageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SendMessageInput> {
    const operation = newSendMessageStep<SendMessageInput>({
      stepType: 'AmazonSQSSendMessage',
      annotations: { groupId: 'amazon-sqs', groupLabel: 'Amazon SQS',
        explanation: 'Send one message to an Amazon SQS queue.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sqs group-label:"Amazon SQS"
// dex:explanation text:"Return the sent result."
class SendMessageCompleted implements Step<MutationResult<SentMessage>> {
  readonly inputCodec = jsonCodec<MutationResult<SentMessage>>();
  getStepType(): string { return 'AmazonSQSSendMessageCompleted'; }
  execute(_context: Context, result: MutationResult<SentMessage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one bounded page of Amazon SQS queues. */
export class ListQueuesFlow implements Flow<ListQueuesInput> {
  private readonly completed = new ListQueuesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSQSListQueuesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListQueuesInput> {
    const operation = newListQueuesStep<ListQueuesInput>({
      stepType: 'AmazonSQSListQueues',
      annotations: { groupId: 'amazon-sqs', groupLabel: 'Amazon SQS',
        explanation: 'List one bounded page of Amazon SQS queues.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      page: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sqs group-label:"Amazon SQS"
// dex:explanation text:"Return the page result."
class ListQueuesCompleted implements Step<QueryResult<QueuePage>> {
  readonly inputCodec = jsonCodec<QueryResult<QueuePage>>();
  getStepType(): string { return 'AmazonSQSListQueuesCompleted'; }
  execute(_context: Context, result: QueryResult<QueuePage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create an Amazon SQS queue with explicit settings. */
export class CreateQueueFlow implements Flow<CreateQueueInput> {
  private readonly completed = new CreateQueueCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSQSCreateQueueTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateQueueInput> {
    const operation = newCreateQueueStep<CreateQueueInput>({
      stepType: 'AmazonSQSCreateQueue',
      annotations: { groupId: 'amazon-sqs', groupLabel: 'Amazon SQS',
        explanation: 'Create an Amazon SQS queue with explicit settings.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sqs group-label:"Amazon SQS"
// dex:explanation text:"Return the created result."
class CreateQueueCompleted implements Step<MutationResult<QueueIdentity>> {
  readonly inputCodec = jsonCodec<MutationResult<QueueIdentity>>();
  getStepType(): string { return 'AmazonSQSCreateQueueCompleted'; }
  execute(_context: Context, result: MutationResult<QueueIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Resolve an Amazon SQS queue name to its URL. */
export class GetQueueURLFlow implements Flow<QueueNameInput> {
  private readonly completed = new GetQueueURLCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSQSGetQueueURLTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<QueueNameInput> {
    const operation = newGetQueueURLStep<QueueNameInput>({
      stepType: 'AmazonSQSGetQueueURL',
      annotations: { groupId: 'amazon-sqs', groupLabel: 'Amazon SQS',
        explanation: 'Resolve an Amazon SQS queue name to its URL.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sqs group-label:"Amazon SQS"
// dex:explanation text:"Return the found result."
class GetQueueURLCompleted implements Step<QueryResult<QueueIdentity>> {
  readonly inputCodec = jsonCodec<QueryResult<QueueIdentity>>();
  getStepType(): string { return 'AmazonSQSGetQueueURLCompleted'; }
  execute(_context: Context, result: QueryResult<QueueIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read settings from an Amazon SQS queue. */
export class GetQueueAttributesFlow implements Flow<QueueURLInput> {
  private readonly completed = new GetQueueAttributesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSQSGetQueueAttributesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<QueueURLInput> {
    const operation = newGetQueueAttributesStep<QueueURLInput>({
      stepType: 'AmazonSQSGetQueueAttributes',
      annotations: { groupId: 'amazon-sqs', groupLabel: 'Amazon SQS',
        explanation: 'Read settings from an Amazon SQS queue.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sqs group-label:"Amazon SQS"
// dex:explanation text:"Return the found result."
class GetQueueAttributesCompleted implements Step<QueryResult<QueueAttributes>> {
  readonly inputCodec = jsonCodec<QueryResult<QueueAttributes>>();
  getStepType(): string { return 'AmazonSQSGetQueueAttributesCompleted'; }
  execute(_context: Context, result: QueryResult<QueueAttributes>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace one setting on an Amazon SQS queue. */
export class SetQueueAttributeFlow implements Flow<SetQueueAttributeInput> {
  private readonly completed = new SetQueueAttributeCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSQSSetQueueAttributeTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SetQueueAttributeInput> {
    const operation = newSetQueueAttributeStep<SetQueueAttributeInput>({
      stepType: 'AmazonSQSSetQueueAttribute',
      annotations: { groupId: 'amazon-sqs', groupLabel: 'Amazon SQS',
        explanation: 'Replace one setting on an Amazon SQS queue.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sqs group-label:"Amazon SQS"
// dex:explanation text:"Return the updated result."
class SetQueueAttributeCompleted implements Step<MutationResult<QueueIdentity>> {
  readonly inputCodec = jsonCodec<MutationResult<QueueIdentity>>();
  getStepType(): string { return 'AmazonSQSSetQueueAttributeCompleted'; }
  execute(_context: Context, result: MutationResult<QueueIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete an Amazon SQS queue and its messages. */
export class DeleteQueueFlow implements Flow<QueueURLInput> {
  private readonly completed = new DeleteQueueCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSQSDeleteQueueTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<QueueURLInput> {
    const operation = newDeleteQueueStep<QueueURLInput>({
      stepType: 'AmazonSQSDeleteQueue',
      annotations: { groupId: 'amazon-sqs', groupLabel: 'Amazon SQS',
        explanation: 'Delete an Amazon SQS queue and its messages.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sqs group-label:"Amazon SQS"
// dex:explanation text:"Return the deleted result."
class DeleteQueueCompleted implements Step<MutationResult<QueueIdentity>> {
  readonly inputCodec = jsonCodec<MutationResult<QueueIdentity>>();
  getStepType(): string { return 'AmazonSQSDeleteQueueCompleted'; }
  execute(_context: Context, result: MutationResult<QueueIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}
