// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { once } from 'node:events';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { isDeepStrictEqual } from 'node:util';
import { createHash } from 'node:crypto';

export class SyntheticRandomSource {
  private readonly seed: Buffer;
  private counter = 0n;
  private block = Buffer.alloc(0);
  private offset = 0;

  constructor(seed: string) {
    if (!seed.startsWith('SYNTHETIC_CONFORMANCE_') || seed.length > 128) {
      throw new Error('random seed must be an obvious synthetic conformance marker');
    }
    this.seed = Buffer.from(seed, 'utf8');
  }

  read(count: number): Buffer {
    if (!Number.isSafeInteger(count) || count < 0) throw new Error('random byte count must be nonnegative');
    const result = Buffer.alloc(count);
    for (let index = 0; index < count; index++) {
      if (this.offset === this.block.length) {
        const counterBytes = Buffer.alloc(8);
        counterBytes.writeBigUInt64BE(this.counter++);
        this.block = createHash('sha256').update(this.seed).update(counterBytes).digest();
        this.offset = 0;
      }
      result[index] = this.block[this.offset++]!;
    }
    return result;
  }

  goRandomInt(maximum: number): number {
    if (!Number.isSafeInteger(maximum) || maximum < 1) throw new Error('random maximum must be positive');
    const bitCount = Math.ceil(Math.log2(maximum));
    const byteCount = Math.ceil(bitCount / 8);
    while (true) {
      const candidate = this.read(byteCount);
      if (bitCount % 8) candidate[0] = candidate[0]! & ((1 << (bitCount % 8)) - 1);
      let number = 0;
      for (const byte of candidate) number = number * 256 + byte;
      if (number < maximum) return number;
    }
  }
}

const nativeJSON = JSON as typeof JSON & {
  rawJSON(token: string): unknown;
  isRawJSON(value: unknown): boolean;
};

function redactSyntheticRandom(actual: unknown, expected: unknown): unknown {
  if (nativeJSON.isRawJSON(actual)) return actual;
  if (typeof expected === 'object' && expected !== null && !Array.isArray(expected) &&
      isDeepStrictEqual(Object.keys(expected), ['$syntheticSha256'])) {
    return { $syntheticSha256: typeof actual === 'string'
      ? createHash('sha256').update(actual).digest('hex') : 'invalid' };
  }
  if (typeof actual === 'object' && actual !== null && !Array.isArray(actual) &&
      typeof expected === 'object' && expected !== null && !Array.isArray(expected)) {
    return Object.fromEntries(Object.entries(actual).map(([key, value]) =>
      [key, redactSyntheticRandom(value, (expected as RecordValue)[key])]));
  }
  if (Array.isArray(actual) && Array.isArray(expected)) {
    return actual.map((value, index) => redactSyntheticRandom(value, expected[index]));
  }
  return actual;
}

function containsSyntheticDigest(value: unknown): boolean {
  if (typeof value !== 'object' || value === null) return false;
  if (Array.isArray(value)) return value.some(containsSyntheticDigest);
  if (isDeepStrictEqual(Object.keys(value), ['$syntheticSha256'])) return true;
  return Object.values(value).some(containsSyntheticDigest);
}

type RecordValue = Record<string, unknown>;
type RequestValues = Record<string, string | string[]>;
export interface Exchange {
  method: string; path: string; keyMode: 'absent' | 'equals-call-id' | 'stable-nonempty' | 'derived';
  status?: number; headers?: Record<string, string>; body?: string; query?: RequestValues;
  form?: RequestValues; requestBody?: unknown; requestHeaders?: RequestValues;
  transportFailure?: 'before-send' | 'after-send'; derivedKey?: string;
}
export interface Expected {
  branch: string; failureKind: string; retry: boolean; retryAfterMs: number;
  uncertain: boolean; requestCount: number; output?: unknown; heartbeat?: unknown;
}
export interface Scenario {
  name: string; operation: string; callId: string; idempotencyKey?: string; input: RecordValue;
  exchanges: Exchange[]; expected: Expected; attempts?: number; randomSeed?: string; randomRequestFields?: string[];
  /** Original Go output when JavaScript numbers cannot reproduce the recorded JSON. */
  recordedOutputJSON?: string;
  intermediate?: Array<{ failureKind: string; retryAfterMs: number; exchangeCount: number; heartbeat?: unknown }>;
  priorHeartbeat?: unknown;
  fixedClock?: string;
}

