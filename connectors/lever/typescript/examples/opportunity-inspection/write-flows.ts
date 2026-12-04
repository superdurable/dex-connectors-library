// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  exactIntegerJSONCodec,
  type CreateInterviewInput,
  type CreateNoteInput,
  type CreateOpportunityInput,
  type CreatePostingInput,
  type CreateUserInput,
  type CreatedOpportunity,
  type DeleteInterviewInput,
  type DeleteNoteInput,
  type InterviewIdentity,
  type InterviewSummary,
  type NoteIdentity,
  type OpportunityArchiveState,
  type OpportunityStage,
  type Posting,
  type SetOpportunityArchiveStateInput,
  type SetUserActivationInput,
  type UpdateInterviewInput,
  type UpdateNoteInput,
  type UpdateOpportunityStageInput,
  type UpdatePostingInput,
  type UpdateUserInput,
  type UserSummary,
  newUpdateOpportunityStageStep,
  newSetOpportunityArchiveStateStep,
  newUpdatePostingStep,
  newUpdateNoteStep,
  newDeleteNoteStep,
  newUpdateInterviewStep,
  newDeleteInterviewStep,
  newUpdateUserStep,
  newDeactivateUserStep,
  newReactivateUserStep,
  newCreateOpportunityStep,
  newCreatePostingStep,
  newCreateNoteStep,
  newCreateInterviewStep,
  newCreateUserStep,
} from '@superdurable/connector-lever';

const ConnectionName = 'lever';


