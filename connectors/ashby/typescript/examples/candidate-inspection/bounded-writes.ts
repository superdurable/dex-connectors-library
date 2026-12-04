// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type ApplicationSummary,
  type CandidateNoteSummary,
  type CandidateProfile,
  type ChangeApplicationStageInput,
  type CreateApplicationInput,
  type CreateCandidateInput,
  type CreateCandidateNoteInput,
  type CreateInterviewScheduleInput,
  type CreateJobInput,
  type FeedbackRequestReceipt,
  type InterviewScheduleSummary,
  type JobSummary,
  type RequestApplicationFeedbackInput,
  newRequestApplicationFeedbackStep,
  newCreateInterviewScheduleStep,
  newCreateApplicationStep,
  newChangeApplicationStageStep,
  newCreateJobStep,
  newCreateCandidateNoteStep,
  newCreateCandidateStep,
} from '@superdurable/connector-ashby';

const ConnectionName = 'ashby';


/** Request feedback from an interviewer for one application. */
export class RequestApplicationFeedbackFlow implements Flow<RequestApplicationFeedbackInput> {
  private readonly completed = new RequestApplicationFeedbackCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyRequestApplicationFeedbackTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<RequestApplicationFeedbackInput> {
    const operation = newRequestApplicationFeedbackStep<RequestApplicationFeedbackInput>({
      stepType: 'AshbyRequestApplicationFeedback',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Request feedback from an interviewer for one application." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      requested: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class RequestApplicationFeedbackCompleted implements Step<MutationResult<FeedbackRequestReceipt>> {
  getStepType(): string { return 'AshbyRequestApplicationFeedbackCompleted'; }
  execute(context: Context, result: MutationResult<FeedbackRequestReceipt>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a scheduled interview event for an application. */
export class CreateInterviewScheduleFlow implements Flow<CreateInterviewScheduleInput> {
  private readonly completed = new CreateInterviewScheduleCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyCreateInterviewScheduleTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<CreateInterviewScheduleInput> {
    const operation = newCreateInterviewScheduleStep<CreateInterviewScheduleInput>({
      stepType: 'AshbyCreateInterviewSchedule',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Create a scheduled interview event for an application." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class CreateInterviewScheduleCompleted implements Step<MutationResult<InterviewScheduleSummary>> {
  getStepType(): string { return 'AshbyCreateInterviewScheduleCompleted'; }
  execute(context: Context, result: MutationResult<InterviewScheduleSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Consider an existing candidate for an Ashby job. */
export class CreateApplicationFlow implements Flow<CreateApplicationInput> {
  private readonly completed = new CreateApplicationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyCreateApplicationTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<CreateApplicationInput> {
    const operation = newCreateApplicationStep<CreateApplicationInput>({
      stepType: 'AshbyCreateApplication',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Consider an existing candidate for an Ashby job." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class CreateApplicationCompleted implements Step<MutationResult<ApplicationSummary>> {
  getStepType(): string { return 'AshbyCreateApplicationCompleted'; }
  execute(context: Context, result: MutationResult<ApplicationSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Move an Ashby application to an absolute interview stage. */
export class ChangeApplicationStageFlow implements Flow<ChangeApplicationStageInput> {
  private readonly completed = new ChangeApplicationStageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyChangeApplicationStageTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<ChangeApplicationStageInput> {
    const operation = newChangeApplicationStageStep<ChangeApplicationStageInput>({
      stepType: 'AshbyChangeApplicationStage',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Move an Ashby application to an absolute interview stage." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      changed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class ChangeApplicationStageCompleted implements Step<MutationResult<ApplicationSummary>> {
  getStepType(): string { return 'AshbyChangeApplicationStageCompleted'; }
  execute(context: Context, result: MutationResult<ApplicationSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create an Ashby job with a title, team, and location. */
export class CreateJobFlow implements Flow<CreateJobInput> {
  private readonly completed = new CreateJobCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyCreateJobTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<CreateJobInput> {
    const operation = newCreateJobStep<CreateJobInput>({
      stepType: 'AshbyCreateJob',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Create an Ashby job with a title, team, and location." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class CreateJobCompleted implements Step<MutationResult<JobSummary>> {
  getStepType(): string { return 'AshbyCreateJobCompleted'; }
  execute(context: Context, result: MutationResult<JobSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a plaintext note on a candidate, omitting its content from the result. */
export class CreateCandidateNoteFlow implements Flow<CreateCandidateNoteInput> {
  private readonly completed = new CreateCandidateNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyCreateCandidateNoteTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<CreateCandidateNoteInput> {
    const operation = newCreateCandidateNoteStep<CreateCandidateNoteInput>({
      stepType: 'AshbyCreateCandidateNote',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Create a plaintext note on a candidate, omitting its content from the result." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class CreateCandidateNoteCompleted implements Step<MutationResult<CandidateNoteSummary>> {
  getStepType(): string { return 'AshbyCreateCandidateNoteCompleted'; }
  execute(context: Context, result: MutationResult<CandidateNoteSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a candidate with a display name; a duplicate after an ambiguous send may be acceptable. */
export class CreateCandidateFlow implements Flow<CreateCandidateInput> {
  private readonly completed = new CreateCandidateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyCreateCandidateTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<CreateCandidateInput> {
    const operation = newCreateCandidateStep<CreateCandidateInput>({
      stepType: 'AshbyCreateCandidate',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Create a candidate with a display name; a duplicate after an ambiguous send may be acceptable." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class CreateCandidateCompleted implements Step<MutationResult<CandidateProfile>> {
  getStepType(): string { return 'AshbyCreateCandidateCompleted'; }
  execute(context: Context, result: MutationResult<CandidateProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
