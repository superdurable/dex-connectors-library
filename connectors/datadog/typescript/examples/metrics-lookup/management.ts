// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newCreateMonitorStep,
  type CreateMonitorInput,
  type Monitor,
  newGetMonitorStep,
  type GetMonitorInput,
  newUpdateMonitorStep,
  type UpdateMonitorInput,
  newDeleteMonitorStep,
  type DeleteMonitorInput,
  type DeletedMonitor,
} from '@superdurable/connector-datadog';

const ConnectionName = 'datadog';


/** Create one metric alert monitor and return its metadata. */
export class CreateMonitorFlow implements Flow<CreateMonitorInput> {
  private readonly completed = new CreateMonitorCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DatadogCreateMonitorTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateMonitorInput> {
    const operation = newCreateMonitorStep<CreateMonitorInput>({
      stepType: 'DatadogCreateMonitor',
      annotations: { groupId: 'datadog-monitors', groupLabel: 'Datadog Monitors',
        explanation: 'Create one metric alert monitor and return its metadata.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:datadog-monitors group-label:"Datadog Monitors"
// dex:explanation text:"Return the created result."
class CreateMonitorCompleted implements Step<MutationResult<Monitor>> {
  readonly inputCodec = jsonCodec<MutationResult<Monitor>>();
  getStepType(): string { return 'DatadogCreateMonitorCompleted'; }
  execute(_context: Context, result: MutationResult<Monitor>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one monitor by its numeric ID. */
export class GetMonitorFlow implements Flow<GetMonitorInput> {
  private readonly completed = new GetMonitorCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DatadogGetMonitorTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetMonitorInput> {
    const operation = newGetMonitorStep<GetMonitorInput>({
      stepType: 'DatadogGetMonitor',
      annotations: { groupId: 'datadog-monitors', groupLabel: 'Datadog Monitors',
        explanation: 'Read one monitor by its numeric ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:datadog-monitors group-label:"Datadog Monitors"
// dex:explanation text:"Return the found result."
class GetMonitorCompleted implements Step<QueryResult<Monitor>> {
  readonly inputCodec = jsonCodec<QueryResult<Monitor>>();
  getStepType(): string { return 'DatadogGetMonitorCompleted'; }
  execute(_context: Context, result: QueryResult<Monitor>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set the supplied fields on one monitor. */
export class UpdateMonitorFlow implements Flow<UpdateMonitorInput> {
  private readonly completed = new UpdateMonitorCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DatadogUpdateMonitorTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateMonitorInput> {
    const operation = newUpdateMonitorStep<UpdateMonitorInput>({
      stepType: 'DatadogUpdateMonitor',
      annotations: { groupId: 'datadog-monitors', groupLabel: 'Datadog Monitors',
        explanation: 'Set the supplied fields on one monitor.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:datadog-monitors group-label:"Datadog Monitors"
// dex:explanation text:"Return the updated result."
class UpdateMonitorCompleted implements Step<MutationResult<Monitor>> {
  readonly inputCodec = jsonCodec<MutationResult<Monitor>>();
  getStepType(): string { return 'DatadogUpdateMonitorCompleted'; }
  execute(_context: Context, result: MutationResult<Monitor>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete the specified monitor and confirm its identity. */
export class DeleteMonitorFlow implements Flow<DeleteMonitorInput> {
  private readonly completed = new DeleteMonitorCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DatadogDeleteMonitorTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteMonitorInput> {
    const operation = newDeleteMonitorStep<DeleteMonitorInput>({
      stepType: 'DatadogDeleteMonitor',
      annotations: { groupId: 'datadog-monitors', groupLabel: 'Datadog Monitors',
        explanation: 'Delete the specified monitor and confirm its identity.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:datadog-monitors group-label:"Datadog Monitors"
// dex:explanation text:"Return the deleted result."
class DeleteMonitorCompleted implements Step<MutationResult<DeletedMonitor>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedMonitor>>();
  getStepType(): string { return 'DatadogDeleteMonitorCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedMonitor>): StepDecision {
    return gracefulComplete(result.value);
  }
}
