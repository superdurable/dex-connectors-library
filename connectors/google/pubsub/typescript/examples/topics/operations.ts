// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { jsonCodec, StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newAcknowledgeMessagesStep,
  newCreateSubscriptionStep,
  newCreateTopicStep,
  newDeleteSubscriptionStep,
  newDeleteTopicStep,
  newGetSubscriptionStep,
  newGetTopicStep,
  newListSubscriptionsStep,
  newPublishMessageStep,
  newPullMessagesStep,
  newUpdateSubscriptionLabelsStep,
  newUpdateTopicLabelsStep,
  type AcknowledgeMessagesInput,
  type AcknowledgedMessages,
  type Connection,
  type CreateSubscriptionInput,
  type CreateTopicInput,
  type DeleteSubscriptionInput,
  type DeleteTopicInput,
  type DeletedSubscription,
  type DeletedTopic,
  type GetSubscriptionInput,
  type GetTopicInput,
  type ListSubscriptionsInput,
  type PublishMessageInput,
  type PublishedMessage,
  type PullMessagesInput,
  type PulledMessages,
  type Subscription,
  type SubscriptionsPage,
  type Topic,
  type UpdateSubscriptionLabelsInput,
  type UpdateTopicLabelsInput,
} from '@superdurable/connector-google-pubsub';

const ConnectionName = 'google-pubsub';


