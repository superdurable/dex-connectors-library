// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type Scenario, type HeartbeatContext } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { CloudflareClient } from '../src/client.js';
import { ListZonesInputSchema, PurgeCacheByURLsInputSchema, CreateDNSRecordInputSchema, PurgeEntireCacheInputSchema, ListDNSRecordsInputSchema, GetDNSRecordInputSchema, UpdateDNSRecordInputSchema, DeleteDNSRecordInputSchema } from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/cloudflare/scenarios.json', import.meta.url));
const connection = { provider: 'cloudflare', name: 'cloudflare' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeCloudflare));

async function invokeCloudflare(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const client = new CloudflareClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ apiToken: new SecretString(scenario.name === 'listZones-defect' ? '' : 'test-apitoken') }),
  }, { send: (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)) });
  const call = scenarioCall(scenario, connection, 'cloudflare', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  switch (scenario.operation) {
    case 'listZones': return client.listZones().invoke(call, ListZonesInputSchema.parse(scenario.input));
    case 'purgeCacheByURLs': return mutation(client.purgeCacheByURLs(), call, PurgeCacheByURLsInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'createDNSRecord': return mutation(client.createDNSRecord(), call, CreateDNSRecordInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'purgeEntireCache': return mutation(client.purgeEntireCache(), call, PurgeEntireCacheInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'listDNSRecords': return client.listDNSRecords().invoke(call, ListDNSRecordsInputSchema.parse(scenario.input));
    case 'getDNSRecord': return client.getDNSRecord().invoke(call, GetDNSRecordInputSchema.parse(scenario.input));
    case 'updateDNSRecord': return mutation(client.updateDNSRecord(), call, UpdateDNSRecordInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'deleteDNSRecord': return mutation(client.deleteDNSRecord(), call, DeleteDNSRecordInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    default: throw new Error(`unknown Cloudflare operation ${scenario.operation}`);
  }
}

function mutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
