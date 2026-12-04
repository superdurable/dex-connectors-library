// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  newQueryBranch,
  zeroReceipt,
  type Call,
  type Failure,
  type Query,
  type QueryAttempt,
} from '@superdurable/connectors-sdk';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';
import type { CohereClient } from './client.js';
import { ChatDefinition, EmbedDefinition, RerankDefinition } from './generated/definitions.js';
import type { ChatInput, ChatOutput, EmbedInput, EmbedOutput, RankedDocument, RerankInput, RerankOutput } from './generated/models.js';

const emptyEmbed: EmbedOutput = { id: '', embeddings: [] };
const emptyRerank: RerankOutput = { results: [] };
const allowedInputTypes = new Set(['search_document', 'search_query', 'classification', 'clustering']);

/** Generate one text reply from a chronological conversation. Repeats can incur additional charges. */
export class ChatOperation implements Query<ChatInput, ChatOutput> {
  /** Bind the provider client. */
  constructor(private readonly client: CohereClient) {}
  /** Return the manifest's billed-operation retry policy. */
  definition() { return ChatDefinition; }
  /** Submit one conversation and concatenate the returned text blocks. */
  async invoke(call: Call, input: ChatInput): Promise<QueryAttempt<ChatOutput>> {
    const empty = { id: '', text: '', finishReason: '' };
    let maxTokens;
    try {
      maxTokens = decodeSignedInteger(input?.max_tokens ?? 0);
    } catch {
      return defect('chat', empty, 'invalid token limit');
    }
    if (
      typeof input?.model !== 'string' ||
      isBlank(input.model) ||
      !Array.isArray(input.messages) ||
      !input.messages.length ||
      input.messages.length > 100 ||
      (typeof maxTokens === 'number' ? maxTokens < 0 : maxTokens.rawJSON.startsWith('-'))
    ) {
      return defect(
        'chat',
        empty,
        'model, 1 to 100 messages, and nonnegative maxTokens are required',
      );
    }
    if (
      input.messages.some(
        (message) =>
          !message ||
          !['system', 'user', 'assistant'].includes(message.role) ||
          typeof message.content !== 'string' ||
          isBlank(message.content),
      )
    ) {
      return defect('chat', empty, 'messages require text and a supported role');
    }
    return this.client.invokeJSON(
      call,
      'chat',
      '/v2/chat',
      {
        model: input.model,
        messages: input.messages.map(({ role, content }) => ({ role, content })),
        ...(maxTokens ? { max_tokens: maxTokens } : {}),
      },
      'answered',
      empty,
      decodeChat,
    );
  }
}

function decodeChat(body: unknown): ChatOutput {
  const reply = asRecord(body);
  const message = asRecord(reply.message);
  if (typeof reply.id !== 'string' || !reply.id || typeof reply.finish_reason !== 'string' || !reply.finish_reason
      || message.role !== 'assistant' || !Array.isArray(message.content)) throw new TypeError('incomplete chat reply');
  const text = message.content.map(part => {
    const block = asRecord(part);
    if (block.type !== 'text' || (block.text != null && typeof block.text !== 'string')) throw new TypeError('unsupported chat content');
    return block.text ?? '';
  }).join('');
  if (!text) throw new TypeError('empty chat reply');
  return { id: reply.id, finishReason: reply.finish_reason, text };
}

/** Cohere v2 text embedding query. */
export class EmbedOperation implements Query<EmbedInput, EmbedOutput> {
  /** Bind an immutable client. */ constructor(private readonly client: CohereClient) { if (!client) throw new TypeError('Cohere client is required'); }
  /** Return manifest identity and retry policy. */ definition() { return EmbedDefinition; }
  /** Validate input and request one float vector per text. */
  async invoke(call: Call, input: EmbedInput): Promise<QueryAttempt<EmbedOutput>> {
    if (
      typeof input?.model !== 'string' ||
      isBlank(input.model) ||
      !Array.isArray(input.texts) ||
      input.texts.length < 1 ||
      input.texts.length > 96
    ) {
      return defect('embed', emptyEmbed, 'model and 1 to 96 texts are required');
    }
    if (input.texts.some((text) => typeof text !== 'string' || isBlank(text)))
      return defect('embed', emptyEmbed, 'texts must be nonempty');
    if (!allowedInputTypes.has(input.input_type))
      return defect('embed', emptyEmbed, 'unsupported input_type');
    return this.client.invokeJSON(
      call,
      'embed',
      '/v2/embed',
      {
        model: input.model,
        texts: input.texts,
        input_type: input.input_type,
        embedding_types: ['float'],
      },
      'embedded',
      emptyEmbed,
      (body) => decodeEmbed(body, input.texts!.length),
    );
  }
}

