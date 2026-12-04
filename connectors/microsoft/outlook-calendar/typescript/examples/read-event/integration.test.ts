// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
import { readFileSync } from "node:fs";
import { mkdtemp, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { randomUUID } from "node:crypto";
import { afterAll, beforeAll, expect, it } from "vitest";
import {
  Client as DexClient,
  Registry,
  Worker,
  openBlobCache,
  type BlobCache,
  type Flow,
} from "@superdurable/dex";
import {
  SecretString,
  StaticCredentialProvider,
} from "@superdurable/connectors-sdk";
import { Client, newConnection, ListCalendarsInputSchema, GetCalendarInputSchema, CreateCalendarInputSchema, UpdateCalendarInputSchema, DeleteCalendarInputSchema, DeleteEventInputSchema } from "../../src/index.js";
import { ConnectionName, ReadEventFlow } from "./flow.js";
import {
  ListCalendarsFlow,
  GetCalendarFlow,
  CreateCalendarFlow,
  UpdateCalendarFlow,
  DeleteCalendarFlow,
  DeleteEventFlow,
} from "./operations.js";
const connectionReference = { provider: "microsoft", name: ConnectionName };
const credential = {
  authMethodId: "microsoft-oauth",
  clientId: "fixture-client",
  clientSecret: new SecretString("fixture-secret"),
  accessToken: new SecretString("fixture-token"),
  refreshToken: new SecretString("fixture-refresh"),
};
const provider = new Client(
  {},
  new StaticCredentialProvider([[connectionReference, credential]]),
  {
    refreshDriver: {
      refreshRequired: () => false,
      refresh: async () => {
        throw new Error("unexpected refresh");
      },
    },
    baseURL: "http://127.0.0.1:40723/v1.0",
    transport: async (request) => {
      const id = request.url.includes("/missing") ? "" : "event-1";
      return id
        ? {
            status: 200,
            headers: {},
            body: Buffer.from(
              JSON.stringify({
                id,
                subject: "Meeting",
                start: { dateTime: "2026-02-24T17:00:00", timeZone: "UTC" },
                end: { dateTime: "2026-02-24T18:00:00", timeZone: "UTC" },
              }),
            ),
          }
        : { status: 404, headers: {}, body: new Uint8Array() };
    },
  },
);
const flow = new ReadEventFlow(newConnection(provider, connectionReference));
const registry = new Registry([flow]);
const dexServerAddress = process.env.DEX_FLOW_SERVICE_ADDRESS ?? "127.0.0.1:40722";
let directory: string;
let cache: BlobCache;
let dexClient: DexClient;
let worker: Worker;
beforeAll(async () => {
  directory = await mkdtemp(join(tmpdir(), "outlook-dex-test-"));
  cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  worker = new Worker(registry, cache, { serverAddress: dexServerAddress });
  dexClient = new DexClient(registry, cache, {
    serverAddress: dexServerAddress,
  });
  await worker.start();
  await worker.waitPullRegistered({ timeoutMs: 15_000 });
}, 30_000);
afterAll(async () => {
  if (dexClient) await dexClient.close();
  if (worker) await worker.close();
  if (cache) cache.close();
  if (directory) await rm(directory, { recursive: true, force: true });
});
it("reads a provider event through Dex", async () => {
  const id = `outlook-read-${randomUUID()}`;
  await dexClient.startFlow(flow, id, {
    eventId: "event-1",
    timeZone: "America/Los_Angeles",
  });
  const result = await dexClient.waitForFlow(id, 20_000);
  expect(result.status).toBe("completed");
  expect(result.singleOutput()).toMatchObject({
    branch: "found",
    value: { id: "event-1", subject: "Meeting" },
  });
}, 30_000);
it("fails when the optional notFound branch is unwired", async () => {
  const id = `outlook-missing-${randomUUID()}`;
  await dexClient.startFlow(flow, id, { eventId: "missing" });
  const result = await dexClient.waitForFlow(id, 20_000);
  expect(result.status).toBe("failed");
}, 30_000);

interface ResourceScenario {
  name: string;
  operation: string;
  input: unknown;
  exchanges: {
    path: string;
    query?: Record<string, string[]>;
    body: string;
    method: string;
    status: number;
    requestBody?: unknown;
  }[];
  expected: { output: unknown };
}

it('runs all OutlookCalendar operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../../conformance/connectors/microsoft/outlook-calendar/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const operations = new Set(['listCalendars', 'getCalendar', 'createCalendar', 'updateCalendar', 'deleteCalendar', 'deleteEvent']);
  const cases = new Map(scenarios.filter(scenario =>
    operations.has(scenario.operation) && scenario.name === scenario.operation + '-success',
  ).map(scenario => [
    'OutlookCalendar' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  let createRequests = 0;
  const provider = new Client({}, new StaticCredentialProvider([[connectionReference, credential]]), {
    baseURL: "http://127.0.0.1:12345/v1.0",
    refreshDriver: {
      refreshRequired: () => false,
      refresh: async () => { throw new Error("unexpected refresh"); },
    },
    transport: async request => {
      expect(request.headers?.Authorization).toBe('Bearer fixture-token');
      const url = new URL(request.url);
      const body = request.body ? JSON.parse(Buffer.from(request.body).toString()) as unknown : undefined;
      const response = replies.get(`${request.method} ${url.pathname.slice('/v1.0'.length)}`);
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      expect(body).toEqual(response.requestBody);
      expect(request.headers?.['Content-Type']).toBe(body ? 'application/json' : undefined);
      if (request.method === 'POST' && url.pathname.endsWith('/calendars') && ++createRequests === 1)
        return { status: 503, headers: {}, body: new Uint8Array() };
      return { status: response.status, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'microsoft', name: ConnectionName });
  const listCalendars = new ListCalendarsFlow(connection);
  const getCalendar = new GetCalendarFlow(connection);
  const createCalendar = new CreateCalendarFlow(connection);
  const updateCalendar = new UpdateCalendarFlow(connection);
  const deleteCalendar = new DeleteCalendarFlow(connection);
  const deleteEvent = new DeleteEventFlow(connection);
  const registry = new Registry([
    listCalendars,
    getCalendar,
    createCalendar,
    updateCalendar,
    deleteCalendar,
    deleteEvent,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-outlook-calendar-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new DexClient(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, listCalendars, ListCalendarsInputSchema.parse, cases);
    await verifyResourceFlow(client, getCalendar, GetCalendarInputSchema.parse, cases);
    await verifyResourceFlow(client, createCalendar, CreateCalendarInputSchema.parse, cases);
    await verifyResourceFlow(client, updateCalendar, UpdateCalendarInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteCalendar, DeleteCalendarInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteEvent, DeleteEventInputSchema.parse, cases);
    expect(createRequests).toBe(2);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyResourceFlow<Input>(
  client: DexClient, flow: Flow<Input>, parse: (input: unknown) => Input, cases: Map<string, ResourceScenario>,
): Promise<void> {
  const scenario = cases.get(flow.getFlowType());
  if (!scenario) throw new Error('no Go fixture for ' + flow.getFlowType());
  const flowId = 'outlook-calendar-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