export class HeartbeatContext {
  attempt: number;
  marker: unknown;
  hasWrittenHeartbeat = false;
  readonly runId = 'run';
  readonly flowStartedAt: Date;
  readonly fixedClock: Date;
  readonly deadline = new Date(Date.now() + 30_000);
  readonly cancellationSignal = new AbortController().signal;
  readonly flowId = 'conformance-flow';
  /**
   * `usesCheckpointMap` tells whether the installed SDK reads the per-call checkpoint map; reads then
   * see a flat marker of `callId` wrapped, and older SDKs see a one-entry map of `callId` as its marker.
   */
  constructor(priorHeartbeat: unknown, fixedClock?: string, readonly scenarioName = '',
    readonly callId = '', readonly usesCheckpointMap = false) {
    this.fixedClock = new Date(fixedClock ?? '1970-01-01T00:00:01Z');
    this.flowStartedAt = new Date('1970-01-01T00:00:01Z');
    this.marker = priorHeartbeat && typeof priorHeartbeat === 'object' && 'value' in priorHeartbeat
      ? (priorHeartbeat as { value: unknown }).value : priorHeartbeat;
    this.attempt = priorHeartbeat === undefined ? 1 : Number((priorHeartbeat as { attempt: number }).attempt) + 1;
  }
  hasLastHeartbeatValue(): boolean { return this.marker !== undefined; }
  getLastHeartbeatValue(): unknown {
    if (this.usesCheckpointMap && isOwnFlatMarker(this.marker, this.callId)) {
      return { [checkpointMarkersField]: { [this.callId]: this.marker } };
    }
    return this.usesCheckpointMap ? this.marker : ownCheckpointEntry(this.marker, this.callId) ?? this.marker;
  }
  async recordHeartbeat(value: unknown): Promise<void> {
    this.marker = process.env.CONNECTOR_CONFORMANCE_MUTATE_HEARTBEAT === this.scenarioName
      ? { __wrong_heartbeat_shape__: true } : value;
    if (value === undefined && process.env.CONNECTOR_CONFORMANCE_MUTATE_CLEAR_AS_NULL === this.scenarioName) this.marker = null;
    this.hasWrittenHeartbeat = true;
  }
}

const checkpointMarkersField = 'singleDispatchMarkers';
const markerFields = new Set(['callId', 'attempt', 'state', 'providerId', 'sendCount']);

/** Reports a single marker of callId, the heartbeat of SDKs before the per-call checkpoint map. */
function isOwnFlatMarker(value: unknown, callId: string): value is Record<string, unknown> {
  if (!callId || !value || typeof value !== 'object' || Array.isArray(value)) return false;
  const fields = Object.keys(value);
  return ['callId', 'attempt', 'state'].every(field => fields.includes(field)) &&
    fields.every(field => markerFields.has(field)) && (value as Record<string, unknown>).callId === callId;
}

/** Returns the only checkpoint-map entry when it is callId's own marker. */
function ownCheckpointEntry(value: unknown, callId: string): Record<string, unknown> | undefined {
  if (!value || typeof value !== 'object' || Array.isArray(value)) return undefined;
  if (Object.keys(value).length !== 1 || !(checkpointMarkersField in value)) return undefined;
  const entries = (value as Record<string, unknown>)[checkpointMarkersField];
  if (!entries || typeof entries !== 'object' || Array.isArray(entries)) return undefined;
  if (Object.keys(entries).length !== 1 || !(callId in entries)) return undefined;
  const entry = (entries as Record<string, unknown>)[callId];
  return isOwnFlatMarker(entry, callId) ? entry : undefined;
}

/**
 * Compares heartbeats exactly, reading a one-entry checkpoint map of callId as its marker. Newer SDKs
 * write every entry's exact sendCount; a recorded marker of callId without one, as SDKs before the
 * checkpoint map wrote, is compared without the actual entry's count.
 */
export function isSameHeartbeat(actual: unknown, recorded: unknown, callId: string): boolean {
  let actualValue = ownCheckpointEntry(actual, callId) ?? actual;
  const recordedValue = ownCheckpointEntry(recorded, callId) ?? recorded;
  if (isOwnFlatMarker(actualValue, callId) && isOwnFlatMarker(recordedValue, callId) && !('sendCount' in recordedValue)) {
    const { sendCount: _ignored, ...withoutSendCount } = actualValue;
    actualValue = withoutSendCount;
  }
  return isDeepStrictEqual(actualValue, recordedValue);
}

let checkpointMapProbe: Promise<boolean> | undefined;

/** Asks the installed connectors SDK whether it decides from a per-call checkpoint map. */
function installedSDKUsesCheckpointMap(): Promise<boolean> {
  checkpointMapProbe ??= (async () => {
    const packageDirectory = join(process.cwd(), 'node_modules', '@superdurable', 'connectors-sdk');
    const manifest = JSON.parse(readFileSync(join(packageDirectory, 'package.json'), 'utf8')) as {
      exports?: Record<string, { import?: string }>;
    };
    const entry = manifest.exports?.['./singledispatch']?.import;
    if (!entry) return false;
    const singledispatch = await import(pathToFileURL(join(packageDirectory, entry)).href) as {
      decideDispatch: (callId: string, attempt: number, lastHeartbeat: unknown) => { kind: string };
    };
    const callId = '5af8fafa-06ff-5b2d-bb13-04693809fabf';
    const checkpoint = { [checkpointMarkersField]: { [callId]: { callId, attempt: 1, state: 'notSent', sendCount: 0 } } };
    return singledispatch.decideDispatch(callId, 2, checkpoint).kind === 'sendAllowed';
  })();
  return checkpointMapProbe;
}

