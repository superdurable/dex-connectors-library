// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCreateBranchStep,
  newCreatePullRequestCommentStep,
  newCreatePullRequestStep,
  newCreateRepositoryStep,
  newDeclinePullRequestStep,
  newDeleteBranchStep,
  newDeletePullRequestCommentStep,
  newDeleteRepositoryStep,
  newGetBranchStep,
  newGetPullRequestCommentStep,
  newGetPullRequestStep,
  newGetRepositoryStep,
  newListBranchesStep,
  newListPullRequestCommentsStep,
  newMergePullRequestStep,
  newResolvePullRequestCommentStep,
  newUnresolvePullRequestCommentStep,
  newUpdatePullRequestCommentStep,
  newUpdatePullRequestTitleStep,
  newUpdateRepositoryStep,
  type Branch,
  type BranchPage,
  type BranchRefInput,
  type Connection,
  type CreateBranchInput,
  type CreatePullRequestCommentInput,
  type CreatePullRequestInput,
  type CreateRepositoryInput,
  type DeleteRepositoryInput,
  type DeletedBranch,
  type DeletedPullRequestComment,
  type DeletedRepository,
  type GetPullRequestInput,
  type GetRepositoryInput,
  type ListBranchesInput,
  type PullRequest,
  type PullRequestActionInput,
  type PullRequestComment,
  type PullRequestCommentIDInput,
  type PullRequestCommentPage,
  type Repository,
  type UpdatePullRequestCommentInput,
  type UpdatePullRequestTitleInput,
  type UpdateRepositoryInput,
} from '@superdurable/connector-atlassian-bitbucket';

const ConnectionName = 'bitbucket-resource-read';