/** Publish one text message to a topic. */
export class PublishMessageFlow implements Flow<PublishMessageInput> {
  private readonly completed = new PublishMessageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GooglePubSubPublishMessageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PublishMessageInput> {
    const operation = newPublishMessageStep<PublishMessageInput>({
      stepType: 'GooglePubSubPublishMessage',
      annotations: { groupId: 'google-pubsub', groupLabel: 'Pub/Sub',
        explanation: "Publish one text message to a topic." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      published: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-pubsub group-label:"Pub/Sub"
// dex:explanation text:"Return the published result."
class PublishMessageCompleted implements Step<MutationResult<PublishedMessage>> {
  readonly inputCodec = jsonCodec<MutationResult<PublishedMessage>>();
  getStepType(): string { return 'GooglePubSubPublishMessageCompleted'; }
  execute(_context: Context, result: MutationResult<PublishedMessage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Pull a bounded batch of messages from a subscription. */
export class PullMessagesFlow implements Flow<PullMessagesInput> {
  private readonly completed = new PullMessagesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GooglePubSubPullMessagesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PullMessagesInput> {
    const operation = newPullMessagesStep<PullMessagesInput>({
      stepType: 'GooglePubSubPullMessages',
      annotations: { groupId: 'google-pubsub', groupLabel: 'Pub/Sub',
        explanation: "Pull a bounded batch of messages from a subscription." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      pulled: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-pubsub group-label:"Pub/Sub"
// dex:explanation text:"Return the pulled result."
class PullMessagesCompleted implements Step<QueryResult<PulledMessages>> {
  readonly inputCodec = jsonCodec<QueryResult<PulledMessages>>();
  getStepType(): string { return 'GooglePubSubPullMessagesCompleted'; }
  execute(_context: Context, result: QueryResult<PulledMessages>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Acknowledge a bounded set of pulled messages. */
export class AcknowledgeMessagesFlow implements Flow<AcknowledgeMessagesInput> {
  private readonly completed = new AcknowledgeMessagesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GooglePubSubAcknowledgeMessagesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<AcknowledgeMessagesInput> {
    const operation = newAcknowledgeMessagesStep<AcknowledgeMessagesInput>({
      stepType: 'GooglePubSubAcknowledgeMessages',
      annotations: { groupId: 'google-pubsub', groupLabel: 'Pub/Sub',
        explanation: "Acknowledge a bounded set of pulled messages." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      acknowledged: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-pubsub group-label:"Pub/Sub"
// dex:explanation text:"Return the acknowledged result."
class AcknowledgeMessagesCompleted implements Step<MutationResult<AcknowledgedMessages>> {
  readonly inputCodec = jsonCodec<MutationResult<AcknowledgedMessages>>();
  getStepType(): string { return 'GooglePubSubAcknowledgeMessagesCompleted'; }
  execute(_context: Context, result: MutationResult<AcknowledgedMessages>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of subscriptions in a Google Cloud project. */
export class ListSubscriptionsFlow implements Flow<ListSubscriptionsInput> {
  private readonly completed = new ListSubscriptionsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GooglePubSubListSubscriptionsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListSubscriptionsInput> {
    const operation = newListSubscriptionsStep<ListSubscriptionsInput>({
      stepType: 'GooglePubSubListSubscriptions',
      annotations: { groupId: 'google-pubsub', groupLabel: 'Pub/Sub',
        explanation: "List one page of subscriptions in a Google Cloud project." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-pubsub group-label:"Pub/Sub"
// dex:explanation text:"Return the listed result."
class ListSubscriptionsCompleted implements Step<QueryResult<SubscriptionsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<SubscriptionsPage>>();
  getStepType(): string { return 'GooglePubSubListSubscriptionsCompleted'; }
  execute(_context: Context, result: QueryResult<SubscriptionsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one subscription configuration. */
export class GetSubscriptionFlow implements Flow<GetSubscriptionInput> {
  private readonly completed = new GetSubscriptionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GooglePubSubGetSubscriptionTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetSubscriptionInput> {
    const operation = newGetSubscriptionStep<GetSubscriptionInput>({
      stepType: 'GooglePubSubGetSubscription',
      annotations: { groupId: 'google-pubsub', groupLabel: 'Pub/Sub',
        explanation: "Read one subscription configuration." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-pubsub group-label:"Pub/Sub"
// dex:explanation text:"Return the found result."
class GetSubscriptionCompleted implements Step<QueryResult<Subscription>> {
  readonly inputCodec = jsonCodec<QueryResult<Subscription>>();
  getStepType(): string { return 'GooglePubSubGetSubscriptionCompleted'; }
  execute(_context: Context, result: QueryResult<Subscription>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a pull subscription at a stable resource name. */
export class CreateSubscriptionFlow implements Flow<CreateSubscriptionInput> {
  private readonly completed = new CreateSubscriptionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GooglePubSubCreateSubscriptionTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateSubscriptionInput> {
    const operation = newCreateSubscriptionStep<CreateSubscriptionInput>({
      stepType: 'GooglePubSubCreateSubscription',
      annotations: { groupId: 'google-pubsub', groupLabel: 'Pub/Sub',
        explanation: "Create a pull subscription at a stable resource name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-pubsub group-label:"Pub/Sub"
// dex:explanation text:"Return the created result."
class CreateSubscriptionCompleted implements Step<MutationResult<Subscription>> {
  readonly inputCodec = jsonCodec<MutationResult<Subscription>>();
  getStepType(): string { return 'GooglePubSubCreateSubscriptionCompleted'; }
  execute(_context: Context, result: MutationResult<Subscription>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace all labels on a subscription. */
export class UpdateSubscriptionLabelsFlow implements Flow<UpdateSubscriptionLabelsInput> {
  private readonly completed = new UpdateSubscriptionLabelsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GooglePubSubUpdateSubscriptionLabelsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateSubscriptionLabelsInput> {
    const operation = newUpdateSubscriptionLabelsStep<UpdateSubscriptionLabelsInput>({
      stepType: 'GooglePubSubUpdateSubscriptionLabels',
      annotations: { groupId: 'google-pubsub', groupLabel: 'Pub/Sub',
        explanation: "Replace all labels on a subscription." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-pubsub group-label:"Pub/Sub"
// dex:explanation text:"Return the provider result."
class UpdateSubscriptionLabelsCompleted implements Step<MutationResult<Subscription>> {
  readonly inputCodec = jsonCodec<MutationResult<Subscription>>();
  getStepType(): string { return 'GooglePubSubUpdateSubscriptionLabelsCompleted'; }
  execute(_context: Context, result: MutationResult<Subscription>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a subscription by its full resource name. */
export class DeleteSubscriptionFlow implements Flow<DeleteSubscriptionInput> {
  private readonly completed = new DeleteSubscriptionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GooglePubSubDeleteSubscriptionTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteSubscriptionInput> {
    const operation = newDeleteSubscriptionStep<DeleteSubscriptionInput>({
      stepType: 'GooglePubSubDeleteSubscription',
      annotations: { groupId: 'google-pubsub', groupLabel: 'Pub/Sub',
        explanation: "Delete a subscription by its full resource name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-pubsub group-label:"Pub/Sub"
// dex:explanation text:"Return the deleted result."
class DeleteSubscriptionCompleted implements Step<MutationResult<DeletedSubscription>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedSubscription>>();
  getStepType(): string { return 'GooglePubSubDeleteSubscriptionCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedSubscription>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a Pub/Sub topic by its full resource name. */
export class GetTopicFlow implements Flow<GetTopicInput> {
  private readonly completed = new GetTopicCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GooglePubSubGetTopicTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetTopicInput> {
    const operation = newGetTopicStep<GetTopicInput>({
      stepType: 'GooglePubSubGetTopic',
      annotations: { groupId: 'google-pubsub', groupLabel: 'Pub/Sub',
        explanation: "Read a Pub/Sub topic by its full resource name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-pubsub group-label:"Pub/Sub"
// dex:explanation text:"Return the found result."
class GetTopicCompleted implements Step<QueryResult<Topic>> {
  readonly inputCodec = jsonCodec<QueryResult<Topic>>();
  getStepType(): string { return 'GooglePubSubGetTopicCompleted'; }
  execute(_context: Context, result: QueryResult<Topic>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a topic at a caller-chosen stable resource name. */
export class CreateTopicFlow implements Flow<CreateTopicInput> {
  private readonly completed = new CreateTopicCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GooglePubSubCreateTopicTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateTopicInput> {
    const operation = newCreateTopicStep<CreateTopicInput>({
      stepType: 'GooglePubSubCreateTopic',
      annotations: { groupId: 'google-pubsub', groupLabel: 'Pub/Sub',
        explanation: "Create a topic at a caller-chosen stable resource name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-pubsub group-label:"Pub/Sub"
// dex:explanation text:"Return the created result."
class CreateTopicCompleted implements Step<MutationResult<Topic>> {
  readonly inputCodec = jsonCodec<MutationResult<Topic>>();
  getStepType(): string { return 'GooglePubSubCreateTopicCompleted'; }
  execute(_context: Context, result: MutationResult<Topic>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a topic's labels absolutely with a Pub/Sub update mask. */
export class UpdateTopicLabelsFlow implements Flow<UpdateTopicLabelsInput> {
  private readonly completed = new UpdateTopicLabelsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GooglePubSubUpdateTopicLabelsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateTopicLabelsInput> {
    const operation = newUpdateTopicLabelsStep<UpdateTopicLabelsInput>({
      stepType: 'GooglePubSubUpdateTopicLabels',
      annotations: { groupId: 'google-pubsub', groupLabel: 'Pub/Sub',
        explanation: "Replace a topic's labels absolutely with a Pub/Sub update mask." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-pubsub group-label:"Pub/Sub"
// dex:explanation text:"Return the provider result."
class UpdateTopicLabelsCompleted implements Step<MutationResult<Topic>> {
  readonly inputCodec = jsonCodec<MutationResult<Topic>>();
  getStepType(): string { return 'GooglePubSubUpdateTopicLabelsCompleted'; }
  execute(_context: Context, result: MutationResult<Topic>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a topic by its full resource name. */
export class DeleteTopicFlow implements Flow<DeleteTopicInput> {
  private readonly completed = new DeleteTopicCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GooglePubSubDeleteTopicTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteTopicInput> {
    const operation = newDeleteTopicStep<DeleteTopicInput>({
      stepType: 'GooglePubSubDeleteTopic',
      annotations: { groupId: 'google-pubsub', groupLabel: 'Pub/Sub',
        explanation: "Delete a topic by its full resource name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-pubsub group-label:"Pub/Sub"
// dex:explanation text:"Return the deleted result."
class DeleteTopicCompleted implements Step<MutationResult<DeletedTopic>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedTopic>>();
  getStepType(): string { return 'GooglePubSubDeleteTopicCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedTopic>): StepDecision {
    return gracefulComplete(result.value);
  }
}
