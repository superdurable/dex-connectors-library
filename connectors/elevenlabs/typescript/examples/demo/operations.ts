// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newListModelsStep,
  type ListModelsInput,
  type ModelsList,
  newListHistoryItemsStep,
  type ListHistoryItemsInput,
  type HistoryItemsPage,
  newGetHistoryItemStep,
  type HistoryItemIdentityInput,
  type HistoryItemMetadata,
  newDeleteHistoryItemStep,
  type DeletedHistoryItem,
  newGetVoiceStep,
  type GetVoiceInput,
  type Voice,
  newEditVoiceMetadataStep,
  type EditVoiceMetadataInput,
  type EditedVoiceMetadata,
  newDeleteVoiceStep,
  type DeletedVoice,
  newUpdateVoiceSettingsStep,
  type UpdateVoiceSettingsInput,
  type UpdatedVoiceSettings,
} from '@superdurable/connector-elevenlabs';

const ConnectionName = 'elevenlabs';


/** List available ElevenLabs speech models and input limits. */
export class ListModelsFlow implements Flow<ListModelsInput> {
  private readonly completed = new ListModelsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ElevenLabsListModelsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListModelsInput> {
    const operation = newListModelsStep<ListModelsInput>({
      stepType: 'ElevenLabsListModels',
      annotations: { groupId: 'elevenlabs', groupLabel: 'ElevenLabs',
        explanation: 'List available ElevenLabs speech models and input limits.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:elevenlabs group-label:"ElevenLabs"
// dex:explanation text:"Return the listed result."
class ListModelsCompleted implements Step<QueryResult<ModelsList>> {
  readonly inputCodec = jsonCodec<QueryResult<ModelsList>>();
  getStepType(): string { return 'ElevenLabsListModelsCompleted'; }
  execute(_context: Context, result: QueryResult<ModelsList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List operational metadata for generated history items. */
export class ListHistoryItemsFlow implements Flow<ListHistoryItemsInput> {
  private readonly completed = new ListHistoryItemsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ElevenLabsListHistoryItemsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListHistoryItemsInput> {
    const operation = newListHistoryItemsStep<ListHistoryItemsInput>({
      stepType: 'ElevenLabsListHistoryItems',
      annotations: { groupId: 'elevenlabs', groupLabel: 'ElevenLabs',
        explanation: 'List operational metadata for generated history items.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:elevenlabs group-label:"ElevenLabs"
// dex:explanation text:"Return the listed result."
class ListHistoryItemsCompleted implements Step<QueryResult<HistoryItemsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<HistoryItemsPage>>();
  getStepType(): string { return 'ElevenLabsListHistoryItemsCompleted'; }
  execute(_context: Context, result: QueryResult<HistoryItemsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read operational metadata for one history item. */
export class GetHistoryItemFlow implements Flow<HistoryItemIdentityInput> {
  private readonly completed = new GetHistoryItemCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ElevenLabsGetHistoryItemTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<HistoryItemIdentityInput> {
    const operation = newGetHistoryItemStep<HistoryItemIdentityInput>({
      stepType: 'ElevenLabsGetHistoryItem',
      annotations: { groupId: 'elevenlabs', groupLabel: 'ElevenLabs',
        explanation: 'Read operational metadata for one history item.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:elevenlabs group-label:"ElevenLabs"
// dex:explanation text:"Return the found result."
class GetHistoryItemCompleted implements Step<QueryResult<HistoryItemMetadata>> {
  readonly inputCodec = jsonCodec<QueryResult<HistoryItemMetadata>>();
  getStepType(): string { return 'ElevenLabsGetHistoryItemCompleted'; }
  execute(_context: Context, result: QueryResult<HistoryItemMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Permanently delete one generated history item. */
export class DeleteHistoryItemFlow implements Flow<HistoryItemIdentityInput> {
  private readonly completed = new DeleteHistoryItemCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ElevenLabsDeleteHistoryItemTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<HistoryItemIdentityInput> {
    const operation = newDeleteHistoryItemStep<HistoryItemIdentityInput>({
      stepType: 'ElevenLabsDeleteHistoryItem',
      annotations: { groupId: 'elevenlabs', groupLabel: 'ElevenLabs',
        explanation: 'Permanently delete one generated history item.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:elevenlabs group-label:"ElevenLabs"
// dex:explanation text:"Return the deleted result."
class DeleteHistoryItemCompleted implements Step<MutationResult<DeletedHistoryItem>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedHistoryItem>>();
  getStepType(): string { return 'ElevenLabsDeleteHistoryItemCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedHistoryItem>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one ElevenLabs voice ID and name. */
export class GetVoiceFlow implements Flow<GetVoiceInput> {
  private readonly completed = new GetVoiceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ElevenLabsGetVoiceTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetVoiceInput> {
    const operation = newGetVoiceStep<GetVoiceInput>({
      stepType: 'ElevenLabsGetVoice',
      annotations: { groupId: 'elevenlabs', groupLabel: 'ElevenLabs',
        explanation: 'Read one ElevenLabs voice ID and name.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:elevenlabs group-label:"ElevenLabs"
// dex:explanation text:"Return the found result."
class GetVoiceCompleted implements Step<QueryResult<Voice>> {
  readonly inputCodec = jsonCodec<QueryResult<Voice>>();
  getStepType(): string { return 'ElevenLabsGetVoiceCompleted'; }
  execute(_context: Context, result: QueryResult<Voice>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a voice name and optionally its description. */
export class EditVoiceMetadataFlow implements Flow<EditVoiceMetadataInput> {
  private readonly completed = new EditVoiceMetadataCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ElevenLabsEditVoiceMetadataTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<EditVoiceMetadataInput> {
    const operation = newEditVoiceMetadataStep<EditVoiceMetadataInput>({
      stepType: 'ElevenLabsEditVoiceMetadata',
      annotations: { groupId: 'elevenlabs', groupLabel: 'ElevenLabs',
        explanation: 'Replace a voice name and optionally its description.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      edited: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:elevenlabs group-label:"ElevenLabs"
// dex:explanation text:"Return the edited result."
class EditVoiceMetadataCompleted implements Step<MutationResult<EditedVoiceMetadata>> {
  readonly inputCodec = jsonCodec<MutationResult<EditedVoiceMetadata>>();
  getStepType(): string { return 'ElevenLabsEditVoiceMetadataCompleted'; }
  execute(_context: Context, result: MutationResult<EditedVoiceMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Permanently delete one ElevenLabs voice. */
export class DeleteVoiceFlow implements Flow<GetVoiceInput> {
  private readonly completed = new DeleteVoiceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ElevenLabsDeleteVoiceTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetVoiceInput> {
    const operation = newDeleteVoiceStep<GetVoiceInput>({
      stepType: 'ElevenLabsDeleteVoice',
      annotations: { groupId: 'elevenlabs', groupLabel: 'ElevenLabs',
        explanation: 'Permanently delete one ElevenLabs voice.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:elevenlabs group-label:"ElevenLabs"
// dex:explanation text:"Return the deleted result."
class DeleteVoiceCompleted implements Step<MutationResult<DeletedVoice>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedVoice>>();
  getStepType(): string { return 'ElevenLabsDeleteVoiceCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedVoice>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the five generation settings for one voice. */
export class UpdateVoiceSettingsFlow implements Flow<UpdateVoiceSettingsInput> {
  private readonly completed = new UpdateVoiceSettingsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ElevenLabsUpdateVoiceSettingsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateVoiceSettingsInput> {
    const operation = newUpdateVoiceSettingsStep<UpdateVoiceSettingsInput>({
      stepType: 'ElevenLabsUpdateVoiceSettings',
      annotations: { groupId: 'elevenlabs', groupLabel: 'ElevenLabs',
        explanation: 'Replace the five generation settings for one voice.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:elevenlabs group-label:"ElevenLabs"
// dex:explanation text:"Return the updated result."
class UpdateVoiceSettingsCompleted implements Step<MutationResult<UpdatedVoiceSettings>> {
  readonly inputCodec = jsonCodec<MutationResult<UpdatedVoiceSettings>>();
  getStepType(): string { return 'ElevenLabsUpdateVoiceSettingsCompleted'; }
  execute(_context: Context, result: MutationResult<UpdatedVoiceSettings>): StepDecision {
    return gracefulComplete(result.value);
  }
}
