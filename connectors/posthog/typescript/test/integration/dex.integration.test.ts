// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { expect, it } from 'vitest';
import { SecretString } from '@superdurable/connectors-sdk';
import { Mock } from '../../src/mock.js';
import { newConnection, PostHogClient, type CapturedEvent, type InsightsPage } from '../../src/index.js';
import { ConnectionName, EventCaptureFlow } from '../../examples/provider-operations/event-capture-flow.js';
import { InsightListFlow } from '../../examples/provider-operations/insight-list-flow.js';
import { ProfileActivityFlow } from '../../examples/provider-operations/profile-activity-flow.js';

it('executes PostHog Flows and retries with a stable event UUID through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const directory = await mkdtemp(join(tmpdir(), 'dex-posthog-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const mock = new Mock(ConnectionName);
  const eventFlow = new EventCaptureFlow(mock.connection());
  const insightFlow = new InsightListFlow(mock.connection());
  const events: { event: string; uuid: string; timestamp: string; properties: unknown }[] = [];
  const provider = new PostHogClient({}, { resolve: async () => ({ projectToken: new SecretString('phc_synthetic') }) }, {
    async send(request) {
      expect(request.method).toBe('POST');
      expect(new URL(request.url).pathname).toBe('/i/v0/e/');
      const document = JSON.parse(Buffer.from(request.body ?? []).toString('utf8')) as {
        token: string; event: string; uuid: string; distinct_id: string; timestamp: string; properties: unknown;
      };
      expect(document.token).toBe('phc_synthetic');
      expect(document.distinct_id).toBe('test-person');
      events.push({ event: document.event, uuid: document.uuid, timestamp: document.timestamp, properties: document.properties });
      return { status: events.length === 2 ? 503 : 200, headers: {}, body: Buffer.from('{"status":"Ok"}') };
    },
  });
  const activity = new ProfileActivityFlow(newConnection(provider, { provider: 'posthog', name: ConnectionName }));
  const registry = new Registry([eventFlow, insightFlow, activity]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const eventFlowId = `posthog-typescript-event-${randomUUID()}`;
    await client.startFlow(eventFlow, eventFlowId, {
      event: 'Signed Up', distinctId: 'member-1', timestamp: '2026-10-29T00:00:00Z',
    });
    const event = await client.waitForFlow(eventFlowId, 60_000);
    expect(event.status, event.errorMessage).toBe('completed');
    expect(event.singleOutput<CapturedEvent>()).toMatchObject({ accepted: true });
    expect(mock.captureEvent().calls()).toHaveLength(1);

    const insightFlowId = `posthog-typescript-insights-${randomUUID()}`;
    await client.startFlow(insightFlow, insightFlowId, { projectId: 42, offset: 0, limit: 20 });
    const insights = await client.waitForFlow(insightFlowId, 60_000);
    expect(insights.status, insights.errorMessage).toBe('completed');
    expect(insights.singleOutput<InsightsPage>()).toMatchObject({ insights: [{ id: 42 }] });
    expect(mock.listInsights().calls()).toHaveLength(1);

    const activityId = `posthog-typescript-activity-${randomUUID()}`;
    await client.startFlow(activity, activityId, {
      distinctId: 'test-person', alias: 'test-alias', timestamp: '2026-10-29T01:00:00.123456789+01:00',
      plan: 'trial', pageUrl: 'https://example.com/start', screenName: 'Welcome',
    });
    const completed = await client.waitForFlow(activityId, 60_000);
    expect(completed.status, completed.errorMessage).toBe('completed');
    expect(events.map(event => event.event)).toEqual(['$create_alias', '$identify', '$identify', '$pageview', '$screen']);
    expect(events.map(event => event.properties)).toEqual([
      { alias: 'test-alias' }, { $set: { plan: 'trial' } }, { $set: { plan: 'trial' } },
      { $current_url: 'https://example.com/start' }, { $screen_name: 'Welcome' },
    ]);
    expect(new Set(events.map(event => event.timestamp))).toEqual(new Set(['2026-10-29T00:00:00.123456789Z']));
    expect(events[1]?.uuid).toBe(events[2]?.uuid);
    expect(new Set(events.map(event => event.uuid)).size).toBe(4);
    expect(completed.singleOutput<CapturedEvent>()).toEqual({ accepted: true, eventId: events.at(-1)?.uuid });
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);
