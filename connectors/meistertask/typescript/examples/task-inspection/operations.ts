// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type ChecklistItemSummary,
  type ChecklistItemsPage,
  type ChecklistSummary,
  type CommentSummary,
  type CommentsPage,
  type GetChecklistInput,
  type GetChecklistItemInput,
  type GetCommentInput,
  type GetProjectInput,
  type GetSectionInput,
  type ListChecklistItemsInput,
  type ListCommentsInput,
  type ListProjectLabelsInput,
  type ListProjectsInput,
  type ListSectionsInput,
  type ListTaskChecklistsInput,
  type ListTaskLabelsInput,
  type ListTasksInput,
  type ProjectLabels,
  type ProjectSummary,
  type ProjectsPage,
  type SectionSummary,
  type SectionsPage,
  type TaskChecklistsPage,
  type TaskLabels,
  type TasksPage,
  newListChecklistItemsStep,
  newGetChecklistItemStep,
  newListTaskChecklistsStep,
  newGetChecklistStep,
  newListProjectLabelsStep,
  newListTaskLabelsStep,
  newListCommentsStep,
  newGetCommentStep,
  newListSectionsStep,
  newGetSectionStep,
  newListProjectsStep,
  newGetProjectStep,
  newListTasksStep,
} from '@superdurable/connector-meistertask';

const ConnectionName = 'meistertask';


