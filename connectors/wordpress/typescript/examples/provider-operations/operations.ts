// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  exactIntegerJSONCodec,
  newUpdatePostStep,
  type UpdatePostInput,
  type CreatedPost,
  newDeletePostStep,
  type DeletePostInput,
  newCreatePageStep,
  type CreatePageInput,
  type Page,
  newGetPageStep,
  type GetPageInput,
  newListPagesStep,
  type ListPagesInput,
  type PagePage,
  newUpdatePageStep,
  type UpdatePageInput,
  newDeletePageStep,
  type DeletePageInput,
  newGetUserStep,
  type GetUserInput,
  type User,
  newListUsersStep,
  type ListUsersInput,
  type UserPage,
  newUpdateUserStep,
  type UpdateUserInput,
} from '@superdurable/connector-wordpress';

const ConnectionName = 'wordpress';


/** Replace the editorial fields of a WordPress post. */
export class UpdatePostFlow implements Flow<UpdatePostInput> {
  private readonly completed = new UpdatePostCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WordPressUpdatePostTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdatePostInput> {
    const operation = newUpdatePostStep<UpdatePostInput>({
      stepType: 'WordPressUpdatePost',
      inputCodec: exactIntegerJSONCodec<UpdatePostInput>(),
      annotations: { groupId: 'wordpress', groupLabel: 'WordPress',
        explanation: 'Replace the editorial fields of a WordPress post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wordpress group-label:"WordPress"
// dex:explanation text:"Return the updated result."
class UpdatePostCompleted implements Step<MutationResult<CreatedPost>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CreatedPost>>();
  getStepType(): string { return 'WordPressUpdatePostCompleted'; }
  execute(_context: Context, result: MutationResult<CreatedPost>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Move a WordPress post to Trash. */
export class DeletePostFlow implements Flow<DeletePostInput> {
  private readonly completed = new DeletePostCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WordPressDeletePostTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeletePostInput> {
    const operation = newDeletePostStep<DeletePostInput>({
      stepType: 'WordPressDeletePost',
      inputCodec: exactIntegerJSONCodec<DeletePostInput>(),
      annotations: { groupId: 'wordpress', groupLabel: 'WordPress',
        explanation: 'Move a WordPress post to Trash.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wordpress group-label:"WordPress"
// dex:explanation text:"Return the deleted result."
class DeletePostCompleted implements Step<MutationResult<CreatedPost>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CreatedPost>>();
  getStepType(): string { return 'WordPressDeletePostCompleted'; }
  execute(_context: Context, result: MutationResult<CreatedPost>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a WordPress page. */
export class CreatePageFlow implements Flow<CreatePageInput> {
  private readonly completed = new CreatePageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WordPressCreatePageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreatePageInput> {
    const operation = newCreatePageStep<CreatePageInput>({
      stepType: 'WordPressCreatePage',
      annotations: { groupId: 'wordpress', groupLabel: 'WordPress',
        explanation: 'Create a WordPress page.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wordpress group-label:"WordPress"
// dex:explanation text:"Return the created result."
class CreatePageCompleted implements Step<MutationResult<Page>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Page>>();
  getStepType(): string { return 'WordPressCreatePageCompleted'; }
  execute(_context: Context, result: MutationResult<Page>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one WordPress page by ID. */
export class GetPageFlow implements Flow<GetPageInput> {
  private readonly completed = new GetPageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WordPressGetPageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetPageInput> {
    const operation = newGetPageStep<GetPageInput>({
      stepType: 'WordPressGetPage',
      inputCodec: exactIntegerJSONCodec<GetPageInput>(),
      annotations: { groupId: 'wordpress', groupLabel: 'WordPress',
        explanation: 'Read one WordPress page by ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wordpress group-label:"WordPress"
// dex:explanation text:"Return the found result."
class GetPageCompleted implements Step<QueryResult<Page>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<Page>>();
  getStepType(): string { return 'WordPressGetPageCompleted'; }
  execute(_context: Context, result: QueryResult<Page>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one WordPress page of pages. */
export class ListPagesFlow implements Flow<ListPagesInput> {
  private readonly completed = new ListPagesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WordPressListPagesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListPagesInput> {
    const operation = newListPagesStep<ListPagesInput>({
      stepType: 'WordPressListPages',
      inputCodec: exactIntegerJSONCodec<ListPagesInput>(),
      annotations: { groupId: 'wordpress', groupLabel: 'WordPress',
        explanation: 'List one WordPress page of pages.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wordpress group-label:"WordPress"
// dex:explanation text:"Return the listed result."
class ListPagesCompleted implements Step<QueryResult<PagePage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<PagePage>>();
  getStepType(): string { return 'WordPressListPagesCompleted'; }
  execute(_context: Context, result: QueryResult<PagePage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the editorial fields of a WordPress page. */
export class UpdatePageFlow implements Flow<UpdatePageInput> {
  private readonly completed = new UpdatePageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WordPressUpdatePageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdatePageInput> {
    const operation = newUpdatePageStep<UpdatePageInput>({
      stepType: 'WordPressUpdatePage',
      inputCodec: exactIntegerJSONCodec<UpdatePageInput>(),
      annotations: { groupId: 'wordpress', groupLabel: 'WordPress',
        explanation: 'Replace the editorial fields of a WordPress page.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wordpress group-label:"WordPress"
// dex:explanation text:"Return the updated result."
class UpdatePageCompleted implements Step<MutationResult<Page>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Page>>();
  getStepType(): string { return 'WordPressUpdatePageCompleted'; }
  execute(_context: Context, result: MutationResult<Page>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Move a WordPress page to Trash. */
export class DeletePageFlow implements Flow<DeletePageInput> {
  private readonly completed = new DeletePageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WordPressDeletePageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeletePageInput> {
    const operation = newDeletePageStep<DeletePageInput>({
      stepType: 'WordPressDeletePage',
      inputCodec: exactIntegerJSONCodec<DeletePageInput>(),
      annotations: { groupId: 'wordpress', groupLabel: 'WordPress',
        explanation: 'Move a WordPress page to Trash.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wordpress group-label:"WordPress"
// dex:explanation text:"Return the deleted result."
class DeletePageCompleted implements Step<MutationResult<Page>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Page>>();
  getStepType(): string { return 'WordPressDeletePageCompleted'; }
  execute(_context: Context, result: MutationResult<Page>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a WordPress user summary. */
export class GetUserFlow implements Flow<GetUserInput> {
  private readonly completed = new GetUserCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WordPressGetUserTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetUserInput> {
    const operation = newGetUserStep<GetUserInput>({
      stepType: 'WordPressGetUser',
      inputCodec: exactIntegerJSONCodec<GetUserInput>(),
      annotations: { groupId: 'wordpress', groupLabel: 'WordPress',
        explanation: 'Read a WordPress user summary.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wordpress group-label:"WordPress"
// dex:explanation text:"Return the found result."
class GetUserCompleted implements Step<QueryResult<User>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<User>>();
  getStepType(): string { return 'WordPressGetUserCompleted'; }
  execute(_context: Context, result: QueryResult<User>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of WordPress user summaries. */
export class ListUsersFlow implements Flow<ListUsersInput> {
  private readonly completed = new ListUsersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WordPressListUsersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListUsersInput> {
    const operation = newListUsersStep<ListUsersInput>({
      stepType: 'WordPressListUsers',
      inputCodec: exactIntegerJSONCodec<ListUsersInput>(),
      annotations: { groupId: 'wordpress', groupLabel: 'WordPress',
        explanation: 'List one page of WordPress user summaries.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wordpress group-label:"WordPress"
// dex:explanation text:"Return the listed result."
class ListUsersCompleted implements Step<QueryResult<UserPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<UserPage>>();
  getStepType(): string { return 'WordPressListUsersCompleted'; }
  execute(_context: Context, result: QueryResult<UserPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the display name of a WordPress user. */
export class UpdateUserFlow implements Flow<UpdateUserInput> {
  private readonly completed = new UpdateUserCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WordPressUpdateUserTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateUserInput> {
    const operation = newUpdateUserStep<UpdateUserInput>({
      stepType: 'WordPressUpdateUser',
      inputCodec: exactIntegerJSONCodec<UpdateUserInput>(),
      annotations: { groupId: 'wordpress', groupLabel: 'WordPress',
        explanation: 'Replace the display name of a WordPress user.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wordpress group-label:"WordPress"
// dex:explanation text:"Return the updated result."
class UpdateUserCompleted implements Step<MutationResult<User>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<User>>();
  getStepType(): string { return 'WordPressUpdateUserCompleted'; }
  execute(_context: Context, result: MutationResult<User>): StepDecision {
    return gracefulComplete(result.value);
  }
}
