// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { describe, expect, it, vi } from 'vitest';
import { once } from 'node:events';
import { createServer } from 'node:http';
import { ReauthorizationRequiredError, SecretString, type Call } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { OpenAIClient, pathEscape } from '../src/client.js';
import { decodeCredentials, type CreateRequest } from '../src/generated/models.js';

/** Return the error the SDK project provider throws when the generated decoder rejects stored material. */
function sdkWrappedMaterialError(): TypeError {
  try { decodeCredentials({ unexpected_field: 'value' }); }
  catch { return new TypeError('project credential decoding failed'); }
  throw new Error('malformed stored material decoded');
}
import { Mock, validateCreateResponseAnswer, validateCreateResponseRequest } from '../src/mock.js';

const input: CreateRequest = { Model: '', Input: 'Summarize this.', Instructions: '', StructuredOutput: null };
const wire = { id: 'resp_123', model: 'gpt-test', status: 'completed', output: [{ content: [{ type: 'output_text', text: 'Done.' }] }], usage: { input_tokens: 4, output_tokens: 2, total_tokens: 6 } };

function call(attempt = 1, previous?: unknown, streaming = false) {
  let marker = previous;
  const heartbeats: unknown[] = [];
  const texts: string[] = [];
  const progresses: unknown[] = [];
  const context = {
    attempt, deadline: new Date(Date.now() + 20_000), cancellationSignal: new AbortController().signal,
    hasLastHeartbeatValue: () => marker !== undefined, getLastHeartbeatValue: () => marker,
    async recordHeartbeat(value: unknown) { marker = value; heartbeats.push(value); },
  };
  const invocation = { id: '8a771c3d-aac1-5b5a-97fd-182c7091fa9e', idempotencyKey: '8a771c3d-aac1-5b5a-97fd-182c7091fa9e',
    operation: { connectorId: 'openai', operationId: 'createResponse' }, connection: { provider: 'openai', name: 'openai' }, context,
    reportProgress(value: unknown) { progresses.push(value); }, writeText(value: string) { texts.push(value); }, hasProgressStream: () => false, hasTextStream: () => streaming,
  } as unknown as Call;
  return { invocation, heartbeats, texts, progresses };
}

function client(send: (request: ProviderRequest) => Promise<ProviderResponse>): OpenAIClient {
  return new OpenAIClient({ endpoint: 'http://localhost:34080/v1', model: 'gpt-test' }, { resolve: async () => ({ apiKey: new SecretString('test-key') }) }, { send });
}

