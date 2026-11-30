// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { SecretString, StaticCredentialProvider, RetryError, runMutation, type Mutation, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { AmazonLambdaClient } from '../src/client.js';
import { ListFunctionsInputSchema, UpdateFunctionDescriptionInputSchema, DeleteFunctionInputSchema, GetFunctionInputSchema } from '../src/generated/models.js';
import { invokeProductionMutation, scenarioCall, answerRecordedRequest, loadScenarios, replay, type ExchangeRecorder, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/amazon/lambda/scenarios.json', import.meta.url));
const connection = { provider: 'amazon-lambda', name: 'amazon-lambda' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeAmazonLambda, ''));

async function invokeAmazonLambda(scenario: Scenario, recorder: ExchangeRecorder) {
  const credentials: Array<[typeof connection, { accessKeyId: SecretString; secretAccessKey: SecretString; sessionToken: SecretString }]> = [[connection, { accessKeyId: new SecretString('AKIALAMBDACONNECTOR'), secretAccessKey: new SecretString('lambda-test-secret'), sessionToken: new SecretString('') }]];
  const client = new AmazonLambdaClient({ endpoint: 'http://127.0.0.1:12345', region: 'eu-west-1' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
    now: () => new Date('2026-10-30T00:00:00Z'),
  });
  const call=scenarioCall(scenario,connection,'amazon-lambda',{flowId:'lambda-conformance',cancellationSignal:new AbortController().signal},{reportProgress(){},writeText(){},hasProgressStream:()=>false,hasTextStream:()=>false}) as Call;
  if (scenario.operation === 'getFunction') return client.getFunction().invoke(call, GetFunctionInputSchema.parse(scenario.input));
  if(scenario.operation==='listFunctions')return client.listFunctions().invoke(call,ListFunctionsInputSchema.parse(scenario.input));
  if(scenario.operation==='updateFunctionDescription')return invokeMutation(client.updateFunctionDescription(),call,UpdateFunctionDescriptionInputSchema.parse(scenario.input),scenario.idempotencyKey!);
  if(scenario.operation==='deleteFunction')return invokeMutation(client.deleteFunction(),call,DeleteFunctionInputSchema.parse(scenario.input),scenario.idempotencyKey!);
  throw new Error(`unknown Amazon Lambda operation ${scenario.operation}`);
}

function invokeMutation<I,O>(operation:Mutation<I,O>,call:Call,input:I,key:string){
 return invokeProductionMutation(operation,key,recording=>runMutation(recording as Mutation<I,O>,call,input),error=>error instanceof RetryError);
}
