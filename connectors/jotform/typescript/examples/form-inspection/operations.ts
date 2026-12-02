// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newGetFormStep,
  type GetFormInput,
  type FormMetadata,
  newListFormSubmissionsStep,
  type ListFormSubmissionsInput,
  type SubmissionsPage,
  newCreateFormStep,
  type CreateFormInput,
  type WriteResult,
  newUpdateFormTitleStep,
  type UpdateFormTitleInput,
  newDeleteFormStep,
  newCreateSubmissionStep,
  type CreateSubmissionInput,
  newUpdateSubmissionStep,
  type UpdateSubmissionInput,
  newDeleteSubmissionStep,
  type GetSubmissionInput,
} from '@superdurable/connector-jotform';

const ConnectionName = 'jotform';


/** Read Jotform form identity, title, and status. */
export class GetFormFlow implements Flow<GetFormInput> {
  private readonly completed = new GetFormCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'JotformGetFormTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetFormInput> {
    const operation = newGetFormStep<GetFormInput>({
      stepType: 'JotformGetForm',
      annotations: { groupId: 'jotform', groupLabel: 'Jotform',
        explanation: 'Read Jotform form identity, title, and status.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:jotform group-label:"Jotform"
// dex:explanation text:"Return the found result."
class GetFormCompleted implements Step<QueryResult<FormMetadata>> {
  readonly inputCodec = jsonCodec<QueryResult<FormMetadata>>();
  getStepType(): string { return 'JotformGetFormCompleted'; }
  execute(_context: Context, result: QueryResult<FormMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of Jotform submission metadata. */
export class ListFormSubmissionsFlow implements Flow<ListFormSubmissionsInput> {
  private readonly completed = new ListFormSubmissionsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'JotformListFormSubmissionsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListFormSubmissionsInput> {
    const operation = newListFormSubmissionsStep<ListFormSubmissionsInput>({
      stepType: 'JotformListFormSubmissions',
      annotations: { groupId: 'jotform', groupLabel: 'Jotform',
        explanation: 'List one page of Jotform submission metadata.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:jotform group-label:"Jotform"
// dex:explanation text:"Return the listed result."
class ListFormSubmissionsCompleted implements Step<QueryResult<SubmissionsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<SubmissionsPage>>();
  getStepType(): string { return 'JotformListFormSubmissionsCompleted'; }
  execute(_context: Context, result: QueryResult<SubmissionsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a titled Jotform form with the default questions. */
export class CreateFormFlow implements Flow<CreateFormInput> {
  private readonly completed = new CreateFormCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'JotformCreateFormTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateFormInput> {
    const operation = newCreateFormStep<CreateFormInput>({
      stepType: 'JotformCreateForm',
      annotations: { groupId: 'jotform', groupLabel: 'Jotform',
        explanation: 'Create a titled Jotform form with the default questions.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:jotform group-label:"Jotform"
// dex:explanation text:"Return the created result."
class CreateFormCompleted implements Step<MutationResult<WriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<WriteResult>>();
  getStepType(): string { return 'JotformCreateFormCompleted'; }
  execute(_context: Context, result: MutationResult<WriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the title of a Jotform form. */
export class UpdateFormTitleFlow implements Flow<UpdateFormTitleInput> {
  private readonly completed = new UpdateFormTitleCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'JotformUpdateFormTitleTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateFormTitleInput> {
    const operation = newUpdateFormTitleStep<UpdateFormTitleInput>({
      stepType: 'JotformUpdateFormTitle',
      annotations: { groupId: 'jotform', groupLabel: 'Jotform',
        explanation: 'Replace the title of a Jotform form.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:jotform group-label:"Jotform"
// dex:explanation text:"Return the updated result."
class UpdateFormTitleCompleted implements Step<MutationResult<WriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<WriteResult>>();
  getStepType(): string { return 'JotformUpdateFormTitleCompleted'; }
  execute(_context: Context, result: MutationResult<WriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a Jotform form by ID. */
export class DeleteFormFlow implements Flow<GetFormInput> {
  private readonly completed = new DeleteFormCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'JotformDeleteFormTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetFormInput> {
    const operation = newDeleteFormStep<GetFormInput>({
      stepType: 'JotformDeleteForm',
      annotations: { groupId: 'jotform', groupLabel: 'Jotform',
        explanation: 'Delete a Jotform form by ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:jotform group-label:"Jotform"
// dex:explanation text:"Return the deleted result."
class DeleteFormCompleted implements Step<MutationResult<WriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<WriteResult>>();
  getStepType(): string { return 'JotformDeleteFormCompleted'; }
  execute(_context: Context, result: MutationResult<WriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Submit answers to a Jotform form. */
export class CreateSubmissionFlow implements Flow<CreateSubmissionInput> {
  private readonly completed = new CreateSubmissionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'JotformCreateSubmissionTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateSubmissionInput> {
    const operation = newCreateSubmissionStep<CreateSubmissionInput>({
      stepType: 'JotformCreateSubmission',
      annotations: { groupId: 'jotform', groupLabel: 'Jotform',
        explanation: 'Submit answers to a Jotform form.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:jotform group-label:"Jotform"
// dex:explanation text:"Return the created result."
class CreateSubmissionCompleted implements Step<MutationResult<WriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<WriteResult>>();
  getStepType(): string { return 'JotformCreateSubmissionCompleted'; }
  execute(_context: Context, result: MutationResult<WriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace selected answers on a Jotform submission. */
export class UpdateSubmissionFlow implements Flow<UpdateSubmissionInput> {
  private readonly completed = new UpdateSubmissionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'JotformUpdateSubmissionTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateSubmissionInput> {
    const operation = newUpdateSubmissionStep<UpdateSubmissionInput>({
      stepType: 'JotformUpdateSubmission',
      annotations: { groupId: 'jotform', groupLabel: 'Jotform',
        explanation: 'Replace selected answers on a Jotform submission.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:jotform group-label:"Jotform"
// dex:explanation text:"Return the updated result."
class UpdateSubmissionCompleted implements Step<MutationResult<WriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<WriteResult>>();
  getStepType(): string { return 'JotformUpdateSubmissionCompleted'; }
  execute(_context: Context, result: MutationResult<WriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a Jotform submission by ID. */
export class DeleteSubmissionFlow implements Flow<GetSubmissionInput> {
  private readonly completed = new DeleteSubmissionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'JotformDeleteSubmissionTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetSubmissionInput> {
    const operation = newDeleteSubmissionStep<GetSubmissionInput>({
      stepType: 'JotformDeleteSubmission',
      annotations: { groupId: 'jotform', groupLabel: 'Jotform',
        explanation: 'Delete a Jotform submission by ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:jotform group-label:"Jotform"
// dex:explanation text:"Return the deleted result."
class DeleteSubmissionCompleted implements Step<MutationResult<WriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<WriteResult>>();
  getStepType(): string { return 'JotformDeleteSubmissionCompleted'; }
  execute(_context: Context, result: MutationResult<WriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}
