// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newSearchContactIDsStep,
  type SearchContactIDsInput,
  type ContactIDsPage,
  newCreateContactStep,
  type CreateContactInput,
  type ContactMetadata,
  newUpdateContactStep,
  type UpdateContactInput,
  newDeleteContactStep,
  type DeleteContactInput,
  type DeletedContact,
  newListContactNotesStep,
  type ListContactNotesInput,
  type ContactNotesPage,
  newGetContactNoteStep,
  type GetContactNoteInput,
  type ContactNote,
  newCreateContactNoteStep,
  type CreateContactNoteInput,
  newUpdateContactNoteStep,
  type UpdateContactNoteInput,
  newDeleteContactNoteStep,
  type DeleteContactNoteInput,
  type DeletedContactNote,
} from '@superdurable/connector-nimble';

const ConnectionName = 'nimble';


/** Search one page of Nimble contact IDs. */
export class SearchContactIDsFlow implements Flow<SearchContactIDsInput> {
  private readonly completed = new SearchContactIDsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'NimbleSearchContactIDsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SearchContactIDsInput> {
    const operation = newSearchContactIDsStep<SearchContactIDsInput>({
      stepType: 'NimbleSearchContactIDs',
      annotations: { groupId: 'nimble', groupLabel: 'Nimble',
        explanation: 'Search one page of Nimble contact IDs.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:nimble group-label:"Nimble"
// dex:explanation text:"Return the listed result."
class SearchContactIDsCompleted implements Step<QueryResult<ContactIDsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<ContactIDsPage>>();
  getStepType(): string { return 'NimbleSearchContactIDsCompleted'; }
  execute(_context: Context, result: QueryResult<ContactIDsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a person contact in Nimble. */
export class CreateContactFlow implements Flow<CreateContactInput> {
  private readonly completed = new CreateContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'NimbleCreateContactTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateContactInput> {
    const operation = newCreateContactStep<CreateContactInput>({
      stepType: 'NimbleCreateContact',
      annotations: { groupId: 'nimble', groupLabel: 'Nimble',
        explanation: 'Create a person contact in Nimble.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:nimble group-label:"Nimble"
// dex:explanation text:"Return the created result."
class CreateContactCompleted implements Step<MutationResult<ContactMetadata>> {
  readonly inputCodec = jsonCodec<MutationResult<ContactMetadata>>();
  getStepType(): string { return 'NimbleCreateContactCompleted'; }
  execute(_context: Context, result: MutationResult<ContactMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the fields of a Nimble contact. */
export class UpdateContactFlow implements Flow<UpdateContactInput> {
  private readonly completed = new UpdateContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'NimbleUpdateContactTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateContactInput> {
    const operation = newUpdateContactStep<UpdateContactInput>({
      stepType: 'NimbleUpdateContact',
      annotations: { groupId: 'nimble', groupLabel: 'Nimble',
        explanation: 'Replace the fields of a Nimble contact.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:nimble group-label:"Nimble"
// dex:explanation text:"Return the updated result."
class UpdateContactCompleted implements Step<MutationResult<ContactMetadata>> {
  readonly inputCodec = jsonCodec<MutationResult<ContactMetadata>>();
  getStepType(): string { return 'NimbleUpdateContactCompleted'; }
  execute(_context: Context, result: MutationResult<ContactMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a contact without the force option. */
export class DeleteContactFlow implements Flow<DeleteContactInput> {
  private readonly completed = new DeleteContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'NimbleDeleteContactTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteContactInput> {
    const operation = newDeleteContactStep<DeleteContactInput>({
      stepType: 'NimbleDeleteContact',
      annotations: { groupId: 'nimble', groupLabel: 'Nimble',
        explanation: 'Delete a contact without the force option.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:nimble group-label:"Nimble"
// dex:explanation text:"Return the deleted result."
class DeleteContactCompleted implements Step<MutationResult<DeletedContact>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedContact>>();
  getStepType(): string { return 'NimbleDeleteContactCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedContact>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of notes attached to a contact. */
export class ListContactNotesFlow implements Flow<ListContactNotesInput> {
  private readonly completed = new ListContactNotesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'NimbleListContactNotesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListContactNotesInput> {
    const operation = newListContactNotesStep<ListContactNotesInput>({
      stepType: 'NimbleListContactNotes',
      annotations: { groupId: 'nimble', groupLabel: 'Nimble',
        explanation: 'List one page of notes attached to a contact.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:nimble group-label:"Nimble"
// dex:explanation text:"Return the listed result."
class ListContactNotesCompleted implements Step<QueryResult<ContactNotesPage>> {
  readonly inputCodec = jsonCodec<QueryResult<ContactNotesPage>>();
  getStepType(): string { return 'NimbleListContactNotesCompleted'; }
  execute(_context: Context, result: QueryResult<ContactNotesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one Nimble contact note. */
export class GetContactNoteFlow implements Flow<GetContactNoteInput> {
  private readonly completed = new GetContactNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'NimbleGetContactNoteTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetContactNoteInput> {
    const operation = newGetContactNoteStep<GetContactNoteInput>({
      stepType: 'NimbleGetContactNote',
      annotations: { groupId: 'nimble', groupLabel: 'Nimble',
        explanation: 'Read one Nimble contact note.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:nimble group-label:"Nimble"
// dex:explanation text:"Return the found result."
class GetContactNoteCompleted implements Step<QueryResult<ContactNote>> {
  readonly inputCodec = jsonCodec<QueryResult<ContactNote>>();
  getStepType(): string { return 'NimbleGetContactNoteCompleted'; }
  execute(_context: Context, result: QueryResult<ContactNote>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Write a note attached to one or more contacts. */
export class CreateContactNoteFlow implements Flow<CreateContactNoteInput> {
  private readonly completed = new CreateContactNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'NimbleCreateContactNoteTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateContactNoteInput> {
    const operation = newCreateContactNoteStep<CreateContactNoteInput>({
      stepType: 'NimbleCreateContactNote',
      annotations: { groupId: 'nimble', groupLabel: 'Nimble',
        explanation: 'Write a note attached to one or more contacts.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:nimble group-label:"Nimble"
// dex:explanation text:"Return the created result."
class CreateContactNoteCompleted implements Step<MutationResult<ContactNote>> {
  readonly inputCodec = jsonCodec<MutationResult<ContactNote>>();
  getStepType(): string { return 'NimbleCreateContactNoteCompleted'; }
  execute(_context: Context, result: MutationResult<ContactNote>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a Nimble contact note and its associations. */
export class UpdateContactNoteFlow implements Flow<UpdateContactNoteInput> {
  private readonly completed = new UpdateContactNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'NimbleUpdateContactNoteTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateContactNoteInput> {
    const operation = newUpdateContactNoteStep<UpdateContactNoteInput>({
      stepType: 'NimbleUpdateContactNote',
      annotations: { groupId: 'nimble', groupLabel: 'Nimble',
        explanation: 'Replace a Nimble contact note and its associations.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:nimble group-label:"Nimble"
// dex:explanation text:"Return the updated result."
class UpdateContactNoteCompleted implements Step<MutationResult<ContactNote>> {
  readonly inputCodec = jsonCodec<MutationResult<ContactNote>>();
  getStepType(): string { return 'NimbleUpdateContactNoteCompleted'; }
  execute(_context: Context, result: MutationResult<ContactNote>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a Nimble contact note. */
export class DeleteContactNoteFlow implements Flow<DeleteContactNoteInput> {
  private readonly completed = new DeleteContactNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'NimbleDeleteContactNoteTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteContactNoteInput> {
    const operation = newDeleteContactNoteStep<DeleteContactNoteInput>({
      stepType: 'NimbleDeleteContactNote',
      annotations: { groupId: 'nimble', groupLabel: 'Nimble',
        explanation: 'Delete a Nimble contact note.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:nimble group-label:"Nimble"
// dex:explanation text:"Return the deleted result."
class DeleteContactNoteCompleted implements Step<MutationResult<DeletedContactNote>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedContactNote>>();
  getStepType(): string { return 'NimbleDeleteContactNoteCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedContactNote>): StepDecision {
    return gracefulComplete(result.value);
  }
}