function record(value: unknown, required: string[], optional: string[], location: string): RecordValue {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) throw new Error(`${location}: expected object`);
  const fields = value as RecordValue;
  if (required.some(key => !(key in fields)) || Object.keys(fields).some(key => !required.includes(key) && !optional.includes(key))) {
    throw new Error(`${location}: missing or unknown fields`);
  }
  return fields;
}

/** Parse a recording without rounding integer tokens outside the safe number range. */
export function parseExactJSONIntegers(source: string): unknown {
  return JSON.parse(source, (_key, value: unknown, context?: { source?: string }) =>
    typeof value === 'number' && !Number.isSafeInteger(value) && context?.source && /^-?(?:0|[1-9][0-9]*)$/.test(context.source)
      ? nativeJSON.rawJSON(context.source) : value);
}

/** Load Go recordings. Enable exact integer inputs for all operations or select them by operation name. */
export function loadScenarios(url: URL, options: { exactIntegerInputs?: boolean | ((operation: string) => boolean) } = {}): Scenario[] {
  const fixture = process.env.CONNECTOR_CONFORMANCE_FIXTURE ?? url;
  const source = readFileSync(fixture, 'utf8');
  const document = record(JSON.parse(source), ['schemaVersion', 'connector', 'scenarios'], [], url.pathname);
  if (document.schemaVersion !== 1 || typeof document.connector !== 'string' || !document.connector ||
      !Array.isArray(document.scenarios) || document.scenarios.length === 0) throw new Error('invalid scenario document');
  for (const item of document.scenarios) {
    const scenario = record(item, ['name', 'operation', 'callId', 'input', 'exchanges', 'expected'], ['idempotencyKey', 'attempts', 'intermediate', 'priorHeartbeat', 'fixedClock', 'randomSeed', 'randomRequestFields'], url.pathname);
    if (typeof scenario.name !== 'string' || !scenario.name || typeof scenario.operation !== 'string' || !scenario.operation ||
        typeof scenario.callId !== 'string' || !scenario.callId || !Array.isArray(scenario.exchanges)) throw new Error('invalid scenario identity or exchanges');
    if ('idempotencyKey' in scenario && typeof scenario.idempotencyKey !== 'string') throw new Error('invalid optional scenario identity');
    if ('randomSeed' in scenario && (typeof scenario.randomSeed !== 'string' || !scenario.randomSeed.startsWith('SYNTHETIC_CONFORMANCE_') || scenario.randomSeed.length > 128)) throw new Error('invalid synthetic random seed');
    if ('randomRequestFields' in scenario && (!('randomSeed' in scenario) || !Array.isArray(scenario.randomRequestFields) || !scenario.randomRequestFields.length ||
      scenario.randomRequestFields.some(field => typeof field !== 'string' || !field.startsWith('/') || field.includes('~')))) throw new Error('invalid random request fields');
    if (typeof scenario.input !== 'object' || scenario.input === null || Array.isArray(scenario.input)) {
      throw new Error(`${scenario.name}: input must be an object`);
    }
    for (const item of scenario.exchanges) {
      const exchange = record(item, ['method', 'path', 'keyMode'], ['status', 'headers', 'body', 'query', 'form', 'requestBody', 'requestHeaders', 'transportFailure', 'derivedKey'], String(scenario.name));
      if (('status' in exchange) === ('transportFailure' in exchange)) throw new Error(`${scenario.name}: expected one response or transport failure`);
      if (typeof exchange.method !== 'string' || !exchange.method || typeof exchange.path !== 'string' || !exchange.path) throw new Error('invalid request method or path');
      if ('status' in exchange && (!('headers' in exchange) || !('body' in exchange))) throw new Error(`${scenario.name}: response requires headers and body`);
      if ('status' in exchange && (typeof exchange.status !== 'number' || !Number.isInteger(exchange.status) ||
          typeof exchange.headers !== 'object' || exchange.headers === null || Array.isArray(exchange.headers) ||
          typeof exchange.body !== 'string')) throw new Error('invalid response');
      if ('transportFailure' in exchange && ('headers' in exchange || 'body' in exchange)) throw new Error(`${scenario.name}: transport failure cannot return a response`);
      if ('transportFailure' in exchange && !['before-send', 'after-send'].includes(String(exchange.transportFailure))) throw new Error('invalid transport failure');
      if (!['absent', 'equals-call-id', 'stable-nonempty', 'derived'].includes(String(exchange.keyMode))) throw new Error('invalid key mode');
      if (exchange.keyMode === 'derived' && !exchange.derivedKey) throw new Error('derived key is missing');
      for (const field of ['query', 'form', 'requestHeaders']) {
        if (field in exchange && (typeof exchange[field] !== 'object' || exchange[field] === null || Array.isArray(exchange[field]) ||
            Object.values(exchange[field] as RecordValue).some(value => typeof value !== 'string' &&
              !(Array.isArray(value) && value.length > 0 && value.every(item => typeof item === 'string'))))) throw new Error(`invalid ${field}`);
      }
      const body = exchange.requestBody;
      if (typeof body === 'object' && body !== null && !Array.isArray(body) && '$multipart' in body) {
        const parts = (body as RecordValue).$multipart;
        if (Object.keys(body).length !== 1 || !Array.isArray(parts) || parts.some(part =>
          typeof part !== 'object' || part === null || Array.isArray(part) ||
          !isDeepStrictEqual(Object.keys(part).sort(), ['bodyBase64', 'headers']) ||
          typeof part.bodyBase64 !== 'string' || typeof part.headers !== 'object' || part.headers === null ||
          Array.isArray(part.headers) || Object.values(part.headers as RecordValue).some(values =>
            !Array.isArray(values) || !values.length || values.some(value => typeof value !== 'string')))) {
          throw new Error('invalid multipart expectation');
        }
      }
      if (typeof body === 'object' && body !== null && !Array.isArray(body) && '$rawMimeContains' in body) {
        const fragments = (body as RecordValue).$rawMimeContains;
        if (Object.keys(body).some(key => !['$rawMimeContains', 'threadId'].includes(key)) ||
            ('threadId' in body && (typeof body.threadId !== 'string' || !body.threadId)) ||
            !Array.isArray(fragments) || !fragments.length ||
            fragments.some(fragment => typeof fragment !== 'string' || !fragment)) throw new Error('invalid raw MIME assertions');
      }
    }
    const expected = record(scenario.expected, ['branch', 'failureKind', 'retry', 'retryAfterMs', 'uncertain', 'requestCount'], ['output', 'heartbeat'], String(scenario.name));
    if (typeof expected.branch !== 'string' || typeof expected.failureKind !== 'string' || typeof expected.retry !== 'boolean' ||
        typeof expected.uncertain !== 'boolean' || !Number.isInteger(expected.retryAfterMs) ||
        !Number.isInteger(expected.requestCount)) throw new Error('invalid expected decision');
    const intermediate = scenario.intermediate ?? [];
    if (!Array.isArray(intermediate) || (scenario.attempts ?? 1) !== intermediate.length + 1) throw new Error(`${scenario.name}: inconsistent attempts`);
    for (const value of intermediate) record(value, ['failureKind', 'retryAfterMs', 'exchangeCount'], ['heartbeat'], String(scenario.name));
    if ('priorHeartbeat' in scenario) {
      const prior = record(scenario.priorHeartbeat, ['attempt'], ['value', 'callId', 'state', 'providerId', 'sendCount'], String(scenario.name));
      if (!Number.isInteger(prior.attempt) || Number(prior.attempt) < 1) throw new Error('invalid prior heartbeat attempt');
      if ('value' in prior) {
        if (Object.keys(prior).length !== 2 || prior.value === null) throw new Error('invalid prior heartbeat value');
      } else {
        record(prior, ['callId', 'attempt', 'state'], ['providerId', 'sendCount'], String(scenario.name));
        if (prior.callId !== scenario.callId) throw new Error('prior heartbeat Call ID differs');
        if (!['notSent', 'claimed', 'canResend'].includes(String(prior.state)) ||
            ('providerId' in prior && typeof prior.providerId !== 'string') ||
            ('sendCount' in prior && (!Number.isInteger(prior.sendCount) || Number(prior.sendCount) < 0))) throw new Error('invalid prior heartbeat');
      }
    }
    if ('fixedClock' in scenario && (typeof scenario.fixedClock !== 'string' ||
        !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,3})?Z$/.test(scenario.fixedClock) ||
        !Number.isFinite(Date.parse(scenario.fixedClock)) ||
        scenario.fixedClock.startsWith('0000-') ||
        (() => { const precision = scenario.fixedClock.includes('.') ? scenario.fixedClock.length - scenario.fixedClock.indexOf('.') - 2 : 0;
          const canonical = new Date(scenario.fixedClock).toISOString();
          return canonical.slice(0, 19) + (precision ? canonical.slice(19, 20 + precision) : '') + 'Z' !== scenario.fixedClock; })())) throw new Error('invalid fixed clock');
  }
  const scenarios = document.scenarios as Scenario[];
  // Some operations accept binary64 inputs while others preserve opaque JSON integers.
  const recordings = (parseExactJSONIntegers(source) as { scenarios: Scenario[] }).scenarios;
  const { exactIntegerInputs } = options;
  const usesExactInputs = typeof exactIntegerInputs === 'function' ? exactIntegerInputs : () => exactIntegerInputs;
  for (const [index, scenario] of scenarios.entries()) {
    const recording = recordings[index]!;
    if (usesExactInputs(scenario.operation)) scenario.input = recording.input;
    scenario.exchanges = recording.exchanges;
    if (!('output' in scenario.expected)) continue;
    const exact = JSON.stringify(recording.expected.output);
    if (exact !== JSON.stringify(scenario.expected.output)) scenario.recordedOutputJSON = exact;
  }
  return scenarios;
}

