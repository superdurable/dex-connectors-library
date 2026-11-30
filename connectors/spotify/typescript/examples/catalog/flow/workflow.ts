// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute,
  StepList,
  StepRef,
  forceFail,
  goTo,
  gracefulComplete,
  type Context,
  type Flow,
  type Step,
  type StepDecision,
  type PersistenceSchema,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  type Connection,
  newGetTrackStep,
  newSearchTracksStep,
  newGetArtistStep,
  newSearchArtistsStep,
  newGetAlbumStep,
  newSearchAlbumsStep,
  newGetPlaylistStep,
  newSearchPlaylistsStep,
  newListArtistAlbumsStep,
  newListAlbumTracksStep,
  newListUserPlaylistsStep,
} from '@superdurable/connector-spotify';

/** Name shared by both Spotify example Flows in Dex Web. */
export const ConnectionName = 'spotify-playlist-reader';

/** Spotify operation, public ID or search terms, and optional page selection. */
export interface CatalogRequest {
  operation: string;
  resourceId?: string;
  query?: string;
  market?: string;
  includeGroups?: string[];
  limit?: number;
  offset?: number;
}

/** Public provider output persisted on the completed Flow. */
export const catalogResult = new Attribute('spotify-catalog-result', exactIntegerJSONCodec<unknown>());

// dex:group group-id:spotify-catalog group-label:"Spotify catalog"
// dex:explanation text:"Select the requested Spotify catalog query."
class SelectCatalogQuery implements Step<CatalogRequest> {
  getStepType(): string {
    return 'SelectSpotifyCatalogQuery';
  }
  execute(_context: Context, input: CatalogRequest): StepDecision {
    switch (input.operation) {
      case 'getTrack':
        return goTo(new StepRef('GetTrack'), input);
      case 'searchTracks':
        return goTo(new StepRef('SearchTracks'), input);
      case 'getArtist':
        return goTo(new StepRef('GetArtist'), input);
      case 'searchArtists':
        return goTo(new StepRef('SearchArtists'), input);
      case 'getAlbum':
        return goTo(new StepRef('GetAlbum'), input);
      case 'searchAlbums':
        return goTo(new StepRef('SearchAlbums'), input);
      case 'getPlaylist':
        return goTo(new StepRef('GetPlaylist'), input);
      case 'searchPlaylists':
        return goTo(new StepRef('SearchPlaylists'), input);
      case 'listArtistAlbums':
        return goTo(new StepRef('ListArtistAlbums'), input);
      case 'listAlbumTracks':
        return goTo(new StepRef('ListAlbumTracks'), input);
      case 'listUserPlaylists':
        return goTo(new StepRef('ListUserPlaylists'), input);
      default:
        return forceFail('Unknown Spotify catalog query');
    }
  }
}

// dex:group group-id:spotify-catalog group-label:"Spotify catalog"
// dex:explanation text:"Persist and return the selected public catalog metadata."
class ReturnCatalogResult implements Step<QueryResult<unknown>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<unknown>>();
  getStepType(): string {
    return 'ReturnSpotifyCatalogResult';
  }
  execute(context: Context, input: QueryResult<unknown>): StepDecision {
    catalogResult.set(context, input.value);
    return gracefulComplete(input.value);
  }
}