/** List Branches in a Bitbucket repository. */
export class ListBranchesFlow implements Flow<ListBranchesInput> {
  private readonly completed = new ListBranchesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketListBranchesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListBranchesInput> {
    const operation = newListBranchesStep<ListBranchesInput>({
      stepType: 'BitbucketListBranches',
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "List Branches in a Bitbucket repository." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the listed result."
class ListBranchesCompleted implements Step<QueryResult<BranchPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<BranchPage>>();
  getStepType(): string { return 'BitbucketListBranchesCompleted'; }
  execute(_context: Context, result: QueryResult<BranchPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Get Branch in a Bitbucket repository. */
export class GetBranchFlow implements Flow<BranchRefInput> {
  private readonly completed = new GetBranchCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketGetBranchTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<BranchRefInput> {
    const operation = newGetBranchStep<BranchRefInput>({
      stepType: 'BitbucketGetBranch',
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Get Branch in a Bitbucket repository." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the found result."
class GetBranchCompleted implements Step<QueryResult<Branch>> {
  getStepType(): string { return 'BitbucketGetBranchCompleted'; }
  execute(_context: Context, result: QueryResult<Branch>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create Branch in a Bitbucket repository. */
export class CreateBranchFlow implements Flow<CreateBranchInput> {
  private readonly completed = new CreateBranchCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketCreateBranchTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateBranchInput> {
    const operation = newCreateBranchStep<CreateBranchInput>({
      stepType: 'BitbucketCreateBranch',
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Create Branch in a Bitbucket repository." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the created result."
class CreateBranchCompleted implements Step<MutationResult<Branch>> {
  getStepType(): string { return 'BitbucketCreateBranchCompleted'; }
  execute(_context: Context, result: MutationResult<Branch>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete Branch in a Bitbucket repository. */
export class DeleteBranchFlow implements Flow<BranchRefInput> {
  private readonly completed = new DeleteBranchCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketDeleteBranchTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<BranchRefInput> {
    const operation = newDeleteBranchStep<BranchRefInput>({
      stepType: 'BitbucketDeleteBranch',
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Delete Branch in a Bitbucket repository." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the deleted result."
class DeleteBranchCompleted implements Step<MutationResult<DeletedBranch>> {
  getStepType(): string { return 'BitbucketDeleteBranchCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedBranch>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List comments on a pull request. */
export class ListPullRequestCommentsFlow implements Flow<PullRequestActionInput> {
  private readonly completed = new ListPullRequestCommentsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketListPullRequestCommentsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PullRequestActionInput> {
    const operation = newListPullRequestCommentsStep<PullRequestActionInput>({
      stepType: 'BitbucketListPullRequestComments',
      inputCodec: exactIntegerJSONCodec<PullRequestActionInput>(),
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "List comments on a pull request." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the listed result."
class ListPullRequestCommentsCompleted implements Step<QueryResult<PullRequestCommentPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<PullRequestCommentPage>>();
  getStepType(): string { return 'BitbucketListPullRequestCommentsCompleted'; }
  execute(_context: Context, result: QueryResult<PullRequestCommentPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one pull request comment. */
export class GetPullRequestCommentFlow implements Flow<PullRequestCommentIDInput> {
  private readonly completed = new GetPullRequestCommentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketGetPullRequestCommentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PullRequestCommentIDInput> {
    const operation = newGetPullRequestCommentStep<PullRequestCommentIDInput>({
      stepType: 'BitbucketGetPullRequestComment',
      inputCodec: exactIntegerJSONCodec<PullRequestCommentIDInput>(),
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Read one pull request comment." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the found result."
class GetPullRequestCommentCompleted implements Step<QueryResult<PullRequestComment>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<PullRequestComment>>();
  getStepType(): string { return 'BitbucketGetPullRequestCommentCompleted'; }
  execute(_context: Context, result: QueryResult<PullRequestComment>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a pull request comment. */
export class CreatePullRequestCommentFlow implements Flow<CreatePullRequestCommentInput> {
  private readonly completed = new CreatePullRequestCommentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketCreatePullRequestCommentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreatePullRequestCommentInput> {
    const operation = newCreatePullRequestCommentStep<CreatePullRequestCommentInput>({
      stepType: 'BitbucketCreatePullRequestComment',
      inputCodec: exactIntegerJSONCodec<CreatePullRequestCommentInput>(),
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Create a pull request comment." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the created result."
class CreatePullRequestCommentCompleted implements Step<MutationResult<PullRequestComment>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PullRequestComment>>();
  getStepType(): string { return 'BitbucketCreatePullRequestCommentCompleted'; }
  execute(_context: Context, result: MutationResult<PullRequestComment>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace pull request comment text. */
export class UpdatePullRequestCommentFlow implements Flow<UpdatePullRequestCommentInput> {
  private readonly completed = new UpdatePullRequestCommentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketUpdatePullRequestCommentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdatePullRequestCommentInput> {
    const operation = newUpdatePullRequestCommentStep<UpdatePullRequestCommentInput>({
      stepType: 'BitbucketUpdatePullRequestComment',
      inputCodec: exactIntegerJSONCodec<UpdatePullRequestCommentInput>(),
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Replace pull request comment text." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the updated result."
class UpdatePullRequestCommentCompleted implements Step<MutationResult<PullRequestComment>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PullRequestComment>>();
  getStepType(): string { return 'BitbucketUpdatePullRequestCommentCompleted'; }
  execute(_context: Context, result: MutationResult<PullRequestComment>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a pull request comment. */
export class DeletePullRequestCommentFlow implements Flow<PullRequestCommentIDInput> {
  private readonly completed = new DeletePullRequestCommentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketDeletePullRequestCommentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PullRequestCommentIDInput> {
    const operation = newDeletePullRequestCommentStep<PullRequestCommentIDInput>({
      stepType: 'BitbucketDeletePullRequestComment',
      inputCodec: exactIntegerJSONCodec<PullRequestCommentIDInput>(),
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Delete a pull request comment." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the deleted result."
class DeletePullRequestCommentCompleted implements Step<MutationResult<DeletedPullRequestComment>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedPullRequestComment>>();
  getStepType(): string { return 'BitbucketDeletePullRequestCommentCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedPullRequestComment>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Resolve a pull request comment. */
export class ResolvePullRequestCommentFlow implements Flow<PullRequestCommentIDInput> {
  private readonly completed = new ResolvePullRequestCommentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketResolvePullRequestCommentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PullRequestCommentIDInput> {
    const operation = newResolvePullRequestCommentStep<PullRequestCommentIDInput>({
      stepType: 'BitbucketResolvePullRequestComment',
      inputCodec: exactIntegerJSONCodec<PullRequestCommentIDInput>(),
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Resolve a pull request comment." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      resolved: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the resolved result."
class ResolvePullRequestCommentCompleted implements Step<MutationResult<PullRequestComment>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PullRequestComment>>();
  getStepType(): string { return 'BitbucketResolvePullRequestCommentCompleted'; }
  execute(_context: Context, result: MutationResult<PullRequestComment>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Reopen a resolved pull request comment. */
export class UnresolvePullRequestCommentFlow implements Flow<PullRequestCommentIDInput> {
  private readonly completed = new UnresolvePullRequestCommentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketUnresolvePullRequestCommentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PullRequestCommentIDInput> {
    const operation = newUnresolvePullRequestCommentStep<PullRequestCommentIDInput>({
      stepType: 'BitbucketUnresolvePullRequestComment',
      inputCodec: exactIntegerJSONCodec<PullRequestCommentIDInput>(),
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Reopen a resolved pull request comment." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      unresolved: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the unresolved result."
class UnresolvePullRequestCommentCompleted implements Step<MutationResult<PullRequestComment>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PullRequestComment>>();
  getStepType(): string { return 'BitbucketUnresolvePullRequestCommentCompleted'; }
  execute(_context: Context, result: MutationResult<PullRequestComment>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a pull request between two branches of one repository. */
export class CreatePullRequestFlow implements Flow<CreatePullRequestInput> {
  private readonly completed = new CreatePullRequestCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketCreatePullRequestTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreatePullRequestInput> {
    const operation = newCreatePullRequestStep<CreatePullRequestInput>({
      stepType: 'BitbucketCreatePullRequest',
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Create a pull request between two branches of one repository." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the created result."
class CreatePullRequestCompleted implements Step<MutationResult<PullRequest>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PullRequest>>();
  getStepType(): string { return 'BitbucketCreatePullRequestCompleted'; }
  execute(_context: Context, result: MutationResult<PullRequest>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Merge an open pull request into its destination branch. */
export class MergePullRequestFlow implements Flow<PullRequestActionInput> {
  private readonly completed = new MergePullRequestCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketMergePullRequestTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PullRequestActionInput> {
    const operation = newMergePullRequestStep<PullRequestActionInput>({
      stepType: 'BitbucketMergePullRequest',
      inputCodec: exactIntegerJSONCodec<PullRequestActionInput>(),
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Merge an open pull request into its destination branch." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      merged: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the merged result."
class MergePullRequestCompleted implements Step<MutationResult<PullRequest>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PullRequest>>();
  getStepType(): string { return 'BitbucketMergePullRequestCompleted'; }
  execute(_context: Context, result: MutationResult<PullRequest>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Decline an open pull request. */
export class DeclinePullRequestFlow implements Flow<PullRequestActionInput> {
  private readonly completed = new DeclinePullRequestCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketDeclinePullRequestTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PullRequestActionInput> {
    const operation = newDeclinePullRequestStep<PullRequestActionInput>({
      stepType: 'BitbucketDeclinePullRequest',
      inputCodec: exactIntegerJSONCodec<PullRequestActionInput>(),
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Decline an open pull request." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      declined: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the declined result."
class DeclinePullRequestCompleted implements Step<MutationResult<PullRequest>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PullRequest>>();
  getStepType(): string { return 'BitbucketDeclinePullRequestCompleted'; }
  execute(_context: Context, result: MutationResult<PullRequest>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a private Bitbucket repository under a workspace. */
export class CreateRepositoryFlow implements Flow<CreateRepositoryInput> {
  private readonly completed = new CreateRepositoryCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketCreateRepositoryTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateRepositoryInput> {
    const operation = newCreateRepositoryStep<CreateRepositoryInput>({
      stepType: 'BitbucketCreateRepository',
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Create a private Bitbucket repository under a workspace." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the created result."
class CreateRepositoryCompleted implements Step<MutationResult<Repository>> {
  getStepType(): string { return 'BitbucketCreateRepositoryCompleted'; }
  execute(_context: Context, result: MutationResult<Repository>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a repository's name and visibility. */
export class UpdateRepositoryFlow implements Flow<UpdateRepositoryInput> {
  private readonly completed = new UpdateRepositoryCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketUpdateRepositoryTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateRepositoryInput> {
    const operation = newUpdateRepositoryStep<UpdateRepositoryInput>({
      stepType: 'BitbucketUpdateRepository',
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Replace a repository's name and visibility." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the updated result."
class UpdateRepositoryCompleted implements Step<MutationResult<Repository>> {
  getStepType(): string { return 'BitbucketUpdateRepositoryCompleted'; }
  execute(_context: Context, result: MutationResult<Repository>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a repository by workspace and slug. */
export class DeleteRepositoryFlow implements Flow<DeleteRepositoryInput> {
  private readonly completed = new DeleteRepositoryCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketDeleteRepositoryTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteRepositoryInput> {
    const operation = newDeleteRepositoryStep<DeleteRepositoryInput>({
      stepType: 'BitbucketDeleteRepository',
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Delete a repository by workspace and slug." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the deleted result."
class DeleteRepositoryCompleted implements Step<MutationResult<DeletedRepository>> {
  getStepType(): string { return 'BitbucketDeleteRepositoryCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedRepository>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one repository by workspace and repository slug. */
export class GetRepositoryFlow implements Flow<GetRepositoryInput> {
  private readonly completed = new GetRepositoryCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketGetRepositoryTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetRepositoryInput> {
    const operation = newGetRepositoryStep<GetRepositoryInput>({
      stepType: 'BitbucketGetRepository',
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Read one repository by workspace and repository slug." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the found result."
class GetRepositoryCompleted implements Step<QueryResult<Repository>> {
  getStepType(): string { return 'BitbucketGetRepositoryCompleted'; }
  execute(_context: Context, result: QueryResult<Repository>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one pull request by workspace, repository, and numeric ID. */
export class GetPullRequestFlow implements Flow<GetPullRequestInput> {
  private readonly completed = new GetPullRequestCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketGetPullRequestTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetPullRequestInput> {
    const operation = newGetPullRequestStep<GetPullRequestInput>({
      stepType: 'BitbucketGetPullRequest',
      inputCodec: exactIntegerJSONCodec<GetPullRequestInput>(),
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Read one pull request by workspace, repository, and numeric ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the found result."
class GetPullRequestCompleted implements Step<QueryResult<PullRequest>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<PullRequest>>();
  getStepType(): string { return 'BitbucketGetPullRequestCompleted'; }
  execute(_context: Context, result: QueryResult<PullRequest>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace one pull request title with an absolute value. */
export class UpdatePullRequestTitleFlow implements Flow<UpdatePullRequestTitleInput> {
  private readonly completed = new UpdatePullRequestTitleCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BitbucketUpdatePullRequestTitleTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdatePullRequestTitleInput> {
    const operation = newUpdatePullRequestTitleStep<UpdatePullRequestTitleInput>({
      stepType: 'BitbucketUpdatePullRequestTitle',
      inputCodec: exactIntegerJSONCodec<UpdatePullRequestTitleInput>(),
      annotations: { groupId: 'bitbucket', groupLabel: 'Bitbucket',
        explanation: "Replace one pull request title with an absolute value." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:bitbucket group-label:"Bitbucket"
// dex:explanation text:"Return the updated result."
class UpdatePullRequestTitleCompleted implements Step<MutationResult<PullRequest>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PullRequest>>();
  getStepType(): string { return 'BitbucketUpdatePullRequestTitleCompleted'; }
  execute(_context: Context, result: MutationResult<PullRequest>): StepDecision {
    return gracefulComplete(result.value);
  }
}
