// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newMutationBranch, newQueryBranch, type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { elevenLabsWrite, type ElevenLabsClient } from './client.js';
import { CreateSpeechDefinition, ListVoicesDefinition, ListModelsDefinition, ListHistoryItemsDefinition, GetHistoryItemDefinition, DeleteHistoryItemDefinition, GetVoiceDefinition, EditVoiceMetadataDefinition, DeleteVoiceDefinition, UpdateVoiceSettingsDefinition } from './generated/definitions.js';
import type { CreateSpeechInput, CreateSpeechOutput, ListVoicesInput, ListVoicesOutput, Voice, DeletedHistoryItem, DeletedVoice, EditVoiceMetadataInput, EditedVoiceMetadata, GetVoiceInput, HistoryItemIdentityInput, HistoryItemMetadata, HistoryItemsPage, ListHistoryItemsInput, ListModelsInput, ModelsList, UpdateVoiceSettingsInput, UpdatedVoiceSettings } from './generated/models.js';

const emptyVoices: ListVoicesOutput = { voices: [], hasMore: false };
const emptySpeech: CreateSpeechOutput = { audioBase64: '', contentType: '' };
const voiceIDPattern = /^[A-Za-z0-9_-]{1,128}$/;

/** List one page of voices using the Go connector's validation and response rules. */
export class ListVoicesOperation implements Query<ListVoicesInput, ListVoicesOutput> {
  /** Bind an authenticated client. */ constructor(private readonly client: ElevenLabsClient) {}
  /** Return the generated manifest definition. */ definition() { return ListVoicesDefinition; }
  /** Validate and fetch one voice page. */
  invoke(call: Call, input: ListVoicesInput): Promise<QueryAttempt<ListVoicesOutput>> {
    const pageSize = input.pageSize ?? 0;
    const token = input.nextPageToken ?? '';
    if (!Number.isSafeInteger(pageSize) || pageSize < 0 || pageSize > 100 || typeof token !== 'string' || /[\r\n]/.test(token)) {
      return Promise.resolve(newQueryBranch('defect', emptyVoices, {}, { kind: 'VALIDATION', provider: 'elevenlabs', operation: 'listVoices', message: 'page size or token is invalid' }));
    }
    const query = new URLSearchParams();
    if (token) query.set('next_page_token', token);
    if (pageSize > 0) query.set('page_size', String(pageSize));
    return this.client.invokeQuery(call, 'listVoices', 'listed', 'GET', '/v2/voices', query, undefined, emptyVoices, decodeVoices);
  }
}

/** Generate bounded MP3 audio from one voice and text. */
export class CreateSpeechOperation implements Query<CreateSpeechInput, CreateSpeechOutput> {
  /** Bind an authenticated client. */ constructor(private readonly client: ElevenLabsClient) {}
  /** Return the generated manifest definition. */ definition() { return CreateSpeechDefinition; }
  /** Validate and synthesize one response. */
  invoke(call: Call, input: CreateSpeechInput): Promise<QueryAttempt<CreateSpeechOutput>> {
    if (typeof input.voiceId !== 'string' || !voiceIDPattern.test(input.voiceId) || typeof input.text !== 'string' || !input.text.trim() || (input.modelId !== undefined && typeof input.modelId !== 'string')) {
      return Promise.resolve(newQueryBranch('defect', emptySpeech, {}, { kind: 'VALIDATION', provider: 'elevenlabs', operation: 'createSpeech', message: 'voiceId and text are required' }));
    }
    const body = Buffer.from(JSON.stringify({ text: input.text, model_id: input.modelId || 'eleven_multilingual_v2' }), 'utf8');
    return this.client.invokeQuery(call, 'createSpeech', 'created', 'POST', `/v1/text-to-speech/${input.voiceId}`, new URLSearchParams({ output_format: 'mp3_44100_128' }), body, emptySpeech, decodeSpeech);
  }
}

function decodeVoices(body: Uint8Array): ListVoicesOutput {
  const document: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
  if (!isObject(document) || !Array.isArray(document.voices)) throw new TypeError('voices missing');
  const voices: Voice[] = document.voices.map(voice => {
    if (!isObject(voice) || typeof voice.voice_id !== 'string' || !voice.voice_id || (voice.name != null && typeof voice.name !== 'string')) throw new TypeError('voice invalid');
    return { voiceId: voice.voice_id, name: voice.name ?? '' };
  });
  if (document.has_more != null && typeof document.has_more !== 'boolean') throw new TypeError('has_more invalid');
  if (document.next_page_token != null && typeof document.next_page_token !== 'string') throw new TypeError('next_page_token invalid');
  return { voices, hasMore: document.has_more ?? false, ...(document.next_page_token ? { nextPageToken: document.next_page_token } : {}) };
}

