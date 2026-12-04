// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newListTasksStep,
  type ListTasksInput,
  type TaskPage,
  newCreateTaskStep,
  type CreateTaskInput,
  type TaskSummary,
  newUpdateTaskStep,
  type UpdateTaskInput,
  newDeleteTaskStep,
  type DeleteTaskInput,
  type DeleteTaskOutput,
  newListProjectsStep,
  type ListProjectsInput,
  type ProjectPage,
  newGetProjectStep,
  type GetProjectInput,
  type ProjectSummary,
  newCreateProjectStep,
  type CreateProjectInput,
  type ProjectID,
  newUpdateProjectStep,
  type UpdateProjectInput,
} from '@superdurable/connector-teamwork';

const ConnectionName = 'teamwork';


/** List one page of Teamwork task summaries. */
export class ListTasksFlow implements Flow<ListTasksInput> {
  private readonly completed = new ListTasksCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TeamworkListTasksTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListTasksInput> {
    const operation = newListTasksStep<ListTasksInput>({
      stepType: 'TeamworkListTasks',
      annotations: { groupId: 'teamwork', groupLabel: 'Teamwork',
        explanation: 'List one page of Teamwork task summaries.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:teamwork group-label:"Teamwork"
// dex:explanation text:"Return the listed result."
class ListTasksCompleted implements Step<QueryResult<TaskPage>> {
  readonly inputCodec = jsonCodec<QueryResult<TaskPage>>();
  getStepType(): string { return 'TeamworkListTasksCompleted'; }
  execute(_context: Context, result: QueryResult<TaskPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one task in a Teamwork task list. */
export class CreateTaskFlow implements Flow<CreateTaskInput> {
  private readonly completed = new CreateTaskCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TeamworkCreateTaskTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateTaskInput> {
    const operation = newCreateTaskStep<CreateTaskInput>({
      stepType: 'TeamworkCreateTask',
      annotations: { groupId: 'teamwork', groupLabel: 'Teamwork',
        explanation: 'Create one task in a Teamwork task list.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:teamwork group-label:"Teamwork"
// dex:explanation text:"Return the created result."
class CreateTaskCompleted implements Step<MutationResult<TaskSummary>> {
  readonly inputCodec = jsonCodec<MutationResult<TaskSummary>>();
  getStepType(): string { return 'TeamworkCreateTaskCompleted'; }
  execute(_context: Context, result: MutationResult<TaskSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the name of a Teamwork task. */
export class UpdateTaskFlow implements Flow<UpdateTaskInput> {
  private readonly completed = new UpdateTaskCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TeamworkUpdateTaskTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateTaskInput> {
    const operation = newUpdateTaskStep<UpdateTaskInput>({
      stepType: 'TeamworkUpdateTask',
      annotations: { groupId: 'teamwork', groupLabel: 'Teamwork',
        explanation: 'Replace the name of a Teamwork task.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:teamwork group-label:"Teamwork"
// dex:explanation text:"Return the updated result."
class UpdateTaskCompleted implements Step<MutationResult<TaskSummary>> {
  readonly inputCodec = jsonCodec<MutationResult<TaskSummary>>();
  getStepType(): string { return 'TeamworkUpdateTaskCompleted'; }
  execute(_context: Context, result: MutationResult<TaskSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a Teamwork task by ID. */
export class DeleteTaskFlow implements Flow<DeleteTaskInput> {
  private readonly completed = new DeleteTaskCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TeamworkDeleteTaskTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteTaskInput> {
    const operation = newDeleteTaskStep<DeleteTaskInput>({
      stepType: 'TeamworkDeleteTask',
      annotations: { groupId: 'teamwork', groupLabel: 'Teamwork',
        explanation: 'Delete a Teamwork task by ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:teamwork group-label:"Teamwork"
// dex:explanation text:"Return the deleted result."
class DeleteTaskCompleted implements Step<MutationResult<DeleteTaskOutput>> {
  readonly inputCodec = jsonCodec<MutationResult<DeleteTaskOutput>>();
  getStepType(): string { return 'TeamworkDeleteTaskCompleted'; }
  execute(_context: Context, result: MutationResult<DeleteTaskOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of Teamwork project summaries. */
export class ListProjectsFlow implements Flow<ListProjectsInput> {
  private readonly completed = new ListProjectsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TeamworkListProjectsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListProjectsInput> {
    const operation = newListProjectsStep<ListProjectsInput>({
      stepType: 'TeamworkListProjects',
      annotations: { groupId: 'teamwork', groupLabel: 'Teamwork',
        explanation: 'List one page of Teamwork project summaries.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:teamwork group-label:"Teamwork"
// dex:explanation text:"Return the listed result."
class ListProjectsCompleted implements Step<QueryResult<ProjectPage>> {
  readonly inputCodec = jsonCodec<QueryResult<ProjectPage>>();
  getStepType(): string { return 'TeamworkListProjectsCompleted'; }
  execute(_context: Context, result: QueryResult<ProjectPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read the identity, name, and status of a Teamwork project. */
export class GetProjectFlow implements Flow<GetProjectInput> {
  private readonly completed = new GetProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TeamworkGetProjectTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetProjectInput> {
    const operation = newGetProjectStep<GetProjectInput>({
      stepType: 'TeamworkGetProject',
      annotations: { groupId: 'teamwork', groupLabel: 'Teamwork',
        explanation: 'Read the identity, name, and status of a Teamwork project.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:teamwork group-label:"Teamwork"
// dex:explanation text:"Return the found result."
class GetProjectCompleted implements Step<QueryResult<ProjectSummary>> {
  readonly inputCodec = jsonCodec<QueryResult<ProjectSummary>>();
  getStepType(): string { return 'TeamworkGetProjectCompleted'; }
  execute(_context: Context, result: QueryResult<ProjectSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one Teamwork project. */
export class CreateProjectFlow implements Flow<CreateProjectInput> {
  private readonly completed = new CreateProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TeamworkCreateProjectTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateProjectInput> {
    const operation = newCreateProjectStep<CreateProjectInput>({
      stepType: 'TeamworkCreateProject',
      annotations: { groupId: 'teamwork', groupLabel: 'Teamwork',
        explanation: 'Create one Teamwork project.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:teamwork group-label:"Teamwork"
// dex:explanation text:"Return the created result."
class CreateProjectCompleted implements Step<MutationResult<ProjectID>> {
  readonly inputCodec = jsonCodec<MutationResult<ProjectID>>();
  getStepType(): string { return 'TeamworkCreateProjectCompleted'; }
  execute(_context: Context, result: MutationResult<ProjectID>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the name of a Teamwork project. */
export class UpdateProjectFlow implements Flow<UpdateProjectInput> {
  private readonly completed = new UpdateProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TeamworkUpdateProjectTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateProjectInput> {
    const operation = newUpdateProjectStep<UpdateProjectInput>({
      stepType: 'TeamworkUpdateProject',
      annotations: { groupId: 'teamwork', groupLabel: 'Teamwork',
        explanation: 'Replace the name of a Teamwork project.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:teamwork group-label:"Teamwork"
// dex:explanation text:"Return the updated result."
class UpdateProjectCompleted implements Step<MutationResult<ProjectID>> {
  readonly inputCodec = jsonCodec<MutationResult<ProjectID>>();
  getStepType(): string { return 'TeamworkUpdateProjectCompleted'; }
  execute(_context: Context, result: MutationResult<ProjectID>): StepDecision {
    return gracefulComplete(result.value);
  }
}