describe('createResponse checkpoint recovery', () => {
  it.each([false, true])('keeps a paid result after response ID heartbeat failures: always=%s', async failEveryResponseBeat => {
    const { invocation } = call();
    const context = invocation.context as { recordHeartbeat: (value: unknown) => Promise<void> };
    let responseBeats = 0;
    context.recordHeartbeat = async value => {
      if ((value as { responseId?: string }).responseId) {
        responseBeats++;
        if (failEveryResponseBeat || responseBeats === 1) throw new Error('response heartbeat unavailable');
      }
    };
    const methods: string[] = [];
    const provider = client(async request => {
      methods.push(request.method);
      return { status: 200, headers: {}, body: Buffer.from(JSON.stringify(wire)) };
    });
    const result = await provider.createResponse().invoke(invocation, input);
    expect(result.kind).toBe('branch');
    if (result.kind === 'branch') expect(result.value.id).toBe('resp_123');
    expect(responseBeats).toBe(failEveryResponseBeat ? 3 : 2);
    expect(methods).toEqual(['POST']);
  });

  it('reads back a checkpointed response without another POST', async () => {
    const methods: string[] = [];
    const provider = client(async request => { methods.push(request.method); return { status: 200, headers: {}, body: Buffer.from(JSON.stringify(wire)) }; });
    const { invocation, heartbeats } = call(2, { callId: '8a771c3d-aac1-5b5a-97fd-182c7091fa9e', attempt: 1, responseId: 'resp_123' });
    const result = await provider.createResponse().invoke(invocation, input);
    expect(result.kind).toBe('branch');
    if (result.kind === 'branch') expect(result.value.id).toBe('resp_123');
    expect(methods).toEqual(['GET']);
    expect(heartbeats).toContainEqual({ callId: invocation.id, attempt: 2, responseId: 'resp_123', sendCount: 1 });
  });

  it('keeps heartbeating during read-back when the first record fails', async () => {
    const { invocation } = call(2, { callId: '8a771c3d-aac1-5b5a-97fd-182c7091fa9e', attempt: 1, responseId: 'resp_123' });
    let heartbeatCount = 0;
    const context = invocation.context as { recordHeartbeat: (value: unknown) => Promise<void> };
    context.recordHeartbeat = async () => { if (++heartbeatCount === 1) throw new Error('transient heartbeat failure'); };
    const provider = client(async () => {
      await new Promise(resolve => setTimeout(resolve, 5500));
      return { status: 200, headers: {}, body: Buffer.from(JSON.stringify(wire)) };
    });
    vi.useFakeTimers();
    try {
      const resultPromise = provider.createResponse().invoke(invocation, input);
      await vi.advanceTimersByTimeAsync(5500);
      const result = await resultPromise;
      expect(result.kind).toBe('branch');
      expect(heartbeatCount).toBeGreaterThanOrEqual(2);
    } finally { vi.useRealTimers(); }
  });

  it('counts every earlier attempt without a checkpoint and sends nothing at the cap', async () => {
    const provider = client(async () => { throw new Error('unexpected send'); });
    const result = await provider.createResponse().invoke(call(4).invocation, input);
    expect(result.kind).toBe('uncertain');
  });

  it.each([
    [1, undefined, 'retry'],
    [2, { callId: '8a771c3d-aac1-5b5a-97fd-182c7091fa9e', attempt: 1, sendCount: 1 }, 'retry'],
    [3, { callId: '8a771c3d-aac1-5b5a-97fd-182c7091fa9e', attempt: 2, sendCount: 2 }, 'uncertain'],
    [5, { callId: '8a771c3d-aac1-5b5a-97fd-182c7091fa9e', attempt: 4, canResend: true, sendCount: 0 }, 'retry'],
  ] as const)('on attempt %i, an unknown 500 resends below the cap of 3', async (attempt, previous, expected) => {
    const methods: string[] = [];
    const provider = client(async request => { methods.push(request.method); return { status: 500, headers: {}, body: Buffer.from('{}') }; });
    const result = await provider.createResponse().invoke(call(attempt, previous).invocation, input);
    expect(result.kind).toBe(expected);
    expect(methods).toEqual(['POST']);
  });

  it('selects uncertain when a resend after a possible create is refused', async () => {
    const provider = client(async () => ({ status: 400, headers: {}, body: Buffer.from('{}') }));
    const { invocation, heartbeats } = call(2, { callId: '8a771c3d-aac1-5b5a-97fd-182c7091fa9e', attempt: 1, sendCount: 1 });
    const result = await provider.createResponse().invoke(invocation, input);
    expect(result.kind).toBe('uncertain');
    expect(heartbeats.at(-1)).toEqual({ callId: invocation.id, attempt: 2, canResend: true, sendCount: 1 });
  });

  it('treats a foreign checkpoint on a later attempt as a possible earlier send', async () => {
    const methods: string[] = [];
    const provider = client(async request => { methods.push(request.method); return { status: 200, headers: {}, body: Buffer.from(JSON.stringify(wire)) }; });
    const result = await provider.createResponse().invoke(call(2, { callId: 'another-call', attempt: 1 }).invocation, input);
    expect(result.kind).toBe('branch');
    if (result.kind === 'branch') expect(result.branch).toBe('completed');
    expect(methods).toEqual(['POST']);
  });

  it('treats a cleared checkpoint as absent and rejects scalar checkpoints', async () => {
    const methods: string[] = [];
    const provider = client(async request => { methods.push(request.method); return { status: 200, headers: {}, body: Buffer.from(JSON.stringify(wire)) }; });
    const cleared = await provider.createResponse().invoke(call(1, null).invocation, input);
    expect(cleared.kind).toBe('branch');
    expect(methods).toEqual(['POST']);
    for (const marker of [0, '']) {
      const invalid = await provider.createResponse().invoke(call(1, marker).invocation, input);
      expect(invalid.kind).toBe('branch');
      if (invalid.kind === 'branch') expect(invalid.branch).toBe('defect');
    }
    expect(methods).toEqual(['POST']);
  });

  it('retries only a transport failure proved to be before-send', async () => {
    const provider = client(async () => { throw new ProviderTransportError(true); });
    const { invocation, heartbeats } = call();
    const result = await provider.createResponse().invoke(invocation, input);
    expect(result.kind).toBe('retry');
    expect(heartbeats.at(-1)).toEqual({ callId: invocation.id, attempt: 1, canResend: true, sendCount: 0 });
  });

  it('decodes streamed text and checkpoints its response ID', async () => {
    const provider = client(async request => {
      const events = [
        { type: 'response.created', sequence_number: 12, response: { id: 'resp_123', status: 'in_progress' } },
        { type: 'response.output_text.delta', delta: 'Done.' },
        { type: 'response.completed', response: wire },
      ].map(event => `data: ${JSON.stringify(event)}\n\n`).join('');
      request.onResponseChunk?.(Buffer.from(events), 200, {});
      return { status: 200, headers: {}, body: Buffer.from(events) };
    });
    const { invocation, heartbeats, texts, progresses } = call(1, undefined, true);
    const result = await provider.createResponse().invoke(invocation, input);
    expect(result.kind).toBe('branch');
    if (result.kind === 'branch') expect(result.branch).toBe('completed');
    expect(texts).toEqual(['Done.']);
    expect(progresses).toContainEqual({ phase: 'response.created', message: 'in_progress', providerSequence: 12 });
    expect(heartbeats).toContainEqual({ callId: invocation.id, attempt: 1, responseId: 'resp_123', sendCount: 1 });
  });

  it('keeps create headers when a known stream is read back after transport failure', async () => {
    const methods: string[] = [];
    const provider = client(async request => {
      methods.push(request.method);
      if (request.method === 'POST') {
        request.onResponseChunk?.(Buffer.from('data: {"type":"response.created","response":{"id":"resp_123","status":"in_progress"}}\n\n'), 200, { 'x-request-id': 'req_create', 'x-ratelimit-remaining-tokens': '90' });
        throw new ProviderTransportError(false);
      }
      return { status: 200, headers: {}, body: Buffer.from(JSON.stringify(wire)) };
    });
    const result = await provider.createResponse().invoke(call(1, undefined, true).invocation, input);
    expect(methods).toEqual(['POST', 'GET']);
    expect(result.kind).toBe('branch');
    if (result.kind === 'branch') {
      expect(result.receipt.providerRequestId).toBe('req_create');
      expect(result.receipt.metadata?.['x-ratelimit-remaining-tokens']).toBe('90');
    }
  });

  it('drains an oversized known response stream before reading it back', async () => {
    const methods: string[] = [];
    let hasFinishedStream = false;
    let wasStreamClosedEarly = false;
    let didReadBackBeforeStreamFinished = false;
    const server = createServer((request, response) => {
      methods.push(request.method ?? '');
      if (request.method === 'GET') {
        didReadBackBeforeStreamFinished = !hasFinishedStream;
        response.setHeader('Content-Type', 'application/json');
        response.end(JSON.stringify(wire));
        return;
      }
      response.on('finish', () => { hasFinishedStream = true; });
      response.on('close', () => { if (!response.writableFinished) wasStreamClosedEarly = true; });
      response.setHeader('Content-Type', 'text/event-stream');
      response.write(`data: ${JSON.stringify({ type: 'response.created', response: { id: 'resp_123', status: 'in_progress' } })}\n\n`);
      setTimeout(() => response.write(`data: ${JSON.stringify({ type: 'response.output_text.delta', delta: 'x'.repeat(256) })}\n\n`), 10);
      setTimeout(() => response.end('data: [DONE]\n\n'), 20);
    });
    server.listen(0, '127.0.0.1');
    await once(server, 'listening');
    const address = server.address();
    if (!address || typeof address === 'string') throw new Error('test server address is unavailable');
    try {
      const provider = new OpenAIClient({ endpoint: `http://127.0.0.1:${address.port}`, model: 'gpt-test', maxResponseBytes: 300 }, { resolve: async () => ({ apiKey: new SecretString('test-key') }) });
      const result = await provider.createResponse().invoke(call(1, undefined, true).invocation, input);
      expect(result.kind).toBe('branch');
      if (result.kind === 'branch') expect(result.value.id).toBe('resp_123');
      expect(methods).toEqual(['POST', 'GET']);
      expect(hasFinishedStream).toBe(true);
      expect(wasStreamClosedEarly).toBe(false);
      expect(didReadBackBeforeStreamFinished).toBe(false);
    } finally { await new Promise<void>(resolve => server.close(() => resolve())); }
  });

  it.each([
    ['a malformed body', async (): Promise<ProviderResponse> => ({ status: 200, headers: {}, body: Buffer.from('{') })],
    ['a body cut off after the headers', async (): Promise<ProviderResponse> => { throw new ProviderTransportError(false, 200, {}); }],
    ['an oversized body', async (): Promise<ProviderResponse> => { throw new BodyTooLargeError(200, {}); }],
  ] as const)('never resends an accepted create with %s below the cap', async (_name, answer) => {
    let posts = 0;
    const provider = client(async () => { posts += 1; return answer(); });
    const result = await provider.createResponse().invoke(call(1).invocation, input);
    expect(result.kind).toBe('uncertain');
    if (result.kind === 'uncertain') expect(result.failure.message).toMatch(/^OpenAI accepted the create request/);
    expect(posts).toBe(1);
  });

  it('selects uncertain for an accepted stream that ends without a response ID', async () => {
    const provider = client(async () => ({ status: 200, headers: { 'content-type': 'text/event-stream' }, body: Buffer.from('data: {"type":"error"}\n\n') }));
    const result = await provider.createResponse().invoke(call(1, undefined, true).invocation, input);
    expect(result.kind).toBe('uncertain');
  });

  it.each([
    ['unavailable', async () => { throw new Error('vault unavailable'); }, 'retry'],
    ['reauthorization', async () => { throw new ReauthorizationRequiredError(); }, 'uncertain'],
    ['invalid', async () => ({ apiKey: new SecretString('bad\nkey') }), 'uncertain'],
    ['malformed stored', async () => { throw sdkWrappedMaterialError(); }, 'uncertain'],
  ] as const)('after a possible create, %s credentials select %s', async (_name, resolve, expected) => {
    const provider = new OpenAIClient({ endpoint: 'http://localhost:34080/v1', model: 'gpt-test' }, { resolve }, { send: async () => { throw new Error('unexpected send'); } });
    const { invocation, heartbeats } = call(2);
    const result = await provider.createResponse().invoke(invocation, input);
    expect(result.kind).toBe(expected);
    if (expected === 'retry') expect(heartbeats.at(-1)).toMatchObject({ canResend: true, sendCount: 1 });
  });

  it.each([
    ['unavailable', async () => { throw new Error('vault unavailable'); }, 'retry'],
    ['reauthorization', async () => { throw new ReauthorizationRequiredError(); }, 'branch'],
    ['malformed stored', async () => { throw sdkWrappedMaterialError(); }, 'branch'],
  ] as const)('before any create, %s credentials select %s', async (_name, resolve, expected) => {
    const provider = new OpenAIClient({ endpoint: 'http://localhost:34080/v1', model: 'gpt-test' }, { resolve }, { send: async () => { throw new Error('unexpected send'); } });
    const { invocation, heartbeats } = call(1);
    const result = await provider.createResponse().invoke(invocation, input);
    expect(result.kind).toBe(expected);
    if (result.kind === 'branch') expect(result.branch).toBe('defect');
    if (expected === 'retry') expect(heartbeats.at(-1)).toMatchObject({ canResend: true, sendCount: 0 });
  });

  it.each([
    ['oversized', async () => ({ status: 400, headers: {}, body: Buffer.alloc((64 << 10) + 1, 32) })],
    ['cut off', async () => { throw new ProviderTransportError(false, 400, {}); }],
  ] as const)('resends a refusal whose body is %s below the cap', async (_name, answer) => {
    let posts = 0;
    const provider = client(async () => { posts++; return answer(); });
    expect((await provider.createResponse().invoke(call(1).invocation, input)).kind).toBe('retry');
    expect((await provider.createResponse().invoke(call(3).invocation, input)).kind).toBe('uncertain');
    expect(posts).toBe(2);
  });

  it.each([400, 429, 500])('reads back a response a %i error answer names and never resends it', async status => {
    const methods: string[] = [];
    const provider = client(async request => {
      methods.push(request.method);
      if (request.method === 'POST') return { status, headers: {}, body: Buffer.from('{"id":"resp_123","error":{"code":"x"}}') };
      return { status: 200, headers: {}, body: Buffer.from(JSON.stringify(wire)) };
    });
    const { invocation, heartbeats } = call(1);
    const result = await provider.createResponse().invoke(invocation, input);
    expect(result).toMatchObject({ kind: 'branch', branch: 'completed', value: { id: 'resp_123' } });
    expect(methods).toEqual(['POST', 'GET']);
    expect(heartbeats.at(-1)).toMatchObject({ responseId: 'resp_123' });
  });

  it('keeps the ID an error answer names, so a later attempt reads it back instead of sending', async () => {
    const methods: string[] = [];
    const provider = client(async request => {
      methods.push(request.method);
      if (request.method === 'POST') return { status: 400, headers: {}, body: Buffer.from('{"id":"resp_123","error":{"code":"x"}}') };
      if (methods.filter(method => method === 'GET').length === 1) return { status: 404, headers: {}, body: new Uint8Array() };
      return { status: 200, headers: {}, body: Buffer.from(JSON.stringify(wire)) };
    });
    const first = call(1);
    expect((await provider.createResponse().invoke(first.invocation, input)).kind).toBe('uncertain');
    expect(first.heartbeats.at(-1)).toMatchObject({ responseId: 'resp_123' });
    const result = await provider.createResponse().invoke(call(2, first.heartbeats.at(-1)).invocation, input);
    expect(result).toMatchObject({ kind: 'branch', branch: 'completed' });
    expect(methods).toEqual(['POST', 'GET', 'GET']);
  });

  it('retries a 429 whose body broke without counting a send', async () => {
    const provider = client(async () => { throw new ProviderTransportError(false, 429, {}); });
    const { invocation, heartbeats } = call(1);
    expect((await provider.createResponse().invoke(invocation, input)).kind).toBe('retry');
    expect(heartbeats.at(-1)).toMatchObject({ canResend: true, sendCount: 0 });
  });

  it('keeps create headers on an oversized body with no response ID', async () => {
    const provider = client(async () => { throw new BodyTooLargeError(200, { 'x-request-id': 'req_large', 'x-ratelimit-remaining-tokens': '80' }); });
    const result = await provider.createResponse().invoke(call(3).invocation, input);
    expect(result.kind).toBe('uncertain');
    if (result.kind === 'uncertain') {
      expect(result.receipt.providerRequestId).toBe('req_large');
      expect(result.receipt.metadata?.['x-ratelimit-remaining-tokens']).toBe('80');
    }
  });
});