/** Read one catalog object or page through the project's Spotify connection. */
export class SpotifyCatalogFlow implements Flow<CatalogRequest> {
  /** Bind the named OAuth connection at Worker startup. */
  constructor(private readonly connection: Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('Spotify catalog connection name differs');
  }
  /** Return the Flow name shown in Dex Web. */
  getFlowType(): string {
    return 'SpotifyCatalogTypeScript';
  }
  /** Bind each selectable read and its success route. */
  getSteps(): StepList<CatalogRequest> {
    const complete = new ReturnCatalogResult();
    return StepList.startStep(new SelectCatalogQuery()).otherSteps(
      newGetTrackStep<CatalogRequest>({
        stepType: 'GetTrack',
        connection: this.connection,
        connectionName: ConnectionName,
        annotations: {
          groupId: 'spotify-catalog',
          groupLabel: 'Spotify catalog',
          explanation: 'Read the selected track.',
        },
        mapToOperationInput: (input) => ({ trackId: input.resourceId ?? '', market: input.market }),
        found: new StepRef('ReturnSpotifyCatalogResult'),
      }),
      newSearchTracksStep<CatalogRequest>({
        stepType: 'SearchTracks',
        connection: this.connection,
        connectionName: ConnectionName,
        annotations: {
          groupId: 'spotify-catalog',
          groupLabel: 'Spotify catalog',
          explanation: 'Search one page of tracks.',
        },
        mapToOperationInput: (input) => ({
          query: input.query ?? '',
          market: input.market,
          limit: input.limit,
          offset: input.offset,
        }),
        listed: new StepRef('ReturnSpotifyCatalogResult'),
      }),
      newGetArtistStep<CatalogRequest>({
        stepType: 'GetArtist',
        connection: this.connection,
        connectionName: ConnectionName,
        annotations: {
          groupId: 'spotify-catalog',
          groupLabel: 'Spotify catalog',
          explanation: 'Read the selected artist.',
        },
        mapToOperationInput: (input) => ({ artistId: input.resourceId ?? '' }),
        found: new StepRef('ReturnSpotifyCatalogResult'),
      }),
      newSearchArtistsStep<CatalogRequest>({
        stepType: 'SearchArtists',
        connection: this.connection,
        connectionName: ConnectionName,
        annotations: {
          groupId: 'spotify-catalog',
          groupLabel: 'Spotify catalog',
          explanation: 'Search one page of artists.',
        },
        mapToOperationInput: (input) => ({
          query: input.query ?? '',
          market: input.market,
          limit: input.limit,
          offset: input.offset,
        }),
        listed: new StepRef('ReturnSpotifyCatalogResult'),
      }),
      newGetAlbumStep<CatalogRequest>({
        stepType: 'GetAlbum',
        connection: this.connection,
        connectionName: ConnectionName,
        annotations: {
          groupId: 'spotify-catalog',
          groupLabel: 'Spotify catalog',
          explanation: 'Read the selected album.',
        },
        mapToOperationInput: (input) => ({ albumId: input.resourceId ?? '', market: input.market }),
        found: new StepRef('ReturnSpotifyCatalogResult'),
      }),
      newSearchAlbumsStep<CatalogRequest>({
        stepType: 'SearchAlbums',
        connection: this.connection,
        connectionName: ConnectionName,
        annotations: {
          groupId: 'spotify-catalog',
          groupLabel: 'Spotify catalog',
          explanation: 'Search one page of albums.',
        },
        mapToOperationInput: (input) => ({
          query: input.query ?? '',
          market: input.market,
          limit: input.limit,
          offset: input.offset,
        }),
        listed: new StepRef('ReturnSpotifyCatalogResult'),
      }),
      newGetPlaylistStep<CatalogRequest>({
        stepType: 'GetPlaylist',
        connection: this.connection,
        connectionName: ConnectionName,
        annotations: {
          groupId: 'spotify-catalog',
          groupLabel: 'Spotify catalog',
          explanation: 'Read the selected playlist.',
        },
        mapToOperationInput: (input) => ({ playlistId: input.resourceId ?? '' }),
        found: new StepRef('ReturnSpotifyCatalogResult'),
      }),
      newSearchPlaylistsStep<CatalogRequest>({
        stepType: 'SearchPlaylists',
        connection: this.connection,
        connectionName: ConnectionName,
        annotations: {
          groupId: 'spotify-catalog',
          groupLabel: 'Spotify catalog',
          explanation: 'Search one page of playlists.',
        },
        mapToOperationInput: (input) => ({
          query: input.query ?? '',
          market: input.market,
          limit: input.limit,
          offset: input.offset,
        }),
        listed: new StepRef('ReturnSpotifyCatalogResult'),
      }),
      newListArtistAlbumsStep<CatalogRequest>({
        stepType: 'ListArtistAlbums',
        connection: this.connection,
        connectionName: ConnectionName,
        annotations: {
          groupId: 'spotify-catalog',
          groupLabel: 'Spotify catalog',
          explanation: 'List albums for the selected artist.',
        },
        mapToOperationInput: (input) => ({
          artistId: input.resourceId ?? '',
          includeGroups: input.includeGroups,
          market: input.market,
          limit: input.limit,
          offset: input.offset,
        }),
        listed: new StepRef('ReturnSpotifyCatalogResult'),
      }),
      newListAlbumTracksStep<CatalogRequest>({
        stepType: 'ListAlbumTracks',
        connection: this.connection,
        connectionName: ConnectionName,
        annotations: {
          groupId: 'spotify-catalog',
          groupLabel: 'Spotify catalog',
          explanation: 'List tracks on the selected album.',
        },
        mapToOperationInput: (input) => ({
          albumId: input.resourceId ?? '',
          market: input.market,
          limit: input.limit,
          offset: input.offset,
        }),
        listed: new StepRef('ReturnSpotifyCatalogResult'),
      }),
      newListUserPlaylistsStep<CatalogRequest>({
        stepType: 'ListUserPlaylists',
        connection: this.connection,
        connectionName: ConnectionName,
        annotations: {
          groupId: 'spotify-catalog',
          groupLabel: 'Spotify catalog',
          explanation: 'List playlists for the authorized user.',
        },
        mapToOperationInput: (input) => ({ limit: input.limit, offset: input.offset }),
        listed: new StepRef('ReturnSpotifyCatalogResult'),
      }),
      complete,
    );
  }
  /** Register the catalog result Attribute. */
  getPersistenceSchema(): PersistenceSchema {
    return { attributes: [catalogResult] };
  }
}
