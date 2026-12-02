// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newGetUserByIDStep,
  type GetUserByIDInput,
  type UserIdentity,
  newTrackEventStep,
  type TrackEventInput,
  type UserWriteResult,
  newSubscribeUserToListStep,
  type SubscribeUserToListInput,
  newUnsubscribeUserFromListStep,
  type UnsubscribeUserFromListInput,
  newUpsertUserStep,
  type UpsertUserInput,
  newDeleteUserStep,
  type DeleteUserInput,
} from '@superdurable/connector-iterable';

const ConnectionName = 'iterable';


/** Read a user by their stable Iterable ID. */
export class GetUserByIDFlow implements Flow<GetUserByIDInput> {
  private readonly completed = new GetUserByIDCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'IterableGetUserByIDTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetUserByIDInput> {
    const operation = newGetUserByIDStep<GetUserByIDInput>({
      stepType: 'IterableGetUserByID',
      annotations: { groupId: 'iterable', groupLabel: 'Iterable',
        explanation: 'Read a user by their stable Iterable ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:iterable group-label:"Iterable"
// dex:explanation text:"Return the found result."
class GetUserByIDCompleted implements Step<QueryResult<UserIdentity>> {
  readonly inputCodec = jsonCodec<QueryResult<UserIdentity>>();
  getStepType(): string { return 'IterableGetUserByIDCompleted'; }
  execute(_context: Context, result: QueryResult<UserIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Track a custom event for one user. */
export class TrackEventFlow implements Flow<TrackEventInput> {
  private readonly completed = new TrackEventCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'IterableTrackEventTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<TrackEventInput> {
    const operation = newTrackEventStep<TrackEventInput>({
      stepType: 'IterableTrackEvent',
      annotations: { groupId: 'iterable', groupLabel: 'Iterable',
        explanation: 'Track a custom event for one user.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      tracked: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:iterable group-label:"Iterable"
// dex:explanation text:"Return the tracked result."
class TrackEventCompleted implements Step<MutationResult<UserWriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<UserWriteResult>>();
  getStepType(): string { return 'IterableTrackEventCompleted'; }
  execute(_context: Context, result: MutationResult<UserWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Subscribe one user to a static list. */
export class SubscribeUserToListFlow implements Flow<SubscribeUserToListInput> {
  private readonly completed = new SubscribeUserToListCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'IterableSubscribeUserToListTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SubscribeUserToListInput> {
    const operation = newSubscribeUserToListStep<SubscribeUserToListInput>({
      stepType: 'IterableSubscribeUserToList',
      annotations: { groupId: 'iterable', groupLabel: 'Iterable',
        explanation: 'Subscribe one user to a static list.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      subscribed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:iterable group-label:"Iterable"
// dex:explanation text:"Return the subscribed result."
class SubscribeUserToListCompleted implements Step<MutationResult<UserWriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<UserWriteResult>>();
  getStepType(): string { return 'IterableSubscribeUserToListCompleted'; }
  execute(_context: Context, result: MutationResult<UserWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Remove one user from a static list. */
export class UnsubscribeUserFromListFlow implements Flow<UnsubscribeUserFromListInput> {
  private readonly completed = new UnsubscribeUserFromListCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'IterableUnsubscribeUserFromListTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UnsubscribeUserFromListInput> {
    const operation = newUnsubscribeUserFromListStep<UnsubscribeUserFromListInput>({
      stepType: 'IterableUnsubscribeUserFromList',
      annotations: { groupId: 'iterable', groupLabel: 'Iterable',
        explanation: 'Remove one user from a static list.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      unsubscribed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:iterable group-label:"Iterable"
// dex:explanation text:"Return the unsubscribed result."
class UnsubscribeUserFromListCompleted implements Step<MutationResult<UserWriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<UserWriteResult>>();
  getStepType(): string { return 'IterableUnsubscribeUserFromListCompleted'; }
  execute(_context: Context, result: MutationResult<UserWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create or update a profile by one identity. */
export class UpsertUserFlow implements Flow<UpsertUserInput> {
  private readonly completed = new UpsertUserCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'IterableUpsertUserTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpsertUserInput> {
    const operation = newUpsertUserStep<UpsertUserInput>({
      stepType: 'IterableUpsertUser',
      annotations: { groupId: 'iterable', groupLabel: 'Iterable',
        explanation: 'Create or update a profile by one identity.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:iterable group-label:"Iterable"
// dex:explanation text:"Return the updated result."
class UpsertUserCompleted implements Step<MutationResult<UserWriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<UserWriteResult>>();
  getStepType(): string { return 'IterableUpsertUserCompleted'; }
  execute(_context: Context, result: MutationResult<UserWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a user by one identity. */
export class DeleteUserFlow implements Flow<DeleteUserInput> {
  private readonly completed = new DeleteUserCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'IterableDeleteUserTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteUserInput> {
    const operation = newDeleteUserStep<DeleteUserInput>({
      stepType: 'IterableDeleteUser',
      annotations: { groupId: 'iterable', groupLabel: 'Iterable',
        explanation: 'Delete a user by one identity.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:iterable group-label:"Iterable"
// dex:explanation text:"Return the deleted result."
class DeleteUserCompleted implements Step<MutationResult<UserWriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<UserWriteResult>>();
  getStepType(): string { return 'IterableDeleteUserCompleted'; }
  execute(_context: Context, result: MutationResult<UserWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}