function decodeSpeech(body: Uint8Array): CreateSpeechOutput {
  if (!body.length) throw new TypeError('audio missing');
  return { audioBase64: Buffer.from(body).toString('base64'), contentType: 'audio/mpeg' };
}

function isObject(value: unknown): value is Record<string, unknown> { return value !== null && typeof value === 'object' && !Array.isArray(value); }


/** List available ElevenLabs speech models and input limits. */
export class ListModelsOperation implements Query<ListModelsInput, ModelsList> {
  /** Bind the provider client. */ constructor(private readonly client: ElevenLabsClient) {}
  /** Return the manifest Query contract. */ definition(): QueryDefinition { return ListModelsDefinition; }

  /** Validate input and classify the provider response. */
  async invoke(call: Call, input: ListModelsInput): Promise<QueryAttempt<ModelsList>> {
    const operation = 'listModels';
    if (!isObject(input)) return queryDefect(operation, emptyModels, 'model catalog input is invalid');
    return this.client.invokeQuery(call, operation, 'listed', 'GET', '/v1/models', new URLSearchParams(), undefined, emptyModels, modelCatalog);
  }
}


/** List operational metadata for generated history items. */
export class ListHistoryItemsOperation implements Query<ListHistoryItemsInput, HistoryItemsPage> {
  /** Bind the provider client. */ constructor(private readonly client: ElevenLabsClient) {}
  /** Return the manifest Query contract. */ definition(): QueryDefinition { return ListHistoryItemsDefinition; }

  /** Validate input and classify the provider response. */
  async invoke(call: Call, input: ListHistoryItemsInput): Promise<QueryAttempt<HistoryItemsPage>> {
    const operation = 'listHistoryItems';
    const { pageSize = 0, startAfterHistoryItemId = '', voiceId = '', modelId = '', source = '' } = input;
    if (!Number.isSafeInteger(pageSize) || pageSize < 0 || pageSize > 1000 ||
        [startAfterHistoryItemId, voiceId, modelId].some(value => value && !isVoiceID(value)) ||
        (modelId && !source) || !['', 'TTS', 'STS', 'Flows'].includes(source)) {
      return queryDefect(operation, emptyHistoryPage, 'history page filters are invalid');
    }
    const query = new URLSearchParams();
    if (pageSize) query.set('page_size', String(pageSize));
    if (startAfterHistoryItemId) query.set('start_after_history_item_id', startAfterHistoryItemId);
    if (voiceId) query.set('voice_id', voiceId);
    if (modelId) query.set('model_id', modelId);
    if (source) query.set('source', source);
    query.sort();
    return this.client.invokeQuery(call, operation, 'listed', 'GET', '/v1/history', query, undefined, emptyHistoryPage, historyPage);
  }
}


/** Read one history item's operational metadata. */
export class GetHistoryItemOperation implements Query<HistoryItemIdentityInput, HistoryItemMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: ElevenLabsClient) {}
  /** Return the manifest Query contract. */ definition(): QueryDefinition { return GetHistoryItemDefinition; }

  /** Validate input and classify the provider response. */
  async invoke(call: Call, input: HistoryItemIdentityInput): Promise<QueryAttempt<HistoryItemMetadata>> {
    const operation = 'getHistoryItem';
    if (!isVoiceID(input.historyItemId)) return queryDefect(operation, emptyHistory, 'history item ID is invalid');
    return this.client.invokeQuery(call, operation, 'found', 'GET', `/v1/history/${input.historyItemId}`, new URLSearchParams(), undefined, emptyHistory, bytes => {
      const item = historyMetadata(parseJSON(bytes));
      if (item.historyItemId !== input.historyItemId) throw new TypeError('history identity differs');
      return item;
    }, true);
  }
}


/** Permanently delete one generated history item. */
export class DeleteHistoryItemOperation implements Mutation<HistoryItemIdentityInput, DeletedHistoryItem> {
  /** Bind the provider client. */ constructor(private readonly client: ElevenLabsClient) {}
  /** Return the manifest Mutation contract. */ definition(): MutationDefinition { return DeleteHistoryItemDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate input and classify the provider response. */
  async invoke(call: Call, input: HistoryItemIdentityInput): Promise<MutationAttempt<DeletedHistoryItem>> {
    const operation = 'deleteHistoryItem';
    if (!isVoiceID(input.historyItemId)) return mutationDefect(operation, emptyDeletion, 'history item ID is invalid');
    return this.client[elevenLabsWrite](call, operation, 'deleted',
      { method: 'DELETE', path: `/v1/history/${input.historyItemId}`, absentIsSuccess: true },
      emptyDeletion, { historyItemId: input.historyItemId, deleted: true });
  }
}


/** Read one ElevenLabs voice ID and name. */
export class GetVoiceOperation implements Query<GetVoiceInput, Voice> {
  /** Bind the provider client. */ constructor(private readonly client: ElevenLabsClient) {}
  /** Return the manifest Query contract. */ definition(): QueryDefinition { return GetVoiceDefinition; }

