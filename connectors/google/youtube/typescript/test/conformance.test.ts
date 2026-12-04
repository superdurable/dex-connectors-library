// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';
import { YouTubeClient } from '../src/client.js';
import * as models from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/google/youtube/scenarios.json', import.meta.url));
const connection = { provider: 'google', name: 'youtube' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeYouTube));

async function invokeYouTube(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const send = async (request: ProviderRequest) => {
    const response = await answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
    // The recorded transport bypasses sendProviderRequest, so apply its response size limit here.
    if (request.maxResponseBytes !== undefined && response.body.length > request.maxResponseBytes) throw new BodyTooLargeError(response.status, response.headers);
    return response;
  };
  const credentials = new StaticCredentialProvider([[connection, { authMethodId: 'google-oauth-manage', accessToken: new SecretString('youtube-token'), oauthClientId: 'client.apps.googleusercontent.com', oauthClientSecret: new SecretString('secret'), refreshToken: new SecretString('refresh') }]]);
  // Matches the Go adapter: a scenario named -oversized uses a 120-byte response limit.
  const maxResponseBytes = scenario.name.endsWith('-oversized') ? 120 : 0;
  const client = new YouTubeClient({ endpoint: 'http://127.0.0.1:42501/youtube/v3', maxResponseBytes }, credentials, { send });
  const call = scenarioCall(scenario, connection, 'google-youtube', context, { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  switch (scenario.operation) {
    case 'searchVideos': return client.searchVideos().invoke(call, scenario.input as never);
    case 'getVideo': return client.getVideo().invoke(call, scenario.input as never);
    case 'getChannel': return client.getChannel().invoke(call, scenario.input as never);
    case 'listPlaylistItems': return client.listPlaylistItems().invoke(call, scenario.input as never);
    case 'addPlaylistItem': return invokeProductionMutation(client.addPlaylistItem(), scenario.idempotencyKey!,
      recording => runMutation(recording as Mutation<{ playlistId: string; videoId: string }, unknown>, call,
        scenario.input as { playlistId: string; videoId: string }), error => error instanceof RetryError);
    case 'listChannels': return client.listChannels().invoke(call, models.ListChannelsInputSchema.parse(scenario.input));
    case 'updateChannel': return productionMutation(client.updateChannel(), call, models.UpdateChannelInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'listVideos': return client.listVideos().invoke(call, models.ListVideosInputSchema.parse(scenario.input));
    case 'listVideoCategories': return client.listVideoCategories().invoke(call, models.ListVideoCategoriesInputSchema.parse(scenario.input));
    case 'rateVideo': return productionMutation(client.rateVideo(), call, models.RateVideoInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'deleteVideo': return productionMutation(client.deleteVideo(), call, models.GetVideoInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'updateVideo': return productionMutation(client.updateVideo(), call, models.UpdateVideoInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'createPlaylist': return productionMutation(client.createPlaylist(), call, models.CreatePlaylistInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'getPlaylistItem': return client.getPlaylistItem().invoke(call, models.PlaylistItemIDInputSchema.parse(scenario.input));
    case 'deletePlaylistItem': return productionMutation(client.deletePlaylistItem(), call, models.PlaylistItemIDInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'getPlaylist': return client.getPlaylist().invoke(call, models.GetPlaylistInputSchema.parse(scenario.input));
    case 'listPlaylists': return client.listPlaylists().invoke(call, models.ListPlaylistsInputSchema.parse(scenario.input));
    case 'updatePlaylist': return productionMutation(client.updatePlaylist(), call, models.UpdatePlaylistInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'deletePlaylist': return productionMutation(client.deletePlaylist(), call, models.GetPlaylistInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    default: throw new Error(`unknown YouTube operation ${scenario.operation}`);
  }
}


function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}
