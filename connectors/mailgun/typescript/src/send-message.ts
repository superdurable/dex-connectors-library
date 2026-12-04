// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomBytes } from 'node:crypto';
import { parseTree, type ParseError } from 'jsonc-parser';
import {
  newMutationBranch,
  newMutationRetry,
  newMutationUncertain,
  type Call,
  type Failure,
  type Mutation,
  type MutationAttempt,
} from '@superdurable/connectors-sdk';
import { Fence } from '@superdurable/connectors-sdk/singledispatch';
import {
  BodyTooLargeError,
  ProviderTransportError,
  parseRetryAfter,
  type ProviderRequest,
  type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import { SendMessageDefinition } from './generated/definitions.js';
import type { SendMessageInput, SentMessage } from './generated/models.js';

type PrepareRequest = (call: Call, path: string, signal: AbortSignal) => Promise<ProviderRequest>;
type Exchange =
  | { response: ProviderResponse; oversized: boolean }
  | { error: 'credential' | 'transport' | 'notSent' };
type SendAttempt = MutationAttempt<SentMessage>;

function validAddress(address: string): boolean {
  return (
    typeof address === 'string' &&
    Buffer.byteLength(address) <= 254 &&
    address.includes('@') &&
    !/[\r\n<>]/.test(address) &&
    !/^\p{White_Space}|\p{White_Space}$/u.test(address)
  );
}

function encodeMessage(input: SendMessageInput): { body: Buffer; contentType: string } {
  if (
    !input ||
    !/^[A-Za-z0-9](?:[A-Za-z0-9.-]{0,251}[A-Za-z0-9])?$/.test(input.domainName) ||
    input.domainName.includes('..') ||
    !validAddress(input.from) ||
    !input.to?.length ||
    input.to.length > 1000 ||
    !input.subject ||
    Buffer.byteLength(input.subject) > 998 ||
    !/\P{White_Space}/u.test(input.subject) ||
    /[\r\n]/.test(input.subject) ||
    !(input.text || input.html)
  )
    throw new TypeError('Invalid message');
  const parts: Array<[string, string]> = [
    ['from', input.from],
    ['subject', input.subject],
  ];
  for (const name of ['to', 'cc', 'bcc'] as const) {
    for (const address of input[name] ?? []) {
      if (!validAddress(address)) throw new TypeError('Invalid recipient');
      parts.push([name, address]);
    }
  }
  if (input.replyTo) {
    if (!validAddress(input.replyTo)) throw new TypeError('Invalid reply address');
    parts.push(['h:Reply-To', input.replyTo]);
  }
  if (input.text) parts.push(['text', input.text]);
  if (input.html) parts.push(['html', input.html]);
  for (const tag of input.tags ?? []) {
    if (!tag || Buffer.byteLength(tag) > 128 || /[\r\n]/.test(tag)) throw new TypeError('Invalid tag');
    parts.push(['o:tag', tag]);
  }
  for (const header of input.customHeaders ?? []) {
    if (
      !/^[A-Za-z][A-Za-z0-9-]{0,98}$/.test(header.name) ||
      /[\r\n]/.test(header.value) ||
      Buffer.byteLength(header.value) > 998
    )
      throw new TypeError('Invalid message header');
    parts.push(['h:' + header.name, header.value]);
  }
  const boundary = randomBytes(30).toString('hex');
  const rows = parts.map(
    ([name, value]) => `--${boundary}\r\nContent-Disposition: form-data; name="${name}"\r\n\r\n${value}\r\n`,
  );
  return {
    body: Buffer.from(rows.join('') + `--${boundary}--\r\n`),
    contentType: 'multipart/form-data; boundary=' + boundary,
  };
}

function responseFields(body: Uint8Array): Array<[string, string]> {
  const text = Buffer.from(body).toString('utf8');
  const errors: ParseError[] = [];
  const root = parseTree(text, errors, { disallowComments: true });
  if (errors.length || root?.type !== 'object') throw new TypeError('Invalid Mailgun response');
  return (root.children ?? []).map((property) => {
    const [key, value] = property.children ?? [];
    if (!key || typeof key.value !== 'string' || !value) throw new TypeError('Invalid Mailgun response');
    return [key.value, text.slice(value.offset, value.offset + value.length)];
  });
}

function confirmedId(body: Uint8Array): string {
  let id = '';
  for (const [name, value] of responseFields(body)) {
    if (name.toLowerCase() !== 'id' || value === 'null') continue;
    if (!value.startsWith('"')) throw new TypeError('Invalid Mailgun message ID');
    id = JSON.parse(value) as string;
  }
  if (
    Buffer.byteLength(id) < 3 ||
    Buffer.byteLength(id) > 255 ||
    !id.startsWith('<') ||
    !id.endsWith('>') ||
    /[\r\n]/.test(id)
  )
    throw new TypeError('Missing Mailgun message ID');
  return id;
}

function definiteRefusal(status: number, body: Uint8Array): boolean {
  if (![400, 401, 403, 404, 411, 413, 414, 415, 422].includes(status)) return false;
  let fields: Map<string, string>;
  try {
    fields = new Map(responseFields(body));
  } catch {
    return false;
  }
  if (['success', 'accepted'].some((k) => fields.get(k) === 'true')) return false;
  if (['id', 'content', 'data'].some((k) => ![undefined, 'null', '{}'].includes(fields.get(k)))) return false;
  return ['error', 'errors', 'message'].some(
    (k) => ![undefined, 'null', '""', '[]', '{}'].includes(fields.get(k)),
  );
}

function failure(kind: Failure['kind'], message: string): Failure {
  return { kind, message, provider: 'mailgun', operation: 'sendMessage' };
}
const checkpointUnavailable = () =>
  newMutationRetry<SentMessage>(failure('AVAILABILITY', 'Send checkpoint unavailable'));

/** Queue one message through a verified Mailgun domain with bounded resend. */
export class SendMessageOperation implements Mutation<SendMessageInput, SentMessage> {
  /** Bind the call-time credential resolver and bounded HTTP sender. */
  constructor(
    private readonly prepare: PrepareRequest,
    private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>,
  ) {}
  /** Return the generated send contract. */
  definition() {
    return SendMessageDefinition;
  }
  /** Correlate Dex attempts by call ID. Mailgun does not deduplicate this value. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Dispatch a validated message, recording a confirmed ID before selecting the sent branch. */
  async invoke(call: Call, input: SendMessageInput): Promise<SendAttempt> {
    const empty = { id: '' };
    let encoded: ReturnType<typeof encodeMessage>;
    try {
      encoded = encodeMessage(input);
    } catch {
      return newMutationBranch('defect', empty, {}, failure('VALIDATION', 'Invalid message'));
    }
    const cap = call.maxSendsOverride ?? SendMessageDefinition.maxSends ?? 3;
    let fence: Fence;
    try {
      fence = new Fence(call, SendMessageDefinition.stepDefaults.executeMethodTimeoutMs ?? 30000, {
        maxSends: cap,
      });
    } catch {
      return newMutationBranch('defect', empty, {}, failure('LOCAL_DEFECT', 'Invalid dispatch checkpoint'));
    }
    const decision = fence.decide();
    if (decision.kind === 'failClosed' || decision.priorSendUpperBound === undefined)
      return newMutationRetry(failure('TRANSPORT', 'Send checkpoint cannot be trusted'));
    const receipt = { callId: call.id, provider: 'mailgun' };
    const saved = decision.marker?.providerId;
    if (saved) return newMutationBranch('sent', { id: saved }, { ...receipt, providerObjectId: saved });
    if (decision.kind === 'readBackRequired')
      return newMutationUncertain(empty, failure('TRANSPORT', 'Message may already be queued'), receipt);
    const prior = decision.priorSendUpperBound;
    let exchange: Exchange;
    try {
      exchange = await fence.dispatch((signal) => this.dispatch(call, input.domainName, encoded, signal));
    } catch {
      return checkpointUnavailable();
    }
    if ('error' in exchange && exchange.error === 'notSent') {
      try {
        await fence.recordCanResend();
      } catch {
        return checkpointUnavailable();
      }
      return newMutationRetry(failure('TRANSPORT', 'Mailgun send did not reach the provider'));
    }
    if ('error' in exchange && exchange.error === 'credential') {
      const problem = failure('AUTHENTICATION', 'Mailgun credentials unavailable');
      return prior
        ? newMutationUncertain(empty, problem, receipt)
        : newMutationBranch('defect', empty, receipt, problem);
    }
    const response = 'response' in exchange ? exchange.response : undefined;
    const status = response?.status ?? 0;
    const retryAfter = Object.entries(response?.headers ?? {}).find(
      ([k]) => k.toLowerCase() === 'retry-after',
    )?.[1];
    let delay = parseRetryAfter(Array.isArray(retryAfter) ? (retryAfter[0] ?? '') : (retryAfter ?? ''));
    if (status === 429 || status === 503) {
      try {
        await fence.recordCanResend();
      } catch {
        return checkpointUnavailable();
      }
      return newMutationRetry(
        failure(status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Send temporarily refused'),
        delay,
      );
    }
    if ('oversized' in exchange && exchange.oversized)
      return newMutationRetry(failure('RESPONSE_TOO_LARGE', 'Send response exceeded the limit'));
    let problem = failure('TRANSPORT', 'Message delivery unconfirmed');
    if (response && (status === 200 || status === 202)) {
      let id: string | undefined;
      try {
        id = confirmedId(response.body);
      } catch {
        problem = failure('PROTOCOL', 'Unconfirmed message ID');
        delay = 0;
      }
      if (id) {
        try {
          await fence.recordProviderId(id);
        } catch {
          return checkpointUnavailable();
        }
        return newMutationBranch('sent', { id }, { ...receipt, providerObjectId: id });
      }
    } else if (response && definiteRefusal(status, response.body)) {
      problem = failure('PROVIDER_REJECTION', 'Mailgun rejected the message');
      if (prior) return newMutationUncertain(empty, problem, receipt);
      try {
        await fence.recordCanResend();
      } catch {
        return checkpointUnavailable();
      }
      return newMutationBranch('providerRejected', empty, receipt, problem);
    }
    return prior + 1 < cap ? newMutationRetry(problem, delay) : newMutationUncertain(empty, problem, receipt);
  }

  private async dispatch(
    call: Call,
    domain: string,
    encoded: ReturnType<typeof encodeMessage>,
    signal: AbortSignal,
  ): Promise<Exchange> {
    let request: ProviderRequest;
    try {
      request = await this.prepare(call, '/v3/' + domain + '/messages', signal);
    } catch {
      return { error: 'credential' };
    }
    try {
      const response = await this.send({
        ...request,
        method: 'POST',
        headers: { ...request.headers, 'Content-Type': encoded.contentType },
        body: encoded.body,
      });
      return { response, oversized: response.body.length > (request.maxResponseBytes ?? Infinity) };
    } catch (error) {
      if (error instanceof BodyTooLargeError)
        return {
          response: { status: error.status ?? 0, headers: error.headers ?? {}, body: new Uint8Array() },
          oversized: true,
        };
      if (error instanceof ProviderTransportError && (error.status === 429 || error.status === 503)) {
        return {
          response: { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() },
          oversized: false,
        };
      }
      return {
        error: error instanceof ProviderTransportError && error.isProvablyNotSent ? 'notSent' : 'transport',
      };
    }
  }
}
