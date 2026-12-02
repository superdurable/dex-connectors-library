// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  exactIntegerJSONCodec,
  type GetInterviewInput,
  type GetNoteInput,
  type GetPostingInput,
  type GetUserInput,
  type InterviewSummary,
  type InterviewsPage,
  type ListInterviewsInput,
  type ListNotesInput,
  type ListOpportunitiesInput,
  type ListPostingsInput,
  type ListUsersInput,
  type NoteSummary,
  type NotesPage,
  type OpportunitiesPage,
  type Posting,
  type PostingsPage,
  type UserSummary,
  type UsersPage,
  newListOpportunitiesStep,
  newGetPostingStep,
  newListPostingsStep,
  newGetNoteStep,
  newListNotesStep,
  newGetInterviewStep,
  newListInterviewsStep,
  newGetUserStep,
  newListUsersStep,
} from '@superdurable/connector-lever';

const ConnectionName = 'lever';


/** List one page of opportunities with optional email and stage filters. */
export class ListOpportunitiesFlow implements Flow<ListOpportunitiesInput> {
  private readonly completed = new ListOpportunitiesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverListOpportunitiesTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<ListOpportunitiesInput> {
    const operation = newListOpportunitiesStep<ListOpportunitiesInput>({
      stepType: 'LeverListOpportunities',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "List one page of opportunities with optional email and stage filters." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class ListOpportunitiesCompleted implements Step<QueryResult<OpportunitiesPage>> {
  getStepType(): string { return 'LeverListOpportunitiesCompleted'; }
  execute(context: Context, result: QueryResult<OpportunitiesPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read selected fields of one Lever job posting. */
export class GetPostingFlow implements Flow<GetPostingInput> {
  private readonly completed = new GetPostingCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverGetPostingTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<GetPostingInput> {
    const operation = newGetPostingStep<GetPostingInput>({
      stepType: 'LeverGetPosting',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Read selected fields of one Lever job posting." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class GetPostingCompleted implements Step<QueryResult<Posting>> {
  getStepType(): string { return 'LeverGetPostingCompleted'; }
  execute(context: Context, result: QueryResult<Posting>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List selected fields of Lever job postings, optionally filtered by state. */
export class ListPostingsFlow implements Flow<ListPostingsInput> {
  private readonly completed = new ListPostingsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverListPostingsTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<ListPostingsInput> {
    const operation = newListPostingsStep<ListPostingsInput>({
      stepType: 'LeverListPostings',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "List selected fields of Lever job postings, optionally filtered by state." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class ListPostingsCompleted implements Step<QueryResult<PostingsPage>> {
  getStepType(): string { return 'LeverListPostingsCompleted'; }
  execute(context: Context, result: QueryResult<PostingsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read the metadata of one opportunity note without exposing its text. */
export class GetNoteFlow implements Flow<GetNoteInput> {
  private readonly completed = new GetNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverGetNoteTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<GetNoteInput> {
    const operation = newGetNoteStep<GetNoteInput>({
      stepType: 'LeverGetNote',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Read the metadata of one opportunity note without exposing its text." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class GetNoteCompleted implements Step<QueryResult<NoteSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<NoteSummary>>();
  getStepType(): string { return 'LeverGetNoteCompleted'; }
  execute(context: Context, result: QueryResult<NoteSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List metadata for one opportunity's notes without exposing note text. */
export class ListNotesFlow implements Flow<ListNotesInput> {
  private readonly completed = new ListNotesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverListNotesTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<ListNotesInput> {
    const operation = newListNotesStep<ListNotesInput>({
      stepType: 'LeverListNotes',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "List metadata for one opportunity's notes without exposing note text." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class ListNotesCompleted implements Step<QueryResult<NotesPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<NotesPage>>();
  getStepType(): string { return 'LeverListNotesCompleted'; }
  execute(context: Context, result: QueryResult<NotesPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read schedule metadata for one interview. */
export class GetInterviewFlow implements Flow<GetInterviewInput> {
  private readonly completed = new GetInterviewCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverGetInterviewTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<GetInterviewInput> {
    const operation = newGetInterviewStep<GetInterviewInput>({
      stepType: 'LeverGetInterview',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Read schedule metadata for one interview." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class GetInterviewCompleted implements Step<QueryResult<InterviewSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<InterviewSummary>>();
  getStepType(): string { return 'LeverGetInterviewCompleted'; }
  execute(context: Context, result: QueryResult<InterviewSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List interview schedule metadata for one opportunity. */
export class ListInterviewsFlow implements Flow<ListInterviewsInput> {
  private readonly completed = new ListInterviewsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverListInterviewsTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<ListInterviewsInput> {
    const operation = newListInterviewsStep<ListInterviewsInput>({
      stepType: 'LeverListInterviews',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "List interview schedule metadata for one opportunity." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class ListInterviewsCompleted implements Step<QueryResult<InterviewsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<InterviewsPage>>();
  getStepType(): string { return 'LeverListInterviewsCompleted'; }
  execute(context: Context, result: QueryResult<InterviewsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read role and activation state for one Lever user. */
export class GetUserFlow implements Flow<GetUserInput> {
  private readonly completed = new GetUserCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverGetUserTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<GetUserInput> {
    const operation = newGetUserStep<GetUserInput>({
      stepType: 'LeverGetUser',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Read role and activation state for one Lever user." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class GetUserCompleted implements Step<QueryResult<UserSummary>> {
  getStepType(): string { return 'LeverGetUserCompleted'; }
  execute(context: Context, result: QueryResult<UserSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List Lever user role and activation metadata, optionally by email. */
export class ListUsersFlow implements Flow<ListUsersInput> {
  private readonly completed = new ListUsersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverListUsersTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<ListUsersInput> {
    const operation = newListUsersStep<ListUsersInput>({
      stepType: 'LeverListUsers',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "List Lever user role and activation metadata, optionally by email." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class ListUsersCompleted implements Step<QueryResult<UsersPage>> {
  getStepType(): string { return 'LeverListUsersCompleted'; }
  execute(context: Context, result: QueryResult<UsersPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