/** Replace an opportunity's current stage with a selected stage UID. */
export class UpdateOpportunityStageFlow implements Flow<UpdateOpportunityStageInput> {
  private readonly completed = new UpdateOpportunityStageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverUpdateOpportunityStageTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<UpdateOpportunityStageInput> {
    const operation = newUpdateOpportunityStageStep<UpdateOpportunityStageInput>({
      stepType: 'LeverUpdateOpportunityStage',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Replace an opportunity's current stage with a selected stage UID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class UpdateOpportunityStageCompleted implements Step<MutationResult<OpportunityStage>> {
  getStepType(): string { return 'LeverUpdateOpportunityStageCompleted'; }
  execute(context: Context, result: MutationResult<OpportunityStage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Archive an opportunity with a reason UID or unarchive it when the reason is blank. */
export class SetOpportunityArchiveStateFlow implements Flow<SetOpportunityArchiveStateInput> {
  private readonly completed = new SetOpportunityArchiveStateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverSetOpportunityArchiveStateTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<SetOpportunityArchiveStateInput> {
    const operation = newSetOpportunityArchiveStateStep<SetOpportunityArchiveStateInput>({
      stepType: 'LeverSetOpportunityArchiveState',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Archive an opportunity with a reason UID or unarchive it when the reason is blank." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class SetOpportunityArchiveStateCompleted implements Step<MutationResult<OpportunityArchiveState>> {
  getStepType(): string { return 'LeverSetOpportunityArchiveStateCompleted'; }
  execute(context: Context, result: MutationResult<OpportunityArchiveState>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Set a posting's title and state to absolute values. */
export class UpdatePostingFlow implements Flow<UpdatePostingInput> {
  private readonly completed = new UpdatePostingCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverUpdatePostingTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<UpdatePostingInput> {
    const operation = newUpdatePostingStep<UpdatePostingInput>({
      stepType: 'LeverUpdatePosting',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Set a posting's title and state to absolute values." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class UpdatePostingCompleted implements Step<MutationResult<Posting>> {
  getStepType(): string { return 'LeverUpdatePostingCompleted'; }
  execute(context: Context, result: MutationResult<Posting>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace all comments of an API-created note. */
export class UpdateNoteFlow implements Flow<UpdateNoteInput> {
  private readonly completed = new UpdateNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverUpdateNoteTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<UpdateNoteInput> {
    const operation = newUpdateNoteStep<UpdateNoteInput>({
      stepType: 'LeverUpdateNote',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Replace all comments of an API-created note." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class UpdateNoteCompleted implements Step<MutationResult<NoteIdentity>> {
  getStepType(): string { return 'LeverUpdateNoteCompleted'; }
  execute(context: Context, result: MutationResult<NoteIdentity>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete an API-created opportunity note. */
export class DeleteNoteFlow implements Flow<DeleteNoteInput> {
  private readonly completed = new DeleteNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverDeleteNoteTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<DeleteNoteInput> {
    const operation = newDeleteNoteStep<DeleteNoteInput>({
      stepType: 'LeverDeleteNote',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Delete an API-created opportunity note." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class DeleteNoteCompleted implements Step<MutationResult<NoteIdentity>> {
  getStepType(): string { return 'LeverDeleteNoteCompleted'; }
  execute(context: Context, result: MutationResult<NoteIdentity>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace the schedule and metadata of an externally managed interview. */
export class UpdateInterviewFlow implements Flow<UpdateInterviewInput> {
  private readonly completed = new UpdateInterviewCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverUpdateInterviewTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<UpdateInterviewInput> {
    const operation = newUpdateInterviewStep<UpdateInterviewInput>({
      stepType: 'LeverUpdateInterview',
      inputCodec: exactIntegerJSONCodec<UpdateInterviewInput>(),
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Replace the schedule and metadata of an externally managed interview." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class UpdateInterviewCompleted implements Step<MutationResult<InterviewSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InterviewSummary>>();
  getStepType(): string { return 'LeverUpdateInterviewCompleted'; }
  execute(context: Context, result: MutationResult<InterviewSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete an interview from an externally managed panel. */
export class DeleteInterviewFlow implements Flow<DeleteInterviewInput> {
  private readonly completed = new DeleteInterviewCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverDeleteInterviewTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<DeleteInterviewInput> {
    const operation = newDeleteInterviewStep<DeleteInterviewInput>({
      stepType: 'LeverDeleteInterview',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Delete an interview from an externally managed panel." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class DeleteInterviewCompleted implements Step<MutationResult<InterviewIdentity>> {
  getStepType(): string { return 'LeverDeleteInterviewCompleted'; }
  execute(context: Context, result: MutationResult<InterviewIdentity>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace a Lever user's name, email, role, and optional directory fields. */
export class UpdateUserFlow implements Flow<UpdateUserInput> {
  private readonly completed = new UpdateUserCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverUpdateUserTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<UpdateUserInput> {
    const operation = newUpdateUserStep<UpdateUserInput>({
      stepType: 'LeverUpdateUser',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Replace a Lever user's name, email, role, and optional directory fields." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class UpdateUserCompleted implements Step<MutationResult<UserSummary>> {
  getStepType(): string { return 'LeverUpdateUserCompleted'; }
  execute(context: Context, result: MutationResult<UserSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Disable login for one Lever user. */
export class DeactivateUserFlow implements Flow<SetUserActivationInput> {
  private readonly completed = new DeactivateUserCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverDeactivateUserTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<SetUserActivationInput> {
    const operation = newDeactivateUserStep<SetUserActivationInput>({
      stepType: 'LeverDeactivateUser',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Disable login for one Lever user." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class DeactivateUserCompleted implements Step<MutationResult<UserSummary>> {
  getStepType(): string { return 'LeverDeactivateUserCompleted'; }
  execute(context: Context, result: MutationResult<UserSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Restore login for one Lever user. */
export class ReactivateUserFlow implements Flow<SetUserActivationInput> {
  private readonly completed = new ReactivateUserCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverReactivateUserTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<SetUserActivationInput> {
    const operation = newReactivateUserStep<SetUserActivationInput>({
      stepType: 'LeverReactivateUser',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Restore login for one Lever user." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class ReactivateUserCompleted implements Step<MutationResult<UserSummary>> {
  getStepType(): string { return 'LeverReactivateUserCompleted'; }
  execute(context: Context, result: MutationResult<UserSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create one candidate opportunity using a name and email address. */
export class CreateOpportunityFlow implements Flow<CreateOpportunityInput> {
  private readonly completed = new CreateOpportunityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverCreateOpportunityTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<CreateOpportunityInput> {
    const operation = newCreateOpportunityStep<CreateOpportunityInput>({
      stepType: 'LeverCreateOpportunity',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Create one candidate opportunity using a name and email address." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class CreateOpportunityCompleted implements Step<MutationResult<CreatedOpportunity>> {
  getStepType(): string { return 'LeverCreateOpportunityCompleted'; }
  execute(context: Context, result: MutationResult<CreatedOpportunity>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a draft job posting with required team, department, and location categories. */
export class CreatePostingFlow implements Flow<CreatePostingInput> {
  private readonly completed = new CreatePostingCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverCreatePostingTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<CreatePostingInput> {
    const operation = newCreatePostingStep<CreatePostingInput>({
      stepType: 'LeverCreatePosting',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Create a draft job posting with required team, department, and location categories." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class CreatePostingCompleted implements Step<MutationResult<Posting>> {
  getStepType(): string { return 'LeverCreatePostingCompleted'; }
  execute(context: Context, result: MutationResult<Posting>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a note on one opportunity. */
export class CreateNoteFlow implements Flow<CreateNoteInput> {
  private readonly completed = new CreateNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverCreateNoteTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<CreateNoteInput> {
    const operation = newCreateNoteStep<CreateNoteInput>({
      stepType: 'LeverCreateNote',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Create a note on one opportunity." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class CreateNoteCompleted implements Step<MutationResult<NoteIdentity>> {
  getStepType(): string { return 'LeverCreateNoteCompleted'; }
  execute(context: Context, result: MutationResult<NoteIdentity>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Schedule an interview on an externally managed panel. */
export class CreateInterviewFlow implements Flow<CreateInterviewInput> {
  private readonly completed = new CreateInterviewCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverCreateInterviewTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<CreateInterviewInput> {
    const operation = newCreateInterviewStep<CreateInterviewInput>({
      stepType: 'LeverCreateInterview',
      inputCodec: exactIntegerJSONCodec<CreateInterviewInput>(),
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Schedule an interview on an externally managed panel." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class CreateInterviewCompleted implements Step<MutationResult<InterviewSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InterviewSummary>>();
  getStepType(): string { return 'LeverCreateInterviewCompleted'; }
  execute(context: Context, result: MutationResult<InterviewSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a Lever user with an explicit access role. */
export class CreateUserFlow implements Flow<CreateUserInput> {
  private readonly completed = new CreateUserCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'LeverCreateUserTypeScript'; }
  /** Register the Lever operation and completion Steps. */
  getSteps(): StepList<CreateUserInput> {
    const operation = newCreateUserStep<CreateUserInput>({
      stepType: 'LeverCreateUser',
      annotations: { groupId: 'lever', groupLabel: 'Lever', explanation: "Create a Lever user with an explicit access role." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:lever group-label:"Lever"
// dex:explanation text:"Return the successful result."
class CreateUserCompleted implements Step<MutationResult<UserSummary>> {
  getStepType(): string { return 'LeverCreateUserCompleted'; }
  execute(context: Context, result: MutationResult<UserSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
