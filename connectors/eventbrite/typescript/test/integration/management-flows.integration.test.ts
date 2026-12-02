// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, loadScenarios, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';
import * as eventbrite from '../../src/index.js';
import { ConnectionName } from '../../examples/organization-inspection/flow.js';
import * as flows from '../../examples/organization-inspection/operations.js';

it('runs Eventbrite operations through Dex and limits creation dispatches', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/eventbrite/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture, { exactIntegerInputs: true }).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'eventbrite', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, {
    privateToken: new SecretString('test-token'),
  }]]);
  const provider = new eventbrite.EventbriteClient({
    baseUrl: 'http://127.0.0.1:8848/v3',
  }, credentials, { send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)) });
  const connection = eventbrite.newConnection(provider, reference);
  const getEvent = new flows.GetEventFlow(connection);
  const publishEvent = new flows.PublishEventFlow(connection);
  const createEvent = new flows.CreateEventFlow(connection);
  const copyEvent = new flows.CopyEventFlow(connection);
  const updateEvent = new flows.UpdateEventFlow(connection);
  const unpublishEvent = new flows.UnpublishEventFlow(connection);
  const cancelEvent = new flows.CancelEventFlow(connection);
  const deleteEvent = new flows.DeleteEventFlow(connection);
  const listAttendeesByEvent = new flows.ListAttendeesByEventFlow(connection);
  const listAttendeesByOrganization = new flows.ListAttendeesByOrganizationFlow(connection);
  const getOrder = new flows.GetOrderFlow(connection);
  const listOrdersByEvent = new flows.ListOrdersByEventFlow(connection);
  const listOrdersByOrganization = new flows.ListOrdersByOrganizationFlow(connection);
  const getTicketClass = new flows.GetTicketClassFlow(connection);
  const listTicketClasses = new flows.ListTicketClassesFlow(connection);
  const updateTicketClass = new flows.UpdateTicketClassFlow(connection);
  const createTicketClass = new flows.CreateTicketClassFlow(connection);
  const registry = new Registry([
    getEvent,
    publishEvent,
    createEvent,
    copyEvent,
    updateEvent,
    unpublishEvent,
    cancelEvent,
    deleteEvent,
    listAttendeesByEvent,
    listAttendeesByOrganization,
    getOrder,
    listOrdersByEvent,
    listOrdersByOrganization,
    getTicketClass,
    listTicketClasses,
    updateTicketClass,
    createTicketClass,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-eventbrite-management-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(client, getEvent, eventbrite.GetEventInputSchema.parse, byName.get('getEvent-success')!);
    await verify(client, publishEvent, eventbrite.PublishEventInputSchema.parse, byName.get('publishEvent-success')!);
    await verify(client, createEvent, eventbrite.CreateEventInputSchema.parse, byName.get('createEvent-success')!);
    await verify(client, copyEvent, eventbrite.CopyEventInputSchema.parse, byName.get('copyEvent-success')!);
    await verify(client, updateEvent, eventbrite.UpdateEventInputSchema.parse, byName.get('updateEvent-success')!);
    await verify(client, unpublishEvent, eventbrite.UnpublishEventInputSchema.parse, byName.get('unpublishEvent-success')!);
    await verify(client, cancelEvent, eventbrite.CancelEventInputSchema.parse, byName.get('cancelEvent-success')!);
    await verify(client, deleteEvent, eventbrite.DeleteEventInputSchema.parse, byName.get('deleteEvent-success')!);
    await verify(client, listAttendeesByEvent, eventbrite.ListAttendeesByEventInputSchema.parse, byName.get('listAttendeesByEvent-success')!);
    await verify(client, listAttendeesByOrganization, eventbrite.ListAttendeesByOrganizationInputSchema.parse, byName.get('listAttendeesByOrganization-success')!);
    await verify(client, getOrder, eventbrite.GetOrderInputSchema.parse, byName.get('getOrder-success')!);
    await verify(client, listOrdersByEvent, eventbrite.ListOrdersByEventInputSchema.parse, byName.get('listOrdersByEvent-success')!);
    await verify(client, listOrdersByOrganization, eventbrite.ListOrdersByOrganizationInputSchema.parse, byName.get('listOrdersByOrganization-success')!);
    await verify(client, getTicketClass, eventbrite.GetTicketClassInputSchema.parse, byName.get('getTicketClass-success')!);
    await verify(client, listTicketClasses, eventbrite.ListTicketClassesInputSchema.parse, byName.get('listTicketClasses-success')!);
    await verify(client, updateTicketClass, eventbrite.UpdateTicketClassInputSchema.parse, byName.get('updateTicketClass-success')!);
    await verify(client, createTicketClass, eventbrite.CreateTicketClassInputSchema.parse, byName.get('createTicketClass-success')!);

    await verify(client, listOrdersByOrganization, eventbrite.ListOrdersByOrganizationInputSchema.parse,
      byName.get('listOrdersByOrganization-exact-int64')!);
    await verify(client, createTicketClass, eventbrite.CreateTicketClassInputSchema.parse,
      byName.get('createTicketClass-exact-int64')!);

    const publication = byName.get('publishEvent-success')!;
    const ambiguous = byName.get('publishEvent-postServerUnavailable')!.exchanges.at(-1)!;
    const alreadyLive = byName.get('publishEvent-alreadyLive')!.exchanges[0]!;
    await verify(client, publishEvent, eventbrite.PublishEventInputSchema.parse, {
      ...publication, name: 'publishEvent-recovered',
      exchanges: [publication.exchanges[0]!, ambiguous, alreadyLive],
      expected: { ...publication.expected, requestCount: 3 },
    });

    await verifyUncertain(client, createTicketClass, eventbrite.CreateTicketClassInputSchema.parse,
      byName.get('createTicketClass-sendCap')!);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '/v3');
    const id = `eventbrite-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    const expected = scenario.recordedOutputJSON
      ? eventbrite.parseExactIntegerJSON(scenario.recordedOutputJSON) : scenario.expected.output;
    expect(result.singleOutput(eventbrite.exactIntegerJSONCodec<unknown>())).toEqual(expected);
  }

  async function verifyUncertain<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input,
    scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '/v3');
    const id = `eventbrite-uncertain-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status).toBe('failed');
    expect(result.errorMessage).toMatch(/uncertain/i);
  }
}, 120_000);
