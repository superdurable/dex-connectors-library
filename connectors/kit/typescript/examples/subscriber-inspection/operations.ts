// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newAddSubscriberToFormStep,
  newAddSubscriberToSequenceStep,
  newCreateCustomFieldStep,
  newCreateTagStep,
  newDeleteCustomFieldStep,
  newGetSubscriberStep,
  newListCustomFieldsStep,
  newListFormSubscribersStep,
  newListFormsStep,
  newListSequenceSubscribersStep,
  newListSequencesStep,
  newListTagSubscribersStep,
  newListTagsStep,
  newRemoveTagFromSubscriberStep,
  newTagSubscriberStep,
  newUpdateCustomFieldStep,
  newUpsertSubscriberStep,
  type AddSubscriberToFormInput,
  type AddSubscriberToSequenceInput,
  type Connection,
  type CreateCustomFieldInput,
  type CreateTagInput,
  type CustomFieldDeletion,
  type CustomFieldIDInput,
  type CustomFieldMetadata,
  type CustomFieldsPage,
  type FormsPage,
  type GetSubscriberInput,
  type ListCustomFieldsInput,
  type ListFormSubscribersInput,
  type ListFormsInput,
  type ListSequenceSubscribersInput,
  type ListSequencesInput,
  type ListTagSubscribersInput,
  type ListTagsInput,
  type SequencesPage,
  type SubscriberMetadata,
  type SubscribersPage,
  type TagMetadata,
  type TagRemoval,
  type TagSubscriberInput,
  type TagsPage,
  type UpdateCustomFieldInput,
  type UpsertSubscriberInput,
} from '@superdurable/connector-kit';

const ConnectionName = 'kit';


