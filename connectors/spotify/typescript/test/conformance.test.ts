// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import {
  answerRecordedRequest,
  ExchangeRecorder,
  loadScenarios,
  replay,
  scenarioCall,
  type Scenario,
} from '../../../../conformance/runners/typescript/connector_scenarios.js';
import * as models from '../src/generated/models.js';
import { SpotifyClient } from '../src/client.js';

const scenarios = loadScenarios(
  new URL('../../../../conformance/connectors/spotify/scenarios.json', import.meta.url),
);
const connection = { provider: 'spotify', name: 'playlist-reader' };

it.each(scenarios)('matches Go conformance: $name', (scenario) => replay(scenario, invokeSpotify));

async function invokeSpotify(scenario: Scenario, recorder: ExchangeRecorder) {
  const send = (request: ProviderRequest) =>
    answerRecordedRequest(recorder, request, (before) => new ProviderTransportError(before));
  const credentials = new StaticCredentialProvider([
    [connection, { accessToken: new SecretString('one-use-token') }],
  ]);
  const client = new SpotifyClient({ endpoint: 'http://127.0.0.1:37801/v1' }, credentials, { send });
  const call = scenarioCall(
    scenario,
    connection,
    'spotify',
    {
      flowId: 'spotify-conformance',
      cancellationSignal: new AbortController().signal,
    },
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false },
  ) as Call;
  switch (scenario.operation) {
    case 'listPlaylistTracks':
      return client
        .listPlaylistTracks()
        .invoke(call, models.ListPlaylistTracksInputSchema.parse(scenario.input));
    case 'getArtist':
      return client.getArtist().invoke(call, models.GetArtistInputSchema.parse(scenario.input));
    case 'getTrack':
      return client.getTrack().invoke(call, models.GetTrackInputSchema.parse(scenario.input));
    case 'getAlbum':
      return client.getAlbum().invoke(call, models.GetAlbumInputSchema.parse(scenario.input));
    case 'getPlaylist':
      return client.getPlaylist().invoke(call, models.GetPlaylistInputSchema.parse(scenario.input));
    case 'searchArtists':
      return client.searchArtists().invoke(call, models.SearchArtistsInputSchema.parse(scenario.input));
    case 'searchTracks':
      return client.searchTracks().invoke(call, models.SearchTracksInputSchema.parse(scenario.input));
    case 'searchAlbums':
      return client.searchAlbums().invoke(call, models.SearchAlbumsInputSchema.parse(scenario.input));
    case 'searchPlaylists':
      return client.searchPlaylists().invoke(call, models.SearchPlaylistsInputSchema.parse(scenario.input));
    case 'listUserPlaylists':
      return client
        .listUserPlaylists()
        .invoke(call, models.ListUserPlaylistsInputSchema.parse(scenario.input));
    case 'listArtistAlbums':
      return client.listArtistAlbums().invoke(call, models.ListArtistAlbumsInputSchema.parse(scenario.input));
    case 'listAlbumTracks':
      return client.listAlbumTracks().invoke(call, models.ListAlbumTracksInputSchema.parse(scenario.input));
    default:
      throw new Error(`unknown Spotify operation ${scenario.operation}`);
  }
}
