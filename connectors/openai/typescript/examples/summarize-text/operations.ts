// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newDeleteResponseStep,
  type DeleteResponseRequest,
  type DeletedResponse,
  newCreateConversationStep,
  type CreateConversationRequest,
  type Conversation,
  newRetrieveConversationStep,
  type ConversationIDRequest,
  newUpdateConversationStep,
  type UpdateConversationRequest,
  newDeleteConversationStep,
  newListFilesStep,
  type ListFilesRequest,
  type FilePage,
  newDeleteFileStep,
  type FileIDRequest,
} from '@superdurable/connector-openai';

const ConnectionName = 'openai-api';


/** Delete a stored OpenAI response. */
export class DeleteResponseFlow implements Flow<DeleteResponseRequest> {
  private readonly completed = new DeleteResponseCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OpenAIDeleteResponseTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteResponseRequest> {
    const operation = newDeleteResponseStep<DeleteResponseRequest>({
      stepType: 'OpenAIDeleteResponse',
      annotations: { groupId: 'openai', groupLabel: 'OpenAI',
        explanation: 'Delete a stored OpenAI response.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:openai group-label:"OpenAI"
// dex:explanation text:"Return the deleted result."
class DeleteResponseCompleted implements Step<MutationResult<DeletedResponse>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedResponse>>();
  getStepType(): string { return 'OpenAIDeleteResponseCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedResponse>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create an OpenAI conversation with optional messages and labels. */
export class CreateConversationFlow implements Flow<CreateConversationRequest> {
  private readonly completed = new CreateConversationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OpenAICreateConversationTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateConversationRequest> {
    const operation = newCreateConversationStep<CreateConversationRequest>({
      stepType: 'OpenAICreateConversation',
      annotations: { groupId: 'openai', groupLabel: 'OpenAI',
        explanation: 'Create an OpenAI conversation with optional messages and labels.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:openai group-label:"OpenAI"
// dex:explanation text:"Return the created result."
class CreateConversationCompleted implements Step<MutationResult<Conversation>> {
  readonly inputCodec = jsonCodec<MutationResult<Conversation>>();
  getStepType(): string { return 'OpenAICreateConversationCompleted'; }
  execute(_context: Context, result: MutationResult<Conversation>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one stored OpenAI conversation. */
export class RetrieveConversationFlow implements Flow<ConversationIDRequest> {
  private readonly completed = new RetrieveConversationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OpenAIRetrieveConversationTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ConversationIDRequest> {
    const operation = newRetrieveConversationStep<ConversationIDRequest>({
      stepType: 'OpenAIRetrieveConversation',
      annotations: { groupId: 'openai', groupLabel: 'OpenAI',
        explanation: 'Read one stored OpenAI conversation.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:openai group-label:"OpenAI"
// dex:explanation text:"Return the found result."
class RetrieveConversationCompleted implements Step<QueryResult<Conversation>> {
  readonly inputCodec = jsonCodec<QueryResult<Conversation>>();
  getStepType(): string { return 'OpenAIRetrieveConversationCompleted'; }
  execute(_context: Context, result: QueryResult<Conversation>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the labels on a stored OpenAI conversation. */
export class UpdateConversationFlow implements Flow<UpdateConversationRequest> {
  private readonly completed = new UpdateConversationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OpenAIUpdateConversationTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateConversationRequest> {
    const operation = newUpdateConversationStep<UpdateConversationRequest>({
      stepType: 'OpenAIUpdateConversation',
      annotations: { groupId: 'openai', groupLabel: 'OpenAI',
        explanation: 'Replace the labels on a stored OpenAI conversation.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:openai group-label:"OpenAI"
// dex:explanation text:"Return the updated result."
class UpdateConversationCompleted implements Step<MutationResult<Conversation>> {
  readonly inputCodec = jsonCodec<MutationResult<Conversation>>();
  getStepType(): string { return 'OpenAIUpdateConversationCompleted'; }
  execute(_context: Context, result: MutationResult<Conversation>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a stored OpenAI conversation. */
export class DeleteConversationFlow implements Flow<ConversationIDRequest> {
  private readonly completed = new DeleteConversationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OpenAIDeleteConversationTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ConversationIDRequest> {
    const operation = newDeleteConversationStep<ConversationIDRequest>({
      stepType: 'OpenAIDeleteConversation',
      annotations: { groupId: 'openai', groupLabel: 'OpenAI',
        explanation: 'Delete a stored OpenAI conversation.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:openai group-label:"OpenAI"
// dex:explanation text:"Return the deleted result."
class DeleteConversationCompleted implements Step<MutationResult<DeletedResponse>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedResponse>>();
  getStepType(): string { return 'OpenAIDeleteConversationCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedResponse>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one bounded page of OpenAI file metadata. */
export class ListFilesFlow implements Flow<ListFilesRequest> {
  private readonly completed = new ListFilesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OpenAIListFilesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListFilesRequest> {
    const operation = newListFilesStep<ListFilesRequest>({
      stepType: 'OpenAIListFiles',
      annotations: { groupId: 'openai', groupLabel: 'OpenAI',
        explanation: 'List one bounded page of OpenAI file metadata.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:openai group-label:"OpenAI"
// dex:explanation text:"Return the found result."
class ListFilesCompleted implements Step<QueryResult<FilePage>> {
  readonly inputCodec = jsonCodec<QueryResult<FilePage>>();
  getStepType(): string { return 'OpenAIListFilesCompleted'; }
  execute(_context: Context, result: QueryResult<FilePage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a stored OpenAI file. */
export class DeleteFileFlow implements Flow<FileIDRequest> {
  private readonly completed = new DeleteFileCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OpenAIDeleteFileTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<FileIDRequest> {
    const operation = newDeleteFileStep<FileIDRequest>({
      stepType: 'OpenAIDeleteFile',
      annotations: { groupId: 'openai', groupLabel: 'OpenAI',
        explanation: 'Delete a stored OpenAI file.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:openai group-label:"OpenAI"
// dex:explanation text:"Return the deleted result."
class DeleteFileCompleted implements Step<MutationResult<DeletedResponse>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedResponse>>();
  getStepType(): string { return 'OpenAIDeleteFileCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedResponse>): StepDecision {
    return gracefulComplete(result.value);
  }
}
