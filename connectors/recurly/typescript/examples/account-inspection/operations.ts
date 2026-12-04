// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCancelSubscriptionStep,
  newCreateAccountStep,
  newCreatePlanStep,
  newDeletePlanStep,
  newGetInvoiceStep,
  newGetPlanStep,
  newGetSubscriptionStep,
  newListAccountsStep,
  newListInvoicesStep,
  newListPlansStep,
  newListSubscriptionsStep,
  newReactivateAccountStep,
  newReactivateSubscriptionStep,
  newRenamePlanStep,
  newSetAccountTimeZoneStep,
  type AccountIdentity,
  type AccountLifecycle,
  type AccountPage,
  type AccountTimeZone,
  type CancelSubscriptionInput,
  type Connection,
  type CreateAccountInput,
  type CreatePlanInput,
  type DeletePlanInput,
  type DeletedPlan,
  type GetInvoiceInput,
  type GetPlanInput,
  type GetSubscriptionInput,
  type InvoicePage,
  type InvoiceSummary,
  type ListAccountsInput,
  type ListInvoicesInput,
  type ListPlansInput,
  type ListSubscriptionsInput,
  type PlanPage,
  type PlanSummary,
  type ReactivateAccountInput,
  type ReactivateSubscriptionInput,
  type RenamePlanInput,
  type SetAccountTimeZoneInput,
  type SubscriptionPage,
  type SubscriptionSummary,
} from '@superdurable/connector-recurly';

const ConnectionName = 'recurly';


