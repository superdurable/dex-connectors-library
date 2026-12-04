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
import * as advertising from '../../src/index.js';
import { ConnectionName } from '../../examples/campaign-discovery/flow.js';
import * as flows from '../../examples/campaign-discovery/operations.js';

it('runs MicrosoftAdvertising operations through Dex and limits creation dispatches', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../../conformance/connectors/microsoft/advertising/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'microsoft-advertising', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, {
    oauthClientId: 'synthetic-client-id', oauthClientSecret: new SecretString('synthetic-client-secret'),
    developerToken: new SecretString('test-developer-token'),
    accessToken: new SecretString('test-microsoft-advertising-token'), refreshToken: new SecretString('synthetic-refresh-token'),
  }]]);
  const provider = new advertising.MicrosoftAdvertisingClient({
    baseUrl: 'http://127.0.0.1:8848', customerId: '73456',
  }, credentials, { send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)) });
  const connection = advertising.newConnection(provider, reference);
  const listAds = new flows.ListAdsFlow(connection);
  const getAd = new flows.GetAdFlow(connection);
  const createResponsiveSearchAd = new flows.CreateResponsiveSearchAdFlow(connection);
  const updateAd = new flows.UpdateAdFlow(connection);
  const deleteAd = new flows.DeleteAdFlow(connection);
  const listKeywords = new flows.ListKeywordsFlow(connection);
  const getKeyword = new flows.GetKeywordFlow(connection);
  const createKeyword = new flows.CreateKeywordFlow(connection);
  const updateKeyword = new flows.UpdateKeywordFlow(connection);
  const deleteKeyword = new flows.DeleteKeywordFlow(connection);
  const listAdGroups = new flows.ListAdGroupsFlow(connection);
  const getAdGroup = new flows.GetAdGroupFlow(connection);
  const createAdGroup = new flows.CreateAdGroupFlow(connection);
  const updateAdGroup = new flows.UpdateAdGroupFlow(connection);
  const deleteAdGroup = new flows.DeleteAdGroupFlow(connection);
  const getCampaign = new flows.GetCampaignFlow(connection);
  const createCampaign = new flows.CreateCampaignFlow(connection);
  const updateCampaign = new flows.UpdateCampaignFlow(connection);
  const deleteCampaign = new flows.DeleteCampaignFlow(connection);
  const registry = new Registry([
    listAds,
    getAd,
    createResponsiveSearchAd,
    updateAd,
    deleteAd,
    listKeywords,
    getKeyword,
    createKeyword,
    updateKeyword,
    deleteKeyword,
    listAdGroups,
    getAdGroup,
    createAdGroup,
    updateAdGroup,
    deleteAdGroup,
    getCampaign,
    createCampaign,
    updateCampaign,
    deleteCampaign,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-advertising-management-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(client, listAds, advertising.ListAdsInputSchema.parse, byName.get('listAds-success')!);
    await verify(client, getAd, advertising.GetAdInputSchema.parse, byName.get('getAd-success')!);
    await verify(client, createResponsiveSearchAd, advertising.CreateResponsiveSearchAdInputSchema.parse, byName.get('createResponsiveSearchAd-success')!);
    await verify(client, updateAd, advertising.UpdateAdInputSchema.parse, byName.get('updateAd-success')!);
    await verify(client, deleteAd, advertising.DeleteAdInputSchema.parse, byName.get('deleteAd-success')!);
    await verify(client, listKeywords, advertising.ListKeywordsInputSchema.parse, byName.get('listKeywords-success')!);
    await verify(client, getKeyword, advertising.GetKeywordInputSchema.parse, byName.get('getKeyword-success')!);
    await verify(client, createKeyword, advertising.CreateKeywordInputSchema.parse, byName.get('createKeyword-success')!);
    await verify(client, updateKeyword, advertising.UpdateKeywordInputSchema.parse, byName.get('updateKeyword-success')!);
    await verify(client, deleteKeyword, advertising.DeleteKeywordInputSchema.parse, byName.get('deleteKeyword-success')!);
    await verify(client, listAdGroups, advertising.ListAdGroupsInputSchema.parse, byName.get('listAdGroups-success')!);
    await verify(client, getAdGroup, advertising.GetAdGroupInputSchema.parse, byName.get('getAdGroup-success')!);
    await verify(client, createAdGroup, advertising.CreateAdGroupInputSchema.parse, byName.get('createAdGroup-success')!);
    await verify(client, updateAdGroup, advertising.UpdateAdGroupInputSchema.parse, byName.get('updateAdGroup-success')!);
    await verify(client, deleteAdGroup, advertising.DeleteAdGroupInputSchema.parse, byName.get('deleteAdGroup-success')!);
    await verify(client, getCampaign, advertising.GetCampaignInputSchema.parse, byName.get('getCampaign-found')!);
    await verify(client, createCampaign, advertising.CreateCampaignInputSchema.parse, byName.get('createCampaign-created')!);
    await verify(client, updateCampaign, advertising.UpdateCampaignInputSchema.parse, byName.get('updateCampaign-updated')!);
    await verify(client, deleteCampaign, advertising.DeleteCampaignInputSchema.parse, byName.get('deleteCampaign-deleted')!);

    const created = byName.get('createCampaign-created')!;
    const unavailable = byName.get('createCampaign-503')!.exchanges[0]!;
    await verify(client, createCampaign, advertising.CreateCampaignInputSchema.parse, {
      ...created, name: 'createCampaign-retried',
      exchanges: [unavailable, ...created.exchanges],
      expected: { ...created.expected, requestCount: 2 },
    });

    const uncertain = byName.get('createCampaign-uncertain')!;
    const ambiguous = byName.get('createCampaign-500')!.exchanges[0]!;
    await verifyUncertain(client, createCampaign, advertising.CreateCampaignInputSchema.parse, {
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
    recorder = new ExchangeRecorder(scenario, '');
    const id = `advertising-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

  async function verifyUncertain<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input,
    scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '');
    const id = `advertising-uncertain-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status).toBe('failed');
    expect(result.errorMessage).toMatch(/uncertain/i);
  }
}, 120_000);