  /** Validate input and classify the provider response. */
  async invoke(call: Call, input: GetVoiceInput): Promise<QueryAttempt<Voice>> {
    const operation = 'getVoice';
    if (!isVoiceID(input.voiceId)) return queryDefect(operation, emptyVoice, 'voiceId is invalid');
    return this.client.invokeQuery(call, operation, 'found', 'GET', `/v1/voices/${input.voiceId}`, new URLSearchParams(), undefined, emptyVoice,
      bytes => {
        const voice = asObject(parseJSON(bytes));
        const voiceId = readString(field(voice, 'voice_id')), name = readString(field(voice, 'name'));
        if (!isVoiceID(voiceId) || !name) throw new TypeError('voice identity missing');
        return { voiceId, name };
      }, true);
  }
}


/** Replace a voice name and optionally its description. */
export class EditVoiceMetadataOperation implements Mutation<EditVoiceMetadataInput, EditedVoiceMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: ElevenLabsClient) {}
  /** Return the manifest Mutation contract. */ definition(): MutationDefinition { return EditVoiceMetadataDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate input and classify the provider response. */
  async invoke(call: Call, input: EditVoiceMetadataInput): Promise<MutationAttempt<EditedVoiceMetadata>> {
    const operation = 'editVoiceMetadata';
    const description = input.description ?? '';
    if (!isVoiceID(input.voiceId) || !input.name.trim() || !isDisplayText(input.name, 256) || !isDisplayText(description, 1000)) {
      return mutationDefect(operation, emptyEdit, 'voice ID, name, or description is invalid');
    }
    const fields = new FormData();
    fields.set('name', input.name);
    if (description) fields.set('description', description);
    const multipart = new Response(fields);
    const contentType = multipart.headers.get('Content-Type');
    if (!contentType) return newMutationBranch('defect', emptyEdit, {}, validationFailure(operation, 'LOCAL_DEFECT', 'voice edit body could not be built'));
    return this.client[elevenLabsWrite](call, operation, 'edited', {
      method: 'POST', path: `/v1/voices/${input.voiceId}/edit`,
      body: new Uint8Array(await multipart.arrayBuffer()), contentType,
    }, emptyEdit, { voiceId: input.voiceId, name: input.name });
  }
}