export interface RecordedRequest { method: string; url: string; headers?: Record<string, string | string[] | undefined>; body?: string | Uint8Array | undefined }
export function scenarioCall(scenario: Scenario, connection: { provider: string; name: string }, connectorId: string,
  context: unknown, extra: Record<string, unknown> = {}) {
  return { ...extra, id: scenario.callId,
    connection, operation: { connectorId, operationId: scenario.operation }, context };
}

export async function invokeProductionMutation<Input, Output, InvocationCall extends { idempotencyKey?: string }>(
  operation: { definition(): unknown; idempotencyKey(callId: string, input: Input): string; invoke(call: InvocationCall, input: Input): Output | Promise<Output> },
  expectedKey: string, runProduction: (recording: unknown) => Promise<unknown>,
  isRetryError: (error: unknown) => boolean,
): Promise<Output> {
  let observedKey = '';
  let observedAttempt: Output | undefined;
  const recording = {
    definition: () => operation.definition(),
    idempotencyKey: (callId: string, value: Input) => operation.idempotencyKey(callId, value),
    invoke: async (invocationCall: InvocationCall, value: Input) => {
      observedKey = invocationCall.idempotencyKey ?? '';
      observedAttempt = await operation.invoke(invocationCall, value);
      return observedAttempt;
    },
  };
  try { await runProduction(recording); }
  catch (error) { if (!isRetryError(error)) throw error; }
  if (observedKey !== expectedKey) throw new Error(`production idempotency key ${observedKey} differs from ${expectedKey}`);
  if (!observedAttempt) throw new Error('operation did not produce an attempt');
  return observedAttempt;
}

