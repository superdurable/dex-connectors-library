// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCreateContactListStep,
  newCreateContactStep,
  newCreateSegmentStep,
  newDeleteContactListStep,
  newDeleteContactStep,
  newDeleteSegmentStep,
  newGetActivityStep,
  newGetContactListStep,
  newGetSegmentStep,
  newListActivitiesStep,
  newListContactListsStep,
  newListContactsStep,
  newListSegmentsStep,
  newUpdateContactListStep,
  newUpdateContactStep,
  newUpdateSegmentStep,
  type ActivitiesPage,
  type ActivityMetadata,
  type Connection,
  type ContactListMetadata,
  type ContactListsPage,
  type ContactMetadata,
  type ContactsPage,
  type CreateContactInput,
  type CreateContactListInput,
  type CreateSegmentInput,
  type DeleteContactInput,
  type DeleteContactListInput,
  type DeleteContactListOutput,
  type DeleteContactOutput,
  type DeleteSegmentInput,
  type DeleteSegmentOutput,
  type GetActivityInput,
  type GetContactListInput,
  type GetSegmentInput,
  type ListActivitiesInput,
  type ListContactListsInput,
  type ListContactsInput,
  type ListSegmentsInput,
  type SegmentMetadata,
  type SegmentsPage,
  type UpdateContactInput,
  type UpdateContactListInput,
  type UpdateSegmentInput,
} from '@superdurable/connector-constantcontact';

const ConnectionName = 'constantcontact';


