// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCreateCompanyStep,
  newCreateLeadStep,
  newCreateOpportunityStep,
  newDeleteCompanyStep,
  newDeleteOpportunityStep,
  newFindLeadsByEmailStep,
  newGetActivityPagingTokenStep,
  newGetCompanyByExternalIDStep,
  newGetOpportunityByExternalIDStep,
  newListActivitiesStep,
  newListActivityTypesStep,
  newUpdateLeadStep,
  newUpsertCompanyStep,
  newUpsertLeadByEmailStep,
  newUpsertOpportunityStep,
  type ActivityPage,
  type ActivityPagingToken,
  type ActivityTypes,
  type CompanyProfile,
  type CompanyWriteResult,
  type Connection,
  type CreateCompanyInput,
  type CreateLeadInput,
  type CreateOpportunityInput,
  type CreatedLead,
  type DeleteCompanyInput,
  type DeleteOpportunityInput,
  type DeletedCompany,
  type DeletedOpportunity,
  type FindLeadsByEmailInput,
  type GetActivityPagingTokenInput,
  type GetCompanyByExternalIDInput,
  type GetOpportunityByExternalIDInput,
  type LeadProfilesPage,
  type ListActivitiesInput,
  type ListActivityTypesInput,
  type OpportunityProfile,
  type OpportunityWriteResult,
  type SyncedLead,
  type UpdateLeadInput,
  type UpdatedLead,
  type UpsertCompanyInput,
  type UpsertLeadByEmailInput,
  type UpsertOpportunityInput,
} from '@superdurable/connector-adobe-marketo';

const ConnectionName = 'adobe-marketo';


