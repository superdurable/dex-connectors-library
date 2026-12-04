// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type AccountSummary,
  type AccountWriteOutput,
  type AccountsPage,
  type ActivitiesPage,
  type ActivitySummary,
  type ActivityWriteOutput,
  type ContactSummary,
  type ContactWriteOutput,
  type ContactsPage,
  type CreateAccountInput,
  type CreateActivityInput,
  type CreateContactInput,
  type CreateLeadInput,
  type CreateOpportunityInput,
  type DeleteAccountInput,
  type DeleteActivityInput,
  type DeleteContactInput,
  type DeleteLeadInput,
  type DeleteOpportunityInput,
  type GetAccountInput,
  type GetActivityInput,
  type GetLeadInput,
  type GetOpportunityInput,
  type LeadSummary,
  type LeadWriteOutput,
  type LeadsPage,
  type ListAccountsInput,
  type ListActivitiesInput,
  type ListContactsInput,
  type ListLeadsInput,
  type ListOpportunitiesInput,
  type OpportunitiesPage,
  type OpportunitySummary,
  type OpportunityWriteOutput,
  type UpdateAccountInput,
  type UpdateActivityInput,
  type UpdateContactInput,
  type UpdateLeadInput,
  type UpdateOpportunityInput,
  newGetLeadStep,
  newListLeadsStep,
  newCreateLeadStep,
  newUpdateLeadStep,
  newDeleteLeadStep,
  newGetAccountStep,
  newListAccountsStep,
  newCreateAccountStep,
  newUpdateAccountStep,
  newDeleteAccountStep,
  newGetOpportunityStep,
  newListOpportunitiesStep,
  newCreateOpportunityStep,
  newUpdateOpportunityStep,
  newDeleteOpportunityStep,
  newGetActivityStep,
  newListActivitiesStep,
  newCreateActivityStep,
  newUpdateActivityStep,
  newDeleteActivityStep,
  newListContactsStep,
  newCreateContactStep,
  newUpdateContactStep,
  newDeleteContactStep,
} from '@superdurable/connector-creatio';

const ConnectionName = 'creatio';


