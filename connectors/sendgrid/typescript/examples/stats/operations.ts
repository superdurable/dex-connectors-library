// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCreateListStep,
  newDeleteContactStep,
  newDeleteListStep,
  newGetContactStep,
  newGetListStep,
  newListContactsStep,
  newListListsStep,
  newSearchContactsStep,
  newSendMailStep,
  newUpdateListStep,
  newUpsertContactStep,
  type Connection,
  type Contact,
  type ContactIDInput,
  type ContactJobOutput,
  type CreateListInput,
  type DeletedListOutput,
  type ListContactsInput,
  type ListIDInput,
  type ListListsInput,
  type ListListsOutput,
  type MarketingList,
  type SearchContactsInput,
  type SearchContactsOutput,
  type SendMailInput,
  type SendMailOutput,
  type UpdateListInput,
  type UpsertContactInput,
} from '@superdurable/connector-sendgrid';

const ConnectionName = 'sendgrid';


/** Read one marketing contact. */
export class GetContactFlow implements Flow<ContactIDInput> {
  private readonly completed = new GetContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SendGridGetContactTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ContactIDInput> {
    const operation = newGetContactStep<ContactIDInput>({
      stepType: 'SendGridGetContact',
      annotations: { groupId: 'sendgrid', groupLabel: 'SendGrid',
        explanation: "Read one marketing contact." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sendgrid group-label:"SendGrid"
// dex:explanation text:"Return the found result."
class GetContactCompleted implements Step<QueryResult<Contact>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<Contact>>();
  getStepType(): string { return 'SendGridGetContactCompleted'; }
  execute(_context: Context, result: QueryResult<Contact>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Search marketing contacts with a bounded SGQL expression. */
export class SearchContactsFlow implements Flow<SearchContactsInput> {
  private readonly completed = new SearchContactsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SendGridSearchContactsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SearchContactsInput> {
    const operation = newSearchContactsStep<SearchContactsInput>({
      stepType: 'SendGridSearchContacts',
      annotations: { groupId: 'sendgrid', groupLabel: 'SendGrid',
        explanation: "Search marketing contacts with a bounded SGQL expression." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sendgrid group-label:"SendGrid"
// dex:explanation text:"Return the found result."
class SearchContactsCompleted implements Step<QueryResult<SearchContactsOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SearchContactsOutput>>();
  getStepType(): string { return 'SendGridSearchContactsCompleted'; }
  execute(_context: Context, result: QueryResult<SearchContactsOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read the recent contact sample. */
export class ListContactsFlow implements Flow<ListContactsInput> {
  private readonly completed = new ListContactsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SendGridListContactsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListContactsInput> {
    const operation = newListContactsStep<ListContactsInput>({
      stepType: 'SendGridListContacts',
      annotations: { groupId: 'sendgrid', groupLabel: 'SendGrid',
        explanation: "Read the recent contact sample." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sendgrid group-label:"SendGrid"
// dex:explanation text:"Return the listed result."
class ListContactsCompleted implements Step<QueryResult<SearchContactsOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SearchContactsOutput>>();
  getStepType(): string { return 'SendGridListContactsCompleted'; }
  execute(_context: Context, result: QueryResult<SearchContactsOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Queue a contact upsert by email. */
export class UpsertContactFlow implements Flow<UpsertContactInput> {
  private readonly completed = new UpsertContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SendGridUpsertContactTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpsertContactInput> {
    const operation = newUpsertContactStep<UpsertContactInput>({
      stepType: 'SendGridUpsertContact',
      annotations: { groupId: 'sendgrid', groupLabel: 'SendGrid',
        explanation: "Queue a contact upsert by email." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      queued: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sendgrid group-label:"SendGrid"
// dex:explanation text:"Return the queued result."
class UpsertContactCompleted implements Step<MutationResult<ContactJobOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ContactJobOutput>>();
  getStepType(): string { return 'SendGridUpsertContactCompleted'; }
  execute(_context: Context, result: MutationResult<ContactJobOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Queue deletion of one contact. */
export class DeleteContactFlow implements Flow<ContactIDInput> {
  private readonly completed = new DeleteContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SendGridDeleteContactTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ContactIDInput> {
    const operation = newDeleteContactStep<ContactIDInput>({
      stepType: 'SendGridDeleteContact',
      annotations: { groupId: 'sendgrid', groupLabel: 'SendGrid',
        explanation: "Queue deletion of one contact." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      queued: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sendgrid group-label:"SendGrid"
// dex:explanation text:"Return the queued result."
class DeleteContactCompleted implements Step<MutationResult<ContactJobOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ContactJobOutput>>();
  getStepType(): string { return 'SendGridDeleteContactCompleted'; }
  execute(_context: Context, result: MutationResult<ContactJobOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one static marketing list. */
export class GetListFlow implements Flow<ListIDInput> {
  private readonly completed = new GetListCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SendGridGetListTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListIDInput> {
    const operation = newGetListStep<ListIDInput>({
      stepType: 'SendGridGetList',
      annotations: { groupId: 'sendgrid', groupLabel: 'SendGrid',
        explanation: "Read one static marketing list." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sendgrid group-label:"SendGrid"
// dex:explanation text:"Return the found result."
class GetListCompleted implements Step<QueryResult<MarketingList>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<MarketingList>>();
  getStepType(): string { return 'SendGridGetListCompleted'; }
  execute(_context: Context, result: QueryResult<MarketingList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one page of static marketing lists. */
export class ListListsFlow implements Flow<ListListsInput> {
  private readonly completed = new ListListsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SendGridListListsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListListsInput> {
    const operation = newListListsStep<ListListsInput>({
      stepType: 'SendGridListLists',
      annotations: { groupId: 'sendgrid', groupLabel: 'SendGrid',
        explanation: "Read one page of static marketing lists." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sendgrid group-label:"SendGrid"
// dex:explanation text:"Return the listed result."
class ListListsCompleted implements Step<QueryResult<ListListsOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ListListsOutput>>();
  getStepType(): string { return 'SendGridListListsCompleted'; }
  execute(_context: Context, result: QueryResult<ListListsOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a static marketing list name. */
export class UpdateListFlow implements Flow<UpdateListInput> {
  private readonly completed = new UpdateListCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SendGridUpdateListTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateListInput> {
    const operation = newUpdateListStep<UpdateListInput>({
      stepType: 'SendGridUpdateList',
      annotations: { groupId: 'sendgrid', groupLabel: 'SendGrid',
        explanation: "Replace a static marketing list name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sendgrid group-label:"SendGrid"
// dex:explanation text:"Return the updated result."
class UpdateListCompleted implements Step<MutationResult<MarketingList>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<MarketingList>>();
  getStepType(): string { return 'SendGridUpdateListCompleted'; }
  execute(_context: Context, result: MutationResult<MarketingList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a list while retaining its contacts. */
export class DeleteListFlow implements Flow<ListIDInput> {
  private readonly completed = new DeleteListCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SendGridDeleteListTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListIDInput> {
    const operation = newDeleteListStep<ListIDInput>({
      stepType: 'SendGridDeleteList',
      annotations: { groupId: 'sendgrid', groupLabel: 'SendGrid',
        explanation: "Delete a list while retaining its contacts." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sendgrid group-label:"SendGrid"
// dex:explanation text:"Return the deleted result."
class DeleteListCompleted implements Step<MutationResult<DeletedListOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedListOutput>>();
  getStepType(): string { return 'SendGridDeleteListCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedListOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a static marketing list. */
export class CreateListFlow implements Flow<CreateListInput> {
  private readonly completed = new CreateListCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SendGridCreateListTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateListInput> {
    const operation = newCreateListStep<CreateListInput>({
      stepType: 'SendGridCreateList',
      annotations: { groupId: 'sendgrid', groupLabel: 'SendGrid',
        explanation: "Create a static marketing list." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sendgrid group-label:"SendGrid"
// dex:explanation text:"Return the created result."
class CreateListCompleted implements Step<MutationResult<MarketingList>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<MarketingList>>();
  getStepType(): string { return 'SendGridCreateListCompleted'; }
  execute(_context: Context, result: MutationResult<MarketingList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Submit one transactional email for delivery. */
export class SendMailFlow implements Flow<SendMailInput> {
  private readonly completed = new SendMailCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'SendGridSendMailTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SendMailInput> {
    const operation = newSendMailStep<SendMailInput>({
      stepType: 'SendGridSendMail',
      annotations: { groupId: 'sendgrid', groupLabel: 'SendGrid',
        explanation: "Submit one transactional email for delivery." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      accepted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sendgrid group-label:"SendGrid"
// dex:explanation text:"Return the accepted result."
class SendMailCompleted implements Step<MutationResult<SendMailOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SendMailOutput>>();
  getStepType(): string { return 'SendGridSendMailCompleted'; }
  execute(_context: Context, result: MutationResult<SendMailOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}