/** Read one opportunity GUID and name by its external ID. */
export class GetOpportunityByExternalIDFlow implements Flow<GetOpportunityByExternalIDInput> {
  private readonly completed = new GetOpportunityByExternalIDCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MarketoGetOpportunityByExternalIDTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetOpportunityByExternalIDInput> {
    const operation = newGetOpportunityByExternalIDStep<GetOpportunityByExternalIDInput>({
      stepType: 'MarketoGetOpportunityByExternalID',
      annotations: { groupId: 'adobe-marketo', groupLabel: 'Adobe Marketo',
        explanation: "Read one opportunity GUID and name by its external ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
// dex:explanation text:"Return the found result."
class GetOpportunityByExternalIDCompleted implements Step<QueryResult<OpportunityProfile>> {
  getStepType(): string { return 'MarketoGetOpportunityByExternalIDCompleted'; }
  execute(_context: Context, result: QueryResult<OpportunityProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one opportunity by external ID with bounded sends. */
export class CreateOpportunityFlow implements Flow<CreateOpportunityInput> {
  private readonly completed = new CreateOpportunityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MarketoCreateOpportunityTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateOpportunityInput> {
    const operation = newCreateOpportunityStep<CreateOpportunityInput>({
      stepType: 'MarketoCreateOpportunity',
      annotations: { groupId: 'adobe-marketo', groupLabel: 'Adobe Marketo',
        explanation: "Create one opportunity by external ID with bounded sends." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
// dex:explanation text:"Return the created result."
class CreateOpportunityCompleted implements Step<MutationResult<OpportunityWriteResult>> {
  getStepType(): string { return 'MarketoCreateOpportunityCompleted'; }
  execute(_context: Context, result: MutationResult<OpportunityWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create or replace an opportunity name using its external ID. */
export class UpsertOpportunityFlow implements Flow<UpsertOpportunityInput> {
  private readonly completed = new UpsertOpportunityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MarketoUpsertOpportunityTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpsertOpportunityInput> {
    const operation = newUpsertOpportunityStep<UpsertOpportunityInput>({
      stepType: 'MarketoUpsertOpportunity',
      annotations: { groupId: 'adobe-marketo', groupLabel: 'Adobe Marketo',
        explanation: "Create or replace an opportunity name using its external ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      synced: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
// dex:explanation text:"Return the synced result."
class UpsertOpportunityCompleted implements Step<MutationResult<OpportunityWriteResult>> {
  getStepType(): string { return 'MarketoUpsertOpportunityCompleted'; }
  execute(_context: Context, result: MutationResult<OpportunityWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete an opportunity by external ID. */
export class DeleteOpportunityFlow implements Flow<DeleteOpportunityInput> {
  private readonly completed = new DeleteOpportunityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MarketoDeleteOpportunityTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteOpportunityInput> {
    const operation = newDeleteOpportunityStep<DeleteOpportunityInput>({
      stepType: 'MarketoDeleteOpportunity',
      annotations: { groupId: 'adobe-marketo', groupLabel: 'Adobe Marketo',
        explanation: "Delete an opportunity by external ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
// dex:explanation text:"Return the deleted result."
class DeleteOpportunityCompleted implements Step<MutationResult<DeletedOpportunity>> {
  getStepType(): string { return 'MarketoDeleteOpportunityCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedOpportunity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one company ID and name by its external company ID. */
export class GetCompanyByExternalIDFlow implements Flow<GetCompanyByExternalIDInput> {
  private readonly completed = new GetCompanyByExternalIDCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MarketoGetCompanyByExternalIDTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetCompanyByExternalIDInput> {
    const operation = newGetCompanyByExternalIDStep<GetCompanyByExternalIDInput>({
      stepType: 'MarketoGetCompanyByExternalID',
      annotations: { groupId: 'adobe-marketo', groupLabel: 'Adobe Marketo',
        explanation: "Read one company ID and name by its external company ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
// dex:explanation text:"Return the found result."
class GetCompanyByExternalIDCompleted implements Step<QueryResult<CompanyProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<CompanyProfile>>();
  getStepType(): string { return 'MarketoGetCompanyByExternalIDCompleted'; }
  execute(_context: Context, result: QueryResult<CompanyProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one company by external ID with bounded sends. */
export class CreateCompanyFlow implements Flow<CreateCompanyInput> {
  private readonly completed = new CreateCompanyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MarketoCreateCompanyTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateCompanyInput> {
    const operation = newCreateCompanyStep<CreateCompanyInput>({
      stepType: 'MarketoCreateCompany',
      annotations: { groupId: 'adobe-marketo', groupLabel: 'Adobe Marketo',
        explanation: "Create one company by external ID with bounded sends." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
// dex:explanation text:"Return the created result."
class CreateCompanyCompleted implements Step<MutationResult<CompanyWriteResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CompanyWriteResult>>();
  getStepType(): string { return 'MarketoCreateCompanyCompleted'; }
  execute(_context: Context, result: MutationResult<CompanyWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set the name of a company by external ID. */
export class UpsertCompanyFlow implements Flow<UpsertCompanyInput> {
  private readonly completed = new UpsertCompanyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MarketoUpsertCompanyTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpsertCompanyInput> {
    const operation = newUpsertCompanyStep<UpsertCompanyInput>({
      stepType: 'MarketoUpsertCompany',
      annotations: { groupId: 'adobe-marketo', groupLabel: 'Adobe Marketo',
        explanation: "Set the name of a company by external ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      synced: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
// dex:explanation text:"Return the synced result."
class UpsertCompanyCompleted implements Step<MutationResult<CompanyWriteResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CompanyWriteResult>>();
  getStepType(): string { return 'MarketoUpsertCompanyCompleted'; }
  execute(_context: Context, result: MutationResult<CompanyWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a company by external ID. */
export class DeleteCompanyFlow implements Flow<DeleteCompanyInput> {
  private readonly completed = new DeleteCompanyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MarketoDeleteCompanyTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteCompanyInput> {
    const operation = newDeleteCompanyStep<DeleteCompanyInput>({
      stepType: 'MarketoDeleteCompany',
      annotations: { groupId: 'adobe-marketo', groupLabel: 'Adobe Marketo',
        explanation: "Delete a company by external ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
// dex:explanation text:"Return the deleted result."
class DeleteCompanyCompleted implements Step<MutationResult<DeletedCompany>> {
  getStepType(): string { return 'MarketoDeleteCompanyCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedCompany>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Get an activity cursor for an ISO 8601 date and time. */
export class GetActivityPagingTokenFlow implements Flow<GetActivityPagingTokenInput> {
  private readonly completed = new GetActivityPagingTokenCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MarketoGetActivityPagingTokenTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetActivityPagingTokenInput> {
    const operation = newGetActivityPagingTokenStep<GetActivityPagingTokenInput>({
      stepType: 'MarketoGetActivityPagingToken',
      annotations: { groupId: 'adobe-marketo', groupLabel: 'Adobe Marketo',
        explanation: "Get an activity cursor for an ISO 8601 date and time." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
// dex:explanation text:"Return the found result."
class GetActivityPagingTokenCompleted implements Step<QueryResult<ActivityPagingToken>> {
  getStepType(): string { return 'MarketoGetActivityPagingTokenCompleted'; }
  execute(_context: Context, result: QueryResult<ActivityPagingToken>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List activity type IDs and names without provider attributes. */
export class ListActivityTypesFlow implements Flow<ListActivityTypesInput> {
  private readonly completed = new ListActivityTypesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MarketoListActivityTypesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListActivityTypesInput> {
    const operation = newListActivityTypesStep<ListActivityTypesInput>({
      stepType: 'MarketoListActivityTypes',
      annotations: { groupId: 'adobe-marketo', groupLabel: 'Adobe Marketo',
        explanation: "List activity type IDs and names without provider attributes." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
// dex:explanation text:"Return the found result."
class ListActivityTypesCompleted implements Step<QueryResult<ActivityTypes>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ActivityTypes>>();
  getStepType(): string { return 'MarketoListActivityTypesCompleted'; }
  execute(_context: Context, result: QueryResult<ActivityTypes>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read selected metadata from one page of Marketo activities. */
export class ListActivitiesFlow implements Flow<ListActivitiesInput> {
  private readonly completed = new ListActivitiesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MarketoListActivitiesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListActivitiesInput> {
    const operation = newListActivitiesStep<ListActivitiesInput>({
      stepType: 'MarketoListActivities',
      inputCodec: exactIntegerJSONCodec<ListActivitiesInput>(),
      annotations: { groupId: 'adobe-marketo', groupLabel: 'Adobe Marketo',
        explanation: "Read selected metadata from one page of Marketo activities." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
// dex:explanation text:"Return the found result."
class ListActivitiesCompleted implements Step<QueryResult<ActivityPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ActivityPage>>();
  getStepType(): string { return 'MarketoListActivitiesCompleted'; }
  execute(_context: Context, result: QueryResult<ActivityPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one lead by email with createOnly and bounded sends. */
export class CreateLeadFlow implements Flow<CreateLeadInput> {
  private readonly completed = new CreateLeadCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MarketoCreateLeadTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateLeadInput> {
    const operation = newCreateLeadStep<CreateLeadInput>({
      stepType: 'MarketoCreateLead',
      annotations: { groupId: 'adobe-marketo', groupLabel: 'Adobe Marketo',
        explanation: "Create one lead by email with createOnly and bounded sends." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
// dex:explanation text:"Return the created result."
class CreateLeadCompleted implements Step<MutationResult<CreatedLead>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CreatedLead>>();
  getStepType(): string { return 'MarketoCreateLeadCompleted'; }
  execute(_context: Context, result: MutationResult<CreatedLead>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set the selected name fields of one lead by email. */
export class UpsertLeadByEmailFlow implements Flow<UpsertLeadByEmailInput> {
  private readonly completed = new UpsertLeadByEmailCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MarketoUpsertLeadByEmailTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpsertLeadByEmailInput> {
    const operation = newUpsertLeadByEmailStep<UpsertLeadByEmailInput>({
      stepType: 'MarketoUpsertLeadByEmail',
      annotations: { groupId: 'adobe-marketo', groupLabel: 'Adobe Marketo',
        explanation: "Set the selected name fields of one lead by email." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      synced: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
// dex:explanation text:"Return the synced result."
class UpsertLeadByEmailCompleted implements Step<MutationResult<SyncedLead>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SyncedLead>>();
  getStepType(): string { return 'MarketoUpsertLeadByEmailCompleted'; }
  execute(_context: Context, result: MutationResult<SyncedLead>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one page of lead IDs and names for the given email. */
export class FindLeadsByEmailFlow implements Flow<FindLeadsByEmailInput> {
  private readonly completed = new FindLeadsByEmailCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MarketoFindLeadsByEmailTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<FindLeadsByEmailInput> {
    const operation = newFindLeadsByEmailStep<FindLeadsByEmailInput>({
      stepType: 'MarketoFindLeadsByEmail',
      annotations: { groupId: 'adobe-marketo', groupLabel: 'Adobe Marketo',
        explanation: "Read one page of lead IDs and names for the given email." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
// dex:explanation text:"Return the found result."
class FindLeadsByEmailCompleted implements Step<QueryResult<LeadProfilesPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<LeadProfilesPage>>();
  getStepType(): string { return 'MarketoFindLeadsByEmailCompleted'; }
  execute(_context: Context, result: QueryResult<LeadProfilesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set the selected names of one lead by ID. */
export class UpdateLeadFlow implements Flow<UpdateLeadInput> {
  private readonly completed = new UpdateLeadCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'MarketoUpdateLeadTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateLeadInput> {
    const operation = newUpdateLeadStep<UpdateLeadInput>({
      stepType: 'MarketoUpdateLead',
      inputCodec: exactIntegerJSONCodec<UpdateLeadInput>(),
      annotations: { groupId: 'adobe-marketo', groupLabel: 'Adobe Marketo',
        explanation: "Set the selected names of one lead by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adobe-marketo group-label:"Adobe Marketo"
// dex:explanation text:"Return the updated result."
class UpdateLeadCompleted implements Step<MutationResult<UpdatedLead>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<UpdatedLead>>();
  getStepType(): string { return 'MarketoUpdateLeadCompleted'; }
  execute(_context: Context, result: MutationResult<UpdatedLead>): StepDecision {
    return gracefulComplete(result.value);
  }
}
