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
import { answerRecordedRequest, ExchangeRecorder, loadScenarios, type Scenario } from '../../../../../../conformance/runners/typescript/connector_scenarios.js';
import * as zendesk from '../../src/index.js';
import { ConnectionName } from '../../examples/customer-issue/flow.js';
import * as flows from '../../examples/customer-issue/operations.js';

it('runs Zendesk Support operations through Dex and limits creation dispatches', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../../conformance/connectors/zendesk/support/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture, { exactIntegerInputs: true }).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'zendesk', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { email: 'agent@acme.example.com', apiToken: new SecretString('zendeskTestToken0123456789abcdef') }]]);
  const provider = new zendesk.ZendeskClient({ subdomain: 'acme' }, credentials, {
    apiBaseURL: 'http://127.0.0.1:8848/api/v2',
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = zendesk.newConnection(provider, reference);
  const listTickets = new flows.ListTicketsFlow(connection);
  const deleteTicket = new flows.DeleteTicketFlow(connection);
  const recoverSuspendedTicket = new flows.RecoverSuspendedTicketFlow(connection);
  const listTicketFields = new flows.ListTicketFieldsFlow(connection);
  const getTicketField = new flows.GetTicketFieldFlow(connection);
  const listUsers = new flows.ListUsersFlow(connection);
  const getUser = new flows.GetUserFlow(connection);
  const searchUsers = new flows.SearchUsersFlow(connection);
  const createUser = new flows.CreateUserFlow(connection);
  const updateUser = new flows.UpdateUserFlow(connection);
  const deleteUser = new flows.DeleteUserFlow(connection);
  const listOrganizations = new flows.ListOrganizationsFlow(connection);
  const countOrganizations = new flows.CountOrganizationsFlow(connection);
  const getOrganization = new flows.GetOrganizationFlow(connection);
  const getOrganizationRelated = new flows.GetOrganizationRelatedFlow(connection);
  const listUserOrganizations = new flows.ListUserOrganizationsFlow(connection);
  const getUserRelated = new flows.GetUserRelatedFlow(connection);
  const createOrganization = new flows.CreateOrganizationFlow(connection);
  const updateOrganization = new flows.UpdateOrganizationFlow(connection);
  const deleteOrganization = new flows.DeleteOrganizationFlow(connection);
  const registry = new Registry([
    listTickets,
    deleteTicket,
    recoverSuspendedTicket,
    listTicketFields,
    getTicketField,
    listUsers,
    getUser,
    searchUsers,
    createUser,
    updateUser,
    deleteUser,
    listOrganizations,
    countOrganizations,
    getOrganization,
    getOrganizationRelated,
    listUserOrganizations,
    getUserRelated,
    createOrganization,
    updateOrganization,
    deleteOrganization,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-zendesk-management-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(client, listTickets, zendesk.ListTicketsInputSchema.parse, byName.get('listTickets-success')!);
    await verify(client, deleteTicket, zendesk.DeleteTicketInputSchema.parse, byName.get('deleteTicket-success')!);
    await verify(client, recoverSuspendedTicket, zendesk.RecoverSuspendedTicketInputSchema.parse, byName.get('recoverSuspendedTicket-success')!);
    await verify(client, listTicketFields, zendesk.ListTicketFieldsInputSchema.parse, byName.get('listTicketFields-success')!);
    await verify(client, getTicketField, zendesk.GetTicketFieldInputSchema.parse, byName.get('getTicketField-success')!);
    await verify(client, listUsers, zendesk.ListUsersInputSchema.parse, byName.get('listUsers-success')!);
    await verify(client, getUser, zendesk.GetUserInputSchema.parse, byName.get('getUser-success')!);
    await verify(client, searchUsers, zendesk.SearchUsersInputSchema.parse, byName.get('searchUsers-success')!);
    await verify(client, createUser, zendesk.CreateUserInputSchema.parse, byName.get('createUser-success')!);
    await verify(client, updateUser, zendesk.UpdateUserInputSchema.parse, byName.get('updateUser-success')!);
    await verify(client, deleteUser, zendesk.DeleteUserInputSchema.parse, byName.get('deleteUser-success')!);
    await verify(client, listOrganizations, zendesk.ListOrganizationsInputSchema.parse, byName.get('listOrganizations-success')!);
    await verify(client, countOrganizations, zendesk.CountOrganizationsInputSchema.parse, byName.get('countOrganizations-success')!);
    await verify(client, getOrganization, zendesk.GetOrganizationInputSchema.parse, byName.get('getOrganization-success')!);
    await verify(client, getOrganizationRelated, zendesk.GetOrganizationRelatedInputSchema.parse, byName.get('getOrganizationRelated-success')!);
    await verify(client, listUserOrganizations, zendesk.ListUserOrganizationsInputSchema.parse, byName.get('listUserOrganizations-success')!);
    await verify(client, getUserRelated, zendesk.GetUserRelatedInputSchema.parse, byName.get('getUserRelated-success')!);
    await verify(client, createOrganization, zendesk.CreateOrganizationInputSchema.parse, byName.get('createOrganization-success')!);
    await verify(client, updateOrganization, zendesk.UpdateOrganizationInputSchema.parse, byName.get('updateOrganization-success')!);
    await verify(client, deleteOrganization, zendesk.DeleteOrganizationInputSchema.parse, byName.get('deleteOrganization-success')!);

    await verify(client, getUser, zendesk.GetUserInputSchema.parse,
      byName.get('getUser-exact-int64')!);
    await verify(client, listTickets, zendesk.ListTicketsInputSchema.parse,
      byName.get('listTickets-exact-int64')!);
    await verify(client, updateUser, zendesk.UpdateUserInputSchema.parse, byName.get('updateUser-clear-tags')!);
    await verify(client, updateOrganization, zendesk.UpdateOrganizationInputSchema.parse,
      byName.get('updateOrganization-clear-domains-and-tags')!);

    const created = byName.get('createUser-success')!;
    const unavailable = byName.get('createUser-service-unavailable')!.exchanges[0]!;
    await verify(client, createUser, zendesk.CreateUserInputSchema.parse, {
      ...created, name: 'createUser-retried',
      exchanges: [{ ...unavailable, status: 503 }, ...created.exchanges],
      expected: { ...created.expected, requestCount: 2 },
    });
    const uncertain = byName.get('createUser-uncertain-cap')!;
    const ambiguous = byName.get('createUser-server-error')!.exchanges[0]!;
    await verifyUncertain(client, createUser, zendesk.CreateUserInputSchema.parse, {
      ...uncertain, exchanges: [ambiguous, ambiguous, ambiguous],
      expected: { ...uncertain.expected, requestCount: 3 },
    });
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '/api/v2');
    const id = `zendesk-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    const expected = scenario.recordedOutputJSON
      ? zendesk.parseExactIntegerJSON(scenario.recordedOutputJSON) : scenario.expected.output;
    expect(result.singleOutput(zendesk.exactIntegerJSONCodec<unknown>())).toEqual(expected);
  }

  async function verifyUncertain<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input,
    scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '/api/v2');
    const id = `zendesk-uncertain-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status).toBe('failed');
    expect(result.errorMessage).toMatch(/uncertain/i);
  }
}, 120_000);
