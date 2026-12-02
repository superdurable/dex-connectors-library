// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type ApplicationFeedbackPage,
  type ApplicationPage,
  type ApplicationSummary,
  type CandidateNotePage,
  type CandidatePage,
  type CandidateProjectPage,
  type CandidateSearchResults,
  type GetApplicationInput,
  type GetInterviewInput,
  type GetInterviewScheduleInput,
  type GetJobInput,
  type InterviewPage,
  type InterviewSchedulePage,
  type InterviewScheduleSummary,
  type InterviewSummary,
  type JobPage,
  type JobSearchResults,
  type JobSummary,
  type ListApplicationFeedbackInput,
  type ListApplicationsInput,
  type ListCandidateNotesInput,
  type ListCandidateProjectsInput,
  type ListCandidatesInput,
  type ListInterviewSchedulesInput,
  type ListInterviewsInput,
  type ListJobsInput,
  type SearchCandidatesInput,
  type SearchJobsInput,
  newListApplicationFeedbackStep,
  newListInterviewsStep,
  newGetInterviewStep,
  newListInterviewSchedulesStep,
  newGetInterviewScheduleStep,
  newListApplicationsStep,
  newGetApplicationStep,
  newListJobsStep,
  newGetJobStep,
  newSearchJobsStep,
  newListCandidateNotesStep,
  newListCandidateProjectsStep,
  newSearchCandidatesStep,
  newListCandidatesStep,
} from '@superdurable/connector-ashby';

const ConnectionName = 'ashby';


