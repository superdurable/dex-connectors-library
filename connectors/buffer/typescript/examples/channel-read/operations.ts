// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCreateIdeaStep,
  newCreatePostStep,
  newCreateScheduledPostStep,
  newDeletePostStep,
  newEditPostStep,
  newGetPostStep,
  newListChannelsStep,
  newListIdeasStep,
  newListOrganizationsStep,
  newListPostsStep,
  newPublishPostNowStep,
  type ChannelsList,
  type Connection,
  type CreateIdeaInput,
  type CreatePostInput,
  type CreateScheduledPostInput,
  type DeletePostInput,
  type EditPostInput,
  type GetPostInput,
  type IdeaProfile,
  type IdeasPage,
  type ListChannelsInput,
  type ListIdeasInput,
  type ListOrganizationsInput,
  type ListPostsInput,
  type OrganizationsList,
  type PostDeleteResult,
  type PostProfile,
  type PostsList,
  type PublishPostNowInput,
} from '@superdurable/connector-buffer';

const ConnectionName = 'buffer';


/** Create a text idea in one organization. */
export class CreateIdeaFlow implements Flow<CreateIdeaInput> {
  private readonly completed = new CreateIdeaCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BufferCreateIdeaTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateIdeaInput> {
    const operation = newCreateIdeaStep<CreateIdeaInput>({
      stepType: 'BufferCreateIdea',
      annotations: { groupId: 'buffer', groupLabel: 'Buffer',
        explanation: "Create a text idea in one organization." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:buffer group-label:"Buffer"
// dex:explanation text:"Return the created result."
class CreateIdeaCompleted implements Step<MutationResult<IdeaProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<IdeaProfile>>();
  getStepType(): string { return 'BufferCreateIdeaCompleted'; }
  execute(_context: Context, result: MutationResult<IdeaProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of idea IDs, titles, and text in an organization. */
export class ListIdeasFlow implements Flow<ListIdeasInput> {
  private readonly completed = new ListIdeasCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BufferListIdeasTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListIdeasInput> {
    const operation = newListIdeasStep<ListIdeasInput>({
      stepType: 'BufferListIdeas',
      annotations: { groupId: 'buffer', groupLabel: 'Buffer',
        explanation: "List one page of idea IDs, titles, and text in an organization." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:buffer group-label:"Buffer"
// dex:explanation text:"Return the listed result."
class ListIdeasCompleted implements Step<QueryResult<IdeasPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<IdeasPage>>();
  getStepType(): string { return 'BufferListIdeasCompleted'; }
  execute(_context: Context, result: QueryResult<IdeasPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List organization IDs and names available to the API key. */
export class ListOrganizationsFlow implements Flow<ListOrganizationsInput> {
  private readonly completed = new ListOrganizationsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BufferListOrganizationsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListOrganizationsInput> {
    const operation = newListOrganizationsStep<ListOrganizationsInput>({
      stepType: 'BufferListOrganizations',
      annotations: { groupId: 'buffer', groupLabel: 'Buffer',
        explanation: "List organization IDs and names available to the API key." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:buffer group-label:"Buffer"
// dex:explanation text:"Return the listed result."
class ListOrganizationsCompleted implements Step<QueryResult<OrganizationsList>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<OrganizationsList>>();
  getStepType(): string { return 'BufferListOrganizationsCompleted'; }
  execute(_context: Context, result: QueryResult<OrganizationsList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List channel IDs, names, and services for an organization. */
export class ListChannelsFlow implements Flow<ListChannelsInput> {
  private readonly completed = new ListChannelsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BufferListChannelsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListChannelsInput> {
    const operation = newListChannelsStep<ListChannelsInput>({
      stepType: 'BufferListChannels',
      annotations: { groupId: 'buffer', groupLabel: 'Buffer',
        explanation: "List channel IDs, names, and services for an organization." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:buffer group-label:"Buffer"
// dex:explanation text:"Return the listed result."
class ListChannelsCompleted implements Step<QueryResult<ChannelsList>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ChannelsList>>();
  getStepType(): string { return 'BufferListChannelsCompleted'; }
  execute(_context: Context, result: QueryResult<ChannelsList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one post's ID, text, and channel ID. */
export class GetPostFlow implements Flow<GetPostInput> {
  private readonly completed = new GetPostCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BufferGetPostTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetPostInput> {
    const operation = newGetPostStep<GetPostInput>({
      stepType: 'BufferGetPost',
      annotations: { groupId: 'buffer', groupLabel: 'Buffer',
        explanation: "Read one post's ID, text, and channel ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:buffer group-label:"Buffer"
// dex:explanation text:"Return the found result."
class GetPostCompleted implements Step<QueryResult<PostProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<PostProfile>>();
  getStepType(): string { return 'BufferGetPostCompleted'; }
  execute(_context: Context, result: QueryResult<PostProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List a page of post IDs and text for an organization. */
export class ListPostsFlow implements Flow<ListPostsInput> {
  private readonly completed = new ListPostsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BufferListPostsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListPostsInput> {
    const operation = newListPostsStep<ListPostsInput>({
      stepType: 'BufferListPosts',
      annotations: { groupId: 'buffer', groupLabel: 'Buffer',
        explanation: "List a page of post IDs and text for an organization." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:buffer group-label:"Buffer"
// dex:explanation text:"Return the listed result."
class ListPostsCompleted implements Step<QueryResult<PostsList>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<PostsList>>();
  getStepType(): string { return 'BufferListPostsCompleted'; }
  execute(_context: Context, result: QueryResult<PostsList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Add a text post to one channel queue. */
export class CreatePostFlow implements Flow<CreatePostInput> {
  private readonly completed = new CreatePostCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BufferCreatePostTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreatePostInput> {
    const operation = newCreatePostStep<CreatePostInput>({
      stepType: 'BufferCreatePost',
      inputCodec: exactIntegerJSONCodec<CreatePostInput>(),
      annotations: { groupId: 'buffer', groupLabel: 'Buffer',
        explanation: "Add a text post to one channel queue." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:buffer group-label:"Buffer"
// dex:explanation text:"Return the created result."
class CreatePostCompleted implements Step<MutationResult<PostProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PostProfile>>();
  getStepType(): string { return 'BufferCreatePostCompleted'; }
  execute(_context: Context, result: MutationResult<PostProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a text post scheduled for a specific UTC time. */
export class CreateScheduledPostFlow implements Flow<CreateScheduledPostInput> {
  private readonly completed = new CreateScheduledPostCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BufferCreateScheduledPostTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateScheduledPostInput> {
    const operation = newCreateScheduledPostStep<CreateScheduledPostInput>({
      stepType: 'BufferCreateScheduledPost',
      inputCodec: exactIntegerJSONCodec<CreateScheduledPostInput>(),
      annotations: { groupId: 'buffer', groupLabel: 'Buffer',
        explanation: "Create a text post scheduled for a specific UTC time." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:buffer group-label:"Buffer"
// dex:explanation text:"Return the created result."
class CreateScheduledPostCompleted implements Step<MutationResult<PostProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PostProfile>>();
  getStepType(): string { return 'BufferCreateScheduledPostCompleted'; }
  execute(_context: Context, result: MutationResult<PostProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a text post for immediate publishing. */
export class PublishPostNowFlow implements Flow<PublishPostNowInput> {
  private readonly completed = new PublishPostNowCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BufferPublishPostNowTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PublishPostNowInput> {
    const operation = newPublishPostNowStep<PublishPostNowInput>({
      stepType: 'BufferPublishPostNow',
      inputCodec: exactIntegerJSONCodec<PublishPostNowInput>(),
      annotations: { groupId: 'buffer', groupLabel: 'Buffer',
        explanation: "Create a text post for immediate publishing." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:buffer group-label:"Buffer"
// dex:explanation text:"Return the created result."
class PublishPostNowCompleted implements Step<MutationResult<PostProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PostProfile>>();
  getStepType(): string { return 'BufferPublishPostNowCompleted'; }
  execute(_context: Context, result: MutationResult<PostProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace one queued post's text. */
export class EditPostFlow implements Flow<EditPostInput> {
  private readonly completed = new EditPostCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BufferEditPostTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<EditPostInput> {
    const operation = newEditPostStep<EditPostInput>({
      stepType: 'BufferEditPost',
      inputCodec: exactIntegerJSONCodec<EditPostInput>(),
      annotations: { groupId: 'buffer', groupLabel: 'Buffer',
        explanation: "Replace one queued post's text." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:buffer group-label:"Buffer"
// dex:explanation text:"Return the updated result."
class EditPostCompleted implements Step<MutationResult<PostProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PostProfile>>();
  getStepType(): string { return 'BufferEditPostCompleted'; }
  execute(_context: Context, result: MutationResult<PostProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one Buffer post by ID. */
export class DeletePostFlow implements Flow<DeletePostInput> {
  private readonly completed = new DeletePostCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BufferDeletePostTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeletePostInput> {
    const operation = newDeletePostStep<DeletePostInput>({
      stepType: 'BufferDeletePost',
      annotations: { groupId: 'buffer', groupLabel: 'Buffer',
        explanation: "Delete one Buffer post by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:buffer group-label:"Buffer"
// dex:explanation text:"Return the deleted result."
class DeletePostCompleted implements Step<MutationResult<PostDeleteResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PostDeleteResult>>();
  getStepType(): string { return 'BufferDeletePostCompleted'; }
  execute(_context: Context, result: MutationResult<PostDeleteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}
