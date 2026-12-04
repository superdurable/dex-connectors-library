// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newGetUserStep,
  type GetUserInput,
  type UserProfile,
  newGetSubredditStep,
  type GetSubredditInput,
  type Subreddit,
  newGetSubredditRulesStep,
  type GetSubredditRulesInput,
  type SubredditRules,
  newSearchSubredditsStep,
  type SearchSubredditsInput,
  type SubredditPage,
  newListSubredditsStep,
  type ListSubredditsInput,
  newListPostCommentsStep,
  type ListPostCommentsInput,
  type CommentPage,
} from '@superdurable/connector-reddit';

const ConnectionName = 'reddit';


/** Read one public Reddit profile. */
export class GetUserFlow implements Flow<GetUserInput> {
  private readonly completed = new GetUserCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RedditGetUserTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetUserInput> {
    const operation = newGetUserStep<GetUserInput>({
      stepType: 'RedditGetUser',
      annotations: { groupId: 'reddit', groupLabel: 'Reddit',
        explanation: 'Read one public Reddit profile.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:reddit group-label:"Reddit"
// dex:explanation text:"Return the found result."
class GetUserCompleted implements Step<QueryResult<UserProfile>> {
  readonly inputCodec = jsonCodec<QueryResult<UserProfile>>();
  getStepType(): string { return 'RedditGetUserCompleted'; }
  execute(_context: Context, result: QueryResult<UserProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read the public details of a subreddit. */
export class GetSubredditFlow implements Flow<GetSubredditInput> {
  private readonly completed = new GetSubredditCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RedditGetSubredditTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetSubredditInput> {
    const operation = newGetSubredditStep<GetSubredditInput>({
      stepType: 'RedditGetSubreddit',
      annotations: { groupId: 'reddit', groupLabel: 'Reddit',
        explanation: 'Read the public details of a subreddit.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:reddit group-label:"Reddit"
// dex:explanation text:"Return the found result."
class GetSubredditCompleted implements Step<QueryResult<Subreddit>> {
  readonly inputCodec = jsonCodec<QueryResult<Subreddit>>();
  getStepType(): string { return 'RedditGetSubredditCompleted'; }
  execute(_context: Context, result: QueryResult<Subreddit>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read the public rules of a subreddit. */
export class GetSubredditRulesFlow implements Flow<GetSubredditRulesInput> {
  private readonly completed = new GetSubredditRulesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RedditGetSubredditRulesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetSubredditRulesInput> {
    const operation = newGetSubredditRulesStep<GetSubredditRulesInput>({
      stepType: 'RedditGetSubredditRules',
      annotations: { groupId: 'reddit', groupLabel: 'Reddit',
        explanation: 'Read the public rules of a subreddit.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:reddit group-label:"Reddit"
// dex:explanation text:"Return the found result."
class GetSubredditRulesCompleted implements Step<QueryResult<SubredditRules>> {
  readonly inputCodec = jsonCodec<QueryResult<SubredditRules>>();
  getStepType(): string { return 'RedditGetSubredditRulesCompleted'; }
  execute(_context: Context, result: QueryResult<SubredditRules>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Search for public subreddits. */
export class SearchSubredditsFlow implements Flow<SearchSubredditsInput> {
  private readonly completed = new SearchSubredditsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RedditSearchSubredditsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SearchSubredditsInput> {
    const operation = newSearchSubredditsStep<SearchSubredditsInput>({
      stepType: 'RedditSearchSubreddits',
      annotations: { groupId: 'reddit', groupLabel: 'Reddit',
        explanation: 'Search for public subreddits.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      searched: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:reddit group-label:"Reddit"
// dex:explanation text:"Return the searched result."
class SearchSubredditsCompleted implements Step<QueryResult<SubredditPage>> {
  readonly inputCodec = jsonCodec<QueryResult<SubredditPage>>();
  getStepType(): string { return 'RedditSearchSubredditsCompleted'; }
  execute(_context: Context, result: QueryResult<SubredditPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one page from a subreddit directory. */
export class ListSubredditsFlow implements Flow<ListSubredditsInput> {
  private readonly completed = new ListSubredditsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RedditListSubredditsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListSubredditsInput> {
    const operation = newListSubredditsStep<ListSubredditsInput>({
      stepType: 'RedditListSubreddits',
      annotations: { groupId: 'reddit', groupLabel: 'Reddit',
        explanation: 'Read one page from a subreddit directory.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:reddit group-label:"Reddit"
// dex:explanation text:"Return the listed result."
class ListSubredditsCompleted implements Step<QueryResult<SubredditPage>> {
  readonly inputCodec = jsonCodec<QueryResult<SubredditPage>>();
  getStepType(): string { return 'RedditListSubredditsCompleted'; }
  execute(_context: Context, result: QueryResult<SubredditPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read the top-level comments on one post. */
export class ListPostCommentsFlow implements Flow<ListPostCommentsInput> {
  private readonly completed = new ListPostCommentsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RedditListPostCommentsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListPostCommentsInput> {
    const operation = newListPostCommentsStep<ListPostCommentsInput>({
      stepType: 'RedditListPostComments',
      annotations: { groupId: 'reddit', groupLabel: 'Reddit',
        explanation: 'Read the top-level comments on one post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:reddit group-label:"Reddit"
// dex:explanation text:"Return the listed result."
class ListPostCommentsCompleted implements Step<QueryResult<CommentPage>> {
  readonly inputCodec = jsonCodec<QueryResult<CommentPage>>();
  getStepType(): string { return 'RedditListPostCommentsCompleted'; }
  execute(_context: Context, result: QueryResult<CommentPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
