// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHmac } from 'node:crypto';
import { once } from 'node:events';
import { readFileSync } from 'node:fs';
import { createServer } from 'node:http';
import {
  SecretString,
  TriggerDeliveryAbortedError,
  newTriggerContext,
  type TriggerEvent,
} from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import {
  BitbucketClient,
  newConnection,
  newRepositoryEventReceivedTrigger,
  repositoryEventReceivedWebhookHandler,
  RepositoryEventKeys,
  RepositoryEventReceivedTriggerConfigurationSchema,
  type RepositoryEvent,
} from '../src/index.js';

interface ProjectionCase {
  name: string;
  key: string;
  uuid: string;
  body: string;
  decision: 'malformed' | 'accepted' | 'ignored';
  eventId?: string;
  payload?: unknown;
}
function exactJSON(text: string): unknown {
  return JSON.parse(text, (_key, value: unknown, context?: { source?: string }) =>
    typeof value === 'number' ? { decimal: context?.source } : value,
  );
}
const cases = exactJSON(
  readFileSync(new URL('../../go/testdata/repository_event_projection.json', import.meta.url), 'utf8'),
) as ProjectionCase[];
const secret = 'bitbucket-test-signature';
const received = new Date('2026-01-02T03:04:05Z');

it('verifies raw bodies and matches Go decisions and exact payloads across repository and workspace events', async () => {
  const reference = { provider: 'bitbucket', name: 'bitbucket' };
  const provider = new BitbucketClient(
    { maxResponseBytes: 4096 },
    { resolve: async () => ({ accessToken: new SecretString('inert-api-token') }) },
    { webhookSecret: new SecretString(secret), now: () => received },
  );
  const connection = newConnection(provider, reference);
  const endpoint = repositoryEventReceivedWebhookHandler(connection);
  expect(repositoryEventReceivedWebhookHandler(connection)).toBe(endpoint);
  const server = createServer((req, res) => {
    void endpoint.serveHTTP(req, res);
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('missing HTTP port');
  const url = 'http://127.0.0.1:' + address.port;
  async function post(c: ProjectionCase, key = secret) {
    const digest = createHmac('sha256', key).update(c.body).digest('hex');
    const reply = await fetch(url, {
      method: 'POST',
      headers: { 'X-Hub-Signature': 'sha256=' + digest, 'X-Event-Key': c.key, 'X-Request-UUID': c.uuid },
      body: c.body,
    });
    await reply.text();
    return reply.status;
  }
  const stop = new AbortController();
  const events: TriggerEvent<RepositoryEvent>[] = [];
  const running = newRepositoryEventReceivedTrigger({
    connection,
    connectionName: 'bitbucket',
    bindingName: 'all',
    configuration: {},
    target: {
      handleTrigger: async (_, event) => {
        events.push(event);
      },
    },
  }).run(newTriggerContext(stop.signal));
  const forks: string[] = [];
  const filtered = newRepositoryEventReceivedTrigger({
    connection,
    connectionName: 'bitbucket',
    bindingName: 'forks',
    configuration: { eventKeys: ['repo:fork'] },
    target: {
      handleTrigger: async (_, event) => {
        forks.push(event.id);
      },
    },
  }).run(newTriggerContext(stop.signal));
  try {
    await expect.poll(() => endpoint.runningSourceCount()).toBe(2);
    expect(await post({ ...cases[0]!, body: 'x'.repeat(4097) })).toBe(413);
    expect(await post(cases[0]!, 'incorrect')).toBe(400);
    for (const c of cases) {
      const before = events.length;
      expect(await post(c), c.name).toBe(c.decision === 'malformed' ? 400 : 200);
      expect(events.length, c.name).toBe(before + (c.decision === 'accepted' ? 1 : 0));
      if (c.decision === 'accepted') {
        const event = events[before]!;
        expect(event.id, c.name).toBe(c.eventId);
        expect(event.occurredAt).toEqual(received);
        expect(exactJSON(JSON.stringify(event.payload)), c.name).toEqual(c.payload);
      }
    }
    expect(forks).toEqual(
      cases.filter((c) => c.key === 'repo:fork' && c.decision === 'accepted').map((c) => c.eventId),
    );
  } finally {
    stop.abort();
    await Promise.all(
      [running, filtered].map((result) => expect(result).rejects.toBeInstanceOf(TriggerDeliveryAbortedError)),
    );
    await new Promise<void>((resolve, reject) =>
      server.close((error) => (error ? reject(error) : resolve())),
    );
  }
});

it('validates the event key filter without narrowing an empty selection', () => {
  expect(RepositoryEventReceivedTriggerConfigurationSchema.parse({})).toEqual({});
  expect(RepositoryEventReceivedTriggerConfigurationSchema.parse({ eventKeys: RepositoryEventKeys })).toEqual(
    { eventKeys: RepositoryEventKeys },
  );
  for (const eventKeys of [['repo:fork', 'repo:fork'], ['unsupported']])
    expect(() => RepositoryEventReceivedTriggerConfigurationSchema.parse({ eventKeys })).toThrow();
});