export async function answerRecordedRequest(recorder: ExchangeRecorder, request: RecordedRequest,
  transportError: (beforeSend: boolean) => Error): Promise<{ status: number; headers: Record<string, string>; body: Uint8Array }> {
  const exchange = recorder.record(request);
  if (exchange.transportFailure) throw transportError(exchange.transportFailure === 'before-send');
  return { status: exchange.status ?? 599,
    headers: Object.fromEntries(Object.entries(exchange.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value])),
    body: Buffer.from(exchange.body ?? '') };
}

export async function withScenarioHTTPServer<Value>(recorder: ExchangeRecorder,
  use: (baseUrl: string) => Promise<Value>): Promise<Value> {
  const server = createServer(async (request, response) => {
    const chunks: Buffer[] = [];
    for await (const chunk of request) chunks.push(Buffer.from(chunk));
    const exchange = recorder.record({ method: request.method ?? '', url: request.url ?? '/', headers: request.headers, body: Buffer.concat(chunks) });
    response.writeHead(exchange.status ?? 599, exchange.headers ?? {});
    response.end(exchange.body ?? '');
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (typeof address === 'string' || address === null) throw new Error('missing server address');
  try { return await use(`http://127.0.0.1:${address.port}`); }
  finally { await new Promise<void>(resolve => server.close(() => resolve())); }
}

function multipartContentType(contentType: string): { mediaType: string; parameters: Record<string, string> } {
  const [type = '', ...rawParameters] = contentType.split(/;(?=(?:[^"]*"[^"]*")*[^"]*$)/);
  const parameters: Record<string, string> = {};
  for (const rawParameter of rawParameters) {
    const separator = rawParameter.indexOf('=');
    if (separator < 0) continue;
    const name = rawParameter.slice(0, separator).trim().toLowerCase();
    if (Object.hasOwn(parameters, name)) throw new Error('duplicate multipart media type parameter');
    const rawValue = rawParameter.slice(separator + 1).trim();
    parameters[name] = rawValue.startsWith('"') && rawValue.endsWith('"')
      ? rawValue.slice(1, -1).replace(/\\(.)/g, '$1') : rawValue;
  }
  return { mediaType: type.trim().toLowerCase(), parameters };
}

function multipartMediaType(contentType: string): { mediaType: string; parameters: Record<string, string> } {
  const result = multipartContentType(contentType);
  delete result.parameters.boundary;
  return result;
}

function isMultipart(contentType: string): boolean {
  return ['multipart/form-data', 'multipart/mixed', 'multipart/related'].includes(multipartContentType(contentType).mediaType);
}

function multipartBody(contentType: string, body: Buffer): RecordValue {
  const parsed = multipartContentType(contentType);
  const boundary = parsed.parameters.boundary;
  if (!isMultipart(contentType) || !boundary) throw new Error('missing multipart boundary');
  const delimiter = Buffer.from(`--${boundary}`);
  if (!body.subarray(0, delimiter.length).equals(delimiter)) throw new Error('invalid multipart opening delimiter');
  let position = delimiter.length;
  const parts: RecordValue[] = [];
  while (true) {
    if (body.subarray(position, position + 2).equals(Buffer.from('--'))) break;
    if (!body.subarray(position, position + 2).equals(Buffer.from('\r\n'))) throw new Error('invalid multipart delimiter');
    const headerStart = position + 2;
    const headerEnd = body.indexOf(Buffer.from('\r\n\r\n'), headerStart);
    if (headerEnd < 0) throw new Error('missing multipart part headers');
    const headers: Record<string, string[]> = {};
    let lastName = '';
    for (const line of new TextDecoder('utf-8', { fatal: true }).decode(body.subarray(headerStart, headerEnd)).split('\r\n')) {
      if (/[\r\n]/.test(line)) throw new Error('invalid multipart part header');
      if (/^[ \t]/.test(line)) {
        if (!lastName) throw new Error('invalid multipart part header');
        headers[lastName]![headers[lastName]!.length - 1] += ` ${line.trim()}`;
        continue;
      }
      const separator = line.indexOf(':');
      if (separator < 0 || !/^[!#$%&'*+.^_`|~0-9A-Za-z-]+$/.test(line.slice(0, separator))) throw new Error('invalid multipart part header');
      const name = line.slice(0, separator).toLowerCase().replace(/(^|-)[a-z]/g, letter => letter.toUpperCase());
      (headers[name] ??= []).push(line.slice(separator + 1).trim());
      lastName = name;
    }
    const contentStart = headerEnd + 4;
    const partDelimiter = Buffer.concat([Buffer.from('\r\n'), delimiter]);
    let contentEnd = body.indexOf(partDelimiter, contentStart);
    while (contentEnd >= 0 && !['\r\n', '--'].includes(body.subarray(contentEnd + partDelimiter.length, contentEnd + partDelimiter.length + 2).toString())) {
      contentEnd = body.indexOf(partDelimiter, contentEnd + 1);
    }
    if (contentEnd < 0) throw new Error('missing multipart closing delimiter');
    parts.push({ headers, bodyBase64: body.subarray(contentStart, contentEnd).toString('base64') });
    position = contentEnd + 2 + delimiter.length;
  }
  return { $multipart: parts };
}

export class ExchangeRecorder {
  readonly mismatches: string[] = [];
  requestCount = 0;
  providerRequestCount = 0;
  private stableKey = '';
  constructor(readonly scenario: Scenario, readonly pathPrefix = '') {}

  record(request: RecordedRequest): Exchange {
    const index = this.requestCount++;
    const exchange = this.scenario.exchanges[index];
    if (!exchange) {
      this.mismatches.push(`request ${index}: unexpected provider request`);
      return { method: request.method, path: '', keyMode: 'absent', status: 599, headers: {}, body: '' };
    }
    if (exchange.transportFailure !== 'before-send') this.providerRequestCount++;
    const url = new URL(request.url, 'http://localhost');
    const bodyBytes = typeof request.body === 'string' ? Buffer.from(request.body) : Buffer.from(request.body ?? []);
    const bodyText = bodyBytes.toString();
    this.equal(index, 'method', request.method, exchange.method);
    // Go records URL.Path, which decodes one layer of escaping; URL.pathname retains that layer.
    let decodedPath = url.pathname;
    try { decodedPath = decodeURIComponent(url.pathname); }
    catch { this.mismatches.push(`request ${index}: invalid percent-encoded path`); }
    this.equal(index, 'path', decodedPath, this.pathPrefix.replace(/\/$/, '') + exchange.path);
    for (const [key, value] of Object.entries(exchange.query ?? {})) this.equal(index, `query ${key}`, url.searchParams.getAll(key), Array.isArray(value) ? value : [value]);
    for (const key of new Set(url.searchParams.keys())) if (!(key in (exchange.query ?? {}))) this.mismatches.push(`request ${index}: unasserted query ${key}=${JSON.stringify(url.searchParams.getAll(key))}`);
    const contentType = Object.entries(request.headers ?? {}).find(([name]) => name.toLowerCase() === 'content-type')?.[1];
    const form = typeof contentType === 'string' && contentType.startsWith('application/x-www-form-urlencoded') ? new URLSearchParams(bodyText) : new URLSearchParams();
    for (const [key, value] of Object.entries(exchange.form ?? {})) this.equal(index, `form ${key}`, form.getAll(key), Array.isArray(value) ? value : [value]);
    for (const key of new Set(form.keys())) if (!(key in (exchange.form ?? {}))) this.mismatches.push(`request ${index}: unasserted form ${key}=${JSON.stringify(form.getAll(key))}`);
    if (exchange.requestBody !== undefined) {
      const expected = exchange.requestBody;
      if (typeof expected === 'object' && expected !== null && !Array.isArray(expected) && '$multipart' in expected) {
        try { this.equal(index, 'multipart body', multipartBody(String(contentType ?? ''), bodyBytes), expected); }
        catch (error) { this.mismatches.push(`request ${index}: invalid multipart body: ${String(error)}`); }
      } else if (typeof expected === 'object' && expected !== null && !Array.isArray(expected) && '$rawMimeContains' in expected) {
        let mime = '';
        try {
          const payload = JSON.parse(bodyText) as RecordValue;
          const expectedKeys = 'threadId' in expected ? ['raw', 'threadId'] : ['raw'];
          if (!isDeepStrictEqual(Object.keys(payload).sort(), expectedKeys.sort())) this.mismatches.push(`request ${index}: invalid MIME request body`);
          if ('threadId' in expected) this.equal(index, 'threadId', payload.threadId, expected.threadId);
          mime = Buffer.from(payload.raw as string, 'base64url').toString();
        } catch { /* A missing or invalid raw field fails each required fragment. */ }
        for (const fragment of (expected as { $rawMimeContains: string[] }).$rawMimeContains) {
          if (!mime.includes(fragment)) this.mismatches.push(`request ${index}: MIME body lacks ${JSON.stringify(fragment)}`);
        }
      } else if (typeof expected === 'object' && expected !== null && !Array.isArray(expected) && '$rawMime' in expected) {
        try {
          const payload = JSON.parse(bodyText) as RecordValue;
          const expectedKeys = 'threadId' in expected ? ['raw', 'threadId'] : ['raw'];
          if (!isDeepStrictEqual(Object.keys(payload).sort(), expectedKeys.sort())) this.mismatches.push(`request ${index}: invalid MIME request body`);
          if ('threadId' in expected) this.equal(index, 'threadId', payload.threadId, expected.threadId);
          this.equal(index, 'MIME body', Buffer.from(payload.raw as string, 'base64url').toString(), expected.$rawMime);
        } catch { this.mismatches.push(`request ${index}: invalid raw MIME encoding`); }
      } else {
        let body: unknown = bodyText;
        if (typeof expected === 'object' && expected !== null) {
          try { body = parseExactJSONIntegers(bodyText); } catch { if (containsSyntheticDigest(expected)) body = 'invalid JSON'; }
        }
        if (containsSyntheticDigest(expected)) {
          const redactedBody = redactSyntheticRandom(body, expected);
          if (!isDeepStrictEqual(redactedBody, expected)) this.mismatches.push(`request ${index}: body mismatch`);
        } else this.equal(index, 'body', body, expected);
      }
    } else if (!exchange.form && bodyText) {
      this.mismatches.push(`request ${index}: unasserted body`);
    }
    const headers = Object.fromEntries(Object.entries(request.headers ?? {}).map(([name, value]) => [name.toLowerCase(), value]));
    const headerValues = (name: string): string[] => {
      const value = headers[name.toLowerCase()];
      return value === undefined ? [] : Array.isArray(value) ? value : [value];
    };
    for (const [name, value] of Object.entries(exchange.requestHeaders ?? {})) {
      const actual = headerValues(name);
      const expected = Array.isArray(value) ? value : [value];
      if (name.toLowerCase() === 'content-type' && actual.length === 1 && expected.length === 1 && isMultipart(expected[0] ?? '')) {
        try { this.equal(index, `header ${name}`, multipartMediaType(actual[0] ?? ''), multipartMediaType(expected[0] ?? '')); }
        catch (error) { this.mismatches.push(`request ${index}: invalid header ${name}: ${String(error)}`); }
      } else this.equal(index, `header ${name}`, actual, expected);
    }
    const assertedHeaders = new Set(Object.keys(exchange.requestHeaders ?? {}).map(name => name.toLowerCase()));
    for (const [name, value] of Object.entries(headers)) {
      if (['host', 'accept-encoding', 'connection', 'content-length', 'idempotency-key'].includes(name)) continue;
      if (name === 'accept' && value === '*/*' || name === 'user-agent' && typeof value === 'string' && value.startsWith('node/')) continue;
      if (!assertedHeaders.has(name)) this.mismatches.push(`request ${index}: unasserted header ${name}=${JSON.stringify(value)}`);
    }
    const keyValues = headerValues('Idempotency-Key');
    const key = keyValues.length === 1 ? keyValues[0] ?? '' : '';
    switch (exchange.keyMode) {
      case 'absent': this.equal(index, 'Idempotency-Key', keyValues, []); break;
      case 'equals-call-id': this.equal(index, 'Idempotency-Key', keyValues, [this.scenario.callId]); break;
      case 'stable-nonempty':
        if (keyValues.length !== 1 || !key) this.mismatches.push(`request ${index}: Idempotency-Key needs one nonempty value`);
        if (this.stableKey && key !== this.stableKey) this.mismatches.push(`request ${index}: Idempotency-Key changed`);
        this.stableKey = key; break;
      case 'derived': this.equal(index, 'Idempotency-Key', keyValues, [exchange.derivedKey ?? '']); break;
    }
    return exchange;
  }

  finish(): void {
    if (this.requestCount !== this.scenario.exchanges.length) throw new Error('unexpected transport attempt count');
    if (this.providerRequestCount !== this.scenario.expected.requestCount) throw new Error(`provider request count ${this.providerRequestCount} differs from expected ${this.scenario.expected.requestCount}`);
    if (this.mismatches.length) throw new Error(this.mismatches.join('\n'));
  }

  private equal(index: number, field: string, actual: unknown, expected: unknown): void {
    if (!isDeepStrictEqual(actual, expected)) this.mismatches.push(`request ${index}: ${field}: ${JSON.stringify(actual)} != ${JSON.stringify(expected)}`);
  }
}

export interface ScenarioOutputCodec { encode(value: unknown): { kind: string; data: unknown } }
function assertAttempt(attempt: { kind: string; branch?: string; failure?: { kind: string }; retryAfterMs?: number; value?: unknown }, expected: Expected, outputCodec: ScenarioOutputCodec, recordedOutputJSON?: string): void {
  const kind = expected.retry ? 'retry' : expected.uncertain ? 'uncertain' : 'branch';
  if (attempt.kind !== kind || (attempt.branch ?? (attempt.kind === 'uncertain' ? 'uncertain' : '')) !== expected.branch ||
      (attempt.failure?.kind ?? '') !== expected.failureKind || (attempt.retryAfterMs ?? 0) !== expected.retryAfterMs) {
    throw new Error(`attempt ${JSON.stringify(attempt)} differs from ${JSON.stringify(expected)}`);
  }
  if ('output' in expected) {
    const encoded = outputCodec.encode(attempt.value);
    if (encoded.kind !== 'json' || typeof encoded.data !== 'string') throw new Error('SDK output codec did not encode JSON');
    const output = parseExactJSONIntegers(encoded.data);
    const expectedJSON = recordedOutputJSON !== undefined && isDeepStrictEqual(JSON.parse(recordedOutputJSON), expected.output)
      ? recordedOutputJSON : JSON.stringify(expected.output);
    if (!isDeepStrictEqual(output, parseExactJSONIntegers(expectedJSON))) {
      throw new Error(`attempt output ${encoded.data} differs from ${expectedJSON}`);
    }
  }
}

function assertHeartbeat(scenario: Scenario, context: HeartbeatContext, expected: { heartbeat?: unknown }, outputCodec: ScenarioOutputCodec): void {
  if (context.hasWrittenHeartbeat !== ('heartbeat' in expected)) {
    throw new Error(`${scenario.name}: heartbeat write differs from Go recording`);
  }
  if ('heartbeat' in expected) {
    const isClear = isDeepStrictEqual(expected.heartbeat, { cleared: true });
    if ((context.marker === undefined) !== isClear) {
      throw new Error(`${scenario.name}: heartbeat clear differs from Go recording`);
    }
    if (isClear) return;
    const encoded = outputCodec.encode(context.marker);
    if (encoded.kind !== 'json' || typeof encoded.data !== 'string') throw new Error('SDK heartbeat codec did not encode JSON');
    const heartbeat = JSON.parse(encoded.data);
    if (!isSameHeartbeat(heartbeat, expected.heartbeat, scenario.callId)) {
      throw new Error(`${scenario.name}: heartbeat ${JSON.stringify(heartbeat)} differs from Go recording ${JSON.stringify(expected.heartbeat)}`);
    }
    context.marker = expected.heartbeat;
  }
}

type ScenarioInvoker = (scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) => Promise<{ kind: string; branch?: string; failure?: { kind: string }; retryAfterMs?: number; value?: unknown }>;

export async function replay(scenario: Scenario, invoke: ScenarioInvoker, pathPrefix = ''): Promise<void> {
  try {
    await doReplay(scenario, invoke, pathPrefix);
  } catch (error) {
    // Vitest truncates long test titles, so the failure names the full scenario.
    const message = error instanceof Error ? error.message : String(error);
    throw new Error(`scenario ${scenario.name}: ${message}`, { cause: error });
  }
}

async function doReplay(scenario: Scenario, invoke: ScenarioInvoker, pathPrefix: string): Promise<void> {
  const sdkPackageDirectory = join(process.cwd(), 'node_modules', '@superdurable', 'dex');
  const sdkPackage = JSON.parse(readFileSync(join(sdkPackageDirectory, 'package.json'), 'utf8')) as {
    exports?: { '.': { import?: string } };
  };
  const sdkEntry = sdkPackage.exports?.['.']?.import;
  if (!sdkEntry) throw new Error('Dex SDK has no importable codec entrypoint');
  const dexSDK = await import(pathToFileURL(join(sdkPackageDirectory, sdkEntry)).href) as {
    jsonCodec: () => ScenarioOutputCodec;
  };
  const outputCodec = dexSDK.jsonCodec();
  const recorder = new ExchangeRecorder(scenario, pathPrefix);
  const context = new HeartbeatContext(scenario.priorHeartbeat, scenario.fixedClock, scenario.name,
    scenario.callId, await installedSDKUsesCheckpointMap());
  for (const intermediate of scenario.intermediate ?? []) {
    context.hasWrittenHeartbeat = false;
    const attempt = await invoke(scenario, recorder, context);
    assertAttempt(attempt, { retry: true, uncertain: false, branch: '', requestCount: 0, ...intermediate }, outputCodec);
    if (recorder.requestCount !== intermediate.exchangeCount) throw new Error('intermediate exchange count differs');
    if (process.env.CONNECTOR_CONFORMANCE_MUTATE_EXTRA_HEARTBEAT === scenario.name && !('heartbeat' in intermediate)) {
      await context.recordHeartbeat({ __extra_heartbeat__: true });
    }
    assertHeartbeat(scenario, context, intermediate, outputCodec);
    context.attempt++;
  }
  context.hasWrittenHeartbeat = false;
  const attempt = await invoke(scenario, recorder, context);
  recorder.finish();
  assertAttempt(attempt, scenario.expected, outputCodec, scenario.recordedOutputJSON);
  if (process.env.CONNECTOR_CONFORMANCE_MUTATE_EXTRA_HEARTBEAT === scenario.name && !('heartbeat' in scenario.expected)) {
    await context.recordHeartbeat({ __extra_heartbeat__: true });
  }
  assertHeartbeat(scenario, context, scenario.expected, outputCodec);
}