/** Read MeisterTask t checklist items. */
export class ListChecklistItemsFlow implements Flow<ListChecklistItemsInput> {
  private readonly completed = new ListChecklistItemsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskListChecklistItemsTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<ListChecklistItemsInput> {
    const operation = newListChecklistItemsStep<ListChecklistItemsInput>({
      stepType: 'MeisterTaskListChecklistItems',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Read MeisterTask t checklist items." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class ListChecklistItemsCompleted implements Step<QueryResult<ChecklistItemsPage>> {
  getStepType(): string { return 'MeisterTaskListChecklistItemsCompleted'; }
  execute(context: Context, result: QueryResult<ChecklistItemsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read MeisterTask checklist item. */
export class GetChecklistItemFlow implements Flow<GetChecklistItemInput> {
  private readonly completed = new GetChecklistItemCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskGetChecklistItemTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<GetChecklistItemInput> {
    const operation = newGetChecklistItemStep<GetChecklistItemInput>({
      stepType: 'MeisterTaskGetChecklistItem',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Read MeisterTask checklist item." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class GetChecklistItemCompleted implements Step<QueryResult<ChecklistItemSummary>> {
  getStepType(): string { return 'MeisterTaskGetChecklistItemCompleted'; }
  execute(context: Context, result: QueryResult<ChecklistItemSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read MeisterTask t task checklists. */
export class ListTaskChecklistsFlow implements Flow<ListTaskChecklistsInput> {
  private readonly completed = new ListTaskChecklistsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskListTaskChecklistsTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<ListTaskChecklistsInput> {
    const operation = newListTaskChecklistsStep<ListTaskChecklistsInput>({
      stepType: 'MeisterTaskListTaskChecklists',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Read MeisterTask t task checklists." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class ListTaskChecklistsCompleted implements Step<QueryResult<TaskChecklistsPage>> {
  getStepType(): string { return 'MeisterTaskListTaskChecklistsCompleted'; }
  execute(context: Context, result: QueryResult<TaskChecklistsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read MeisterTask checklist. */
export class GetChecklistFlow implements Flow<GetChecklistInput> {
  private readonly completed = new GetChecklistCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskGetChecklistTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<GetChecklistInput> {
    const operation = newGetChecklistStep<GetChecklistInput>({
      stepType: 'MeisterTaskGetChecklist',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Read MeisterTask checklist." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class GetChecklistCompleted implements Step<QueryResult<ChecklistSummary>> {
  getStepType(): string { return 'MeisterTaskGetChecklistCompleted'; }
  execute(context: Context, result: QueryResult<ChecklistSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read MeisterTask t project labels. */
export class ListProjectLabelsFlow implements Flow<ListProjectLabelsInput> {
  private readonly completed = new ListProjectLabelsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskListProjectLabelsTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<ListProjectLabelsInput> {
    const operation = newListProjectLabelsStep<ListProjectLabelsInput>({
      stepType: 'MeisterTaskListProjectLabels',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Read MeisterTask t project labels." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class ListProjectLabelsCompleted implements Step<QueryResult<ProjectLabels>> {
  getStepType(): string { return 'MeisterTaskListProjectLabelsCompleted'; }
  execute(context: Context, result: QueryResult<ProjectLabels>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read MeisterTask t task labels. */
export class ListTaskLabelsFlow implements Flow<ListTaskLabelsInput> {
  private readonly completed = new ListTaskLabelsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskListTaskLabelsTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<ListTaskLabelsInput> {
    const operation = newListTaskLabelsStep<ListTaskLabelsInput>({
      stepType: 'MeisterTaskListTaskLabels',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Read MeisterTask t task labels." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class ListTaskLabelsCompleted implements Step<QueryResult<TaskLabels>> {
  getStepType(): string { return 'MeisterTaskListTaskLabelsCompleted'; }
  execute(context: Context, result: QueryResult<TaskLabels>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read MeisterTask t comments. */
export class ListCommentsFlow implements Flow<ListCommentsInput> {
  private readonly completed = new ListCommentsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskListCommentsTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<ListCommentsInput> {
    const operation = newListCommentsStep<ListCommentsInput>({
      stepType: 'MeisterTaskListComments',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Read MeisterTask t comments." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class ListCommentsCompleted implements Step<QueryResult<CommentsPage>> {
  getStepType(): string { return 'MeisterTaskListCommentsCompleted'; }
  execute(context: Context, result: QueryResult<CommentsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read MeisterTask comment. */
export class GetCommentFlow implements Flow<GetCommentInput> {
  private readonly completed = new GetCommentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskGetCommentTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<GetCommentInput> {
    const operation = newGetCommentStep<GetCommentInput>({
      stepType: 'MeisterTaskGetComment',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Read MeisterTask comment." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class GetCommentCompleted implements Step<QueryResult<CommentSummary>> {
  getStepType(): string { return 'MeisterTaskGetCommentCompleted'; }
  execute(context: Context, result: QueryResult<CommentSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read MeisterTask t sections. */
export class ListSectionsFlow implements Flow<ListSectionsInput> {
  private readonly completed = new ListSectionsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskListSectionsTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<ListSectionsInput> {
    const operation = newListSectionsStep<ListSectionsInput>({
      stepType: 'MeisterTaskListSections',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Read MeisterTask t sections." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class ListSectionsCompleted implements Step<QueryResult<SectionsPage>> {
  getStepType(): string { return 'MeisterTaskListSectionsCompleted'; }
  execute(context: Context, result: QueryResult<SectionsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read MeisterTask section. */
export class GetSectionFlow implements Flow<GetSectionInput> {
  private readonly completed = new GetSectionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskGetSectionTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<GetSectionInput> {
    const operation = newGetSectionStep<GetSectionInput>({
      stepType: 'MeisterTaskGetSection',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Read MeisterTask section." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class GetSectionCompleted implements Step<QueryResult<SectionSummary>> {
  getStepType(): string { return 'MeisterTaskGetSectionCompleted'; }
  execute(context: Context, result: QueryResult<SectionSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read MeisterTask t projects. */
export class ListProjectsFlow implements Flow<ListProjectsInput> {
  private readonly completed = new ListProjectsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskListProjectsTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<ListProjectsInput> {
    const operation = newListProjectsStep<ListProjectsInput>({
      stepType: 'MeisterTaskListProjects',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Read MeisterTask t projects." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class ListProjectsCompleted implements Step<QueryResult<ProjectsPage>> {
  getStepType(): string { return 'MeisterTaskListProjectsCompleted'; }
  execute(context: Context, result: QueryResult<ProjectsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read MeisterTask project. */
export class GetProjectFlow implements Flow<GetProjectInput> {
  private readonly completed = new GetProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskGetProjectTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<GetProjectInput> {
    const operation = newGetProjectStep<GetProjectInput>({
      stepType: 'MeisterTaskGetProject',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Read MeisterTask project." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class GetProjectCompleted implements Step<QueryResult<ProjectSummary>> {
  getStepType(): string { return 'MeisterTaskGetProjectCompleted'; }
  execute(context: Context, result: QueryResult<ProjectSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read MeisterTask t tasks. */
export class ListTasksFlow implements Flow<ListTasksInput> {
  private readonly completed = new ListTasksCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MeisterTaskListTasksTypeScript'; }
  /** Register the MeisterTask operation and completion Steps. */
  getSteps(): StepList<ListTasksInput> {
    const operation = newListTasksStep<ListTasksInput>({
      stepType: 'MeisterTaskListTasks',
      annotations: { groupId: 'meistertask', groupLabel: 'MeisterTask', explanation: "Read MeisterTask t tasks." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:meistertask group-label:"MeisterTask"
// dex:explanation text:"Return the successful result."
class ListTasksCompleted implements Step<QueryResult<TasksPage>> {
  getStepType(): string { return 'MeisterTaskListTasksCompleted'; }
  execute(context: Context, result: QueryResult<TasksPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