/** List feedback submission identities for one application. */
export class ListApplicationFeedbackFlow implements Flow<ListApplicationFeedbackInput> {
  private readonly completed = new ListApplicationFeedbackCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyListApplicationFeedbackTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<ListApplicationFeedbackInput> {
    const operation = newListApplicationFeedbackStep<ListApplicationFeedbackInput>({
      stepType: 'AshbyListApplicationFeedback',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "List feedback submission identities for one application." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class ListApplicationFeedbackCompleted implements Step<QueryResult<ApplicationFeedbackPage>> {
  getStepType(): string { return 'AshbyListApplicationFeedbackCompleted'; }
  execute(context: Context, result: QueryResult<ApplicationFeedbackPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List Ashby interview identities and types. */
export class ListInterviewsFlow implements Flow<ListInterviewsInput> {
  private readonly completed = new ListInterviewsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyListInterviewsTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<ListInterviewsInput> {
    const operation = newListInterviewsStep<ListInterviewsInput>({
      stepType: 'AshbyListInterviews',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "List Ashby interview identities and types." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class ListInterviewsCompleted implements Step<QueryResult<InterviewPage>> {
  getStepType(): string { return 'AshbyListInterviewsCompleted'; }
  execute(context: Context, result: QueryResult<InterviewPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one Ashby interview identity. */
export class GetInterviewFlow implements Flow<GetInterviewInput> {
  private readonly completed = new GetInterviewCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyGetInterviewTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<GetInterviewInput> {
    const operation = newGetInterviewStep<GetInterviewInput>({
      stepType: 'AshbyGetInterview',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Read one Ashby interview identity." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class GetInterviewCompleted implements Step<QueryResult<InterviewSummary>> {
  getStepType(): string { return 'AshbyGetInterviewCompleted'; }
  execute(context: Context, result: QueryResult<InterviewSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List interview schedules for an application. */
export class ListInterviewSchedulesFlow implements Flow<ListInterviewSchedulesInput> {
  private readonly completed = new ListInterviewSchedulesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyListInterviewSchedulesTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<ListInterviewSchedulesInput> {
    const operation = newListInterviewSchedulesStep<ListInterviewSchedulesInput>({
      stepType: 'AshbyListInterviewSchedules',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "List interview schedules for an application." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class ListInterviewSchedulesCompleted implements Step<QueryResult<InterviewSchedulePage>> {
  getStepType(): string { return 'AshbyListInterviewSchedulesCompleted'; }
  execute(context: Context, result: QueryResult<InterviewSchedulePage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one Ashby interview schedule. */
export class GetInterviewScheduleFlow implements Flow<GetInterviewScheduleInput> {
  private readonly completed = new GetInterviewScheduleCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyGetInterviewScheduleTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<GetInterviewScheduleInput> {
    const operation = newGetInterviewScheduleStep<GetInterviewScheduleInput>({
      stepType: 'AshbyGetInterviewSchedule',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Read one Ashby interview schedule." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class GetInterviewScheduleCompleted implements Step<QueryResult<InterviewScheduleSummary>> {
  getStepType(): string { return 'AshbyGetInterviewScheduleCompleted'; }
  execute(context: Context, result: QueryResult<InterviewScheduleSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List a bounded page of Ashby application identities. */
export class ListApplicationsFlow implements Flow<ListApplicationsInput> {
  private readonly completed = new ListApplicationsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyListApplicationsTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<ListApplicationsInput> {
    const operation = newListApplicationsStep<ListApplicationsInput>({
      stepType: 'AshbyListApplications',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "List a bounded page of Ashby application identities." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class ListApplicationsCompleted implements Step<QueryResult<ApplicationPage>> {
  getStepType(): string { return 'AshbyListApplicationsCompleted'; }
  execute(context: Context, result: QueryResult<ApplicationPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one Ashby application identity and stage. */
export class GetApplicationFlow implements Flow<GetApplicationInput> {
  private readonly completed = new GetApplicationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyGetApplicationTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<GetApplicationInput> {
    const operation = newGetApplicationStep<GetApplicationInput>({
      stepType: 'AshbyGetApplication',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Read one Ashby application identity and stage." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class GetApplicationCompleted implements Step<QueryResult<ApplicationSummary>> {
  getStepType(): string { return 'AshbyGetApplicationCompleted'; }
  execute(context: Context, result: QueryResult<ApplicationSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List a bounded page of Ashby job identities. */
export class ListJobsFlow implements Flow<ListJobsInput> {
  private readonly completed = new ListJobsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyListJobsTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<ListJobsInput> {
    const operation = newListJobsStep<ListJobsInput>({
      stepType: 'AshbyListJobs',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "List a bounded page of Ashby job identities." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class ListJobsCompleted implements Step<QueryResult<JobPage>> {
  getStepType(): string { return 'AshbyListJobsCompleted'; }
  execute(context: Context, result: QueryResult<JobPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one Ashby job identity and status. */
export class GetJobFlow implements Flow<GetJobInput> {
  private readonly completed = new GetJobCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyGetJobTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<GetJobInput> {
    const operation = newGetJobStep<GetJobInput>({
      stepType: 'AshbyGetJob',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Read one Ashby job identity and status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class GetJobCompleted implements Step<QueryResult<JobSummary>> {
  getStepType(): string { return 'AshbyGetJobCompleted'; }
  execute(context: Context, result: QueryResult<JobSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Search Ashby jobs by title or requisition ID. */
export class SearchJobsFlow implements Flow<SearchJobsInput> {
  private readonly completed = new SearchJobsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbySearchJobsTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<SearchJobsInput> {
    const operation = newSearchJobsStep<SearchJobsInput>({
      stepType: 'AshbySearchJobs',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Search Ashby jobs by title or requisition ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class SearchJobsCompleted implements Step<QueryResult<JobSearchResults>> {
  getStepType(): string { return 'AshbySearchJobsCompleted'; }
  execute(context: Context, result: QueryResult<JobSearchResults>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List note identities for a candidate without exposing content or author details. */
export class ListCandidateNotesFlow implements Flow<ListCandidateNotesInput> {
  private readonly completed = new ListCandidateNotesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyListCandidateNotesTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<ListCandidateNotesInput> {
    const operation = newListCandidateNotesStep<ListCandidateNotesInput>({
      stepType: 'AshbyListCandidateNotes',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "List note identities for a candidate without exposing content or author details." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class ListCandidateNotesCompleted implements Step<QueryResult<CandidateNotePage>> {
  getStepType(): string { return 'AshbyListCandidateNotesCompleted'; }
  execute(context: Context, result: QueryResult<CandidateNotePage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List a bounded page of projects associated with one candidate. */
export class ListCandidateProjectsFlow implements Flow<ListCandidateProjectsInput> {
  private readonly completed = new ListCandidateProjectsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyListCandidateProjectsTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<ListCandidateProjectsInput> {
    const operation = newListCandidateProjectsStep<ListCandidateProjectsInput>({
      stepType: 'AshbyListCandidateProjects',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "List a bounded page of projects associated with one candidate." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class ListCandidateProjectsCompleted implements Step<QueryResult<CandidateProjectPage>> {
  getStepType(): string { return 'AshbyListCandidateProjectsCompleted'; }
  execute(context: Context, result: QueryResult<CandidateProjectPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Search candidate identities by name or email, omitting contact information from results. */
export class SearchCandidatesFlow implements Flow<SearchCandidatesInput> {
  private readonly completed = new SearchCandidatesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbySearchCandidatesTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<SearchCandidatesInput> {
    const operation = newSearchCandidatesStep<SearchCandidatesInput>({
      stepType: 'AshbySearchCandidates',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Search candidate identities by name or email, omitting contact information from results." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class SearchCandidatesCompleted implements Step<QueryResult<CandidateSearchResults>> {
  getStepType(): string { return 'AshbySearchCandidatesCompleted'; }
  execute(context: Context, result: QueryResult<CandidateSearchResults>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List a bounded page of candidate identities without contact information. */
export class ListCandidatesFlow implements Flow<ListCandidatesInput> {
  private readonly completed = new ListCandidatesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyListCandidatesTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<ListCandidatesInput> {
    const operation = newListCandidatesStep<ListCandidatesInput>({
      stepType: 'AshbyListCandidates',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "List a bounded page of candidate identities without contact information." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class ListCandidatesCompleted implements Step<QueryResult<CandidatePage>> {
  getStepType(): string { return 'AshbyListCandidatesCompleted'; }
  execute(context: Context, result: QueryResult<CandidatePage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
