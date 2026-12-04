// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCountOrganizationsStep,
  newCreateOrganizationStep,
  newCreateUserStep,
  newDeleteOrganizationStep,
  newDeleteTicketStep,
  newDeleteUserStep,
  newGetOrganizationRelatedStep,
  newGetOrganizationStep,
  newGetTicketFieldStep,
  newGetUserRelatedStep,
  newGetUserStep,
  newListOrganizationsStep,
  newListTicketFieldsStep,
  newListTicketsStep,
  newListUserOrganizationsStep,
  newListUsersStep,
  newRecoverSuspendedTicketStep,
  newSearchUsersStep,
  newUpdateOrganizationStep,
  newUpdateUserStep,
  type Connection,
  type CountOrganizationsInput,
  type CountOrganizationsOutput,
  type CreateOrganizationInput,
  type CreateOrganizationOutput,
  type CreateUserInput,
  type CreateUserOutput,
  type DeleteOrganizationInput,
  type DeleteOrganizationOutput,
  type DeleteTicketInput,
  type DeleteTicketOutput,
  type DeleteUserInput,
  type DeleteUserOutput,
  type GetOrganizationInput,
  type GetOrganizationOutput,
  type GetOrganizationRelatedInput,
  type GetOrganizationRelatedOutput,
  type GetTicketFieldInput,
  type GetTicketFieldOutput,
  type GetUserInput,
  type GetUserOutput,
  type GetUserRelatedInput,
  type GetUserRelatedOutput,
  type ListOrganizationsInput,
  type ListOrganizationsOutput,
  type ListTicketFieldsInput,
  type ListTicketFieldsOutput,
  type ListTicketsInput,
  type ListTicketsOutput,
  type ListUserOrganizationsInput,
  type ListUserOrganizationsOutput,
  type ListUsersInput,
  type ListUsersOutput,
  type RecoverSuspendedTicketInput,
  type RecoverSuspendedTicketOutput,
  type SearchUsersInput,
  type SearchUsersOutput,
  type UpdateOrganizationInput,
  type UpdateOrganizationOutput,
  type UpdateUserInput,
  type UpdateUserOutput,
} from '@superdurable/connector-zendesk-support';

const ConnectionName = 'zendesk-support';


