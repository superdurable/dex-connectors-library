// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newSetKeyStep,
  type SetKeyInput,
  type KeyWrite,
  newDeleteKeyStep,
  type DeleteKeyInput,
  type KeyDeletion,
  newListKeysStep,
  type ListKeysInput,
  type KeyList,
  newGetListLengthStep,
  type GetListLengthInput,
  type ListLength,
  newGetInfoStep,
  type GetInfoInput,
  type DatabaseInfo,
  newPushListItemStep,
  type PushListItemInput,
  type ListPush,
  newPublishMessageStep,
  type PublishMessageInput,
  type MessagePublication,
} from '@superdurable/connector-upstash-redis';

const ConnectionName = 'upstash-redis';


/** Replace a Redis string with an optional absolute expiration. */
export class SetKeyFlow implements Flow<SetKeyInput> {
  private readonly completed = new SetKeyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UpstashRedisSetKeyTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SetKeyInput> {
    const operation = newSetKeyStep<SetKeyInput>({
      stepType: 'UpstashRedisSetKey',
      annotations: { groupId: 'upstash-redis', groupLabel: 'Upstash Redis',
        explanation: 'Replace a Redis string with an optional absolute expiration.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      set: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:upstash-redis group-label:"Upstash Redis"
// dex:explanation text:"Return the set result."
class SetKeyCompleted implements Step<MutationResult<KeyWrite>> {
  readonly inputCodec = jsonCodec<MutationResult<KeyWrite>>();
  getStepType(): string { return 'UpstashRedisSetKeyCompleted'; }
  execute(_context: Context, result: MutationResult<KeyWrite>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Remove a Redis key and report whether it existed. */
export class DeleteKeyFlow implements Flow<DeleteKeyInput> {
  private readonly completed = new DeleteKeyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UpstashRedisDeleteKeyTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteKeyInput> {
    const operation = newDeleteKeyStep<DeleteKeyInput>({
      stepType: 'UpstashRedisDeleteKey',
      annotations: { groupId: 'upstash-redis', groupLabel: 'Upstash Redis',
        explanation: 'Remove a Redis key and report whether it existed.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:upstash-redis group-label:"Upstash Redis"
// dex:explanation text:"Return the deleted result."
class DeleteKeyCompleted implements Step<MutationResult<KeyDeletion>> {
  readonly inputCodec = jsonCodec<MutationResult<KeyDeletion>>();
  getStepType(): string { return 'UpstashRedisDeleteKeyCompleted'; }
  execute(_context: Context, result: MutationResult<KeyDeletion>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List Redis keys matching a glob pattern. */
export class ListKeysFlow implements Flow<ListKeysInput> {
  private readonly completed = new ListKeysCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UpstashRedisListKeysTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListKeysInput> {
    const operation = newListKeysStep<ListKeysInput>({
      stepType: 'UpstashRedisListKeys',
      annotations: { groupId: 'upstash-redis', groupLabel: 'Upstash Redis',
        explanation: 'List Redis keys matching a glob pattern.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:upstash-redis group-label:"Upstash Redis"
// dex:explanation text:"Return the listed result."
class ListKeysCompleted implements Step<QueryResult<KeyList>> {
  readonly inputCodec = jsonCodec<QueryResult<KeyList>>();
  getStepType(): string { return 'UpstashRedisListKeysCompleted'; }
  execute(_context: Context, result: QueryResult<KeyList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read the number of elements in a Redis list. */
export class GetListLengthFlow implements Flow<GetListLengthInput> {
  private readonly completed = new GetListLengthCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UpstashRedisGetListLengthTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetListLengthInput> {
    const operation = newGetListLengthStep<GetListLengthInput>({
      stepType: 'UpstashRedisGetListLength',
      annotations: { groupId: 'upstash-redis', groupLabel: 'Upstash Redis',
        explanation: 'Read the number of elements in a Redis list.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:upstash-redis group-label:"Upstash Redis"
// dex:explanation text:"Return the found result."
class GetListLengthCompleted implements Step<QueryResult<ListLength>> {
  readonly inputCodec = jsonCodec<QueryResult<ListLength>>();
  getStepType(): string { return 'UpstashRedisGetListLengthCompleted'; }
  execute(_context: Context, result: QueryResult<ListLength>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read the Redis INFO report. */
export class GetInfoFlow implements Flow<GetInfoInput> {
  private readonly completed = new GetInfoCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UpstashRedisGetInfoTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetInfoInput> {
    const operation = newGetInfoStep<GetInfoInput>({
      stepType: 'UpstashRedisGetInfo',
      annotations: { groupId: 'upstash-redis', groupLabel: 'Upstash Redis',
        explanation: 'Read the Redis INFO report.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:upstash-redis group-label:"Upstash Redis"
// dex:explanation text:"Return the found result."
class GetInfoCompleted implements Step<QueryResult<DatabaseInfo>> {
  readonly inputCodec = jsonCodec<QueryResult<DatabaseInfo>>();
  getStepType(): string { return 'UpstashRedisGetInfoCompleted'; }
  execute(_context: Context, result: QueryResult<DatabaseInfo>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Push a string onto one end of a Redis list. */
export class PushListItemFlow implements Flow<PushListItemInput> {
  private readonly completed = new PushListItemCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UpstashRedisPushListItemTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PushListItemInput> {
    const operation = newPushListItemStep<PushListItemInput>({
      stepType: 'UpstashRedisPushListItem',
      annotations: { groupId: 'upstash-redis', groupLabel: 'Upstash Redis',
        explanation: 'Push a string onto one end of a Redis list.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      pushed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:upstash-redis group-label:"Upstash Redis"
// dex:explanation text:"Return the pushed result."
class PushListItemCompleted implements Step<MutationResult<ListPush>> {
  readonly inputCodec = jsonCodec<MutationResult<ListPush>>();
  getStepType(): string { return 'UpstashRedisPushListItemCompleted'; }
  execute(_context: Context, result: MutationResult<ListPush>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Publish a Redis message and return the subscriber count. */
export class PublishMessageFlow implements Flow<PublishMessageInput> {
  private readonly completed = new PublishMessageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UpstashRedisPublishMessageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PublishMessageInput> {
    const operation = newPublishMessageStep<PublishMessageInput>({
      stepType: 'UpstashRedisPublishMessage',
      annotations: { groupId: 'upstash-redis', groupLabel: 'Upstash Redis',
        explanation: 'Publish a Redis message and return the subscriber count.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      published: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:upstash-redis group-label:"Upstash Redis"
// dex:explanation text:"Return the published result."
class PublishMessageCompleted implements Step<MutationResult<MessagePublication>> {
  readonly inputCodec = jsonCodec<MutationResult<MessagePublication>>();
  getStepType(): string { return 'UpstashRedisPublishMessageCompleted'; }
  execute(_context: Context, result: MutationResult<MessagePublication>): StepDecision {
    return gracefulComplete(result.value);
  }
}
