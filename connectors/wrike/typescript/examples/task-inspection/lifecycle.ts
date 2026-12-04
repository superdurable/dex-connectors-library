// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newCreateTaskStep, newDeleteTaskStep, newListTasksStep, newUpdateTaskStep,
  type Connection, type DeleteTaskInput, type ListTasksInput,
  type TaskPage, type TaskStatus, type UpdateTaskInput,
} from '@superdurable/connector-wrike';

const ConnectionName = 'wrike';

/** A test folder, initial title, and replacement title. */
export interface TaskLifecycleRequest { folderId: string; title: string; updatedTitle: string }

const taskRequest = new Attribute('wrike-test-task-request', jsonCodec<TaskLifecycleRequest>());

/** Read a page of public Task identities. */
export class TaskListingFlow implements Flow<ListTasksInput> {
  private readonly complete = new Listed();
  /** Keep the connection outside Flow state. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable listing Flow identity. */
  getFlowType(): string { return 'WrikeTaskListing'; }
  /** Register the listing and its completion Step. */
  getSteps(): StepList<ListTasksInput> {
    const list = newListTasksStep<ListTasksInput>({
      stepType: 'ListWrikeExampleTasks',
      annotations: { groupId: 'wrike-task', groupLabel: 'Wrike Task', explanation: 'Read one page of Task identities.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.complete,
    });
    return StepList.startStep(list).otherSteps(this.complete);
  }
}

/** Create, rename, and remove a disposable Task. */
export class TaskLifecycleFlow implements Flow<TaskLifecycleRequest> {
  private readonly start = new StartLifecycle();
  private readonly created = new Created();
  private readonly updated = new Updated();
  private readonly deleted = new Deleted();
  /** Keep the connection outside Flow state. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable lifecycle Flow identity. */
  getFlowType(): string { return 'WrikeTestTaskLifecycle'; }
  /** Register the create, update, and delete Steps. */
  getSteps(): StepList<TaskLifecycleRequest> {
    const create = newCreateTaskStep<TaskLifecycleRequest>({
      stepType: 'CreateWrikeTestTask',
      annotations: { groupId: 'wrike-task', groupLabel: 'Wrike Task', explanation: 'Create a disposable task in the supplied test folder.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => ({ folderId: input.folderId, title: input.title }),
      created: this.created,
    });
    const update = newUpdateTaskStep<UpdateTaskInput>({
      stepType: 'UpdateWrikeTestTask',
      annotations: { groupId: 'wrike-task', groupLabel: 'Wrike Task', explanation: 'Set the title on the newly created Task.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.updated,
    });
    const remove = newDeleteTaskStep<DeleteTaskInput>({
      stepType: 'DeleteWrikeTestTask',
      annotations: { groupId: 'wrike-task', groupLabel: 'Wrike Task', explanation: 'Delete the disposable Task by ID.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.deleted,
    });
    return StepList.startStep(this.start).otherSteps(create, this.created, update, this.updated, remove, this.deleted);
  }
  /** Register the request used to rename the Task after creation. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [taskRequest] }; }
}

// dex:group group-id:wrike-task group-label:"Wrike Task"
// dex:explanation text:"Return the public Task identities on this page."
class Listed implements Step<QueryResult<TaskPage>> {
  readonly inputCodec = jsonCodec<QueryResult<TaskPage>>();
  getStepType(): string { return 'ListWrikeTasksCompleted'; }
  execute(_context: Context, result: QueryResult<TaskPage>): StepDecision { return gracefulComplete(result.value); }
}

// dex:group group-id:wrike-task group-label:"Wrike Task"
// dex:explanation text:"Persist the title and begin creating a disposable test task."
class StartLifecycle implements Step<TaskLifecycleRequest> {
  readonly inputCodec = jsonCodec<TaskLifecycleRequest>();
  getStepType(): string { return 'StartWrikeTestTaskLifecycle'; }
  execute(context: Context, request: TaskLifecycleRequest): StepDecision {
    taskRequest.set(context, request);
    return goTo(new StepRef('CreateWrikeTestTask'), request);
  }
}

// dex:group group-id:wrike-task group-label:"Wrike Task"
// dex:explanation text:"Rename the newly created Task by its provider ID."
class Created implements Step<MutationResult<TaskStatus>> {
  readonly inputCodec = jsonCodec<MutationResult<TaskStatus>>();
  getStepType(): string { return 'WrikeTestTaskCreated'; }
  execute(context: Context, result: MutationResult<TaskStatus>): StepDecision {
    return goTo(new StepRef('UpdateWrikeTestTask'), { taskId: result.value.id, title: taskRequest.get(context).updatedTitle });
  }
}

// dex:group group-id:wrike-task group-label:"Wrike Task"
// dex:explanation text:"Remove the same test Task after its title is changed."
class Updated implements Step<MutationResult<TaskStatus>> {
  readonly inputCodec = jsonCodec<MutationResult<TaskStatus>>();
  getStepType(): string { return 'WrikeTestTaskUpdated'; }
  execute(_context: Context, result: MutationResult<TaskStatus>): StepDecision {
    return goTo(new StepRef('DeleteWrikeTestTask'), { taskId: result.value.id });
  }
}

// dex:group group-id:wrike-task group-label:"Wrike Task"
// dex:explanation text:"Return the ID of the test Task that was removed."
class Deleted implements Step<MutationResult<TaskStatus>> {
  readonly inputCodec = jsonCodec<MutationResult<TaskStatus>>();
  getStepType(): string { return 'WrikeTestTaskDeleted'; }
  execute(_context: Context, result: MutationResult<TaskStatus>): StepDecision { return gracefulComplete(result.value); }
}
