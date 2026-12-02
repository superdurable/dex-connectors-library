// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newCreateCollectorStep,
  newCreateSurveyStep,
  newDeleteCollectorStep,
  newDeleteResponseStep,
  newDeleteSurveyStep,
  newGetCollectorStep,
  newGetSurveyStep,
  newListCollectorsStep,
  newListResponsesStep,
  newUpdateCollectorStep,
  newUpdateSurveyStep,
  type CollectorMetadata,
  type CollectorsPage,
  type Connection,
  type CreateCollectorInput,
  type CreateSurveyInput,
  type DeleteCollectorInput,
  type DeleteCollectorOutput,
  type DeleteResponseInput,
  type DeleteResponseOutput,
  type DeleteSurveyInput,
  type DeleteSurveyOutput,
  type GetCollectorInput,
  type GetSurveyInput,
  type ListCollectorsInput,
  type ListResponsesInput,
  type ResponseIDsPage,
  type SurveyMetadata,
  type UpdateCollectorInput,
  type UpdateSurveyInput,
} from '@superdurable/connector-surveymonkey';

const ConnectionName = 'surveymonkey';


/** Read one survey's metadata. */
export class GetSurveyFlow implements Flow<GetSurveyInput> {
  private readonly completed = new GetSurveyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SurveyMonkeyGetSurveyTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetSurveyInput> {
    const operation = newGetSurveyStep<GetSurveyInput>({
      stepType: 'SurveyMonkeyGetSurvey',
      annotations: { groupId: 'surveymonkey', groupLabel: 'SurveyMonkey',
        explanation: "Read one survey's metadata." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:surveymonkey group-label:"SurveyMonkey"
// dex:explanation text:"Return the found result."
class GetSurveyCompleted implements Step<QueryResult<SurveyMetadata>> {
  getStepType(): string { return 'SurveyMonkeyGetSurveyCompleted'; }
  execute(_context: Context, result: QueryResult<SurveyMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create an empty survey with a title. */
export class CreateSurveyFlow implements Flow<CreateSurveyInput> {
  private readonly completed = new CreateSurveyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SurveyMonkeyCreateSurveyTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateSurveyInput> {
    const operation = newCreateSurveyStep<CreateSurveyInput>({
      stepType: 'SurveyMonkeyCreateSurvey',
      annotations: { groupId: 'surveymonkey', groupLabel: 'SurveyMonkey',
        explanation: "Create an empty survey with a title." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:surveymonkey group-label:"SurveyMonkey"
// dex:explanation text:"Return the created result."
class CreateSurveyCompleted implements Step<MutationResult<SurveyMetadata>> {
  getStepType(): string { return 'SurveyMonkeyCreateSurveyCompleted'; }
  execute(_context: Context, result: MutationResult<SurveyMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the survey title. */
export class UpdateSurveyFlow implements Flow<UpdateSurveyInput> {
  private readonly completed = new UpdateSurveyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SurveyMonkeyUpdateSurveyTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateSurveyInput> {
    const operation = newUpdateSurveyStep<UpdateSurveyInput>({
      stepType: 'SurveyMonkeyUpdateSurvey',
      annotations: { groupId: 'surveymonkey', groupLabel: 'SurveyMonkey',
        explanation: "Replace the survey title." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:surveymonkey group-label:"SurveyMonkey"
// dex:explanation text:"Return the updated result."
class UpdateSurveyCompleted implements Step<MutationResult<SurveyMetadata>> {
  getStepType(): string { return 'SurveyMonkeyUpdateSurveyCompleted'; }
  execute(_context: Context, result: MutationResult<SurveyMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a survey by ID. */
export class DeleteSurveyFlow implements Flow<DeleteSurveyInput> {
  private readonly completed = new DeleteSurveyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SurveyMonkeyDeleteSurveyTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteSurveyInput> {
    const operation = newDeleteSurveyStep<DeleteSurveyInput>({
      stepType: 'SurveyMonkeyDeleteSurvey',
      annotations: { groupId: 'surveymonkey', groupLabel: 'SurveyMonkey',
        explanation: "Delete a survey by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:surveymonkey group-label:"SurveyMonkey"
// dex:explanation text:"Return the deleted result."
class DeleteSurveyCompleted implements Step<MutationResult<DeleteSurveyOutput>> {
  getStepType(): string { return 'SurveyMonkeyDeleteSurveyCompleted'; }
  execute(_context: Context, result: MutationResult<DeleteSurveyOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of a survey's collectors. */
export class ListCollectorsFlow implements Flow<ListCollectorsInput> {
  private readonly completed = new ListCollectorsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SurveyMonkeyListCollectorsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCollectorsInput> {
    const operation = newListCollectorsStep<ListCollectorsInput>({
      stepType: 'SurveyMonkeyListCollectors',
      annotations: { groupId: 'surveymonkey', groupLabel: 'SurveyMonkey',
        explanation: "List one page of a survey's collectors." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:surveymonkey group-label:"SurveyMonkey"
// dex:explanation text:"Return the listed result."
class ListCollectorsCompleted implements Step<QueryResult<CollectorsPage>> {
  getStepType(): string { return 'SurveyMonkeyListCollectorsCompleted'; }
  execute(_context: Context, result: QueryResult<CollectorsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a collector's metadata. */
export class GetCollectorFlow implements Flow<GetCollectorInput> {
  private readonly completed = new GetCollectorCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SurveyMonkeyGetCollectorTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetCollectorInput> {
    const operation = newGetCollectorStep<GetCollectorInput>({
      stepType: 'SurveyMonkeyGetCollector',
      annotations: { groupId: 'surveymonkey', groupLabel: 'SurveyMonkey',
        explanation: "Read a collector's metadata." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:surveymonkey group-label:"SurveyMonkey"
// dex:explanation text:"Return the found result."
class GetCollectorCompleted implements Step<QueryResult<CollectorMetadata>> {
  getStepType(): string { return 'SurveyMonkeyGetCollectorCompleted'; }
  execute(_context: Context, result: QueryResult<CollectorMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a named weblink collector. */
export class CreateCollectorFlow implements Flow<CreateCollectorInput> {
  private readonly completed = new CreateCollectorCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SurveyMonkeyCreateCollectorTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateCollectorInput> {
    const operation = newCreateCollectorStep<CreateCollectorInput>({
      stepType: 'SurveyMonkeyCreateCollector',
      annotations: { groupId: 'surveymonkey', groupLabel: 'SurveyMonkey',
        explanation: "Create a named weblink collector." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:surveymonkey group-label:"SurveyMonkey"
// dex:explanation text:"Return the created result."
class CreateCollectorCompleted implements Step<MutationResult<CollectorMetadata>> {
  getStepType(): string { return 'SurveyMonkeyCreateCollectorCompleted'; }
  execute(_context: Context, result: MutationResult<CollectorMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the collector name. */
export class UpdateCollectorFlow implements Flow<UpdateCollectorInput> {
  private readonly completed = new UpdateCollectorCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SurveyMonkeyUpdateCollectorTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateCollectorInput> {
    const operation = newUpdateCollectorStep<UpdateCollectorInput>({
      stepType: 'SurveyMonkeyUpdateCollector',
      annotations: { groupId: 'surveymonkey', groupLabel: 'SurveyMonkey',
        explanation: "Replace the collector name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:surveymonkey group-label:"SurveyMonkey"
// dex:explanation text:"Return the updated result."
class UpdateCollectorCompleted implements Step<MutationResult<CollectorMetadata>> {
  getStepType(): string { return 'SurveyMonkeyUpdateCollectorCompleted'; }
  execute(_context: Context, result: MutationResult<CollectorMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a collector by ID. */
export class DeleteCollectorFlow implements Flow<DeleteCollectorInput> {
  private readonly completed = new DeleteCollectorCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SurveyMonkeyDeleteCollectorTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteCollectorInput> {
    const operation = newDeleteCollectorStep<DeleteCollectorInput>({
      stepType: 'SurveyMonkeyDeleteCollector',
      annotations: { groupId: 'surveymonkey', groupLabel: 'SurveyMonkey',
        explanation: "Delete a collector by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:surveymonkey group-label:"SurveyMonkey"
// dex:explanation text:"Return the deleted result."
class DeleteCollectorCompleted implements Step<MutationResult<DeleteCollectorOutput>> {
  getStepType(): string { return 'SurveyMonkeyDeleteCollectorCompleted'; }
  execute(_context: Context, result: MutationResult<DeleteCollectorOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of response IDs. */
export class ListResponsesFlow implements Flow<ListResponsesInput> {
  private readonly completed = new ListResponsesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SurveyMonkeyListResponsesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListResponsesInput> {
    const operation = newListResponsesStep<ListResponsesInput>({
      stepType: 'SurveyMonkeyListResponses',
      annotations: { groupId: 'surveymonkey', groupLabel: 'SurveyMonkey',
        explanation: "List one page of response IDs." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:surveymonkey group-label:"SurveyMonkey"
// dex:explanation text:"Return the listed result."
class ListResponsesCompleted implements Step<QueryResult<ResponseIDsPage>> {
  getStepType(): string { return 'SurveyMonkeyListResponsesCompleted'; }
  execute(_context: Context, result: QueryResult<ResponseIDsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a response from its collector. */
export class DeleteResponseFlow implements Flow<DeleteResponseInput> {
  private readonly completed = new DeleteResponseCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SurveyMonkeyDeleteResponseTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteResponseInput> {
    const operation = newDeleteResponseStep<DeleteResponseInput>({
      stepType: 'SurveyMonkeyDeleteResponse',
      annotations: { groupId: 'surveymonkey', groupLabel: 'SurveyMonkey',
        explanation: "Delete a response from its collector." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:surveymonkey group-label:"SurveyMonkey"
// dex:explanation text:"Return the deleted result."
class DeleteResponseCompleted implements Step<MutationResult<DeleteResponseOutput>> {
  getStepType(): string { return 'SurveyMonkeyDeleteResponseCompleted'; }
  execute(_context: Context, result: MutationResult<DeleteResponseOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}
