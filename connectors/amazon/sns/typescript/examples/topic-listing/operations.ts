// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newCreateTopicStep,
  newDeleteTopicStep,
  newGetSubscriptionAttributesStep,
  newGetTopicAttributesStep,
  newListSubscriptionsByTopicStep,
  newListSubscriptionsStep,
  newPublishMessageStep,
  newSetSubscriptionAttributeStep,
  newSetTopicAttributeStep,
  newSubscribeEndpointStep,
  newUnsubscribeEndpointStep,
  type Connection,
  type CreateTopicInput,
  type ListSubscriptionsByTopicInput,
  type ListSubscriptionsInput,
  type PublishMessageInput,
  type PublishedMessage,
  type SetSubscriptionAttributeInput,
  type SetTopicAttributeInput,
  type SubscribeEndpointInput,
  type SubscriptionARNInput,
  type SubscriptionAttributes,
  type SubscriptionIdentity,
  type SubscriptionPage,
  type TopicARNInput,
  type TopicAttributes,
  type TopicIdentity,
} from '@superdurable/connector-amazon-sns';

const ConnectionName = 'amazon-sns';


/** Create or return a standard SNS topic with the supplied name. */
export class CreateTopicFlow implements Flow<CreateTopicInput> {
  private readonly completed = new CreateTopicCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSNSCreateTopicTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateTopicInput> {
    const operation = newCreateTopicStep<CreateTopicInput>({
      stepType: 'AmazonSNSCreateTopic',
      annotations: { groupId: 'amazon-sns', groupLabel: 'Amazon SNS',
        explanation: "Create or return a standard SNS topic with the supplied name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sns group-label:"Amazon SNS"
// dex:explanation text:"Return the created result."
class CreateTopicCompleted implements Step<MutationResult<TopicIdentity>> {
  getStepType(): string { return 'AmazonSNSCreateTopicCompleted'; }
  execute(_context: Context, result: MutationResult<TopicIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a topic and its subscriptions by ARN. Repeated deletion succeeds. */
export class DeleteTopicFlow implements Flow<TopicARNInput> {
  private readonly completed = new DeleteTopicCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSNSDeleteTopicTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<TopicARNInput> {
    const operation = newDeleteTopicStep<TopicARNInput>({
      stepType: 'AmazonSNSDeleteTopic',
      annotations: { groupId: 'amazon-sns', groupLabel: 'Amazon SNS',
        explanation: "Delete a topic and its subscriptions by ARN. Repeated deletion succeeds." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sns group-label:"Amazon SNS"
// dex:explanation text:"Return the deleted result."
class DeleteTopicCompleted implements Step<MutationResult<TopicIdentity>> {
  getStepType(): string { return 'AmazonSNSDeleteTopicCompleted'; }
  execute(_context: Context, result: MutationResult<TopicIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace one SNS topic attribute with an absolute value. */
export class SetTopicAttributeFlow implements Flow<SetTopicAttributeInput> {
  private readonly completed = new SetTopicAttributeCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSNSSetTopicAttributeTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SetTopicAttributeInput> {
    const operation = newSetTopicAttributeStep<SetTopicAttributeInput>({
      stepType: 'AmazonSNSSetTopicAttribute',
      annotations: { groupId: 'amazon-sns', groupLabel: 'Amazon SNS',
        explanation: "Replace one SNS topic attribute with an absolute value." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sns group-label:"Amazon SNS"
// dex:explanation text:"Return the updated result."
class SetTopicAttributeCompleted implements Step<MutationResult<TopicIdentity>> {
  getStepType(): string { return 'AmazonSNSSetTopicAttributeCompleted'; }
  execute(_context: Context, result: MutationResult<TopicIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one topic's non-secret SNS settings. */
export class GetTopicAttributesFlow implements Flow<TopicARNInput> {
  private readonly completed = new GetTopicAttributesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSNSGetTopicAttributesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<TopicARNInput> {
    const operation = newGetTopicAttributesStep<TopicARNInput>({
      stepType: 'AmazonSNSGetTopicAttributes',
      annotations: { groupId: 'amazon-sns', groupLabel: 'Amazon SNS',
        explanation: "Read one topic's non-secret SNS settings." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sns group-label:"Amazon SNS"
// dex:explanation text:"Return the found result."
class GetTopicAttributesCompleted implements Step<QueryResult<TopicAttributes>> {
  getStepType(): string { return 'AmazonSNSGetTopicAttributesCompleted'; }
  execute(_context: Context, result: QueryResult<TopicAttributes>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Publish one UTF-8 message to a topic. Duplicate delivery is possible after an unknown outcome. */
export class PublishMessageFlow implements Flow<PublishMessageInput> {
  private readonly completed = new PublishMessageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSNSPublishMessageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PublishMessageInput> {
    const operation = newPublishMessageStep<PublishMessageInput>({
      stepType: 'AmazonSNSPublishMessage',
      annotations: { groupId: 'amazon-sns', groupLabel: 'Amazon SNS',
        explanation: "Publish one UTF-8 message to a topic. Duplicate delivery is possible after an unknown outcome." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      published: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sns group-label:"Amazon SNS"
// dex:explanation text:"Return the published result."
class PublishMessageCompleted implements Step<MutationResult<PublishedMessage>> {
  getStepType(): string { return 'AmazonSNSPublishMessageCompleted'; }
  execute(_context: Context, result: MutationResult<PublishedMessage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Subscribe one HTTPS, email, SQS, or Lambda endpoint to a topic with bounded possible requests. */
export class SubscribeEndpointFlow implements Flow<SubscribeEndpointInput> {
  private readonly completed = new SubscribeEndpointCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSNSSubscribeEndpointTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SubscribeEndpointInput> {
    const operation = newSubscribeEndpointStep<SubscribeEndpointInput>({
      stepType: 'AmazonSNSSubscribeEndpoint',
      annotations: { groupId: 'amazon-sns', groupLabel: 'Amazon SNS',
        explanation: "Subscribe one HTTPS, email, SQS, or Lambda endpoint to a topic with bounded possible requests." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      subscribed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sns group-label:"Amazon SNS"
// dex:explanation text:"Return the subscribed result."
class SubscribeEndpointCompleted implements Step<MutationResult<SubscriptionIdentity>> {
  getStepType(): string { return 'AmazonSNSSubscribeEndpointCompleted'; }
  execute(_context: Context, result: MutationResult<SubscriptionIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of subscriptions for a topic. */
export class ListSubscriptionsByTopicFlow implements Flow<ListSubscriptionsByTopicInput> {
  private readonly completed = new ListSubscriptionsByTopicCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSNSListSubscriptionsByTopicTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListSubscriptionsByTopicInput> {
    const operation = newListSubscriptionsByTopicStep<ListSubscriptionsByTopicInput>({
      stepType: 'AmazonSNSListSubscriptionsByTopic',
      annotations: { groupId: 'amazon-sns', groupLabel: 'Amazon SNS',
        explanation: "List one page of subscriptions for a topic." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      page: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sns group-label:"Amazon SNS"
// dex:explanation text:"Return the page result."
class ListSubscriptionsByTopicCompleted implements Step<QueryResult<SubscriptionPage>> {
  getStepType(): string { return 'AmazonSNSListSubscriptionsByTopicCompleted'; }
  execute(_context: Context, result: QueryResult<SubscriptionPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of account subscriptions. */
export class ListSubscriptionsFlow implements Flow<ListSubscriptionsInput> {
  private readonly completed = new ListSubscriptionsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSNSListSubscriptionsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListSubscriptionsInput> {
    const operation = newListSubscriptionsStep<ListSubscriptionsInput>({
      stepType: 'AmazonSNSListSubscriptions',
      annotations: { groupId: 'amazon-sns', groupLabel: 'Amazon SNS',
        explanation: "List one page of account subscriptions." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      page: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sns group-label:"Amazon SNS"
// dex:explanation text:"Return the page result."
class ListSubscriptionsCompleted implements Step<QueryResult<SubscriptionPage>> {
  getStepType(): string { return 'AmazonSNSListSubscriptionsCompleted'; }
  execute(_context: Context, result: QueryResult<SubscriptionPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read non-secret SNS subscription attributes. */
export class GetSubscriptionAttributesFlow implements Flow<SubscriptionARNInput> {
  private readonly completed = new GetSubscriptionAttributesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSNSGetSubscriptionAttributesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SubscriptionARNInput> {
    const operation = newGetSubscriptionAttributesStep<SubscriptionARNInput>({
      stepType: 'AmazonSNSGetSubscriptionAttributes',
      annotations: { groupId: 'amazon-sns', groupLabel: 'Amazon SNS',
        explanation: "Read non-secret SNS subscription attributes." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sns group-label:"Amazon SNS"
// dex:explanation text:"Return the found result."
class GetSubscriptionAttributesCompleted implements Step<QueryResult<SubscriptionAttributes>> {
  getStepType(): string { return 'AmazonSNSGetSubscriptionAttributesCompleted'; }
  execute(_context: Context, result: QueryResult<SubscriptionAttributes>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace one subscription delivery or filter attribute. */
export class SetSubscriptionAttributeFlow implements Flow<SetSubscriptionAttributeInput> {
  private readonly completed = new SetSubscriptionAttributeCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSNSSetSubscriptionAttributeTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SetSubscriptionAttributeInput> {
    const operation = newSetSubscriptionAttributeStep<SetSubscriptionAttributeInput>({
      stepType: 'AmazonSNSSetSubscriptionAttribute',
      annotations: { groupId: 'amazon-sns', groupLabel: 'Amazon SNS',
        explanation: "Replace one subscription delivery or filter attribute." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sns group-label:"Amazon SNS"
// dex:explanation text:"Return the updated result."
class SetSubscriptionAttributeCompleted implements Step<MutationResult<SubscriptionIdentity>> {
  getStepType(): string { return 'AmazonSNSSetSubscriptionAttributeCompleted'; }
  execute(_context: Context, result: MutationResult<SubscriptionIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a subscription. An absent subscription counts as success. */
export class UnsubscribeEndpointFlow implements Flow<SubscriptionARNInput> {
  private readonly completed = new UnsubscribeEndpointCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSNSUnsubscribeEndpointTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SubscriptionARNInput> {
    const operation = newUnsubscribeEndpointStep<SubscriptionARNInput>({
      stepType: 'AmazonSNSUnsubscribeEndpoint',
      annotations: { groupId: 'amazon-sns', groupLabel: 'Amazon SNS',
        explanation: "Delete a subscription. An absent subscription counts as success." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      unsubscribed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-sns group-label:"Amazon SNS"
// dex:explanation text:"Return the unsubscribed result."
class UnsubscribeEndpointCompleted implements Step<MutationResult<SubscriptionIdentity>> {
  getStepType(): string { return 'AmazonSNSUnsubscribeEndpointCompleted'; }
  execute(_context: Context, result: MutationResult<SubscriptionIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}
