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
import * as marketo from '../../src/index.js';
import { ConnectionName } from '../../examples/lead-inspection/flow.js';
import * as flows from '../../examples/lead-inspection/operations.js';

it('runs Marketo operations through Dex and limits creation dispatches', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../../conformance/connectors/adobe/marketo/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'adobe', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, {
    clientId: 'sample-client-id', clientSecret: new SecretString('sample-client-secret'),
    accessToken: new SecretString('sample-access-token'),
  }]]);
  const provider = new marketo.MarketoClient({
    restEndpoint: 'https://123-ABC-456.mktorest.com/rest',
    tokenEndpoint: 'https://123-ABC-456.mktorest.com/identity/oauth/token',
  }, credentials, { send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)) });
  const connection = marketo.newConnection(provider, reference);
  const getOpportunityByExternalID = new flows.GetOpportunityByExternalIDFlow(connection);
  const createOpportunity = new flows.CreateOpportunityFlow(connection);
  const upsertOpportunity = new flows.UpsertOpportunityFlow(connection);
  const deleteOpportunity = new flows.DeleteOpportunityFlow(connection);
  const getCompanyByExternalID = new flows.GetCompanyByExternalIDFlow(connection);
  const createCompany = new flows.CreateCompanyFlow(connection);
  const upsertCompany = new flows.UpsertCompanyFlow(connection);
  const deleteCompany = new flows.DeleteCompanyFlow(connection);
  const getActivityPagingToken = new flows.GetActivityPagingTokenFlow(connection);
  const listActivityTypes = new flows.ListActivityTypesFlow(connection);
  const listActivities = new flows.ListActivitiesFlow(connection);
  const createLead = new flows.CreateLeadFlow(connection);
  const upsertLeadByEmail = new flows.UpsertLeadByEmailFlow(connection);
  const findLeadsByEmail = new flows.FindLeadsByEmailFlow(connection);
  const updateLead = new flows.UpdateLeadFlow(connection);
  const registry = new Registry([
    getOpportunityByExternalID,
    createOpportunity,
    upsertOpportunity,
    deleteOpportunity,
    getCompanyByExternalID,
    createCompany,
    upsertCompany,
    deleteCompany,
    getActivityPagingToken,
    listActivityTypes,
    listActivities,
    createLead,
    upsertLeadByEmail,
    findLeadsByEmail,
    updateLead,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-marketo-management-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(client, getOpportunityByExternalID, marketo.GetOpportunityByExternalIDInputSchema.parse, byName.get('getOpportunityByExternalID-found')!);
    await verify(client, createOpportunity, marketo.CreateOpportunityInputSchema.parse, byName.get('createOpportunity-created')!);
    await verify(client, upsertOpportunity, marketo.UpsertOpportunityInputSchema.parse, byName.get('upsertOpportunity-synced')!);
    await verify(client, deleteOpportunity, marketo.DeleteOpportunityInputSchema.parse, byName.get('deleteOpportunity-deleted')!);
    await verify(client, getCompanyByExternalID, marketo.GetCompanyByExternalIDInputSchema.parse, byName.get('getCompanyByExternalID-found')!);
    await verify(client, createCompany, marketo.CreateCompanyInputSchema.parse, byName.get('createCompany-created')!);
    await verify(client, upsertCompany, marketo.UpsertCompanyInputSchema.parse, byName.get('upsertCompany-synced')!);
    await verify(client, deleteCompany, marketo.DeleteCompanyInputSchema.parse, byName.get('deleteCompany-deleted')!);
    await verify(client, getActivityPagingToken, marketo.GetActivityPagingTokenInputSchema.parse, byName.get('getActivityPagingToken-found')!);
    await verify(client, listActivityTypes, marketo.ListActivityTypesInputSchema.parse, byName.get('listActivityTypes-found')!);
    await verify(client, listActivities, marketo.ListActivitiesInputSchema.parse, byName.get('listActivities-found')!);
    await verify(client, createLead, marketo.CreateLeadInputSchema.parse, byName.get('createLead-success')!);
    await verify(client, upsertLeadByEmail, marketo.UpsertLeadByEmailInputSchema.parse, byName.get('upsertLeadByEmail-success')!);
    await verify(client, findLeadsByEmail, marketo.FindLeadsByEmailInputSchema.parse, byName.get('findLeadsByEmail-success')!);
    await verify(client, updateLead, marketo.UpdateLeadInputSchema.parse, byName.get('updateLead-success')!);

    const company = byName.get('createCompany-created')!;
    const retry = byName.get('createCompany-unavailable')!.exchanges[0]!;
    await verify(client, createCompany, marketo.CreateCompanyInputSchema.parse, {
      ...company, exchanges: [retry, ...company.exchanges], expected: { ...company.expected, requestCount: 2 },
    });

    const profile = byName.get('getCompanyByExternalID-found')!;
    const largeID = '9223372036854775807';
    await verify(client, getCompanyByExternalID, marketo.GetCompanyByExternalIDInputSchema.parse, {
      ...profile, name: 'getCompanyByExternalID-exact-int64',
      expected: { ...profile.expected, output: marketo.parseExactIntegerJSON(JSON.stringify(profile.expected.output)
        .replace('"id":3433', `"id":${largeID}`)) },
      exchanges: profile.exchanges.map(exchange => ({
        ...exchange, body: exchange.body!.replace('"id":3433', `"id":${largeID}`),
      })),
    });

    const duplicate = byName.get('createLead-already-exists')!;
    const failure = byName.get('createLead-retry-500')!.exchanges[0]!;
    await verifyUncertain(client, createLead, marketo.CreateLeadInputSchema.parse, {
      ...duplicate, exchanges: [failure, ...duplicate.exchanges, ...duplicate.exchanges],
      expected: { ...duplicate.expected, requestCount: 3 },
    });
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '/rest');
    const id = `marketo-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput(marketo.exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
  }

  async function verifyUncertain<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input,
    scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '/rest');
    const id = `marketo-uncertain-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status).toBe('failed');
    expect(result.errorMessage).toMatch(/uncertain/i);
  }
}, 120_000);