/** Cohere v2 document relevance query. */
export class RerankOperation implements Query<RerankInput, RerankOutput> {
  /** Bind an immutable client. */ constructor(private readonly client: CohereClient) { if (!client) throw new TypeError('Cohere client is required'); }
  /** Return manifest identity and retry policy. */ definition() { return RerankDefinition; }
  /** Validate input and rank document indices by relevance. */
  async invoke(call: Call, input: RerankInput): Promise<QueryAttempt<RerankOutput>> {
    if (
      typeof input?.model !== 'string' ||
      isBlank(input.model) ||
      typeof input.query !== 'string' ||
      isBlank(input.query) ||
      !Array.isArray(input.documents) ||
      input.documents.length < 1 ||
      input.documents.length > 1000 ||
      !Number.isInteger(input.top_n ?? 0) ||
      (input.top_n ?? 0) < 0 ||
      (input.top_n ?? 0) > input.documents.length
    ) {
      return defect(
        'rerank',
        emptyRerank,
        'model, query, 1 to 1000 documents, and valid topN are required',
      );
    }
    if (input.documents.some((document) => typeof document !== 'string' || isBlank(document)))
      return defect('rerank', emptyRerank, 'documents must be nonempty');
    return this.client.invokeJSON(
      call,
      'rerank',
      '/v2/rerank',
      {
        model: input.model,
        query: input.query,
        documents: input.documents,
        ...(input.top_n ? { top_n: input.top_n } : {}),
      },
      'ranked',
      emptyRerank,
      (body) => decodeRerank(body, input.documents!.length),
      parseJSONNumberTokens,
    );
  }
}

function decodeEmbed(body: unknown, expectedCount: number): EmbedOutput {
  const reply = asRecord(body);
  const vectors = asRecord(reply.embeddings).float;
  if (
    typeof reply.id !== 'string' ||
    !reply.id ||
    !Array.isArray(vectors) ||
    vectors.length !== expectedCount
  )
    throw new TypeError('incomplete embeddings');
  return {
    id: reply.id,
    embeddings: vectors.map((vector) => {
      if (!Array.isArray(vector) || !vector.length) throw new TypeError('empty embedding');
      return vector.map(finiteNumber);
    }),
  };
}

function decodeRerank(body: unknown, documentCount: number): RerankOutput {
  const results = asRecord(body).results;
  if (!Array.isArray(results)) throw new TypeError('missing ranking');
  const seen = new Set<number>();
  const ranked: RankedDocument[] = [];
  for (const entry of results) {
    const row = asRecord(entry);
    const index = decodeSignedInteger(row.index ?? 0);
    const score = row.relevance_score;
    const number =
      score != null &&
      typeof score === 'object' &&
      (JSON as JSON & { isRawJSON(value: unknown): boolean }).isRawJSON(score)
        ? Number((score as { rawJSON: string }).rawJSON)
        : score;
    if (typeof index !== 'number' || index < 0 || index >= documentCount || seen.has(index))
      throw new TypeError('invalid document index');
    seen.add(index);
    ranked.push({ index, relevanceScore: finiteNumber(number) });
  }
  return { results: ranked };
}

function finiteNumber(value: unknown): number {
  if (value == null) return 0;
  if (typeof value !== 'number' || !Number.isFinite(value))
    throw new TypeError('expected a finite Cohere number');
  return value;
}

function asRecord(value: unknown): Record<string, unknown> {
  if (value == null) return {};
  if (typeof value !== 'object' || Array.isArray(value))
    throw new TypeError('expected a Cohere response object');
  return Object.fromEntries(
    Object.entries(value).map(([key, field]) => [key.toLowerCase().replaceAll('ſ', 's'), field]),
  );
}

function isBlank(value: string): boolean {
  return /^\p{White_Space}*$/u.test(value);
}

function defect<Output>(operation: string, empty: Output, message: string): QueryAttempt<Output> {
  const failure: Failure = { kind: 'VALIDATION', provider: 'cohere', operation, message };
  return newQueryBranch('defect', empty, zeroReceipt(), failure);
}
