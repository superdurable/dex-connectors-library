// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newListAccountsStep,
  type ListAccountsInput,
  type Accounts,
  newGetAccountStep,
  type GetAccountInput,
  type Account,
  newCreateAccountStep,
  type CreateAccountInput,
  newUpdateAccountStep,
  type UpdateAccountInput,
  newDeleteAccountStep,
  type DeleteAccountInput,
  type AccountDeletion,
} from '@superdurable/connector-microsoft-dynamics-365-sales';

const ConnectionName = 'microsoft-dynamics-365-sales';


/** Read a bounded set of Dataverse accounts. */
export class ListAccountsFlow implements Flow<ListAccountsInput> {
  private readonly completed = new ListAccountsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'Dynamics365SalesListAccountsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListAccountsInput> {
    const operation = newListAccountsStep<ListAccountsInput>({
      stepType: 'Dynamics365SalesListAccounts',
      annotations: { groupId: 'dataverse-accounts', groupLabel: 'Dataverse accounts',
        explanation: 'Read a bounded set of Dataverse accounts.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dataverse-accounts group-label:"Dataverse accounts"
// dex:explanation text:"Return the listed result."
class ListAccountsCompleted implements Step<QueryResult<Accounts>> {
  readonly inputCodec = jsonCodec<QueryResult<Accounts>>();
  getStepType(): string { return 'Dynamics365SalesListAccountsCompleted'; }
  execute(_context: Context, result: QueryResult<Accounts>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one Dataverse account by UUID. */
export class GetAccountFlow implements Flow<GetAccountInput> {
  private readonly completed = new GetAccountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'Dynamics365SalesGetAccountTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetAccountInput> {
    const operation = newGetAccountStep<GetAccountInput>({
      stepType: 'Dynamics365SalesGetAccount',
      annotations: { groupId: 'dataverse-accounts', groupLabel: 'Dataverse accounts',
        explanation: 'Read one Dataverse account by UUID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dataverse-accounts group-label:"Dataverse accounts"
// dex:explanation text:"Return the found result."
class GetAccountCompleted implements Step<QueryResult<Account>> {
  readonly inputCodec = jsonCodec<QueryResult<Account>>();
  getStepType(): string { return 'Dynamics365SalesGetAccountCompleted'; }
  execute(_context: Context, result: QueryResult<Account>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one account at a stable Dataverse UUID. */
export class CreateAccountFlow implements Flow<CreateAccountInput> {
  private readonly completed = new CreateAccountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'Dynamics365SalesCreateAccountTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateAccountInput> {
    const operation = newCreateAccountStep<CreateAccountInput>({
      stepType: 'Dynamics365SalesCreateAccount',
      annotations: { groupId: 'dataverse-accounts', groupLabel: 'Dataverse accounts',
        explanation: 'Create one account at a stable Dataverse UUID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dataverse-accounts group-label:"Dataverse accounts"
// dex:explanation text:"Return the created result."
class CreateAccountCompleted implements Step<MutationResult<Account>> {
  readonly inputCodec = jsonCodec<MutationResult<Account>>();
  getStepType(): string { return 'Dynamics365SalesCreateAccountCompleted'; }
  execute(_context: Context, result: MutationResult<Account>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the name of an existing Dataverse account. */
export class UpdateAccountFlow implements Flow<UpdateAccountInput> {
  private readonly completed = new UpdateAccountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'Dynamics365SalesUpdateAccountTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateAccountInput> {
    const operation = newUpdateAccountStep<UpdateAccountInput>({
      stepType: 'Dynamics365SalesUpdateAccount',
      annotations: { groupId: 'dataverse-accounts', groupLabel: 'Dataverse accounts',
        explanation: 'Replace the name of an existing Dataverse account.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dataverse-accounts group-label:"Dataverse accounts"
// dex:explanation text:"Return the updated result."
class UpdateAccountCompleted implements Step<MutationResult<Account>> {
  readonly inputCodec = jsonCodec<MutationResult<Account>>();
  getStepType(): string { return 'Dynamics365SalesUpdateAccountCompleted'; }
  execute(_context: Context, result: MutationResult<Account>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete the account if present. */
export class DeleteAccountFlow implements Flow<DeleteAccountInput> {
  private readonly completed = new DeleteAccountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'Dynamics365SalesDeleteAccountTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteAccountInput> {
    const operation = newDeleteAccountStep<DeleteAccountInput>({
      stepType: 'Dynamics365SalesDeleteAccount',
      annotations: { groupId: 'dataverse-accounts', groupLabel: 'Dataverse accounts',
        explanation: 'Delete the account if present.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dataverse-accounts group-label:"Dataverse accounts"
// dex:explanation text:"Return the deleted result."
class DeleteAccountCompleted implements Step<MutationResult<AccountDeletion>> {
  readonly inputCodec = jsonCodec<MutationResult<AccountDeletion>>();
  getStepType(): string { return 'Dynamics365SalesDeleteAccountCompleted'; }
  execute(_context: Context, result: MutationResult<AccountDeletion>): StepDecision {
    return gracefulComplete(result.value);
  }
}
