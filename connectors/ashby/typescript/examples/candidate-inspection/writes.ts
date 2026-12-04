// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type ApplicationSummary,
  type CancelInterviewEventInput,
  type CancelInterviewScheduleInput,
  type CandidateProfile,
  type CandidateProjectInput,
  type CandidateTagInput,
  type DeleteApplicationInput,
  type DeletedApplication,
  type FeedbackSubmissionReceipt,
  type InterviewScheduleSummary,
  type JobSummary,
  type SetApplicationSourceInput,
  type SetJobStatusInput,
  type SubmitApplicationFeedbackInput,
  type TransferApplicationInput,
  type UpdateCandidateInput,
  type UpdateJobTitleInput,
  newSubmitApplicationFeedbackStep,
  newCancelInterviewScheduleStep,
  newCancelInterviewEventStep,
  newTransferApplicationStep,
  newSetApplicationSourceStep,
  newDeleteApplicationStep,
  newUpdateJobTitleStep,
  newSetJobStatusStep,
  newAddCandidateProjectStep,
  newRemoveCandidateProjectStep,
  newAddCandidateTagStep,
  newRemoveCandidateTagStep,
  newUpdateCandidateStep,
} from '@superdurable/connector-ashby';

const ConnectionName = 'ashby';


/** Submit or replace feedback for an interview event and user. */
export class SubmitApplicationFeedbackFlow implements Flow<SubmitApplicationFeedbackInput> {
  private readonly completed = new SubmitApplicationFeedbackCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbySubmitApplicationFeedbackTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<SubmitApplicationFeedbackInput> {
    const operation = newSubmitApplicationFeedbackStep<SubmitApplicationFeedbackInput>({
      stepType: 'AshbySubmitApplicationFeedback',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Submit or replace feedback for an interview event and user." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      submitted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class SubmitApplicationFeedbackCompleted implements Step<MutationResult<FeedbackSubmissionReceipt>> {
  getStepType(): string { return 'AshbySubmitApplicationFeedbackCompleted'; }
  execute(context: Context, result: MutationResult<FeedbackSubmissionReceipt>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Cancel an existing interview schedule. */
export class CancelInterviewScheduleFlow implements Flow<CancelInterviewScheduleInput> {
  private readonly completed = new CancelInterviewScheduleCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyCancelInterviewScheduleTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<CancelInterviewScheduleInput> {
    const operation = newCancelInterviewScheduleStep<CancelInterviewScheduleInput>({
      stepType: 'AshbyCancelInterviewSchedule',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Cancel an existing interview schedule." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      cancelled: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class CancelInterviewScheduleCompleted implements Step<MutationResult<InterviewScheduleSummary>> {
  getStepType(): string { return 'AshbyCancelInterviewScheduleCompleted'; }
  execute(context: Context, result: MutationResult<InterviewScheduleSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Cancel one event on an API-created interview schedule. */
export class CancelInterviewEventFlow implements Flow<CancelInterviewEventInput> {
  private readonly completed = new CancelInterviewEventCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyCancelInterviewEventTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<CancelInterviewEventInput> {
    const operation = newCancelInterviewEventStep<CancelInterviewEventInput>({
      stepType: 'AshbyCancelInterviewEvent',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Cancel one event on an API-created interview schedule." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      cancelled: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class CancelInterviewEventCompleted implements Step<MutationResult<InterviewScheduleSummary>> {
  getStepType(): string { return 'AshbyCancelInterviewEventCompleted'; }
  execute(context: Context, result: MutationResult<InterviewScheduleSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Transfer an Ashby application to an absolute job and stage. */
export class TransferApplicationFlow implements Flow<TransferApplicationInput> {
  private readonly completed = new TransferApplicationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyTransferApplicationTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<TransferApplicationInput> {
    const operation = newTransferApplicationStep<TransferApplicationInput>({
      stepType: 'AshbyTransferApplication',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Transfer an Ashby application to an absolute job and stage." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      transferred: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class TransferApplicationCompleted implements Step<MutationResult<ApplicationSummary>> {
  getStepType(): string { return 'AshbyTransferApplicationCompleted'; }
  execute(context: Context, result: MutationResult<ApplicationSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace an Ashby application's source. */
export class SetApplicationSourceFlow implements Flow<SetApplicationSourceInput> {
  private readonly completed = new SetApplicationSourceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbySetApplicationSourceTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<SetApplicationSourceInput> {
    const operation = newSetApplicationSourceStep<SetApplicationSourceInput>({
      stepType: 'AshbySetApplicationSource',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Replace an Ashby application's source." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      set: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class SetApplicationSourceCompleted implements Step<MutationResult<ApplicationSummary>> {
  getStepType(): string { return 'AshbySetApplicationSourceCompleted'; }
  execute(context: Context, result: MutationResult<ApplicationSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete an Ashby application by ID. */
export class DeleteApplicationFlow implements Flow<DeleteApplicationInput> {
  private readonly completed = new DeleteApplicationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyDeleteApplicationTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<DeleteApplicationInput> {
    const operation = newDeleteApplicationStep<DeleteApplicationInput>({
      stepType: 'AshbyDeleteApplication',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Delete an Ashby application by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class DeleteApplicationCompleted implements Step<MutationResult<DeletedApplication>> {
  getStepType(): string { return 'AshbyDeleteApplicationCompleted'; }
  execute(context: Context, result: MutationResult<DeletedApplication>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace an Ashby job title by ID. */
export class UpdateJobTitleFlow implements Flow<UpdateJobTitleInput> {
  private readonly completed = new UpdateJobTitleCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyUpdateJobTitleTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<UpdateJobTitleInput> {
    const operation = newUpdateJobTitleStep<UpdateJobTitleInput>({
      stepType: 'AshbyUpdateJobTitle',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Replace an Ashby job title by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class UpdateJobTitleCompleted implements Step<MutationResult<JobSummary>> {
  getStepType(): string { return 'AshbyUpdateJobTitleCompleted'; }
  execute(context: Context, result: MutationResult<JobSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Set an Ashby job status to Draft, Open, Closed, or Archived. */
export class SetJobStatusFlow implements Flow<SetJobStatusInput> {
  private readonly completed = new SetJobStatusCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbySetJobStatusTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<SetJobStatusInput> {
    const operation = newSetJobStatusStep<SetJobStatusInput>({
      stepType: 'AshbySetJobStatus',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Set an Ashby job status to Draft, Open, Closed, or Archived." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      set: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class SetJobStatusCompleted implements Step<MutationResult<JobSummary>> {
  getStepType(): string { return 'AshbySetJobStatusCompleted'; }
  execute(context: Context, result: MutationResult<JobSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Add a candidate to an existing Ashby project. */
export class AddCandidateProjectFlow implements Flow<CandidateProjectInput> {
  private readonly completed = new AddCandidateProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyAddCandidateProjectTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<CandidateProjectInput> {
    const operation = newAddCandidateProjectStep<CandidateProjectInput>({
      stepType: 'AshbyAddCandidateProject',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Add a candidate to an existing Ashby project." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      added: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class AddCandidateProjectCompleted implements Step<MutationResult<CandidateProfile>> {
  getStepType(): string { return 'AshbyAddCandidateProjectCompleted'; }
  execute(context: Context, result: MutationResult<CandidateProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Remove a candidate from an Ashby project. */
export class RemoveCandidateProjectFlow implements Flow<CandidateProjectInput> {
  private readonly completed = new RemoveCandidateProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyRemoveCandidateProjectTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<CandidateProjectInput> {
    const operation = newRemoveCandidateProjectStep<CandidateProjectInput>({
      stepType: 'AshbyRemoveCandidateProject',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Remove a candidate from an Ashby project." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      removed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class RemoveCandidateProjectCompleted implements Step<MutationResult<CandidateProfile>> {
  getStepType(): string { return 'AshbyRemoveCandidateProjectCompleted'; }
  execute(context: Context, result: MutationResult<CandidateProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Add an existing tag to a candidate. */
export class AddCandidateTagFlow implements Flow<CandidateTagInput> {
  private readonly completed = new AddCandidateTagCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyAddCandidateTagTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<CandidateTagInput> {
    const operation = newAddCandidateTagStep<CandidateTagInput>({
      stepType: 'AshbyAddCandidateTag',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Add an existing tag to a candidate." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      added: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class AddCandidateTagCompleted implements Step<MutationResult<CandidateProfile>> {
  getStepType(): string { return 'AshbyAddCandidateTagCompleted'; }
  execute(context: Context, result: MutationResult<CandidateProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Remove an existing tag from a candidate. */
export class RemoveCandidateTagFlow implements Flow<CandidateTagInput> {
  private readonly completed = new RemoveCandidateTagCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyRemoveCandidateTagTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<CandidateTagInput> {
    const operation = newRemoveCandidateTagStep<CandidateTagInput>({
      stepType: 'AshbyRemoveCandidateTag',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Remove an existing tag from a candidate." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      removed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class RemoveCandidateTagCompleted implements Step<MutationResult<CandidateProfile>> {
  getStepType(): string { return 'AshbyRemoveCandidateTagCompleted'; }
  execute(context: Context, result: MutationResult<CandidateProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace a candidate's display name by ID. */
export class UpdateCandidateFlow implements Flow<UpdateCandidateInput> {
  private readonly completed = new UpdateCandidateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'AshbyUpdateCandidateTypeScript'; }
  /** Register the Ashby operation and completion Steps. */
  getSteps(): StepList<UpdateCandidateInput> {
    const operation = newUpdateCandidateStep<UpdateCandidateInput>({
      stepType: 'AshbyUpdateCandidate',
      annotations: { groupId: 'ashby', groupLabel: 'Ashby', explanation: "Replace a candidate's display name by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:ashby group-label:"Ashby"
// dex:explanation text:"Return the successful result."
class UpdateCandidateCompleted implements Step<MutationResult<CandidateProfile>> {
  getStepType(): string { return 'AshbyUpdateCandidateCompleted'; }
  execute(context: Context, result: MutationResult<CandidateProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
