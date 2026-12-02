// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newQueryChartStep,
  type QueryChartInput,
  type ChartResult,
  newGetActiveUserCountsStep,
  type ActiveUserCountsInput,
  type ActiveUserCounts,
  newGetUserActivityStep,
  type GetUserActivityInput,
  type UserActivity,
  newTrackEventStep,
  type TrackEventInput,
  type TrackedEvent,
  newIdentifyUserStep,
  type IdentifyUserInput,
  type IdentifiedUser,
  newUnsetUserPropertyStep,
  type UnsetUserPropertyInput,
} from '@superdurable/connector-amplitude';

const ConnectionName = 'amplitude';


/** Read one saved chart by its ID. */
export class QueryChartFlow implements Flow<QueryChartInput> {
  private readonly completed = new QueryChartCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmplitudeQueryChartTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<QueryChartInput> {
    const operation = newQueryChartStep<QueryChartInput>({
      stepType: 'AmplitudeQueryChart',
      annotations: { groupId: 'amplitude', groupLabel: 'Amplitude',
        explanation: 'Read one saved chart by its ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amplitude group-label:"Amplitude"
// dex:explanation text:"Return the found result."
class QueryChartCompleted implements Step<QueryResult<ChartResult>> {
  readonly inputCodec = jsonCodec<QueryResult<ChartResult>>();
  getStepType(): string { return 'AmplitudeQueryChartCompleted'; }
  execute(_context: Context, result: QueryResult<ChartResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read active or new user counts by date. */
export class GetActiveUserCountsFlow implements Flow<ActiveUserCountsInput> {
  private readonly completed = new GetActiveUserCountsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmplitudeGetActiveUserCountsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ActiveUserCountsInput> {
    const operation = newGetActiveUserCountsStep<ActiveUserCountsInput>({
      stepType: 'AmplitudeGetActiveUserCounts',
      annotations: { groupId: 'amplitude', groupLabel: 'Amplitude',
        explanation: 'Read active or new user counts by date.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      counted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amplitude group-label:"Amplitude"
// dex:explanation text:"Return the counted result."
class GetActiveUserCountsCompleted implements Step<QueryResult<ActiveUserCounts>> {
  readonly inputCodec = jsonCodec<QueryResult<ActiveUserCounts>>();
  getStepType(): string { return 'AmplitudeGetActiveUserCountsCompleted'; }
  execute(_context: Context, result: QueryResult<ActiveUserCounts>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one page of user activity. */
export class GetUserActivityFlow implements Flow<GetUserActivityInput> {
  private readonly completed = new GetUserActivityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmplitudeGetUserActivityTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetUserActivityInput> {
    const operation = newGetUserActivityStep<GetUserActivityInput>({
      stepType: 'AmplitudeGetUserActivity',
      annotations: { groupId: 'amplitude', groupLabel: 'Amplitude',
        explanation: 'Read one page of user activity.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amplitude group-label:"Amplitude"
// dex:explanation text:"Return the found result."
class GetUserActivityCompleted implements Step<QueryResult<UserActivity>> {
  readonly inputCodec = jsonCodec<QueryResult<UserActivity>>();
  getStepType(): string { return 'AmplitudeGetUserActivityCompleted'; }
  execute(_context: Context, result: QueryResult<UserActivity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Upload one event with a stable insert ID. */
export class TrackEventFlow implements Flow<TrackEventInput> {
  private readonly completed = new TrackEventCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmplitudeTrackEventTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<TrackEventInput> {
    const operation = newTrackEventStep<TrackEventInput>({
      stepType: 'AmplitudeTrackEvent',
      annotations: { groupId: 'amplitude', groupLabel: 'Amplitude',
        explanation: 'Upload one event with a stable insert ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      tracked: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amplitude group-label:"Amplitude"
// dex:explanation text:"Return the tracked result."
class TrackEventCompleted implements Step<MutationResult<TrackedEvent>> {
  readonly inputCodec = jsonCodec<MutationResult<TrackedEvent>>();
  getStepType(): string { return 'AmplitudeTrackEventCompleted'; }
  execute(_context: Context, result: MutationResult<TrackedEvent>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace one string user property. */
export class IdentifyUserFlow implements Flow<IdentifyUserInput> {
  private readonly completed = new IdentifyUserCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmplitudeIdentifyUserTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<IdentifyUserInput> {
    const operation = newIdentifyUserStep<IdentifyUserInput>({
      stepType: 'AmplitudeIdentifyUser',
      annotations: { groupId: 'amplitude', groupLabel: 'Amplitude',
        explanation: 'Replace one string user property.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      identified: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amplitude group-label:"Amplitude"
// dex:explanation text:"Return the identified result."
class IdentifyUserCompleted implements Step<MutationResult<IdentifiedUser>> {
  readonly inputCodec = jsonCodec<MutationResult<IdentifiedUser>>();
  getStepType(): string { return 'AmplitudeIdentifyUserCompleted'; }
  execute(_context: Context, result: MutationResult<IdentifiedUser>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Remove one user property from future events. */
export class UnsetUserPropertyFlow implements Flow<UnsetUserPropertyInput> {
  private readonly completed = new UnsetUserPropertyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmplitudeUnsetUserPropertyTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UnsetUserPropertyInput> {
    const operation = newUnsetUserPropertyStep<UnsetUserPropertyInput>({
      stepType: 'AmplitudeUnsetUserProperty',
      annotations: { groupId: 'amplitude', groupLabel: 'Amplitude',
        explanation: 'Remove one user property from future events.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      unset: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amplitude group-label:"Amplitude"
// dex:explanation text:"Return the unset result."
class UnsetUserPropertyCompleted implements Step<MutationResult<IdentifiedUser>> {
  readonly inputCodec = jsonCodec<MutationResult<IdentifiedUser>>();
  getStepType(): string { return 'AmplitudeUnsetUserPropertyCompleted'; }
  execute(_context: Context, result: MutationResult<IdentifiedUser>): StepDecision {
    return gracefulComplete(result.value);
  }
}
