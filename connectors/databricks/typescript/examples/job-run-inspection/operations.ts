// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newCreateJobStep,
  type CreateJobInput,
  type JobSummary,
  newUpdateJobNameStep,
  type UpdateJobNameInput,
  newDeleteJobStep,
  type DeleteJobInput,
  type DeletedJob,
  newListJobsStep,
  type ListJobsInput,
  type JobPage,
  newGetJobStep,
  type GetJobInput,
  newListJobRunsStep,
  type ListJobRunsInput,
  type JobRunPage,
  newRunJobStep,
  type RunJobInput,
  type StartedJobRun,
  newCancelJobRunStep,
  type CancelJobRunInput,
  type CancelledJobRun,
} from '@superdurable/connector-databricks';

const ConnectionName = 'databricks';


/** Create a notebook job on a Databricks cluster. */
export class CreateJobFlow implements Flow<CreateJobInput> {
  private readonly completed = new CreateJobCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DatabricksCreateJobTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateJobInput> {
    const operation = newCreateJobStep<CreateJobInput>({
      stepType: 'DatabricksCreateJob',
      annotations: { groupId: 'databricks', groupLabel: 'Databricks',
        explanation: 'Create a notebook job on a Databricks cluster.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:databricks group-label:"Databricks"
// dex:explanation text:"Return the created result."
class CreateJobCompleted implements Step<MutationResult<JobSummary>> {
  readonly inputCodec = jsonCodec<MutationResult<JobSummary>>();
  getStepType(): string { return 'DatabricksCreateJobCompleted'; }
  execute(_context: Context, result: MutationResult<JobSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the name of a Databricks job. */
export class UpdateJobNameFlow implements Flow<UpdateJobNameInput> {
  private readonly completed = new UpdateJobNameCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DatabricksUpdateJobNameTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateJobNameInput> {
    const operation = newUpdateJobNameStep<UpdateJobNameInput>({
      stepType: 'DatabricksUpdateJobName',
      annotations: { groupId: 'databricks', groupLabel: 'Databricks',
        explanation: 'Replace the name of a Databricks job.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:databricks group-label:"Databricks"
// dex:explanation text:"Return the updated result."
class UpdateJobNameCompleted implements Step<MutationResult<JobSummary>> {
  readonly inputCodec = jsonCodec<MutationResult<JobSummary>>();
  getStepType(): string { return 'DatabricksUpdateJobNameCompleted'; }
  execute(_context: Context, result: MutationResult<JobSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a saved Databricks job by ID. */
export class DeleteJobFlow implements Flow<DeleteJobInput> {
  private readonly completed = new DeleteJobCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DatabricksDeleteJobTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteJobInput> {
    const operation = newDeleteJobStep<DeleteJobInput>({
      stepType: 'DatabricksDeleteJob',
      annotations: { groupId: 'databricks', groupLabel: 'Databricks',
        explanation: 'Delete a saved Databricks job by ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:databricks group-label:"Databricks"
// dex:explanation text:"Return the deleted result."
class DeleteJobCompleted implements Step<MutationResult<DeletedJob>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedJob>>();
  getStepType(): string { return 'DatabricksDeleteJobCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedJob>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of jobs and their names. */
export class ListJobsFlow implements Flow<ListJobsInput> {
  private readonly completed = new ListJobsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DatabricksListJobsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListJobsInput> {
    const operation = newListJobsStep<ListJobsInput>({
      stepType: 'DatabricksListJobs',
      annotations: { groupId: 'databricks', groupLabel: 'Databricks',
        explanation: 'List one page of jobs and their names.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:databricks group-label:"Databricks"
// dex:explanation text:"Return the listed result."
class ListJobsCompleted implements Step<QueryResult<JobPage>> {
  readonly inputCodec = jsonCodec<QueryResult<JobPage>>();
  getStepType(): string { return 'DatabricksListJobsCompleted'; }
  execute(_context: Context, result: QueryResult<JobPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a Databricks job ID and name. */
export class GetJobFlow implements Flow<GetJobInput> {
  private readonly completed = new GetJobCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DatabricksGetJobTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetJobInput> {
    const operation = newGetJobStep<GetJobInput>({
      stepType: 'DatabricksGetJob',
      annotations: { groupId: 'databricks', groupLabel: 'Databricks',
        explanation: 'Read a Databricks job ID and name.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:databricks group-label:"Databricks"
// dex:explanation text:"Return the found result."
class GetJobCompleted implements Step<QueryResult<JobSummary>> {
  readonly inputCodec = jsonCodec<QueryResult<JobSummary>>();
  getStepType(): string { return 'DatabricksGetJobCompleted'; }
  execute(_context: Context, result: QueryResult<JobSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of runs for a Databricks job. */
export class ListJobRunsFlow implements Flow<ListJobRunsInput> {
  private readonly completed = new ListJobRunsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DatabricksListJobRunsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListJobRunsInput> {
    const operation = newListJobRunsStep<ListJobRunsInput>({
      stepType: 'DatabricksListJobRuns',
      annotations: { groupId: 'databricks', groupLabel: 'Databricks',
        explanation: 'List one page of runs for a Databricks job.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:databricks group-label:"Databricks"
// dex:explanation text:"Return the listed result."
class ListJobRunsCompleted implements Step<QueryResult<JobRunPage>> {
  readonly inputCodec = jsonCodec<QueryResult<JobRunPage>>();
  getStepType(): string { return 'DatabricksListJobRunsCompleted'; }
  execute(_context: Context, result: QueryResult<JobRunPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Start a Databricks job using the Dex call ID as a repeat token. */
export class RunJobFlow implements Flow<RunJobInput> {
  private readonly completed = new RunJobCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DatabricksRunJobTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<RunJobInput> {
    const operation = newRunJobStep<RunJobInput>({
      stepType: 'DatabricksRunJob',
      annotations: { groupId: 'databricks', groupLabel: 'Databricks',
        explanation: 'Start a Databricks job using the Dex call ID as a repeat token.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      started: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:databricks group-label:"Databricks"
// dex:explanation text:"Return the started result."
class RunJobCompleted implements Step<MutationResult<StartedJobRun>> {
  readonly inputCodec = jsonCodec<MutationResult<StartedJobRun>>();
  getStepType(): string { return 'DatabricksRunJobCompleted'; }
  execute(_context: Context, result: MutationResult<StartedJobRun>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Ask Databricks to cancel a job run. */
export class CancelJobRunFlow implements Flow<CancelJobRunInput> {
  private readonly completed = new CancelJobRunCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DatabricksCancelJobRunTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CancelJobRunInput> {
    const operation = newCancelJobRunStep<CancelJobRunInput>({
      stepType: 'DatabricksCancelJobRun',
      annotations: { groupId: 'databricks', groupLabel: 'Databricks',
        explanation: 'Ask Databricks to cancel a job run.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      cancelled: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:databricks group-label:"Databricks"
// dex:explanation text:"Return the cancelled result."
class CancelJobRunCompleted implements Step<MutationResult<CancelledJobRun>> {
  readonly inputCodec = jsonCodec<MutationResult<CancelledJobRun>>();
  getStepType(): string { return 'DatabricksCancelJobRunCompleted'; }
  execute(_context: Context, result: MutationResult<CancelledJobRun>): StepDecision {
    return gracefulComplete(result.value);
  }
}
