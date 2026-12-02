// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { Client } from '../src/client.js';
import { SearchPhotosInputSchema, GetPhotoInputSchema, ListPhotosInputSchema, GetRandomPhotoInputSchema, SearchCollectionsInputSchema, ListCollectionsInputSchema, GetCollectionInputSchema, ListCollectionPhotosInputSchema, GetUserInputSchema, ListUserPhotosInputSchema, SearchUsersInputSchema, ListTopicsInputSchema, GetTopicInputSchema, ListTopicPhotosInputSchema, TrackPhotoDownloadInputSchema, type TrackPhotoDownloadInput, type TrackedPhotoDownload } from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/unsplash/scenarios.json', import.meta.url));
const connection = { provider: 'unsplash', name: 'unsplash' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeUnsplash));
async function invokeUnsplash(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const client = new Client({ baseUrl: 'https://api.unsplash.com' },
    new StaticCredentialProvider([[connection, { accessKey: new SecretString('unsplash-test-key') }]]),
    { send: (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)) });
  const call = scenarioCall(scenario, connection, 'unsplash', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  switch (scenario.operation) {
    case 'searchPhotos': return client.searchPhotos().invoke(call, SearchPhotosInputSchema.parse(scenario.input));
    case 'getPhoto': return client.getPhoto().invoke(call, GetPhotoInputSchema.parse(scenario.input));
    case 'listPhotos': return client.listPhotos().invoke(call, ListPhotosInputSchema.parse(scenario.input));
    case 'getRandomPhoto': return client.getRandomPhoto().invoke(call, GetRandomPhotoInputSchema.parse(scenario.input));
    case 'searchCollections': return client.searchCollections().invoke(call, SearchCollectionsInputSchema.parse(scenario.input));
    case 'listCollections': return client.listCollections().invoke(call, ListCollectionsInputSchema.parse(scenario.input));
    case 'getCollection': return client.getCollection().invoke(call, GetCollectionInputSchema.parse(scenario.input));
    case 'listCollectionPhotos': return client.listCollectionPhotos().invoke(call, ListCollectionPhotosInputSchema.parse(scenario.input));
    case 'getUser': return client.getUser().invoke(call, GetUserInputSchema.parse(scenario.input));
    case 'listUserPhotos': return client.listUserPhotos().invoke(call, ListUserPhotosInputSchema.parse(scenario.input));
    case 'searchUsers': return client.searchUsers().invoke(call, SearchUsersInputSchema.parse(scenario.input));
    case 'listTopics': return client.listTopics().invoke(call, ListTopicsInputSchema.parse(scenario.input));
    case 'getTopic': return client.getTopic().invoke(call, GetTopicInputSchema.parse(scenario.input));
    case 'listTopicPhotos': return client.listTopicPhotos().invoke(call, ListTopicPhotosInputSchema.parse(scenario.input));
    case 'trackPhotoDownload': {
      const input = TrackPhotoDownloadInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.trackPhotoDownload(), scenario.idempotencyKey ?? "",
        recording => runMutation(recording as Mutation<TrackPhotoDownloadInput, TrackedPhotoDownload>, call, input),
        error => error instanceof RetryError);
    }
    default: throw new Error(`unknown operation ${scenario.operation}`);
  }
}