/** Read one lead's UUID and name through OData 4. */
export class GetLeadFlow implements Flow<GetLeadInput> {
  private readonly completed = new GetLeadCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioGetLeadTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<GetLeadInput> {
    const operation = newGetLeadStep<GetLeadInput>({
      stepType: 'CreatioGetLead',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Read one lead's UUID and name through OData 4." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class GetLeadCompleted implements Step<QueryResult<LeadSummary>> {
  getStepType(): string { return 'CreatioGetLeadCompleted'; }
  execute(context: Context, result: QueryResult<LeadSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one bounded page of lead IDs and names. */
export class ListLeadsFlow implements Flow<ListLeadsInput> {
  private readonly completed = new ListLeadsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioListLeadsTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<ListLeadsInput> {
    const operation = newListLeadsStep<ListLeadsInput>({
      stepType: 'CreatioListLeads',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Read one bounded page of lead IDs and names." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class ListLeadsCompleted implements Step<QueryResult<LeadsPage>> {
  getStepType(): string { return 'CreatioListLeadsCompleted'; }
  execute(context: Context, result: QueryResult<LeadsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create one lead with a bounded send count. */
export class CreateLeadFlow implements Flow<CreateLeadInput> {
  private readonly completed = new CreateLeadCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioCreateLeadTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<CreateLeadInput> {
    const operation = newCreateLeadStep<CreateLeadInput>({
      stepType: 'CreatioCreateLead',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Create one lead with a bounded send count." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class CreateLeadCompleted implements Step<MutationResult<LeadSummary>> {
  getStepType(): string { return 'CreatioCreateLeadCompleted'; }
  execute(context: Context, result: MutationResult<LeadSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Patch selected Lead fields while preserving other fields. */
export class UpdateLeadFlow implements Flow<UpdateLeadInput> {
  private readonly completed = new UpdateLeadCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioUpdateLeadTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<UpdateLeadInput> {
    const operation = newUpdateLeadStep<UpdateLeadInput>({
      stepType: 'CreatioUpdateLead',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Patch selected Lead fields while preserving other fields." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class UpdateLeadCompleted implements Step<MutationResult<LeadWriteOutput>> {
  getStepType(): string { return 'CreatioUpdateLeadCompleted'; }
  execute(context: Context, result: MutationResult<LeadWriteOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Permanently delete one Lead by UUID. */
export class DeleteLeadFlow implements Flow<DeleteLeadInput> {
  private readonly completed = new DeleteLeadCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioDeleteLeadTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<DeleteLeadInput> {
    const operation = newDeleteLeadStep<DeleteLeadInput>({
      stepType: 'CreatioDeleteLead',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Permanently delete one Lead by UUID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class DeleteLeadCompleted implements Step<MutationResult<LeadWriteOutput>> {
  getStepType(): string { return 'CreatioDeleteLeadCompleted'; }
  execute(context: Context, result: MutationResult<LeadWriteOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one account's UUID and name through OData 4. */
export class GetAccountFlow implements Flow<GetAccountInput> {
  private readonly completed = new GetAccountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioGetAccountTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<GetAccountInput> {
    const operation = newGetAccountStep<GetAccountInput>({
      stepType: 'CreatioGetAccount',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Read one account's UUID and name through OData 4." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class GetAccountCompleted implements Step<QueryResult<AccountSummary>> {
  getStepType(): string { return 'CreatioGetAccountCompleted'; }
  execute(context: Context, result: QueryResult<AccountSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one bounded page of account IDs and names. */
export class ListAccountsFlow implements Flow<ListAccountsInput> {
  private readonly completed = new ListAccountsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioListAccountsTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<ListAccountsInput> {
    const operation = newListAccountsStep<ListAccountsInput>({
      stepType: 'CreatioListAccounts',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Read one bounded page of account IDs and names." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class ListAccountsCompleted implements Step<QueryResult<AccountsPage>> {
  getStepType(): string { return 'CreatioListAccountsCompleted'; }
  execute(context: Context, result: QueryResult<AccountsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create one account with a bounded send count. */
export class CreateAccountFlow implements Flow<CreateAccountInput> {
  private readonly completed = new CreateAccountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioCreateAccountTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<CreateAccountInput> {
    const operation = newCreateAccountStep<CreateAccountInput>({
      stepType: 'CreatioCreateAccount',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Create one account with a bounded send count." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class CreateAccountCompleted implements Step<MutationResult<AccountSummary>> {
  getStepType(): string { return 'CreatioCreateAccountCompleted'; }
  execute(context: Context, result: MutationResult<AccountSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Patch selected Account fields while preserving other fields. */
export class UpdateAccountFlow implements Flow<UpdateAccountInput> {
  private readonly completed = new UpdateAccountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioUpdateAccountTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<UpdateAccountInput> {
    const operation = newUpdateAccountStep<UpdateAccountInput>({
      stepType: 'CreatioUpdateAccount',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Patch selected Account fields while preserving other fields." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class UpdateAccountCompleted implements Step<MutationResult<AccountWriteOutput>> {
  getStepType(): string { return 'CreatioUpdateAccountCompleted'; }
  execute(context: Context, result: MutationResult<AccountWriteOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Permanently delete one Account by UUID. */
export class DeleteAccountFlow implements Flow<DeleteAccountInput> {
  private readonly completed = new DeleteAccountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioDeleteAccountTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<DeleteAccountInput> {
    const operation = newDeleteAccountStep<DeleteAccountInput>({
      stepType: 'CreatioDeleteAccount',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Permanently delete one Account by UUID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class DeleteAccountCompleted implements Step<MutationResult<AccountWriteOutput>> {
  getStepType(): string { return 'CreatioDeleteAccountCompleted'; }
  execute(context: Context, result: MutationResult<AccountWriteOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one opportunity's UUID and name through OData 4. */
export class GetOpportunityFlow implements Flow<GetOpportunityInput> {
  private readonly completed = new GetOpportunityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioGetOpportunityTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<GetOpportunityInput> {
    const operation = newGetOpportunityStep<GetOpportunityInput>({
      stepType: 'CreatioGetOpportunity',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Read one opportunity's UUID and name through OData 4." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class GetOpportunityCompleted implements Step<QueryResult<OpportunitySummary>> {
  getStepType(): string { return 'CreatioGetOpportunityCompleted'; }
  execute(context: Context, result: QueryResult<OpportunitySummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one bounded page of opportunity IDs and names. */
export class ListOpportunitiesFlow implements Flow<ListOpportunitiesInput> {
  private readonly completed = new ListOpportunitiesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioListOpportunitiesTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<ListOpportunitiesInput> {
    const operation = newListOpportunitiesStep<ListOpportunitiesInput>({
      stepType: 'CreatioListOpportunities',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Read one bounded page of opportunity IDs and names." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class ListOpportunitiesCompleted implements Step<QueryResult<OpportunitiesPage>> {
  getStepType(): string { return 'CreatioListOpportunitiesCompleted'; }
  execute(context: Context, result: QueryResult<OpportunitiesPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create one opportunity with a bounded send count. */
export class CreateOpportunityFlow implements Flow<CreateOpportunityInput> {
  private readonly completed = new CreateOpportunityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioCreateOpportunityTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<CreateOpportunityInput> {
    const operation = newCreateOpportunityStep<CreateOpportunityInput>({
      stepType: 'CreatioCreateOpportunity',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Create one opportunity with a bounded send count." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class CreateOpportunityCompleted implements Step<MutationResult<OpportunitySummary>> {
  getStepType(): string { return 'CreatioCreateOpportunityCompleted'; }
  execute(context: Context, result: MutationResult<OpportunitySummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Patch selected Opportunity fields while preserving other fields. */
export class UpdateOpportunityFlow implements Flow<UpdateOpportunityInput> {
  private readonly completed = new UpdateOpportunityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioUpdateOpportunityTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<UpdateOpportunityInput> {
    const operation = newUpdateOpportunityStep<UpdateOpportunityInput>({
      stepType: 'CreatioUpdateOpportunity',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Patch selected Opportunity fields while preserving other fields." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class UpdateOpportunityCompleted implements Step<MutationResult<OpportunityWriteOutput>> {
  getStepType(): string { return 'CreatioUpdateOpportunityCompleted'; }
  execute(context: Context, result: MutationResult<OpportunityWriteOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Permanently delete one Opportunity by UUID. */
export class DeleteOpportunityFlow implements Flow<DeleteOpportunityInput> {
  private readonly completed = new DeleteOpportunityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioDeleteOpportunityTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<DeleteOpportunityInput> {
    const operation = newDeleteOpportunityStep<DeleteOpportunityInput>({
      stepType: 'CreatioDeleteOpportunity',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Permanently delete one Opportunity by UUID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class DeleteOpportunityCompleted implements Step<MutationResult<OpportunityWriteOutput>> {
  getStepType(): string { return 'CreatioDeleteOpportunityCompleted'; }
  execute(context: Context, result: MutationResult<OpportunityWriteOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one activity's UUID and title through OData 4. */
export class GetActivityFlow implements Flow<GetActivityInput> {
  private readonly completed = new GetActivityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioGetActivityTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<GetActivityInput> {
    const operation = newGetActivityStep<GetActivityInput>({
      stepType: 'CreatioGetActivity',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Read one activity's UUID and title through OData 4." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class GetActivityCompleted implements Step<QueryResult<ActivitySummary>> {
  getStepType(): string { return 'CreatioGetActivityCompleted'; }
  execute(context: Context, result: QueryResult<ActivitySummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one bounded page of activity IDs and titles. */
export class ListActivitiesFlow implements Flow<ListActivitiesInput> {
  private readonly completed = new ListActivitiesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioListActivitiesTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<ListActivitiesInput> {
    const operation = newListActivitiesStep<ListActivitiesInput>({
      stepType: 'CreatioListActivities',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Read one bounded page of activity IDs and titles." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class ListActivitiesCompleted implements Step<QueryResult<ActivitiesPage>> {
  getStepType(): string { return 'CreatioListActivitiesCompleted'; }
  execute(context: Context, result: QueryResult<ActivitiesPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create one activity with a bounded send count. */
export class CreateActivityFlow implements Flow<CreateActivityInput> {
  private readonly completed = new CreateActivityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioCreateActivityTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<CreateActivityInput> {
    const operation = newCreateActivityStep<CreateActivityInput>({
      stepType: 'CreatioCreateActivity',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Create one activity with a bounded send count." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class CreateActivityCompleted implements Step<MutationResult<ActivitySummary>> {
  getStepType(): string { return 'CreatioCreateActivityCompleted'; }
  execute(context: Context, result: MutationResult<ActivitySummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Patch selected Activity fields while preserving other fields. */
export class UpdateActivityFlow implements Flow<UpdateActivityInput> {
  private readonly completed = new UpdateActivityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioUpdateActivityTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<UpdateActivityInput> {
    const operation = newUpdateActivityStep<UpdateActivityInput>({
      stepType: 'CreatioUpdateActivity',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Patch selected Activity fields while preserving other fields." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class UpdateActivityCompleted implements Step<MutationResult<ActivityWriteOutput>> {
  getStepType(): string { return 'CreatioUpdateActivityCompleted'; }
  execute(context: Context, result: MutationResult<ActivityWriteOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Permanently delete one Activity by UUID. */
export class DeleteActivityFlow implements Flow<DeleteActivityInput> {
  private readonly completed = new DeleteActivityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioDeleteActivityTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<DeleteActivityInput> {
    const operation = newDeleteActivityStep<DeleteActivityInput>({
      stepType: 'CreatioDeleteActivity',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Permanently delete one Activity by UUID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class DeleteActivityCompleted implements Step<MutationResult<ActivityWriteOutput>> {
  getStepType(): string { return 'CreatioDeleteActivityCompleted'; }
  execute(context: Context, result: MutationResult<ActivityWriteOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one bounded page of contact IDs, names, and emails. */
export class ListContactsFlow implements Flow<ListContactsInput> {
  private readonly completed = new ListContactsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioListContactsTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<ListContactsInput> {
    const operation = newListContactsStep<ListContactsInput>({
      stepType: 'CreatioListContacts',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Read one bounded page of contact IDs, names, and emails." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class ListContactsCompleted implements Step<QueryResult<ContactsPage>> {
  getStepType(): string { return 'CreatioListContactsCompleted'; }
  execute(context: Context, result: QueryResult<ContactsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create one contact with a bounded send count. */
export class CreateContactFlow implements Flow<CreateContactInput> {
  private readonly completed = new CreateContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioCreateContactTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<CreateContactInput> {
    const operation = newCreateContactStep<CreateContactInput>({
      stepType: 'CreatioCreateContact',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Create one contact with a bounded send count." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class CreateContactCompleted implements Step<MutationResult<ContactSummary>> {
  getStepType(): string { return 'CreatioCreateContactCompleted'; }
  execute(context: Context, result: MutationResult<ContactSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Patch selected Contact fields while preserving other fields. */
export class UpdateContactFlow implements Flow<UpdateContactInput> {
  private readonly completed = new UpdateContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioUpdateContactTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<UpdateContactInput> {
    const operation = newUpdateContactStep<UpdateContactInput>({
      stepType: 'CreatioUpdateContact',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Patch selected Contact fields while preserving other fields." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class UpdateContactCompleted implements Step<MutationResult<ContactWriteOutput>> {
  getStepType(): string { return 'CreatioUpdateContactCompleted'; }
  execute(context: Context, result: MutationResult<ContactWriteOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Permanently delete one Contact by UUID. */
export class DeleteContactFlow implements Flow<DeleteContactInput> {
  private readonly completed = new DeleteContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CreatioDeleteContactTypeScript'; }
  /** Register the Creatio operation and completion Steps. */
  getSteps(): StepList<DeleteContactInput> {
    const operation = newDeleteContactStep<DeleteContactInput>({
      stepType: 'CreatioDeleteContact',
      annotations: { groupId: 'creatio', groupLabel: 'Creatio', explanation: "Permanently delete one Contact by UUID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:creatio group-label:"Creatio"
// dex:explanation text:"Return the successful result."
class DeleteContactCompleted implements Step<MutationResult<ContactWriteOutput>> {
  getStepType(): string { return 'CreatioDeleteContactCompleted'; }
  execute(context: Context, result: MutationResult<ContactWriteOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