/** Permanently delete one ElevenLabs voice. */
export class DeleteVoiceOperation implements Mutation<GetVoiceInput, DeletedVoice> {
  /** Bind the provider client. */ constructor(private readonly client: ElevenLabsClient) {}
  /** Return the manifest Mutation contract. */ definition(): MutationDefinition { return DeleteVoiceDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate input and classify the provider response. */
  async invoke(call: Call, input: GetVoiceInput): Promise<MutationAttempt<DeletedVoice>> {
    const operation = 'deleteVoice';
    if (!isVoiceID(input.voiceId)) return mutationDefect(operation, emptyVoiceDeletion, 'voice ID is invalid');
    return this.client[elevenLabsWrite](call, operation, 'deleted',
      { method: 'DELETE', path: `/v1/voices/${input.voiceId}`, absentIsSuccess: true },
      emptyVoiceDeletion, { voiceId: input.voiceId, deleted: true });
  }
}


/** Replace the five generation settings for one voice. */
export class UpdateVoiceSettingsOperation implements Mutation<UpdateVoiceSettingsInput, UpdatedVoiceSettings> {
  /** Bind the provider client. */ constructor(private readonly client: ElevenLabsClient) {}
  /** Return the manifest Mutation contract. */ definition(): MutationDefinition { return UpdateVoiceSettingsDefinition; }
  /** Preserve one call identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate input and classify the provider response. */
  async invoke(call: Call, input: UpdateVoiceSettingsInput): Promise<MutationAttempt<UpdatedVoiceSettings>> {
    const operation = 'updateVoiceSettings';
    if (!isVoiceID(input.voiceId) || !Number.isFinite(input.speed) || input.speed <= 0 ||
        ![input.stability, input.similarityBoost, input.style].every(value => value >= 0 && value <= 1)) {
      return mutationDefect(operation, emptySettings, 'voice ID or settings are invalid');
    }
    const body = Buffer.from(JSON.stringify({ stability: input.stability, similarity_boost: input.similarityBoost,
      style: input.style, speed: input.speed, use_speaker_boost: input.useSpeakerBoost }));
    return this.client[elevenLabsWrite](call, operation, 'updated', {
      method: 'POST', path: `/v1/voices/${input.voiceId}/settings/edit`, body,
    }, emptySettings, { voiceId: input.voiceId });
  }
}

const emptyModels: ModelsList = { models: [] };
const emptyHistoryPage: HistoryItemsPage = { items: [], hasMore: false };
const emptyHistory: HistoryItemMetadata = { historyItemId: '', dateUnix: 0, contentType: '' };
const emptyDeletion: DeletedHistoryItem = { historyItemId: '', deleted: false };
const emptyVoice: Voice = { voiceId: '', name: '' };
const emptyEdit: EditedVoiceMetadata = { voiceId: '', name: '' };
const emptyVoiceDeletion: DeletedVoice = { voiceId: '', deleted: false };
const emptySettings: UpdatedVoiceSettings = { voiceId: '' };

function isVoiceID(value: string): boolean { return voiceIDPattern.exec(value)?.[0] === value; }

function isDisplayText(value: string, limit: number): boolean {
  return ![...value].some(character => {
    const point = character.charCodeAt(0);
    return point < 32 || point >= 127 && point <= 159;
  }) && !/[\uD800-\uDFFF]/u.test(value) && Buffer.byteLength(value) <= limit;
}

function modelCatalog(body: Uint8Array): ModelsList {
  const list = parseJSON(body);
  if (!Array.isArray(list)) throw new TypeError('model catalog missing');
  return { models: list.map((row: unknown) => {
    const document = asObject(row);
    const modelId = readString(field(document, 'model_id'));
    const maximumTextLengthPerRequest = readInteger(field(document, 'maximum_text_length_per_request'));
    const supported = field(document, 'can_do_text_to_speech');
    if (!isVoiceID(modelId) || maximumTextLengthPerRequest < 0 || (supported != null && typeof supported !== 'boolean')) {
      throw new TypeError('model metadata invalid');
    }
    return { modelId, name: readString(field(document, 'name')), maximumTextLengthPerRequest, canDoTextToSpeech: supported ?? false };
  }) };
}

function historyMetadata(value: unknown): HistoryItemMetadata {
  const document = asObject(value);
  const historyItemId = readString(field(document, 'history_item_id'));
  const dateUnix = readInteger(field(document, 'date_unix'));
  const voiceId = readString(field(document, 'voice_id'));
  const modelId = readString(field(document, 'model_id'));
  const contentType = readString(field(document, 'content_type'));
  const source = readString(field(document, 'source'));
  if (!isVoiceID(historyItemId) || dateUnix <= 0 || !contentType.trim() ||
      (voiceId && !isVoiceID(voiceId)) || (modelId && !isVoiceID(modelId))) throw new TypeError('history metadata invalid');
  return { historyItemId, dateUnix, contentType, ...(voiceId ? { voiceId } : {}), ...(modelId ? { modelId } : {}), ...(source ? { source } : {}) };
}

function historyPage(body: Uint8Array): HistoryItemsPage {
  const document = asObject(parseJSON(body));
  const history = field(document, 'history'), hasMore = field(document, 'has_more');
  const lastHistoryItemId = readString(field(document, 'last_history_item_id'));
  if (!Array.isArray(history) || typeof hasMore !== 'boolean' || (hasMore && !isVoiceID(lastHistoryItemId))) {
    throw new TypeError('history page invalid');
  }
  return { items: history.map(historyMetadata), hasMore, ...(lastHistoryItemId ? { lastHistoryItemId } : {}) };
}

function parseJSON(body: Uint8Array): unknown {
  return JSON.parse(Buffer.from(body).toString('utf8'), (key: string, value: unknown, context?: { source?: string }) => {
    if (['date_unix', 'maximum_text_length_per_request'].includes(key.toLowerCase()) &&
        typeof value === 'number' && context?.source && !/^-?[0-9]+$/u.test(context.source)) return Number.NaN;
    return value;
  }) as unknown;
}

function asObject(value: unknown): Record<string, unknown> {
  if (!isObject(value)) throw new TypeError('ElevenLabs response object missing');
  return value;
}

function field(document: Record<string, unknown>, name: string): unknown {
  const key = Object.keys(document).reverse().find(candidate => candidate.toLowerCase() === name);
  return key === undefined ? undefined : document[key];
}

function readString(value: unknown): string {
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('ElevenLabs response string invalid');
  return value;
}

function readInteger(value: unknown): number {
  if (value == null) return 0;
  if (typeof value !== 'number' || !Number.isSafeInteger(value)) throw new TypeError('ElevenLabs response integer invalid');
  return value;
}

function queryDefect<Output>(operation: string, value: Output, message: string): QueryAttempt<Output> {
  return newQueryBranch('defect', value, {}, validationFailure(operation, 'VALIDATION', message));
}

function mutationDefect<Output>(operation: string, value: Output, message: string): MutationAttempt<Output> {
  return newMutationBranch('defect', value, {}, validationFailure(operation, 'VALIDATION', message));
}

function validationFailure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { kind, provider: 'elevenlabs', operation, message };
}
