// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCreateIssueCommentStep,
  newCreateIssueStep,
  newCreateReleaseStep,
  newDeleteIssueStep,
  newDeleteReleaseStep,
  newEditIssueStep,
  newGetIssueStep,
  newGetReleaseStep,
  newListReleasesStep,
  newListRepositoryTreeStep,
  newListUserProjectsStep,
  newLockIssueStep,
  newUpdateReleaseStep,
  type Connection,
  type CreateIssueCommentInput,
  type CreateIssueInput,
  type CreateReleaseInput,
  type DeleteIssueOutput,
  type DeleteReleaseOutput,
  type EditIssueInput,
  type GetIssueInput,
  type GetReleaseInput,
  type Issue,
  type IssueComment,
  type ListReleasesInput,
  type ListRepositoryTreeInput,
  type ListUserProjectsInput,
  type Release,
  type ReleasesPage,
  type RepositoryTreePage,
  type UpdateReleaseInput,
  type UserProjectsPage,
} from '@superdurable/connector-gitlab';

const ConnectionName = 'gitlab';


/** Create a project issue with a title and optional description. */
export class CreateIssueFlow implements Flow<CreateIssueInput> {
  private readonly completed = new CreateIssueCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GitLabCreateIssueTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateIssueInput> {
    const operation = newCreateIssueStep<CreateIssueInput>({
      stepType: 'GitLabCreateIssue',
      annotations: { groupId: 'gitlab', groupLabel: 'GitLab',
        explanation: "Create a project issue with a title and optional description." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:gitlab group-label:"GitLab"
// dex:explanation text:"Return the created result."
class CreateIssueCompleted implements Step<MutationResult<Issue>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Issue>>();
  getStepType(): string { return 'GitLabCreateIssueCompleted'; }
  execute(_context: Context, result: MutationResult<Issue>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Add a comment to a project issue. */
export class CreateIssueCommentFlow implements Flow<CreateIssueCommentInput> {
  private readonly completed = new CreateIssueCommentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GitLabCreateIssueCommentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateIssueCommentInput> {
    const operation = newCreateIssueCommentStep<CreateIssueCommentInput>({
      stepType: 'GitLabCreateIssueComment',
      inputCodec: exactIntegerJSONCodec<CreateIssueCommentInput>(),
      annotations: { groupId: 'gitlab', groupLabel: 'GitLab',
        explanation: "Add a comment to a project issue." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:gitlab group-label:"GitLab"
// dex:explanation text:"Return the created result."
class CreateIssueCommentCompleted implements Step<MutationResult<IssueComment>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<IssueComment>>();
  getStepType(): string { return 'GitLabCreateIssueCommentCompleted'; }
  execute(_context: Context, result: MutationResult<IssueComment>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one project issue by IID. */
export class GetIssueFlow implements Flow<GetIssueInput> {
  private readonly completed = new GetIssueCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GitLabGetIssueTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetIssueInput> {
    const operation = newGetIssueStep<GetIssueInput>({
      stepType: 'GitLabGetIssue',
      inputCodec: exactIntegerJSONCodec<GetIssueInput>(),
      annotations: { groupId: 'gitlab', groupLabel: 'GitLab',
        explanation: "Read one project issue by IID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:gitlab group-label:"GitLab"
// dex:explanation text:"Return the found result."
class GetIssueCompleted implements Step<QueryResult<Issue>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<Issue>>();
  getStepType(): string { return 'GitLabGetIssueCompleted'; }
  execute(_context: Context, result: QueryResult<Issue>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set an issue's title, description, or state to supplied absolute values. */
export class EditIssueFlow implements Flow<EditIssueInput> {
  private readonly completed = new EditIssueCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GitLabEditIssueTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<EditIssueInput> {
    const operation = newEditIssueStep<EditIssueInput>({
      stepType: 'GitLabEditIssue',
      inputCodec: exactIntegerJSONCodec<EditIssueInput>(),
      annotations: { groupId: 'gitlab', groupLabel: 'GitLab',
        explanation: "Set an issue's title, description, or state to supplied absolute values." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:gitlab group-label:"GitLab"
// dex:explanation text:"Return the provider result."
class EditIssueCompleted implements Step<MutationResult<Issue>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Issue>>();
  getStepType(): string { return 'GitLabEditIssueCompleted'; }
  execute(_context: Context, result: MutationResult<Issue>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Lock discussion on a project issue. */
export class LockIssueFlow implements Flow<GetIssueInput> {
  private readonly completed = new LockIssueCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GitLabLockIssueTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetIssueInput> {
    const operation = newLockIssueStep<GetIssueInput>({
      stepType: 'GitLabLockIssue',
      inputCodec: exactIntegerJSONCodec<GetIssueInput>(),
      annotations: { groupId: 'gitlab', groupLabel: 'GitLab',
        explanation: "Lock discussion on a project issue." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      locked: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:gitlab group-label:"GitLab"
// dex:explanation text:"Return the locked result."
class LockIssueCompleted implements Step<MutationResult<Issue>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Issue>>();
  getStepType(): string { return 'GitLabLockIssueCompleted'; }
  execute(_context: Context, result: MutationResult<Issue>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Permanently delete a project issue by IID. */
export class DeleteIssueFlow implements Flow<GetIssueInput> {
  private readonly completed = new DeleteIssueCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GitLabDeleteIssueTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetIssueInput> {
    const operation = newDeleteIssueStep<GetIssueInput>({
      stepType: 'GitLabDeleteIssue',
      inputCodec: exactIntegerJSONCodec<GetIssueInput>(),
      annotations: { groupId: 'gitlab', groupLabel: 'GitLab',
        explanation: "Permanently delete a project issue by IID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:gitlab group-label:"GitLab"
// dex:explanation text:"Return the deleted result."
class DeleteIssueCompleted implements Step<MutationResult<DeleteIssueOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeleteIssueOutput>>();
  getStepType(): string { return 'GitLabDeleteIssueCompleted'; }
  execute(_context: Context, result: MutationResult<DeleteIssueOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a release for a Git tag, optionally creating the tag from a ref. */
export class CreateReleaseFlow implements Flow<CreateReleaseInput> {
  private readonly completed = new CreateReleaseCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GitLabCreateReleaseTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateReleaseInput> {
    const operation = newCreateReleaseStep<CreateReleaseInput>({
      stepType: 'GitLabCreateRelease',
      annotations: { groupId: 'gitlab', groupLabel: 'GitLab',
        explanation: "Create a release for a Git tag, optionally creating the tag from a ref." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:gitlab group-label:"GitLab"
// dex:explanation text:"Return the created result."
class CreateReleaseCompleted implements Step<MutationResult<Release>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Release>>();
  getStepType(): string { return 'GitLabCreateReleaseCompleted'; }
  execute(_context: Context, result: MutationResult<Release>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one project release by tag. */
export class GetReleaseFlow implements Flow<GetReleaseInput> {
  private readonly completed = new GetReleaseCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GitLabGetReleaseTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetReleaseInput> {
    const operation = newGetReleaseStep<GetReleaseInput>({
      stepType: 'GitLabGetRelease',
      annotations: { groupId: 'gitlab', groupLabel: 'GitLab',
        explanation: "Read one project release by tag." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:gitlab group-label:"GitLab"
// dex:explanation text:"Return the found result."
class GetReleaseCompleted implements Step<QueryResult<Release>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<Release>>();
  getStepType(): string { return 'GitLabGetReleaseCompleted'; }
  execute(_context: Context, result: QueryResult<Release>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of project releases. */
export class ListReleasesFlow implements Flow<ListReleasesInput> {
  private readonly completed = new ListReleasesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GitLabListReleasesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListReleasesInput> {
    const operation = newListReleasesStep<ListReleasesInput>({
      stepType: 'GitLabListReleases',
      inputCodec: exactIntegerJSONCodec<ListReleasesInput>(),
      annotations: { groupId: 'gitlab', groupLabel: 'GitLab',
        explanation: "List one page of project releases." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:gitlab group-label:"GitLab"
// dex:explanation text:"Return the listed result."
class ListReleasesCompleted implements Step<QueryResult<ReleasesPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ReleasesPage>>();
  getStepType(): string { return 'GitLabListReleasesCompleted'; }
  execute(_context: Context, result: QueryResult<ReleasesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace selected release fields with absolute values. */
export class UpdateReleaseFlow implements Flow<UpdateReleaseInput> {
  private readonly completed = new UpdateReleaseCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GitLabUpdateReleaseTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateReleaseInput> {
    const operation = newUpdateReleaseStep<UpdateReleaseInput>({
      stepType: 'GitLabUpdateRelease',
      annotations: { groupId: 'gitlab', groupLabel: 'GitLab',
        explanation: "Replace selected release fields with absolute values." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:gitlab group-label:"GitLab"
// dex:explanation text:"Return the provider result."
class UpdateReleaseCompleted implements Step<MutationResult<Release>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Release>>();
  getStepType(): string { return 'GitLabUpdateReleaseCompleted'; }
  execute(_context: Context, result: MutationResult<Release>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a release while keeping its Git tag. */
export class DeleteReleaseFlow implements Flow<GetReleaseInput> {
  private readonly completed = new DeleteReleaseCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GitLabDeleteReleaseTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetReleaseInput> {
    const operation = newDeleteReleaseStep<GetReleaseInput>({
      stepType: 'GitLabDeleteRelease',
      annotations: { groupId: 'gitlab', groupLabel: 'GitLab',
        explanation: "Delete a release while keeping its Git tag." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:gitlab group-label:"GitLab"
// dex:explanation text:"Return the deleted result."
class DeleteReleaseCompleted implements Step<MutationResult<DeleteReleaseOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeleteReleaseOutput>>();
  getStepType(): string { return 'GitLabDeleteReleaseCompleted'; }
  execute(_context: Context, result: MutationResult<DeleteReleaseOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List files and directories in one project repository path. */
export class ListRepositoryTreeFlow implements Flow<ListRepositoryTreeInput> {
  private readonly completed = new ListRepositoryTreeCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GitLabListRepositoryTreeTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListRepositoryTreeInput> {
    const operation = newListRepositoryTreeStep<ListRepositoryTreeInput>({
      stepType: 'GitLabListRepositoryTree',
      inputCodec: exactIntegerJSONCodec<ListRepositoryTreeInput>(),
      annotations: { groupId: 'gitlab', groupLabel: 'GitLab',
        explanation: "List files and directories in one project repository path." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:gitlab group-label:"GitLab"
// dex:explanation text:"Return the listed result."
class ListRepositoryTreeCompleted implements Step<QueryResult<RepositoryTreePage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<RepositoryTreePage>>();
  getStepType(): string { return 'GitLabListRepositoryTreeCompleted'; }
  execute(_context: Context, result: QueryResult<RepositoryTreePage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of a user's personal projects. */
export class ListUserProjectsFlow implements Flow<ListUserProjectsInput> {
  private readonly completed = new ListUserProjectsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GitLabListUserProjectsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListUserProjectsInput> {
    const operation = newListUserProjectsStep<ListUserProjectsInput>({
      stepType: 'GitLabListUserProjects',
      inputCodec: exactIntegerJSONCodec<ListUserProjectsInput>(),
      annotations: { groupId: 'gitlab', groupLabel: 'GitLab',
        explanation: "List one page of a user's personal projects." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:gitlab group-label:"GitLab"
// dex:explanation text:"Return the listed result."
class ListUserProjectsCompleted implements Step<QueryResult<UserProjectsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<UserProjectsPage>>();
  getStepType(): string { return 'GitLabListUserProjectsCompleted'; }
  execute(_context: Context, result: QueryResult<UserProjectsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