/** List one bounded page of invoice states. */
export class ListInvoicesFlow implements Flow<ListInvoicesInput> {
  private readonly completed = new ListInvoicesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RecurlyListInvoicesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListInvoicesInput> {
    const operation = newListInvoicesStep<ListInvoicesInput>({
      stepType: 'RecurlyListInvoices',
      annotations: { groupId: 'recurly', groupLabel: 'Recurly',
        explanation: "List one bounded page of invoice states." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:recurly group-label:"Recurly"
// dex:explanation text:"Return the listed result."
class ListInvoicesCompleted implements Step<QueryResult<InvoicePage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<InvoicePage>>();
  getStepType(): string { return 'RecurlyListInvoicesCompleted'; }
  execute(_context: Context, result: QueryResult<InvoicePage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one invoice state by ID. */
export class GetInvoiceFlow implements Flow<GetInvoiceInput> {
  private readonly completed = new GetInvoiceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RecurlyGetInvoiceTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetInvoiceInput> {
    const operation = newGetInvoiceStep<GetInvoiceInput>({
      stepType: 'RecurlyGetInvoice',
      annotations: { groupId: 'recurly', groupLabel: 'Recurly',
        explanation: "Read one invoice state by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:recurly group-label:"Recurly"
// dex:explanation text:"Return the found result."
class GetInvoiceCompleted implements Step<QueryResult<InvoiceSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<InvoiceSummary>>();
  getStepType(): string { return 'RecurlyGetInvoiceCompleted'; }
  execute(_context: Context, result: QueryResult<InvoiceSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one bounded page of plan identities. */
export class ListPlansFlow implements Flow<ListPlansInput> {
  private readonly completed = new ListPlansCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RecurlyListPlansTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListPlansInput> {
    const operation = newListPlansStep<ListPlansInput>({
      stepType: 'RecurlyListPlans',
      annotations: { groupId: 'recurly', groupLabel: 'Recurly',
        explanation: "List one bounded page of plan identities." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:recurly group-label:"Recurly"
// dex:explanation text:"Return the listed result."
class ListPlansCompleted implements Step<QueryResult<PlanPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<PlanPage>>();
  getStepType(): string { return 'RecurlyListPlansCompleted'; }
  execute(_context: Context, result: QueryResult<PlanPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one plan identity by ID or code. */
export class GetPlanFlow implements Flow<GetPlanInput> {
  private readonly completed = new GetPlanCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RecurlyGetPlanTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetPlanInput> {
    const operation = newGetPlanStep<GetPlanInput>({
      stepType: 'RecurlyGetPlan',
      annotations: { groupId: 'recurly', groupLabel: 'Recurly',
        explanation: "Read one plan identity by ID or code." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:recurly group-label:"Recurly"
// dex:explanation text:"Return the found result."
class GetPlanCompleted implements Step<QueryResult<PlanSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<PlanSummary>>();
  getStepType(): string { return 'RecurlyGetPlanCompleted'; }
  execute(_context: Context, result: QueryResult<PlanSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a fixed-price plan with a call-derived unique code. */
export class CreatePlanFlow implements Flow<CreatePlanInput> {
  private readonly completed = new CreatePlanCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RecurlyCreatePlanTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreatePlanInput> {
    const operation = newCreatePlanStep<CreatePlanInput>({
      stepType: 'RecurlyCreatePlan',
      inputCodec: exactIntegerJSONCodec<CreatePlanInput>(),
      annotations: { groupId: 'recurly', groupLabel: 'Recurly',
        explanation: "Create a fixed-price plan with a call-derived unique code." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:recurly group-label:"Recurly"
// dex:explanation text:"Return the created result."
class CreatePlanCompleted implements Step<MutationResult<PlanSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PlanSummary>>();
  getStepType(): string { return 'RecurlyCreatePlanCompleted'; }
  execute(_context: Context, result: MutationResult<PlanSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a plan's displayed name. */
export class RenamePlanFlow implements Flow<RenamePlanInput> {
  private readonly completed = new RenamePlanCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RecurlyRenamePlanTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<RenamePlanInput> {
    const operation = newRenamePlanStep<RenamePlanInput>({
      stepType: 'RecurlyRenamePlan',
      annotations: { groupId: 'recurly', groupLabel: 'Recurly',
        explanation: "Replace a plan's displayed name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      renamed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:recurly group-label:"Recurly"
// dex:explanation text:"Return the renamed result."
class RenamePlanCompleted implements Step<MutationResult<PlanSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PlanSummary>>();
  getStepType(): string { return 'RecurlyRenamePlanCompleted'; }
  execute(_context: Context, result: MutationResult<PlanSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Remove a plan from future use. */
export class DeletePlanFlow implements Flow<DeletePlanInput> {
  private readonly completed = new DeletePlanCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RecurlyDeletePlanTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeletePlanInput> {
    const operation = newDeletePlanStep<DeletePlanInput>({
      stepType: 'RecurlyDeletePlan',
      annotations: { groupId: 'recurly', groupLabel: 'Recurly',
        explanation: "Remove a plan from future use." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:recurly group-label:"Recurly"
// dex:explanation text:"Return the deleted result."
class DeletePlanCompleted implements Step<MutationResult<DeletedPlan>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedPlan>>();
  getStepType(): string { return 'RecurlyDeletePlanCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedPlan>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one bounded page of subscription states. */
export class ListSubscriptionsFlow implements Flow<ListSubscriptionsInput> {
  private readonly completed = new ListSubscriptionsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RecurlyListSubscriptionsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListSubscriptionsInput> {
    const operation = newListSubscriptionsStep<ListSubscriptionsInput>({
      stepType: 'RecurlyListSubscriptions',
      annotations: { groupId: 'recurly', groupLabel: 'Recurly',
        explanation: "List one bounded page of subscription states." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:recurly group-label:"Recurly"
// dex:explanation text:"Return the listed result."
class ListSubscriptionsCompleted implements Step<QueryResult<SubscriptionPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SubscriptionPage>>();
  getStepType(): string { return 'RecurlyListSubscriptionsCompleted'; }
  execute(_context: Context, result: QueryResult<SubscriptionPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one subscription state by ID. */
export class GetSubscriptionFlow implements Flow<GetSubscriptionInput> {
  private readonly completed = new GetSubscriptionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RecurlyGetSubscriptionTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetSubscriptionInput> {
    const operation = newGetSubscriptionStep<GetSubscriptionInput>({
      stepType: 'RecurlyGetSubscription',
      annotations: { groupId: 'recurly', groupLabel: 'Recurly',
        explanation: "Read one subscription state by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:recurly group-label:"Recurly"
// dex:explanation text:"Return the found result."
class GetSubscriptionCompleted implements Step<QueryResult<SubscriptionSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SubscriptionSummary>>();
  getStepType(): string { return 'RecurlyGetSubscriptionCompleted'; }
  execute(_context: Context, result: QueryResult<SubscriptionSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Cancel a subscription at its term end. */
export class CancelSubscriptionFlow implements Flow<CancelSubscriptionInput> {
  private readonly completed = new CancelSubscriptionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RecurlyCancelSubscriptionTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CancelSubscriptionInput> {
    const operation = newCancelSubscriptionStep<CancelSubscriptionInput>({
      stepType: 'RecurlyCancelSubscription',
      annotations: { groupId: 'recurly', groupLabel: 'Recurly',
        explanation: "Cancel a subscription at its term end." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      cancelled: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:recurly group-label:"Recurly"
// dex:explanation text:"Return the cancelled result."
class CancelSubscriptionCompleted implements Step<MutationResult<SubscriptionSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SubscriptionSummary>>();
  getStepType(): string { return 'RecurlyCancelSubscriptionCompleted'; }
  execute(_context: Context, result: MutationResult<SubscriptionSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Reactivate a cancelled subscription before expiration. */
export class ReactivateSubscriptionFlow implements Flow<ReactivateSubscriptionInput> {
  private readonly completed = new ReactivateSubscriptionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RecurlyReactivateSubscriptionTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ReactivateSubscriptionInput> {
    const operation = newReactivateSubscriptionStep<ReactivateSubscriptionInput>({
      stepType: 'RecurlyReactivateSubscription',
      annotations: { groupId: 'recurly', groupLabel: 'Recurly',
        explanation: "Reactivate a cancelled subscription before expiration." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      reactivated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:recurly group-label:"Recurly"
// dex:explanation text:"Return the reactivated result."
class ReactivateSubscriptionCompleted implements Step<MutationResult<SubscriptionSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SubscriptionSummary>>();
  getStepType(): string { return 'RecurlyReactivateSubscriptionCompleted'; }
  execute(_context: Context, result: MutationResult<SubscriptionSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one bounded page of account identities. */
export class ListAccountsFlow implements Flow<ListAccountsInput> {
  private readonly completed = new ListAccountsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RecurlyListAccountsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListAccountsInput> {
    const operation = newListAccountsStep<ListAccountsInput>({
      stepType: 'RecurlyListAccounts',
      annotations: { groupId: 'recurly', groupLabel: 'Recurly',
        explanation: "List one bounded page of account identities." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:recurly group-label:"Recurly"
// dex:explanation text:"Return the listed result."
class ListAccountsCompleted implements Step<QueryResult<AccountPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<AccountPage>>();
  getStepType(): string { return 'RecurlyListAccountsCompleted'; }
  execute(_context: Context, result: QueryResult<AccountPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace an account's preferred IANA time zone. */
export class SetAccountTimeZoneFlow implements Flow<SetAccountTimeZoneInput> {
  private readonly completed = new SetAccountTimeZoneCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RecurlySetAccountTimeZoneTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SetAccountTimeZoneInput> {
    const operation = newSetAccountTimeZoneStep<SetAccountTimeZoneInput>({
      stepType: 'RecurlySetAccountTimeZone',
      annotations: { groupId: 'recurly', groupLabel: 'Recurly',
        explanation: "Replace an account's preferred IANA time zone." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:recurly group-label:"Recurly"
// dex:explanation text:"Return the updated result."
class SetAccountTimeZoneCompleted implements Step<MutationResult<AccountTimeZone>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<AccountTimeZone>>();
  getStepType(): string { return 'RecurlySetAccountTimeZoneCompleted'; }
  execute(_context: Context, result: MutationResult<AccountTimeZone>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Reactivate an inactive account without restoring deleted billing details. */
export class ReactivateAccountFlow implements Flow<ReactivateAccountInput> {
  private readonly completed = new ReactivateAccountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RecurlyReactivateAccountTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ReactivateAccountInput> {
    const operation = newReactivateAccountStep<ReactivateAccountInput>({
      stepType: 'RecurlyReactivateAccount',
      annotations: { groupId: 'recurly', groupLabel: 'Recurly',
        explanation: "Reactivate an inactive account without restoring deleted billing details." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      reactivated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:recurly group-label:"Recurly"
// dex:explanation text:"Return the reactivated result."
class ReactivateAccountCompleted implements Step<MutationResult<AccountLifecycle>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<AccountLifecycle>>();
  getStepType(): string { return 'RecurlyReactivateAccountCompleted'; }
  execute(_context: Context, result: MutationResult<AccountLifecycle>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create an account with a call-derived unique code. */
export class CreateAccountFlow implements Flow<CreateAccountInput> {
  private readonly completed = new CreateAccountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RecurlyCreateAccountTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateAccountInput> {
    const operation = newCreateAccountStep<CreateAccountInput>({
      stepType: 'RecurlyCreateAccount',
      annotations: { groupId: 'recurly', groupLabel: 'Recurly',
        explanation: "Create an account with a call-derived unique code." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:recurly group-label:"Recurly"
// dex:explanation text:"Return the created result."
class CreateAccountCompleted implements Step<MutationResult<AccountIdentity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<AccountIdentity>>();
  getStepType(): string { return 'RecurlyCreateAccountCompleted'; }
  execute(_context: Context, result: MutationResult<AccountIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}
