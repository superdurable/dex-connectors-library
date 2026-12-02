// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type AddTaskLabelInput,
  type ChecklistItemSummary,
  type ChecklistSummary,
  type CommentSummary,
  type CreateChecklistItemInput,
  type CreateCommentInput,
  type CreateProjectInput,
  type CreateSectionInput,
  type CreateTaskChecklistInput,
  type CreateTaskInput,
  type ProjectSummary,
  type SectionSummary,
  type TaskLabelSummary,
  type TaskSummary,
  newCreateChecklistItemStep,
  newCreateTaskChecklistStep,
  newAddTaskLabelStep,
  newCreateCommentStep,
  newCreateSectionStep,
  newCreateProjectStep,
  newCreateTaskStep,
} from '@superdurable/connector-meistertask';

const ConnectionName = 'meistertask';


/** Create a MeisterTask checklistitem. */
export class CreateChecklistItemFlow implements Flow<CreateChecklistItemInput> {
  private readonly completed = new CreateChecklistItemCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskCreateChecklistItemTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<CreateChecklistItemInput> {
    const operation = newCreateChecklistItemStep<CreateChecklistItemInput>({
      stepType: 'MeisterTaskCreateChecklistItem',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Create a MeisterTask checklistitem." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class CreateChecklistItemCompleted implements Step<MutationResult<ChecklistItemSummary>> {
  getStepType(): string { return 'MeisterTaskCreateChecklistItemCompleted'; }
  execute(context: Context, result: MutationResult<ChecklistItemSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a MeisterTask checklist. */
export class CreateTaskChecklistFlow implements Flow<CreateTaskChecklistInput> {
  private readonly completed = new CreateTaskChecklistCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskCreateTaskChecklistTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<CreateTaskChecklistInput> {
    const operation = newCreateTaskChecklistStep<CreateTaskChecklistInput>({
      stepType: 'MeisterTaskCreateTaskChecklist',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Create a MeisterTask checklist." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class CreateTaskChecklistCompleted implements Step<MutationResult<ChecklistSummary>> {
  getStepType(): string { return 'MeisterTaskCreateTaskChecklistCompleted'; }
  execute(context: Context, result: MutationResult<ChecklistSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Attach a label to a MeisterTask task. */
export class AddTaskLabelFlow implements Flow<AddTaskLabelInput> {
  private readonly completed = new AddTaskLabelCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskAddTaskLabelTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<AddTaskLabelInput> {
    const operation = newAddTaskLabelStep<AddTaskLabelInput>({
      stepType: 'MeisterTaskAddTaskLabel',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Attach a label to a MeisterTask task." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      added: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class AddTaskLabelCompleted implements Step<MutationResult<TaskLabelSummary>> {
  getStepType(): string { return 'MeisterTaskAddTaskLabelCompleted'; }
  execute(context: Context, result: MutationResult<TaskLabelSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a MeisterTask comment. */
export class CreateCommentFlow implements Flow<CreateCommentInput> {
  private readonly completed = new CreateCommentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskCreateCommentTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<CreateCommentInput> {
    const operation = newCreateCommentStep<CreateCommentInput>({
      stepType: 'MeisterTaskCreateComment',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Create a MeisterTask comment." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class CreateCommentCompleted implements Step<MutationResult<CommentSummary>> {
  getStepType(): string { return 'MeisterTaskCreateCommentCompleted'; }
  execute(context: Context, result: MutationResult<CommentSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a MeisterTask section. */
export class CreateSectionFlow implements Flow<CreateSectionInput> {
  private readonly completed = new CreateSectionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskCreateSectionTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<CreateSectionInput> {
    const operation = newCreateSectionStep<CreateSectionInput>({
      stepType: 'MeisterTaskCreateSection',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Create a MeisterTask section." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class CreateSectionCompleted implements Step<MutationResult<SectionSummary>> {
  getStepType(): string { return 'MeisterTaskCreateSectionCompleted'; }
  execute(context: Context, result: MutationResult<SectionSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a MeisterTask project. */
export class CreateProjectFlow implements Flow<CreateProjectInput> {
  private readonly completed = new CreateProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskCreateProjectTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<CreateProjectInput> {
    const operation = newCreateProjectStep<CreateProjectInput>({
      stepType: 'MeisterTaskCreateProject',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Create a MeisterTask project." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class CreateProjectCompleted implements Step<MutationResult<ProjectSummary>> {
  getStepType(): string { return 'MeisterTaskCreateProjectCompleted'; }
  execute(context: Context, result: MutationResult<ProjectSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a MeisterTask task. */
export class CreateTaskFlow implements Flow<CreateTaskInput> {
  private readonly completed = new CreateTaskCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskCreateTaskTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<CreateTaskInput> {
    const operation = newCreateTaskStep<CreateTaskInput>({
      stepType: 'MeisterTaskCreateTask',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Create a MeisterTask task." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class CreateTaskCompleted implements Step<MutationResult<TaskSummary>> {
  getStepType(): string { return 'MeisterTaskCreateTaskCompleted'; }
  execute(context: Context, result: MutationResult<TaskSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