/** Read one subscriber's metadata. */
export class GetSubscriberFlow implements Flow<GetSubscriberInput> {
  private readonly completed = new GetSubscriberCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'KitGetSubscriberTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetSubscriberInput> {
    const operation = newGetSubscriberStep<GetSubscriberInput>({
      stepType: 'KitGetSubscriber',
      inputCodec: exactIntegerJSONCodec<GetSubscriberInput>(),
      annotations: { groupId: 'kit', groupLabel: 'Kit',
        explanation: "Read one subscriber's metadata." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:kit group-label:"Kit"
// dex:explanation text:"Return the found result."
class GetSubscriberCompleted implements Step<QueryResult<SubscriberMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SubscriberMetadata>>();
  getStepType(): string { return 'KitGetSubscriberCompleted'; }
  execute(_context: Context, result: QueryResult<SubscriberMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create or update a subscriber by email address. */
export class UpsertSubscriberFlow implements Flow<UpsertSubscriberInput> {
  private readonly completed = new UpsertSubscriberCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'KitUpsertSubscriberTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpsertSubscriberInput> {
    const operation = newUpsertSubscriberStep<UpsertSubscriberInput>({
      stepType: 'KitUpsertSubscriber',
      inputCodec: exactIntegerJSONCodec<UpsertSubscriberInput>(),
      annotations: { groupId: 'kit', groupLabel: 'Kit',
        explanation: "Create or update a subscriber by email address." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      upserted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:kit group-label:"Kit"
// dex:explanation text:"Return the upserted result."
class UpsertSubscriberCompleted implements Step<MutationResult<SubscriberMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SubscriberMetadata>>();
  getStepType(): string { return 'KitUpsertSubscriberCompleted'; }
  execute(_context: Context, result: MutationResult<SubscriberMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one cursor page of tag IDs and names. */
export class ListTagsFlow implements Flow<ListTagsInput> {
  private readonly completed = new ListTagsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'KitListTagsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListTagsInput> {
    const operation = newListTagsStep<ListTagsInput>({
      stepType: 'KitListTags',
      inputCodec: exactIntegerJSONCodec<ListTagsInput>(),
      annotations: { groupId: 'kit', groupLabel: 'Kit',
        explanation: "List one cursor page of tag IDs and names." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:kit group-label:"Kit"
// dex:explanation text:"Return the listed result."
class ListTagsCompleted implements Step<QueryResult<TagsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<TagsPage>>();
  getStepType(): string { return 'KitListTagsCompleted'; }
  execute(_context: Context, result: QueryResult<TagsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a tag, reusing a case-insensitive name match. */
export class CreateTagFlow implements Flow<CreateTagInput> {
  private readonly completed = new CreateTagCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'KitCreateTagTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateTagInput> {
    const operation = newCreateTagStep<CreateTagInput>({
      stepType: 'KitCreateTag',
      inputCodec: exactIntegerJSONCodec<CreateTagInput>(),
      annotations: { groupId: 'kit', groupLabel: 'Kit',
        explanation: "Create a tag, reusing a case-insensitive name match." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:kit group-label:"Kit"
// dex:explanation text:"Return the created result."
class CreateTagCompleted implements Step<MutationResult<TagMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<TagMetadata>>();
  getStepType(): string { return 'KitCreateTagCompleted'; }
  execute(_context: Context, result: MutationResult<TagMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Attach an existing tag to an existing subscriber. */
export class TagSubscriberFlow implements Flow<TagSubscriberInput> {
  private readonly completed = new TagSubscriberCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'KitTagSubscriberTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<TagSubscriberInput> {
    const operation = newTagSubscriberStep<TagSubscriberInput>({
      stepType: 'KitTagSubscriber',
      inputCodec: exactIntegerJSONCodec<TagSubscriberInput>(),
      annotations: { groupId: 'kit', groupLabel: 'Kit',
        explanation: "Attach an existing tag to an existing subscriber." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      tagged: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:kit group-label:"Kit"
// dex:explanation text:"Return the tagged result."
class TagSubscriberCompleted implements Step<MutationResult<SubscriberMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SubscriberMetadata>>();
  getStepType(): string { return 'KitTagSubscriberCompleted'; }
  execute(_context: Context, result: MutationResult<SubscriberMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Remove one tag from a subscriber. */
export class RemoveTagFromSubscriberFlow implements Flow<TagSubscriberInput> {
  private readonly completed = new RemoveTagFromSubscriberCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'KitRemoveTagFromSubscriberTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<TagSubscriberInput> {
    const operation = newRemoveTagFromSubscriberStep<TagSubscriberInput>({
      stepType: 'KitRemoveTagFromSubscriber',
      inputCodec: exactIntegerJSONCodec<TagSubscriberInput>(),
      annotations: { groupId: 'kit', groupLabel: 'Kit',
        explanation: "Remove one tag from a subscriber." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      removed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:kit group-label:"Kit"
// dex:explanation text:"Return the removed result."
class RemoveTagFromSubscriberCompleted implements Step<MutationResult<TagRemoval>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<TagRemoval>>();
  getStepType(): string { return 'KitRemoveTagFromSubscriberCompleted'; }
  execute(_context: Context, result: MutationResult<TagRemoval>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one cursor page of subscriber custom fields. */
export class ListCustomFieldsFlow implements Flow<ListCustomFieldsInput> {
  private readonly completed = new ListCustomFieldsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'KitListCustomFieldsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCustomFieldsInput> {
    const operation = newListCustomFieldsStep<ListCustomFieldsInput>({
      stepType: 'KitListCustomFields',
      inputCodec: exactIntegerJSONCodec<ListCustomFieldsInput>(),
      annotations: { groupId: 'kit', groupLabel: 'Kit',
        explanation: "List one cursor page of subscriber custom fields." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:kit group-label:"Kit"
// dex:explanation text:"Return the listed result."
class ListCustomFieldsCompleted implements Step<QueryResult<CustomFieldsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<CustomFieldsPage>>();
  getStepType(): string { return 'KitListCustomFieldsCompleted'; }
  execute(_context: Context, result: QueryResult<CustomFieldsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create or reuse a custom field by unique label. */
export class CreateCustomFieldFlow implements Flow<CreateCustomFieldInput> {
  private readonly completed = new CreateCustomFieldCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'KitCreateCustomFieldTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateCustomFieldInput> {
    const operation = newCreateCustomFieldStep<CreateCustomFieldInput>({
      stepType: 'KitCreateCustomField',
      inputCodec: exactIntegerJSONCodec<CreateCustomFieldInput>(),
      annotations: { groupId: 'kit', groupLabel: 'Kit',
        explanation: "Create or reuse a custom field by unique label." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:kit group-label:"Kit"
// dex:explanation text:"Return the created result."
class CreateCustomFieldCompleted implements Step<MutationResult<CustomFieldMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CustomFieldMetadata>>();
  getStepType(): string { return 'KitCreateCustomFieldCompleted'; }
  execute(_context: Context, result: MutationResult<CustomFieldMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a custom field's label. */
export class UpdateCustomFieldFlow implements Flow<UpdateCustomFieldInput> {
  private readonly completed = new UpdateCustomFieldCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'KitUpdateCustomFieldTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateCustomFieldInput> {
    const operation = newUpdateCustomFieldStep<UpdateCustomFieldInput>({
      stepType: 'KitUpdateCustomField',
      inputCodec: exactIntegerJSONCodec<UpdateCustomFieldInput>(),
      annotations: { groupId: 'kit', groupLabel: 'Kit',
        explanation: "Replace a custom field's label." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:kit group-label:"Kit"
// dex:explanation text:"Return the updated result."
class UpdateCustomFieldCompleted implements Step<MutationResult<CustomFieldMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CustomFieldMetadata>>();
  getStepType(): string { return 'KitUpdateCustomFieldCompleted'; }
  execute(_context: Context, result: MutationResult<CustomFieldMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a custom field and its subscriber values. */
export class DeleteCustomFieldFlow implements Flow<CustomFieldIDInput> {
  private readonly completed = new DeleteCustomFieldCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'KitDeleteCustomFieldTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CustomFieldIDInput> {
    const operation = newDeleteCustomFieldStep<CustomFieldIDInput>({
      stepType: 'KitDeleteCustomField',
      inputCodec: exactIntegerJSONCodec<CustomFieldIDInput>(),
      annotations: { groupId: 'kit', groupLabel: 'Kit',
        explanation: "Delete a custom field and its subscriber values." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:kit group-label:"Kit"
// dex:explanation text:"Return the deleted result."
class DeleteCustomFieldCompleted implements Step<MutationResult<CustomFieldDeletion>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CustomFieldDeletion>>();
  getStepType(): string { return 'KitDeleteCustomFieldCompleted'; }
  execute(_context: Context, result: MutationResult<CustomFieldDeletion>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one cursor page of Kit forms and landing pages. */
export class ListFormsFlow implements Flow<ListFormsInput> {
  private readonly completed = new ListFormsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'KitListFormsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListFormsInput> {
    const operation = newListFormsStep<ListFormsInput>({
      stepType: 'KitListForms',
      inputCodec: exactIntegerJSONCodec<ListFormsInput>(),
      annotations: { groupId: 'kit', groupLabel: 'Kit',
        explanation: "List one cursor page of Kit forms and landing pages." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:kit group-label:"Kit"
// dex:explanation text:"Return the listed result."
class ListFormsCompleted implements Step<QueryResult<FormsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<FormsPage>>();
  getStepType(): string { return 'KitListFormsCompleted'; }
  execute(_context: Context, result: QueryResult<FormsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one cursor page of a form's subscribers. */
export class ListFormSubscribersFlow implements Flow<ListFormSubscribersInput> {
  private readonly completed = new ListFormSubscribersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'KitListFormSubscribersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListFormSubscribersInput> {
    const operation = newListFormSubscribersStep<ListFormSubscribersInput>({
      stepType: 'KitListFormSubscribers',
      inputCodec: exactIntegerJSONCodec<ListFormSubscribersInput>(),
      annotations: { groupId: 'kit', groupLabel: 'Kit',
        explanation: "List one cursor page of a form's subscribers." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:kit group-label:"Kit"
// dex:explanation text:"Return the listed result."
class ListFormSubscribersCompleted implements Step<QueryResult<SubscribersPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SubscribersPage>>();
  getStepType(): string { return 'KitListFormSubscribersCompleted'; }
  execute(_context: Context, result: QueryResult<SubscribersPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Add an existing subscriber to a form with a referrer URL. */
export class AddSubscriberToFormFlow implements Flow<AddSubscriberToFormInput> {
  private readonly completed = new AddSubscriberToFormCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'KitAddSubscriberToFormTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<AddSubscriberToFormInput> {
    const operation = newAddSubscriberToFormStep<AddSubscriberToFormInput>({
      stepType: 'KitAddSubscriberToForm',
      inputCodec: exactIntegerJSONCodec<AddSubscriberToFormInput>(),
      annotations: { groupId: 'kit', groupLabel: 'Kit',
        explanation: "Add an existing subscriber to a form with a referrer URL." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      added: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:kit group-label:"Kit"
// dex:explanation text:"Return the added result."
class AddSubscriberToFormCompleted implements Step<MutationResult<SubscriberMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SubscriberMetadata>>();
  getStepType(): string { return 'KitAddSubscriberToFormCompleted'; }
  execute(_context: Context, result: MutationResult<SubscriberMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one cursor page of Kit email sequences. */
export class ListSequencesFlow implements Flow<ListSequencesInput> {
  private readonly completed = new ListSequencesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'KitListSequencesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListSequencesInput> {
    const operation = newListSequencesStep<ListSequencesInput>({
      stepType: 'KitListSequences',
      inputCodec: exactIntegerJSONCodec<ListSequencesInput>(),
      annotations: { groupId: 'kit', groupLabel: 'Kit',
        explanation: "List one cursor page of Kit email sequences." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:kit group-label:"Kit"
// dex:explanation text:"Return the listed result."
class ListSequencesCompleted implements Step<QueryResult<SequencesPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SequencesPage>>();
  getStepType(): string { return 'KitListSequencesCompleted'; }
  execute(_context: Context, result: QueryResult<SequencesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one cursor page of a sequence's subscribers. */
export class ListSequenceSubscribersFlow implements Flow<ListSequenceSubscribersInput> {
  private readonly completed = new ListSequenceSubscribersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'KitListSequenceSubscribersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListSequenceSubscribersInput> {
    const operation = newListSequenceSubscribersStep<ListSequenceSubscribersInput>({
      stepType: 'KitListSequenceSubscribers',
      inputCodec: exactIntegerJSONCodec<ListSequenceSubscribersInput>(),
      annotations: { groupId: 'kit', groupLabel: 'Kit',
        explanation: "List one cursor page of a sequence's subscribers." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:kit group-label:"Kit"
// dex:explanation text:"Return the listed result."
class ListSequenceSubscribersCompleted implements Step<QueryResult<SubscribersPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SubscribersPage>>();
  getStepType(): string { return 'KitListSequenceSubscribersCompleted'; }
  execute(_context: Context, result: QueryResult<SubscribersPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Add an existing subscriber to a sequence with bounded sends. */
export class AddSubscriberToSequenceFlow implements Flow<AddSubscriberToSequenceInput> {
  private readonly completed = new AddSubscriberToSequenceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'KitAddSubscriberToSequenceTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<AddSubscriberToSequenceInput> {
    const operation = newAddSubscriberToSequenceStep<AddSubscriberToSequenceInput>({
      stepType: 'KitAddSubscriberToSequence',
      inputCodec: exactIntegerJSONCodec<AddSubscriberToSequenceInput>(),
      annotations: { groupId: 'kit', groupLabel: 'Kit',
        explanation: "Add an existing subscriber to a sequence with bounded sends." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      added: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:kit group-label:"Kit"
// dex:explanation text:"Return the added result."
class AddSubscriberToSequenceCompleted implements Step<MutationResult<SubscriberMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SubscriberMetadata>>();
  getStepType(): string { return 'KitAddSubscriberToSequenceCompleted'; }
  execute(_context: Context, result: MutationResult<SubscriberMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one cursor page of subscribers who have a tag. */
export class ListTagSubscribersFlow implements Flow<ListTagSubscribersInput> {
  private readonly completed = new ListTagSubscribersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'KitListTagSubscribersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListTagSubscribersInput> {
    const operation = newListTagSubscribersStep<ListTagSubscribersInput>({
      stepType: 'KitListTagSubscribers',
      inputCodec: exactIntegerJSONCodec<ListTagSubscribersInput>(),
      annotations: { groupId: 'kit', groupLabel: 'Kit',
        explanation: "List one cursor page of subscribers who have a tag." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:kit group-label:"Kit"
// dex:explanation text:"Return the listed result."
class ListTagSubscribersCompleted implements Step<QueryResult<SubscribersPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SubscribersPage>>();
  getStepType(): string { return 'KitListTagSubscribersCompleted'; }
  execute(_context: Context, result: QueryResult<SubscribersPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