/** Read a segment and its complete selection criteria. */
export class GetSegmentFlow implements Flow<GetSegmentInput> {
  private readonly completed = new GetSegmentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ConstantContactGetSegmentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetSegmentInput> {
    const operation = newGetSegmentStep<GetSegmentInput>({
      stepType: 'ConstantContactGetSegment',
      inputCodec: exactIntegerJSONCodec<GetSegmentInput>(),
      annotations: { groupId: 'constantcontact', groupLabel: 'Constant Contact',
        explanation: "Read a segment and its complete selection criteria." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:constantcontact group-label:"Constant Contact"
// dex:explanation text:"Return the found result."
class GetSegmentCompleted implements Step<QueryResult<SegmentMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SegmentMetadata>>();
  getStepType(): string { return 'ConstantContactGetSegmentCompleted'; }
  execute(_context: Context, result: QueryResult<SegmentMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a bounded page of segments. */
export class ListSegmentsFlow implements Flow<ListSegmentsInput> {
  private readonly completed = new ListSegmentsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ConstantContactListSegmentsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListSegmentsInput> {
    const operation = newListSegmentsStep<ListSegmentsInput>({
      stepType: 'ConstantContactListSegments',
      annotations: { groupId: 'constantcontact', groupLabel: 'Constant Contact',
        explanation: "Read a bounded page of segments." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:constantcontact group-label:"Constant Contact"
// dex:explanation text:"Return the listed result."
class ListSegmentsCompleted implements Step<QueryResult<SegmentsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SegmentsPage>>();
  getStepType(): string { return 'ConstantContactListSegmentsCompleted'; }
  execute(_context: Context, result: QueryResult<SegmentsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a uniquely named segment with complete selection criteria. */
export class CreateSegmentFlow implements Flow<CreateSegmentInput> {
  private readonly completed = new CreateSegmentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ConstantContactCreateSegmentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateSegmentInput> {
    const operation = newCreateSegmentStep<CreateSegmentInput>({
      stepType: 'ConstantContactCreateSegment',
      annotations: { groupId: 'constantcontact', groupLabel: 'Constant Contact',
        explanation: "Create a uniquely named segment with complete selection criteria." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:constantcontact group-label:"Constant Contact"
// dex:explanation text:"Return the created result."
class CreateSegmentCompleted implements Step<MutationResult<SegmentMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SegmentMetadata>>();
  getStepType(): string { return 'ConstantContactCreateSegmentCompleted'; }
  execute(_context: Context, result: MutationResult<SegmentMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the name of one segment and complete criteria. */
export class UpdateSegmentFlow implements Flow<UpdateSegmentInput> {
  private readonly completed = new UpdateSegmentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ConstantContactUpdateSegmentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateSegmentInput> {
    const operation = newUpdateSegmentStep<UpdateSegmentInput>({
      stepType: 'ConstantContactUpdateSegment',
      inputCodec: exactIntegerJSONCodec<UpdateSegmentInput>(),
      annotations: { groupId: 'constantcontact', groupLabel: 'Constant Contact',
        explanation: 'Replace the name of one segment and complete criteria.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:constantcontact group-label:"Constant Contact"
// dex:explanation text:"Return the updated result."
class UpdateSegmentCompleted implements Step<MutationResult<SegmentMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SegmentMetadata>>();
  getStepType(): string { return 'ConstantContactUpdateSegmentCompleted'; }
  execute(_context: Context, result: MutationResult<SegmentMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Remove one segment from the active collection. */
export class DeleteSegmentFlow implements Flow<DeleteSegmentInput> {
  private readonly completed = new DeleteSegmentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ConstantContactDeleteSegmentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteSegmentInput> {
    const operation = newDeleteSegmentStep<DeleteSegmentInput>({
      stepType: 'ConstantContactDeleteSegment',
      inputCodec: exactIntegerJSONCodec<DeleteSegmentInput>(),
      annotations: { groupId: 'constantcontact', groupLabel: 'Constant Contact',
        explanation: "Remove one segment from the active collection." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:constantcontact group-label:"Constant Contact"
// dex:explanation text:"Return the deleted result."
class DeleteSegmentCompleted implements Step<MutationResult<DeleteSegmentOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeleteSegmentOutput>>();
  getStepType(): string { return 'ConstantContactDeleteSegmentCompleted'; }
  execute(_context: Context, result: MutationResult<DeleteSegmentOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read the current state and progress of one recent bulk activity. */
export class GetActivityFlow implements Flow<GetActivityInput> {
  private readonly completed = new GetActivityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ConstantContactGetActivityTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetActivityInput> {
    const operation = newGetActivityStep<GetActivityInput>({
      stepType: 'ConstantContactGetActivity',
      annotations: { groupId: 'constantcontact', groupLabel: 'Constant Contact',
        explanation: "Read the current state and progress of one recent bulk activity." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:constantcontact group-label:"Constant Contact"
// dex:explanation text:"Return the found result."
class GetActivityCompleted implements Step<QueryResult<ActivityMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ActivityMetadata>>();
  getStepType(): string { return 'ConstantContactGetActivityCompleted'; }
  execute(_context: Context, result: QueryResult<ActivityMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read recent bulk activity states retained for ten days. */
export class ListActivitiesFlow implements Flow<ListActivitiesInput> {
  private readonly completed = new ListActivitiesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ConstantContactListActivitiesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListActivitiesInput> {
    const operation = newListActivitiesStep<ListActivitiesInput>({
      stepType: 'ConstantContactListActivities',
      annotations: { groupId: 'constantcontact', groupLabel: 'Constant Contact',
        explanation: "Read recent bulk activity states retained for ten days." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:constantcontact group-label:"Constant Contact"
// dex:explanation text:"Return the listed result."
class ListActivitiesCompleted implements Step<QueryResult<ActivitiesPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ActivitiesPage>>();
  getStepType(): string { return 'ConstantContactListActivitiesCompleted'; }
  execute(_context: Context, result: QueryResult<ActivitiesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create an email contact with its documented permission and source. */
export class CreateContactFlow implements Flow<CreateContactInput> {
  private readonly completed = new CreateContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ConstantContactCreateContactTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateContactInput> {
    const operation = newCreateContactStep<CreateContactInput>({
      stepType: 'ConstantContactCreateContact',
      annotations: { groupId: 'constantcontact', groupLabel: 'Constant Contact',
        explanation: "Create an email contact with its documented permission and source." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:constantcontact group-label:"Constant Contact"
// dex:explanation text:"Return the created result."
class CreateContactCompleted implements Step<MutationResult<ContactMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ContactMetadata>>();
  getStepType(): string { return 'ConstantContactCreateContactCompleted'; }
  execute(_context: Context, result: MutationResult<ContactMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Search contacts by exact email or page through the contact collection. */
export class ListContactsFlow implements Flow<ListContactsInput> {
  private readonly completed = new ListContactsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ConstantContactListContactsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListContactsInput> {
    const operation = newListContactsStep<ListContactsInput>({
      stepType: 'ConstantContactListContacts',
      annotations: { groupId: 'constantcontact', groupLabel: 'Constant Contact',
        explanation: "Search contacts by exact email or page through the contact collection." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:constantcontact group-label:"Constant Contact"
// dex:explanation text:"Return the listed result."
class ListContactsCompleted implements Step<QueryResult<ContactsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ContactsPage>>();
  getStepType(): string { return 'ConstantContactListContactsCompleted'; }
  execute(_context: Context, result: QueryResult<ContactsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Update selected fields while preserving the other contact core fields. */
export class UpdateContactFlow implements Flow<UpdateContactInput> {
  private readonly completed = new UpdateContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ConstantContactUpdateContactTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateContactInput> {
    const operation = newUpdateContactStep<UpdateContactInput>({
      stepType: 'ConstantContactUpdateContact',
      annotations: { groupId: 'constantcontact', groupLabel: 'Constant Contact',
        explanation: "Update selected fields while preserving the other contact core fields." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:constantcontact group-label:"Constant Contact"
// dex:explanation text:"Return the updated result."
class UpdateContactCompleted implements Step<MutationResult<ContactMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ContactMetadata>>();
  getStepType(): string { return 'ConstantContactUpdateContactCompleted'; }
  execute(_context: Context, result: MutationResult<ContactMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one contact and its list memberships by contact UUID. */
export class DeleteContactFlow implements Flow<DeleteContactInput> {
  private readonly completed = new DeleteContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ConstantContactDeleteContactTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteContactInput> {
    const operation = newDeleteContactStep<DeleteContactInput>({
      stepType: 'ConstantContactDeleteContact',
      annotations: { groupId: 'constantcontact', groupLabel: 'Constant Contact',
        explanation: "Delete one contact and its list memberships by contact UUID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:constantcontact group-label:"Constant Contact"
// dex:explanation text:"Return the deleted result."
class DeleteContactCompleted implements Step<MutationResult<DeleteContactOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeleteContactOutput>>();
  getStepType(): string { return 'ConstantContactDeleteContactCompleted'; }
  execute(_context: Context, result: MutationResult<DeleteContactOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one contact list by UUID. */
export class GetContactListFlow implements Flow<GetContactListInput> {
  private readonly completed = new GetContactListCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ConstantContactGetContactListTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetContactListInput> {
    const operation = newGetContactListStep<GetContactListInput>({
      stepType: 'ConstantContactGetContactList',
      annotations: { groupId: 'constantcontact', groupLabel: 'Constant Contact',
        explanation: "Read one contact list by UUID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:constantcontact group-label:"Constant Contact"
// dex:explanation text:"Return the found result."
class GetContactListCompleted implements Step<QueryResult<ContactListMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ContactListMetadata>>();
  getStepType(): string { return 'ConstantContactGetContactListCompleted'; }
  execute(_context: Context, result: QueryResult<ContactListMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a bounded collection of contact lists, optionally by exact name. */
export class ListContactListsFlow implements Flow<ListContactListsInput> {
  private readonly completed = new ListContactListsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ConstantContactListContactListsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListContactListsInput> {
    const operation = newListContactListsStep<ListContactListsInput>({
      stepType: 'ConstantContactListContactLists',
      annotations: { groupId: 'constantcontact', groupLabel: 'Constant Contact',
        explanation: "Read a bounded collection of contact lists, optionally by exact name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:constantcontact group-label:"Constant Contact"
// dex:explanation text:"Return the listed result."
class ListContactListsCompleted implements Step<QueryResult<ContactListsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ContactListsPage>>();
  getStepType(): string { return 'ConstantContactListContactListsCompleted'; }
  execute(_context: Context, result: QueryResult<ContactListsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one named contact list. */
export class CreateContactListFlow implements Flow<CreateContactListInput> {
  private readonly completed = new CreateContactListCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ConstantContactCreateContactListTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateContactListInput> {
    const operation = newCreateContactListStep<CreateContactListInput>({
      stepType: 'ConstantContactCreateContactList',
      annotations: { groupId: 'constantcontact', groupLabel: 'Constant Contact',
        explanation: "Create one named contact list." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:constantcontact group-label:"Constant Contact"
// dex:explanation text:"Return the created result."
class CreateContactListCompleted implements Step<MutationResult<ContactListMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ContactListMetadata>>();
  getStepType(): string { return 'ConstantContactCreateContactListCompleted'; }
  execute(_context: Context, result: MutationResult<ContactListMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the name, description, and favorite state of one list. */
export class UpdateContactListFlow implements Flow<UpdateContactListInput> {
  private readonly completed = new UpdateContactListCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ConstantContactUpdateContactListTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateContactListInput> {
    const operation = newUpdateContactListStep<UpdateContactListInput>({
      stepType: 'ConstantContactUpdateContactList',
      annotations: { groupId: 'constantcontact', groupLabel: 'Constant Contact',
        explanation: "Replace the name, description, and favorite state of one list." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:constantcontact group-label:"Constant Contact"
// dex:explanation text:"Return the updated result."
class UpdateContactListCompleted implements Step<MutationResult<ContactListMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ContactListMetadata>>();
  getStepType(): string { return 'ConstantContactUpdateContactListCompleted'; }
  execute(_context: Context, result: MutationResult<ContactListMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Request asynchronous deletion of one contact list. */
export class DeleteContactListFlow implements Flow<DeleteContactListInput> {
  private readonly completed = new DeleteContactListCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ConstantContactDeleteContactListTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteContactListInput> {
    const operation = newDeleteContactListStep<DeleteContactListInput>({
      stepType: 'ConstantContactDeleteContactList',
      annotations: { groupId: 'constantcontact', groupLabel: 'Constant Contact',
        explanation: "Request asynchronous deletion of one contact list." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      accepted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:constantcontact group-label:"Constant Contact"
// dex:explanation text:"Return the accepted result."
class DeleteContactListCompleted implements Step<MutationResult<DeleteContactListOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeleteContactListOutput>>();
  getStepType(): string { return 'ConstantContactDeleteContactListCompleted'; }
  execute(_context: Context, result: MutationResult<DeleteContactListOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}
