// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { OneSpanSignClient } from '../src/client.js';
import { AddSignerInputSchema, CreateDraftPackageInputSchema, DeletePackageInputSchema, GetPackageInputSchema, GetSignerRoleInputSchema, ListPackagesInputSchema, ListSignerRolesInputSchema, RemoveSignerInputSchema, SendPackageInputSchema, TrashPackageInputSchema, UpdatePackageNameInputSchema, UpdateSignerInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/onespan/sign/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'onespan-sign', name: 'onespan-sign' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeOneSpanSign, '/api'));

async function invokeOneSpanSign(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [[connection, { apiKey: new SecretString('sample-onespan-sign-api-key') }]];
  const client = new OneSpanSignClient({ baseUrl: 'http://127.0.0.1:12345/api' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'onespan-sign', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'getPackage') return client.getPackage().invoke(call, GetPackageInputSchema.parse(scenario.input));
  if (scenario.operation === 'listPackages') return client.listPackages().invoke(call, ListPackagesInputSchema.parse(scenario.input));
  if (scenario.operation === 'createDraftPackage') return productionMutation(client.createDraftPackage(), call, CreateDraftPackageInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updatePackageName') return productionMutation(client.updatePackageName(), call, UpdatePackageNameInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendPackage') return productionMutation(client.sendPackage(), call, SendPackageInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'trashPackage') return productionMutation(client.trashPackage(), call, TrashPackageInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deletePackage') return productionMutation(client.deletePackage(), call, DeletePackageInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listSignerRoles') return client.listSignerRoles().invoke(call, ListSignerRolesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getSignerRole') return client.getSignerRole().invoke(call, GetSignerRoleInputSchema.parse(scenario.input));
  if (scenario.operation === 'addSigner') return productionMutation(client.addSigner(), call, AddSignerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateSigner') return productionMutation(client.updateSigner(), call, UpdateSignerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'removeSigner') return productionMutation(client.removeSigner(), call, RemoveSignerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown OneSpanSign operation ${scenario.operation}`);
}

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
