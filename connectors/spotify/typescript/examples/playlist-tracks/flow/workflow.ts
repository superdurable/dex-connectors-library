// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, StepRef, forceFail, goTo, gracefulComplete, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { exactIntegerJSONCodec, newListPlaylistTracksStep, type Connection, type PlaylistTrackPage } from '@superdurable/connector-spotify';

/** Playlist and page selected by the application user. */
export interface PlaylistRequest {
  playlistId: string;
  market?: string | undefined;
  limit?: number | undefined;
  offset?: number | undefined;
}

/** Static connection selected in Dex Web. */
export const ConnectionName = 'spotify-playlist-reader';
/** Safe page selected by this Flow. */
export const playlistPage = new Attribute<PlaylistTrackPage>('spotify-playlist-page', exactIntegerJSONCodec<PlaylistTrackPage>());

/** Read one bounded playlist page through the Spotify connector. */
export class PlaylistTracksFlow implements Flow<PlaylistRequest> {
  private readonly prepare = new PreparePlaylistTracks();
  private readonly complete = new CompletePlaylistTracks();
  /** Bind the static provider connection. */ constructor(private readonly connection: Connection) {}
  /** Stable Flow identity. */ getFlowType(): string { return 'SpotifyPlaylistTracksFlow'; }
  /** Register the playlist query and completion Steps. */
  getSteps(): StepList<PlaylistRequest> {
    return StepList.startStep(this.prepare).otherSteps(
      newListPlaylistTracksStep({
        stepType: 'ListSpotifyPlaylistTracks',
        annotations: { groupId: 'spotify-playlist', groupLabel: 'Spotify Playlist', explanation: 'Read one bounded page of playlist tracks.' },
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: input => input,
        listed: this.complete,
      }),
      this.complete,
    );
  }
  /** Register persisted provider output. */ getPersistenceSchema(): PersistenceSchema { return { attributes: [playlistPage] }; }
}

/** Validate a playlist selection before a provider call. */
// dex:group group-id:spotify-playlist group-label:"Spotify Playlist"
// dex:explanation text:"Validate the playlist ID before invoking Spotify."
export class PreparePlaylistTracks implements Step<PlaylistRequest> {
  /** Stable Step identity. */ getStepType(): string { return 'PrepareSpotifyPlaylistTracks'; }
  /** Start the provider query with nonsecret input. */
  execute(_context: Context, input: PlaylistRequest): StepDecision {
    if (!/^[A-Za-z0-9]{22}$/.test(input.playlistId)) return forceFail('Spotify playlist ID is invalid');
    return goTo(new StepRef('ListSpotifyPlaylistTracks'), input);
  }
}

/** Complete the Flow with a bounded playlist page. */
// dex:group group-id:spotify-playlist group-label:"Spotify Playlist"
// dex:explanation text:"Persist the bounded track page and complete the Flow."
export class CompletePlaylistTracks implements Step<QueryResult<PlaylistTrackPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<PlaylistTrackPage>>();
  /** Stable Step identity. */ getStepType(): string { return 'CompleteSpotifyPlaylistTracks'; }
  /** Keep only safe provider metadata. */
  execute(context: Context, result: QueryResult<PlaylistTrackPage>): StepDecision {
    playlistPage.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