it('preserves Go path escaping and rejects wrong-typed provider fields', async () => {
  expect(pathEscape("a!b/c$&+=:@,;?~")).toBe('a%21b%2Fc$&+=:@%2C%3B%3F~');
  const provider = client(async () => ({ status: 200, headers: {}, body: Buffer.from('{"id":12,"status":"completed"}') }));
  const result = await provider.retrieveResponse().invoke(call().invocation, { ResponseID: 'resp_123' });
  expect(result.kind).toBe('branch');
  if (result.kind === 'branch') expect(result.branch).toBe('invalidResponse');
});

it('classifies oversized error bodies by status and oversized success bodies as invalid', async () => {
  const server = createServer((request, response) => {
    response.writeHead(request.url?.endsWith('/rate') ? 429 : 200, { 'Retry-After': '2' });
    response.end('x'.repeat(100));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('test server address is unavailable');
  try {
    const provider = new OpenAIClient({ endpoint: `http://127.0.0.1:${address.port}`, maxResponseBytes: 10 }, { resolve: async () => ({ apiKey: new SecretString('test-key') }) });
    const limited = await provider.retrieveResponse().invoke(call().invocation, { ResponseID: 'rate' });
    expect(limited.kind).toBe('retry');
    if (limited.kind === 'retry') expect(limited.failure.kind).toBe('RATE_LIMIT');
    const oversized = await provider.retrieveResponse().invoke(call().invocation, { ResponseID: 'large' });
    expect(oversized.kind).toBe('branch');
    if (oversized.kind === 'branch') { expect(oversized.branch).toBe('invalidResponse'); expect(oversized.failure?.kind).toBe('RESPONSE_TOO_LARGE'); }
  } finally { await new Promise<void>(resolve => server.close(() => resolve())); }
});

it('uses portable schema checks only in mock answer validation', () => {
  const request: CreateRequest = { ...input, StructuredOutput: { name: 'summary', schema: { type: 'object', properties: { title: { type: 'string' } }, required: ['title'], additionalProperties: false }, strict: true } };
  expect(validateCreateResponseRequest(request)).toBeUndefined();
  expect(() => validateCreateResponseAnswer(request, { id: 'resp_1', model: 'gpt-test', status: 'completed', outputText: '{"title":"ok"}', usage: { inputTokens: 0, cachedInputTokens: 0, outputTokens: 0, reasoningOutputTokens: 0, totalTokens: 0 } })).not.toThrow();
  expect(() => validateCreateResponseAnswer(request, { id: 'resp_1', model: 'gpt-test', status: 'completed', outputText: '{"other":"bad"}', usage: { inputTokens: 0, cachedInputTokens: 0, outputTokens: 0, reasoningOutputTokens: 0, totalTokens: 0 } })).toThrow();
  expect(new Mock('openai').connection().reference.name).toBe('openai');
});


describe('OpenAI resource operations', () => {
  it('rejects an ID containing a newline before dispatching a delete', async () => {
    const send = vi.fn<(request: ProviderRequest) => Promise<ProviderResponse>>();
    const provider = client(send);
    const invocation = {
      ...call().invocation, operation: { connectorId: 'openai', operationId: 'deleteFile' },
    };
    const result = await provider.deleteFile().invoke(invocation, { fileId: 'file_123\n' });
    expect(result).toMatchObject({ kind: 'branch', branch: 'defect', failure: { kind: 'VALIDATION' } });
    expect(send).not.toHaveBeenCalled();
  });

  it('keeps a 503 retry delay when the create response body is interrupted', async () => {
    const provider = client(async () => { throw new ProviderTransportError(false, 503, { 'retry-after': '7' }); });
    const { invocation, heartbeats } = call();
    const result = await provider.createConversation().invoke({
      ...invocation, operation: { connectorId: 'openai', operationId: 'createConversation' },
    }, { metadata: { topic: 'fixture' } });
    expect(result).toMatchObject({ kind: 'retry', retryAfterMs: 7000, failure: { kind: 'AVAILABILITY' } });
    expect(heartbeats.at(-1)).toMatchObject({ singleDispatchMarkers: { [invocation.id]: { state: 'canResend', sendCount: 0 } } });
  });
});
