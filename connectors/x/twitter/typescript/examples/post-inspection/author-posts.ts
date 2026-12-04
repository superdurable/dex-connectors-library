// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  goTo,
  gracefulComplete,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetUserStep,
  newSearchRecentPostsStep,
  type Connection,
  type PostPage,
  type SearchRecentPostsInput,
  type UserMetadata,
} from '@superdurable/connector-x-twitter';
const ConnectionName = 'x-twitter';

/** Select an author by public handle. */
export interface AuthorSelection {
  /** X handle without the leading @. */
  username: string;
}

/** Verify an author's profile and return the first page of their recent public Posts. */
export class AuthorPostsFlow implements Flow<AuthorSelection> {
  private readonly profile;
  private readonly search;
  private readonly searchAuthor = new SearchAuthor();
  private readonly complete = new ReturnPage();

  /** Bind both queries to the same project connection. */
  constructor(connection: Connection) {
    this.profile = newGetUserStep<AuthorSelection>({
      stepType: 'ReadAuthorProfile',
      connection,
      connectionName: ConnectionName,
      annotations: { groupId: 'x', groupLabel: 'X', explanation: 'Verify the public author profile.' },
      mapToOperationInput: (request) => ({ username: request.username }),
      found: new StepRef('SearchVerifiedAuthor'),
    });
    this.search = newSearchRecentPostsStep<SearchRecentPostsInput>({
      stepType: 'ReadRecentAuthorPosts',
      connection,
      connectionName: ConnectionName,
      annotations: {
        groupId: 'x',
        groupLabel: 'X',
        explanation: 'Read the first page of recent Posts by the author.',
      },
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnRecentAuthorPosts'),
    });
  }
  /** Return the registered Flow identity. */
  getFlowType(): string {
    return 'XRecentAuthorPostsTypeScript';
  }
  /** Register the lookups and their result handlers. */
  getSteps(): StepList<AuthorSelection> {
    return StepList.startStep(this.profile).otherSteps(this.searchAuthor, this.search, this.complete);
  }
  /** Only the final page is returned. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}

// dex:group group-id:x group-label:"X"
// dex:explanation text:"Search the last seven days using the handle returned by X."
class SearchAuthor implements Step<QueryResult<UserMetadata>> {
  getStepType(): string {
    return 'SearchVerifiedAuthor';
  }
  execute(_context: Context, result: QueryResult<UserMetadata>): StepDecision {
    return goTo(new StepRef('ReadRecentAuthorPosts'), {
      query: 'from:' + result.value.username,
      maxResults: 10,
    });
  }
}

// dex:group group-id:x group-label:"X"
// dex:explanation text:"Return the matching Posts and continuation token."
class ReturnPage implements Step<QueryResult<PostPage>> {
  getStepType(): string {
    return 'ReturnRecentAuthorPosts';
  }
  execute(_context: Context, result: QueryResult<PostPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
