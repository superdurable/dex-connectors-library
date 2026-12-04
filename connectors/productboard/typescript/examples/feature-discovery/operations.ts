// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newGetFeatureStep,
  type GetFeatureInput,
  type FeatureMetadata,
  newCreateFeatureStep,
  type CreateFeatureInput,
  newRenameFeatureStep,
  type RenameFeatureInput,
  newDeleteFeatureStep,
  type DeleteFeatureInput,
  type DeletedFeature,
  newListNotesStep,
  type ListNotesInput,
  type NotesPage,
  newGetNoteStep,
  type GetNoteInput,
  type NoteMetadata,
  newCreateTextNoteStep,
  type CreateTextNoteInput,
  newRenameNoteStep,
  type RenameNoteInput,
  type RenamedNote,
  newArchiveNoteStep,
  type ArchiveNoteInput,
  type ArchivedNote,
  newDeleteNoteStep,
  type DeleteNoteInput,
  type DeletedNote,
} from '@superdurable/connector-productboard';

const ConnectionName = 'productboard';


/** Read one Productboard feature by ID. */
export class GetFeatureFlow implements Flow<GetFeatureInput> {
  private readonly completed = new GetFeatureCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ProductboardGetFeatureTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetFeatureInput> {
    const operation = newGetFeatureStep<GetFeatureInput>({
      stepType: 'ProductboardGetFeature',
      annotations: { groupId: 'productboard', groupLabel: 'Productboard',
        explanation: 'Read one Productboard feature by ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:productboard group-label:"Productboard"
// dex:explanation text:"Return the found result."
class GetFeatureCompleted implements Step<QueryResult<FeatureMetadata>> {
  readonly inputCodec = jsonCodec<QueryResult<FeatureMetadata>>();
  getStepType(): string { return 'ProductboardGetFeatureCompleted'; }
  execute(_context: Context, result: QueryResult<FeatureMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a feature below a Productboard component. */
export class CreateFeatureFlow implements Flow<CreateFeatureInput> {
  private readonly completed = new CreateFeatureCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ProductboardCreateFeatureTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateFeatureInput> {
    const operation = newCreateFeatureStep<CreateFeatureInput>({
      stepType: 'ProductboardCreateFeature',
      annotations: { groupId: 'productboard', groupLabel: 'Productboard',
        explanation: 'Create a feature below a Productboard component.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:productboard group-label:"Productboard"
// dex:explanation text:"Return the created result."
class CreateFeatureCompleted implements Step<MutationResult<FeatureMetadata>> {
  readonly inputCodec = jsonCodec<MutationResult<FeatureMetadata>>();
  getStepType(): string { return 'ProductboardCreateFeatureCompleted'; }
  execute(_context: Context, result: MutationResult<FeatureMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the name of a Productboard feature. */
export class RenameFeatureFlow implements Flow<RenameFeatureInput> {
  private readonly completed = new RenameFeatureCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ProductboardRenameFeatureTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<RenameFeatureInput> {
    const operation = newRenameFeatureStep<RenameFeatureInput>({
      stepType: 'ProductboardRenameFeature',
      annotations: { groupId: 'productboard', groupLabel: 'Productboard',
        explanation: 'Replace the name of a Productboard feature.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      renamed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:productboard group-label:"Productboard"
// dex:explanation text:"Return the renamed result."
class RenameFeatureCompleted implements Step<MutationResult<FeatureMetadata>> {
  readonly inputCodec = jsonCodec<MutationResult<FeatureMetadata>>();
  getStepType(): string { return 'ProductboardRenameFeatureCompleted'; }
  execute(_context: Context, result: MutationResult<FeatureMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one Productboard feature and its subfeatures. */
export class DeleteFeatureFlow implements Flow<DeleteFeatureInput> {
  private readonly completed = new DeleteFeatureCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ProductboardDeleteFeatureTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteFeatureInput> {
    const operation = newDeleteFeatureStep<DeleteFeatureInput>({
      stepType: 'ProductboardDeleteFeature',
      annotations: { groupId: 'productboard', groupLabel: 'Productboard',
        explanation: 'Delete one Productboard feature and its subfeatures.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:productboard group-label:"Productboard"
// dex:explanation text:"Return the deleted result."
class DeleteFeatureCompleted implements Step<MutationResult<DeletedFeature>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedFeature>>();
  getStepType(): string { return 'ProductboardDeleteFeatureCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedFeature>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of Productboard note metadata. */
export class ListNotesFlow implements Flow<ListNotesInput> {
  private readonly completed = new ListNotesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ProductboardListNotesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListNotesInput> {
    const operation = newListNotesStep<ListNotesInput>({
      stepType: 'ProductboardListNotes',
      annotations: { groupId: 'productboard', groupLabel: 'Productboard',
        explanation: 'List one page of Productboard note metadata.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:productboard group-label:"Productboard"
// dex:explanation text:"Return the listed result."
class ListNotesCompleted implements Step<QueryResult<NotesPage>> {
  readonly inputCodec = jsonCodec<QueryResult<NotesPage>>();
  getStepType(): string { return 'ProductboardListNotesCompleted'; }
  execute(_context: Context, result: QueryResult<NotesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one note without returning its content. */
export class GetNoteFlow implements Flow<GetNoteInput> {
  private readonly completed = new GetNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ProductboardGetNoteTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetNoteInput> {
    const operation = newGetNoteStep<GetNoteInput>({
      stepType: 'ProductboardGetNote',
      annotations: { groupId: 'productboard', groupLabel: 'Productboard',
        explanation: 'Read one note without returning its content.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:productboard group-label:"Productboard"
// dex:explanation text:"Return the found result."
class GetNoteCompleted implements Step<QueryResult<NoteMetadata>> {
  readonly inputCodec = jsonCodec<QueryResult<NoteMetadata>>();
  getStepType(): string { return 'ProductboardGetNoteCompleted'; }
  execute(_context: Context, result: QueryResult<NoteMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a Productboard text note. */
export class CreateTextNoteFlow implements Flow<CreateTextNoteInput> {
  private readonly completed = new CreateTextNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ProductboardCreateTextNoteTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateTextNoteInput> {
    const operation = newCreateTextNoteStep<CreateTextNoteInput>({
      stepType: 'ProductboardCreateTextNote',
      annotations: { groupId: 'productboard', groupLabel: 'Productboard',
        explanation: 'Create a Productboard text note.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:productboard group-label:"Productboard"
// dex:explanation text:"Return the created result."
class CreateTextNoteCompleted implements Step<MutationResult<NoteMetadata>> {
  readonly inputCodec = jsonCodec<MutationResult<NoteMetadata>>();
  getStepType(): string { return 'ProductboardCreateTextNoteCompleted'; }
  execute(_context: Context, result: MutationResult<NoteMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the title of a Productboard note. */
export class RenameNoteFlow implements Flow<RenameNoteInput> {
  private readonly completed = new RenameNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ProductboardRenameNoteTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<RenameNoteInput> {
    const operation = newRenameNoteStep<RenameNoteInput>({
      stepType: 'ProductboardRenameNote',
      annotations: { groupId: 'productboard', groupLabel: 'Productboard',
        explanation: 'Replace the title of a Productboard note.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      renamed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:productboard group-label:"Productboard"
// dex:explanation text:"Return the renamed result."
class RenameNoteCompleted implements Step<MutationResult<RenamedNote>> {
  readonly inputCodec = jsonCodec<MutationResult<RenamedNote>>();
  getStepType(): string { return 'ProductboardRenameNoteCompleted'; }
  execute(_context: Context, result: MutationResult<RenamedNote>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Archive a Productboard note. */
export class ArchiveNoteFlow implements Flow<ArchiveNoteInput> {
  private readonly completed = new ArchiveNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ProductboardArchiveNoteTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ArchiveNoteInput> {
    const operation = newArchiveNoteStep<ArchiveNoteInput>({
      stepType: 'ProductboardArchiveNote',
      annotations: { groupId: 'productboard', groupLabel: 'Productboard',
        explanation: 'Archive a Productboard note.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      archived: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:productboard group-label:"Productboard"
// dex:explanation text:"Return the archived result."
class ArchiveNoteCompleted implements Step<MutationResult<ArchivedNote>> {
  readonly inputCodec = jsonCodec<MutationResult<ArchivedNote>>();
  getStepType(): string { return 'ProductboardArchiveNoteCompleted'; }
  execute(_context: Context, result: MutationResult<ArchivedNote>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one Productboard note and its relationships. */
export class DeleteNoteFlow implements Flow<DeleteNoteInput> {
  private readonly completed = new DeleteNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ProductboardDeleteNoteTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteNoteInput> {
    const operation = newDeleteNoteStep<DeleteNoteInput>({
      stepType: 'ProductboardDeleteNote',
      annotations: { groupId: 'productboard', groupLabel: 'Productboard',
        explanation: 'Delete one Productboard note and its relationships.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:productboard group-label:"Productboard"
// dex:explanation text:"Return the deleted result."
class DeleteNoteCompleted implements Step<MutationResult<DeletedNote>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedNote>>();
  getStepType(): string { return 'ProductboardDeleteNoteCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedNote>): StepDecision {
    return gracefulComplete(result.value);
  }
}