/** List one bounded cursor page of tickets available to the agent. */
export class ListTicketsFlow implements Flow<ListTicketsInput> {
  private readonly completed = new ListTicketsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportListTicketsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListTicketsInput> {
    const operation = newListTicketsStep<ListTicketsInput>({
      stepType: 'ZendeskSupportListTickets',
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "List one bounded cursor page of tickets available to the agent." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the listed result."
class ListTicketsCompleted implements Step<QueryResult<ListTicketsOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ListTicketsOutput>>();
  getStepType(): string { return 'ZendeskSupportListTicketsCompleted'; }
  execute(_context: Context, result: QueryResult<ListTicketsOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Soft-delete one ticket by ID when the connection has delete permission. */
export class DeleteTicketFlow implements Flow<DeleteTicketInput> {
  private readonly completed = new DeleteTicketCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportDeleteTicketTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteTicketInput> {
    const operation = newDeleteTicketStep<DeleteTicketInput>({
      stepType: 'ZendeskSupportDeleteTicket',
      inputCodec: exactIntegerJSONCodec<DeleteTicketInput>(),
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "Soft-delete one ticket by ID when the connection has delete permission." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the deleted result."
class DeleteTicketCompleted implements Step<MutationResult<DeleteTicketOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeleteTicketOutput>>();
  getStepType(): string { return 'ZendeskSupportDeleteTicketCompleted'; }
  execute(_context: Context, result: MutationResult<DeleteTicketOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Recover one suspended ticket, assigning the authenticated agent as requester. */
export class RecoverSuspendedTicketFlow implements Flow<RecoverSuspendedTicketInput> {
  private readonly completed = new RecoverSuspendedTicketCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportRecoverSuspendedTicketTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<RecoverSuspendedTicketInput> {
    const operation = newRecoverSuspendedTicketStep<RecoverSuspendedTicketInput>({
      stepType: 'ZendeskSupportRecoverSuspendedTicket',
      inputCodec: exactIntegerJSONCodec<RecoverSuspendedTicketInput>(),
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "Recover one suspended ticket, assigning the authenticated agent as requester." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      recovered: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the recovered result."
class RecoverSuspendedTicketCompleted implements Step<MutationResult<RecoverSuspendedTicketOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<RecoverSuspendedTicketOutput>>();
  getStepType(): string { return 'ZendeskSupportRecoverSuspendedTicketCompleted'; }
  execute(_context: Context, result: MutationResult<RecoverSuspendedTicketOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one cursor page of system and custom ticket fields visible to the agent. */
export class ListTicketFieldsFlow implements Flow<ListTicketFieldsInput> {
  private readonly completed = new ListTicketFieldsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportListTicketFieldsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListTicketFieldsInput> {
    const operation = newListTicketFieldsStep<ListTicketFieldsInput>({
      stepType: 'ZendeskSupportListTicketFields',
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "List one cursor page of system and custom ticket fields visible to the agent." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the listed result."
class ListTicketFieldsCompleted implements Step<QueryResult<ListTicketFieldsOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ListTicketFieldsOutput>>();
  getStepType(): string { return 'ZendeskSupportListTicketFieldsCompleted'; }
  execute(_context: Context, result: QueryResult<ListTicketFieldsOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one ticket field by its numeric Zendesk ID. */
export class GetTicketFieldFlow implements Flow<GetTicketFieldInput> {
  private readonly completed = new GetTicketFieldCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportGetTicketFieldTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetTicketFieldInput> {
    const operation = newGetTicketFieldStep<GetTicketFieldInput>({
      stepType: 'ZendeskSupportGetTicketField',
      inputCodec: exactIntegerJSONCodec<GetTicketFieldInput>(),
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "Read one ticket field by its numeric Zendesk ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the found result."
class GetTicketFieldCompleted implements Step<QueryResult<GetTicketFieldOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<GetTicketFieldOutput>>();
  getStepType(): string { return 'ZendeskSupportGetTicketFieldCompleted'; }
  execute(_context: Context, result: QueryResult<GetTicketFieldOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one cursor page of users visible to the authenticated agent. */
export class ListUsersFlow implements Flow<ListUsersInput> {
  private readonly completed = new ListUsersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportListUsersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListUsersInput> {
    const operation = newListUsersStep<ListUsersInput>({
      stepType: 'ZendeskSupportListUsers',
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "List one cursor page of users visible to the authenticated agent." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the listed result."
class ListUsersCompleted implements Step<QueryResult<ListUsersOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ListUsersOutput>>();
  getStepType(): string { return 'ZendeskSupportListUsersCompleted'; }
  execute(_context: Context, result: QueryResult<ListUsersOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one user by numeric Zendesk ID. */
export class GetUserFlow implements Flow<GetUserInput> {
  private readonly completed = new GetUserCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportGetUserTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetUserInput> {
    const operation = newGetUserStep<GetUserInput>({
      stepType: 'ZendeskSupportGetUser',
      inputCodec: exactIntegerJSONCodec<GetUserInput>(),
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "Read one user by numeric Zendesk ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the found result."
class GetUserCompleted implements Step<QueryResult<GetUserOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<GetUserOutput>>();
  getStepType(): string { return 'ZendeskSupportGetUserCompleted'; }
  execute(_context: Context, result: QueryResult<GetUserOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Search users by a nonempty Zendesk query using offset pagination. */
export class SearchUsersFlow implements Flow<SearchUsersInput> {
  private readonly completed = new SearchUsersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportSearchUsersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SearchUsersInput> {
    const operation = newSearchUsersStep<SearchUsersInput>({
      stepType: 'ZendeskSupportSearchUsers',
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "Search users by a nonempty Zendesk query using offset pagination." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      searched: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the searched result."
class SearchUsersCompleted implements Step<QueryResult<SearchUsersOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SearchUsersOutput>>();
  getStepType(): string { return 'ZendeskSupportSearchUsersCompleted'; }
  execute(_context: Context, result: QueryResult<SearchUsersOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create an end user with an optional external ID; blank derives one from the Dex call ID for retry reconciliation. */
export class CreateUserFlow implements Flow<CreateUserInput> {
  private readonly completed = new CreateUserCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportCreateUserTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateUserInput> {
    const operation = newCreateUserStep<CreateUserInput>({
      stepType: 'ZendeskSupportCreateUser',
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "Create an end user with an optional external ID; blank derives one from the Dex call ID for retry reconciliation." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the created result."
class CreateUserCompleted implements Step<MutationResult<CreateUserOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CreateUserOutput>>();
  getStepType(): string { return 'ZendeskSupportCreateUserCompleted'; }
  execute(_context: Context, result: MutationResult<CreateUserOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace selected end-user profile fields by user ID. */
export class UpdateUserFlow implements Flow<UpdateUserInput> {
  private readonly completed = new UpdateUserCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportUpdateUserTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateUserInput> {
    const operation = newUpdateUserStep<UpdateUserInput>({
      stepType: 'ZendeskSupportUpdateUser',
      inputCodec: exactIntegerJSONCodec<UpdateUserInput>(),
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "Replace selected end-user profile fields by user ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the updated result."
class UpdateUserCompleted implements Step<MutationResult<UpdateUserOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<UpdateUserOutput>>();
  getStepType(): string { return 'ZendeskSupportUpdateUserCompleted'; }
  execute(_context: Context, result: MutationResult<UpdateUserOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one user by ID; Zendesk does not allow recovery. */
export class DeleteUserFlow implements Flow<DeleteUserInput> {
  private readonly completed = new DeleteUserCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportDeleteUserTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteUserInput> {
    const operation = newDeleteUserStep<DeleteUserInput>({
      stepType: 'ZendeskSupportDeleteUser',
      inputCodec: exactIntegerJSONCodec<DeleteUserInput>(),
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "Delete one user by ID; Zendesk does not allow recovery." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the deleted result."
class DeleteUserCompleted implements Step<MutationResult<DeleteUserOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeleteUserOutput>>();
  getStepType(): string { return 'ZendeskSupportDeleteUserCompleted'; }
  execute(_context: Context, result: MutationResult<DeleteUserOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one cursor page of organizations visible to the connection's agent. */
export class ListOrganizationsFlow implements Flow<ListOrganizationsInput> {
  private readonly completed = new ListOrganizationsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportListOrganizationsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListOrganizationsInput> {
    const operation = newListOrganizationsStep<ListOrganizationsInput>({
      stepType: 'ZendeskSupportListOrganizations',
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "List one cursor page of organizations visible to the connection's agent." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the listed result."
class ListOrganizationsCompleted implements Step<QueryResult<ListOrganizationsOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ListOrganizationsOutput>>();
  getStepType(): string { return 'ZendeskSupportListOrganizationsCompleted'; }
  execute(_context: Context, result: QueryResult<ListOrganizationsOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read Zendesk's approximate organization count. */
export class CountOrganizationsFlow implements Flow<CountOrganizationsInput> {
  private readonly completed = new CountOrganizationsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportCountOrganizationsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CountOrganizationsInput> {
    const operation = newCountOrganizationsStep<CountOrganizationsInput>({
      stepType: 'ZendeskSupportCountOrganizations',
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "Read Zendesk's approximate organization count." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      counted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the counted result."
class CountOrganizationsCompleted implements Step<QueryResult<CountOrganizationsOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<CountOrganizationsOutput>>();
  getStepType(): string { return 'ZendeskSupportCountOrganizationsCompleted'; }
  execute(_context: Context, result: QueryResult<CountOrganizationsOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one organization by its numeric Zendesk ID. */
export class GetOrganizationFlow implements Flow<GetOrganizationInput> {
  private readonly completed = new GetOrganizationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportGetOrganizationTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetOrganizationInput> {
    const operation = newGetOrganizationStep<GetOrganizationInput>({
      stepType: 'ZendeskSupportGetOrganization',
      inputCodec: exactIntegerJSONCodec<GetOrganizationInput>(),
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "Read one organization by its numeric Zendesk ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the found result."
class GetOrganizationCompleted implements Step<QueryResult<GetOrganizationOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<GetOrganizationOutput>>();
  getStepType(): string { return 'ZendeskSupportGetOrganizationCompleted'; }
  execute(_context: Context, result: QueryResult<GetOrganizationOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read ticket and user counts related to one organization. */
export class GetOrganizationRelatedFlow implements Flow<GetOrganizationRelatedInput> {
  private readonly completed = new GetOrganizationRelatedCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportGetOrganizationRelatedTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetOrganizationRelatedInput> {
    const operation = newGetOrganizationRelatedStep<GetOrganizationRelatedInput>({
      stepType: 'ZendeskSupportGetOrganizationRelated',
      inputCodec: exactIntegerJSONCodec<GetOrganizationRelatedInput>(),
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "Read ticket and user counts related to one organization." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the found result."
class GetOrganizationRelatedCompleted implements Step<QueryResult<GetOrganizationRelatedOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<GetOrganizationRelatedOutput>>();
  getStepType(): string { return 'ZendeskSupportGetOrganizationRelatedCompleted'; }
  execute(_context: Context, result: QueryResult<GetOrganizationRelatedOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one cursor page of organizations associated with a user. */
export class ListUserOrganizationsFlow implements Flow<ListUserOrganizationsInput> {
  private readonly completed = new ListUserOrganizationsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportListUserOrganizationsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListUserOrganizationsInput> {
    const operation = newListUserOrganizationsStep<ListUserOrganizationsInput>({
      stepType: 'ZendeskSupportListUserOrganizations',
      inputCodec: exactIntegerJSONCodec<ListUserOrganizationsInput>(),
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "List one cursor page of organizations associated with a user." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the listed result."
class ListUserOrganizationsCompleted implements Step<QueryResult<ListUserOrganizationsOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ListUserOrganizationsOutput>>();
  getStepType(): string { return 'ZendeskSupportListUserOrganizationsCompleted'; }
  execute(_context: Context, result: QueryResult<ListUserOrganizationsOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read ticket and subscription counts related to one user. */
export class GetUserRelatedFlow implements Flow<GetUserRelatedInput> {
  private readonly completed = new GetUserRelatedCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportGetUserRelatedTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetUserRelatedInput> {
    const operation = newGetUserRelatedStep<GetUserRelatedInput>({
      stepType: 'ZendeskSupportGetUserRelated',
      inputCodec: exactIntegerJSONCodec<GetUserRelatedInput>(),
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "Read ticket and subscription counts related to one user." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the found result."
class GetUserRelatedCompleted implements Step<QueryResult<GetUserRelatedOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<GetUserRelatedOutput>>();
  getStepType(): string { return 'ZendeskSupportGetUserRelatedCompleted'; }
  execute(_context: Context, result: QueryResult<GetUserRelatedOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create an organization with an optional external ID; blank derives one from the Dex call ID for exact retry read-back. */
export class CreateOrganizationFlow implements Flow<CreateOrganizationInput> {
  private readonly completed = new CreateOrganizationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportCreateOrganizationTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateOrganizationInput> {
    const operation = newCreateOrganizationStep<CreateOrganizationInput>({
      stepType: 'ZendeskSupportCreateOrganization',
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "Create an organization with an optional external ID; blank derives one from the Dex call ID for exact retry read-back." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the created result."
class CreateOrganizationCompleted implements Step<MutationResult<CreateOrganizationOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CreateOrganizationOutput>>();
  getStepType(): string { return 'ZendeskSupportCreateOrganizationCompleted'; }
  execute(_context: Context, result: MutationResult<CreateOrganizationOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace selected organization fields by numeric ID. */
export class UpdateOrganizationFlow implements Flow<UpdateOrganizationInput> {
  private readonly completed = new UpdateOrganizationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportUpdateOrganizationTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateOrganizationInput> {
    const operation = newUpdateOrganizationStep<UpdateOrganizationInput>({
      stepType: 'ZendeskSupportUpdateOrganization',
      inputCodec: exactIntegerJSONCodec<UpdateOrganizationInput>(),
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "Replace selected organization fields by numeric ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the updated result."
class UpdateOrganizationCompleted implements Step<MutationResult<UpdateOrganizationOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<UpdateOrganizationOutput>>();
  getStepType(): string { return 'ZendeskSupportUpdateOrganizationCompleted'; }
  execute(_context: Context, result: MutationResult<UpdateOrganizationOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one organization by numeric ID. */
export class DeleteOrganizationFlow implements Flow<DeleteOrganizationInput> {
  private readonly completed = new DeleteOrganizationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSupportDeleteOrganizationTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteOrganizationInput> {
    const operation = newDeleteOrganizationStep<DeleteOrganizationInput>({
      stepType: 'ZendeskSupportDeleteOrganization',
      inputCodec: exactIntegerJSONCodec<DeleteOrganizationInput>(),
      annotations: { groupId: 'zendesk-support', groupLabel: 'Zendesk Support',
        explanation: "Delete one organization by numeric ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-support group-label:"Zendesk Support"
// dex:explanation text:"Return the deleted result."
class DeleteOrganizationCompleted implements Step<MutationResult<DeleteOrganizationOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeleteOrganizationOutput>>();
  getStepType(): string { return 'ZendeskSupportDeleteOrganizationCompleted'; }
  execute(_context: Context, result: MutationResult<DeleteOrganizationOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}
