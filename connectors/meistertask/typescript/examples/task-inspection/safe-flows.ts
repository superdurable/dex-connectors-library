// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type ChecklistItemSummary,
  type ChecklistSummary,
  type DeleteChecklistInput,
  type DeleteChecklistItemInput,
  type DeleteCommentInput,
  type DeletedChecklist,
  type DeletedChecklistItem,
  type DeletedComment,
  type ProjectSummary,
  type RemoveTaskLabelInput,
  type RemovedTaskLabel,
  type SectionSummary,
  type TaskSummary,
  type UpdateChecklistInput,
  type UpdateChecklistItemInput,
  type UpdateProjectInput,
  type UpdateSectionInput,
  type UpdateTaskInput,
  newUpdateChecklistItemStep,
  newDeleteChecklistItemStep,
  newUpdateChecklistStep,
  newDeleteChecklistStep,
  newRemoveTaskLabelStep,
  newDeleteCommentStep,
  newUpdateSectionStep,
  newUpdateProjectStep,
  newUpdateTaskStep,
} from '@superdurable/connector-meistertask';

const ConnectionName = 'meistertask';


/** Update a MeisterTask checklistitem. */
export class UpdateChecklistItemFlow implements Flow<UpdateChecklistItemInput> {
  private readonly completed = new UpdateChecklistItemCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskUpdateChecklistItemTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<UpdateChecklistItemInput> {
    const operation = newUpdateChecklistItemStep<UpdateChecklistItemInput>({
      stepType: 'MeisterTaskUpdateChecklistItem',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Update a MeisterTask checklistitem." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class UpdateChecklistItemCompleted implements Step<MutationResult<ChecklistItemSummary>> {
  getStepType(): string { return 'MeisterTaskUpdateChecklistItemCompleted'; }
  execute(context: Context, result: MutationResult<ChecklistItemSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Remove a MeisterTask checklistitem. */
export class DeleteChecklistItemFlow implements Flow<DeleteChecklistItemInput> {
  private readonly completed = new DeleteChecklistItemCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskDeleteChecklistItemTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<DeleteChecklistItemInput> {
    const operation = newDeleteChecklistItemStep<DeleteChecklistItemInput>({
      stepType: 'MeisterTaskDeleteChecklistItem',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Remove a MeisterTask checklistitem." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class DeleteChecklistItemCompleted implements Step<MutationResult<DeletedChecklistItem>> {
  getStepType(): string { return 'MeisterTaskDeleteChecklistItemCompleted'; }
  execute(context: Context, result: MutationResult<DeletedChecklistItem>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Update a MeisterTask checklist. */
export class UpdateChecklistFlow implements Flow<UpdateChecklistInput> {
  private readonly completed = new UpdateChecklistCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskUpdateChecklistTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<UpdateChecklistInput> {
    const operation = newUpdateChecklistStep<UpdateChecklistInput>({
      stepType: 'MeisterTaskUpdateChecklist',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Update a MeisterTask checklist." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class UpdateChecklistCompleted implements Step<MutationResult<ChecklistSummary>> {
  getStepType(): string { return 'MeisterTaskUpdateChecklistCompleted'; }
  execute(context: Context, result: MutationResult<ChecklistSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Remove a MeisterTask checklist. */
export class DeleteChecklistFlow implements Flow<DeleteChecklistInput> {
  private readonly completed = new DeleteChecklistCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskDeleteChecklistTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<DeleteChecklistInput> {
    const operation = newDeleteChecklistStep<DeleteChecklistInput>({
      stepType: 'MeisterTaskDeleteChecklist',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Remove a MeisterTask checklist." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class DeleteChecklistCompleted implements Step<MutationResult<DeletedChecklist>> {
  getStepType(): string { return 'MeisterTaskDeleteChecklistCompleted'; }
  execute(context: Context, result: MutationResult<DeletedChecklist>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Remove a MeisterTask tasklabel. */
export class RemoveTaskLabelFlow implements Flow<RemoveTaskLabelInput> {
  private readonly completed = new RemoveTaskLabelCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskRemoveTaskLabelTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<RemoveTaskLabelInput> {
    const operation = newRemoveTaskLabelStep<RemoveTaskLabelInput>({
      stepType: 'MeisterTaskRemoveTaskLabel',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Remove a MeisterTask tasklabel." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      removed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class RemoveTaskLabelCompleted implements Step<MutationResult<RemovedTaskLabel>> {
  getStepType(): string { return 'MeisterTaskRemoveTaskLabelCompleted'; }
  execute(context: Context, result: MutationResult<RemovedTaskLabel>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Remove a MeisterTask comment. */
export class DeleteCommentFlow implements Flow<DeleteCommentInput> {
  private readonly completed = new DeleteCommentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskDeleteCommentTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<DeleteCommentInput> {
    const operation = newDeleteCommentStep<DeleteCommentInput>({
      stepType: 'MeisterTaskDeleteComment',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Remove a MeisterTask comment." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class DeleteCommentCompleted implements Step<MutationResult<DeletedComment>> {
  getStepType(): string { return 'MeisterTaskDeleteCommentCompleted'; }
  execute(context: Context, result: MutationResult<DeletedComment>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Update a MeisterTask section. */
export class UpdateSectionFlow implements Flow<UpdateSectionInput> {
  private readonly completed = new UpdateSectionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskUpdateSectionTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<UpdateSectionInput> {
    const operation = newUpdateSectionStep<UpdateSectionInput>({
      stepType: 'MeisterTaskUpdateSection',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Update a MeisterTask section." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class UpdateSectionCompleted implements Step<MutationResult<SectionSummary>> {
  getStepType(): string { return 'MeisterTaskUpdateSectionCompleted'; }
  execute(context: Context, result: MutationResult<SectionSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Update a MeisterTask project. */
export class UpdateProjectFlow implements Flow<UpdateProjectInput> {
  private readonly completed = new UpdateProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskUpdateProjectTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<UpdateProjectInput> {
    const operation = newUpdateProjectStep<UpdateProjectInput>({
      stepType: 'MeisterTaskUpdateProject',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Update a MeisterTask project." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class UpdateProjectCompleted implements Step<MutationResult<ProjectSummary>> {
  getStepType(): string { return 'MeisterTaskUpdateProjectCompleted'; }
  execute(context: Context, result: MutationResult<ProjectSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Update a MeisterTask task. */
export class UpdateTaskFlow implements Flow<UpdateTaskInput> {
  private readonly completed = new UpdateTaskCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskUpdateTaskTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<UpdateTaskInput> {
    const operation = newUpdateTaskStep<UpdateTaskInput>({
      stepType: 'MeisterTaskUpdateTask',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Update a MeisterTask task." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class UpdateTaskCompleted implements Step<MutationResult<TaskSummary>> {
  getStepType(): string { return 'MeisterTaskUpdateTaskCompleted'; }
  execute(context: Context, result: MutationResult<TaskSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
