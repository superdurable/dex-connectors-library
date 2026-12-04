// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  newQueryBranch,
  newQueryRetry,
  zeroReceipt,
  type Call,
  type Failure,
  type Query,
  type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { catalogResponse, integer, wide, type CatalogResource } from './catalog-json.js';
import type { SpotifyResponse } from './client.js';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';
import type * as models from './generated/models.js';
import {
  album as playlistAlbum,
  artists,
  metadata,
  record,
  spotifyURL,
  spotifyURI,
  stringField,
} from './metadata.js';

export interface CatalogTarget {
  path: string;
  query: URLSearchParams;
}
type Fields = Record<string, unknown>;
interface Shape<Output> {
  resource: CatalogResource;
  page: boolean;
  empty(): Output;
  decode(fields: Fields, path: string): Output;
}
type Read = (call: Call, target: CatalogTarget) => Promise<SpotifyResponse | undefined>;

/** Invoke a single Spotify read with the operation's validation, routes, and typed result. */
export function query<Input, Output>(
  read: Read,
  definition: QueryDefinition,
  target: (input: Input) => CatalogTarget,
  shape: Shape<Output>,
): Query<Input, Output> {
  const failure = (kind: Failure['kind'], message: string): Failure => ({
    kind,
    provider: 'spotify',
    operation: definition.operation.operationId,
    message,
  });
  const branch = (route: string, kind: Failure['kind'], message: string) =>
    newQueryBranch(route, shape.empty(), zeroReceipt(), failure(kind, message));
  return {
    definition: () => definition,
    async invoke(call, input) {
      let request: CatalogTarget;
      try {
        request = target(input);
      } catch {
        return branch('defect', 'VALIDATION', 'Spotify resource input is invalid');
      }
      let response: SpotifyResponse | undefined;
      try {
        response = await read(call, request);
      } catch {
        return newQueryRetry(failure('AVAILABILITY', 'Spotify is unavailable'));
      }
      if (!response)
        return branch('defect', 'AUTHENTICATION', 'Spotify authorization is unavailable or revoked');
      if (response.isTooLarge)
        return branch(
          'invalidResponse',
          'RESPONSE_TOO_LARGE',
          'Spotify response exceeds the configured size limit',
        );
      switch (response.status) {
        case 200:
          break;
        case 401:
          return branch(
            'authorizationRevoked',
            'AUTHENTICATION',
            'Spotify authorization is invalid or revoked',
          );
        case 403:
          return branch('accessDenied', 'AUTHORIZATION', 'Spotify denied access to the resource');
        case 404:
          return branch('notFound', 'NOT_FOUND', 'Spotify resource was not found');
        case 429:
          return newQueryRetry(
            failure('RATE_LIMIT', 'Spotify rate limit was reached'),
            retryDelay(response.headers),
          );
        default:
          return response.status >= 500
            ? newQueryRetry(failure('AVAILABILITY', 'Spotify is unavailable'))
            : branch('providerRejected', 'PROVIDER_REJECTION', 'Spotify rejected the resource query');
      }
      try {
        const fields = catalogResponse(response.body, shape.resource, shape.page, request.path === '/search');
        if (!shape.page && fields.id !== request.path.split('/').at(-1))
          throw new TypeError('Spotify returned a different resource');
        return newQueryBranch(
          shape.page ? 'listed' : 'found',
          shape.decode(fields, request.path),
          zeroReceipt(),
        );
      } catch {
        return branch('invalidResponse', 'PROTOCOL', 'Spotify returned invalid resource metadata');
      }
    },
  };
}
function retryDelay(headers: SpotifyResponse['headers']): number {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === 'retry-after')?.[1];
  const text = (typeof entry === 'string' ? entry : (entry?.[0] ?? '')).trim();
  if (!/^\+?[0-9]+$/.test(text)) return 60_000;
  const seconds = BigInt(text);
  return seconds > 0n && seconds < 1n << 63n
    ? Number(BigInt.asIntN(64, seconds * 1_000_000_000n)) / 1_000_000
    : 60_000;
}
function id(value: unknown): string {
  if (typeof value !== 'string' || value.length !== 22 || /[^A-Za-z0-9]/.test(value))
    throw new TypeError('invalid Spotify resource ID');
  return value;
}
function trim(value: string): string {
  return value.replace(/^\p{White_Space}+|\p{White_Space}+$/gu, '');
}
function marketQuery(value = ''): URLSearchParams {
  const query = new URLSearchParams();
  const market = Array.from(trim(value), (c) => (c.toUpperCase().length === 1 ? c.toUpperCase() : c)).join(
    '',
  );
  if (market) {
    if (!/^[A-Z]{2}$/.test(market)) throw new TypeError('invalid Spotify market');
    query.set('market', market);
  }
  return query;
}
interface Pagination {
  limit?: number | undefined;
  offset?: number | undefined;
  market?: string | undefined;
}
function pagination(input: Pagination, maximum = 50): URLSearchParams {
  const query = marketQuery(input.market);
  const limit = input.limit ?? 0,
    offset = input.offset ?? 0;
  if (
    !Number.isInteger(limit) ||
    limit < 0 ||
    limit > maximum ||
    !Number.isInteger(offset) ||
    offset < 0 ||
    offset > 2147483647
  )
    throw new TypeError('invalid Spotify pagination');
  query.set('limit', String(limit || Math.min(20, maximum)));
  query.set('offset', String(offset));
  return query;
}
function searchTarget(resource: CatalogResource, input: Pagination & { query: string }): CatalogTarget {
  const text = trim(input.query);
  if (!text || Buffer.byteLength(text) > 256 || /\p{Cc}/u.test(text) || Buffer.from(text).toString() !== text)
    throw new TypeError('invalid Spotify search text');
  const query = pagination(input, 10);
  query.set('q', text);
  query.set('type', resource);
  return { path: '/search', query };
}

function trackSummary(value: Fields): models.TrackSummary {
  const duration = integer(value, 'duration_ms');
  if (wide(duration) < 0n) throw new TypeError('invalid Spotify duration');
  const uri = spotifyURI(stringField(value, 'uri')),
    url = spotifyURL(stringField(record(value.external_urls ?? {}), 'spotify'));
  return {
    id: id(value.id),
    name: metadata(stringField(value, 'name'), true),
    artists: artists(value.artists),
    durationMilliseconds: duration,
    ...(value.album == null ? {} : { album: albumSummary(record(value.album)) }),
    ...(uri ? { uri } : {}),
    ...(url ? { spotifyUrl: url } : {}),
  };
}
function albumSummary(value: Fields): models.AlbumSummary {
  const album = playlistAlbum(value),
    totalTracks = integer(value, 'total_tracks');
  if (wide(totalTracks) < 0n) throw new TypeError('invalid Spotify album track count');
  return {
    id: id(album.id),
    name: album.name,
    artists: album.artists,
    totalTracks,
    ...(album.uri ? { uri: album.uri } : {}),
    ...(album.releaseDate ? { releaseDate: album.releaseDate } : {}),
    ...(album.spotifyUrl ? { spotifyUrl: album.spotifyUrl } : {}),
  };
}
function artistSummary(value: Fields): models.ArtistSummary {
  const artist = artists([value])[0]!;
  const genres = value.genres ?? [];
  if (!Array.isArray(genres)) throw new TypeError('invalid Spotify genres');
  return {
    ...artist,
    id: id(artist.id),
    genres: genres.map((genre) => metadata(typeof genre === 'string' ? genre : '', true)),
  };
}
function playlistSummary(value: Fields): models.PlaylistSummary {
  const description = metadata(stringField(value, 'description'));
  return {
    id: id(value.id),
    name: metadata(stringField(value, 'name'), true),
    ownerUserId: metadata(stringField(record(value.owner), 'id'), true),
    snapshotId: metadata(stringField(value, 'snapshot_id'), true),
    spotifyUrl: spotifyURL(stringField(record(value.external_urls ?? {}), 'spotify')),
    ...(description ? { description } : {}),
    ...(typeof value.public === 'boolean' ? { public: value.public } : {}),
  };
}
function pageFields<Item>(value: Fields, maximum: number, decode: (value: Fields) => Item) {
  const limit = integer(value, 'limit'),
    offset = integer(value, 'offset'),
    total = integer(value, 'total');
  const items = value.items ?? [];
  if (
    typeof limit !== 'number' ||
    limit < 1 ||
    limit > maximum ||
    wide(offset) < 0n ||
    wide(total) < 0n ||
    !Array.isArray(items) ||
    items.length > limit
  )
    throw new TypeError('invalid Spotify page');
  const next = BigInt.asIntN(64, wide(offset) + BigInt(limit));
  return {
    items: items.map((item) => decode(record(item))),
    pagination: {
      limit,
      offset,
      total,
      ...(next !== 0n && next < wide(total)
        ? { nextOffset: decodeSignedInteger(parseJSONNumberTokens(String(next))) }
        : {}),
    },
  };
}

export function listUserPlaylistsTarget(input: models.ListUserPlaylistsInput): CatalogTarget {
  return { path: '/me/playlists', query: pagination({ limit: input.limit, offset: input.offset }) };
}
export function listAlbumTracksTarget(input: models.ListAlbumTracksInput): CatalogTarget {
  return { path: '/albums/' + id(input.albumId) + '/tracks', query: pagination(input) };
}
export function listArtistAlbumsTarget(input: models.ListArtistAlbumsInput): CatalogTarget {
  const query = pagination(input),
    groups = input.includeGroups ?? [];
  if (
    !Array.isArray(groups) ||
    new Set(groups).size !== groups.length ||
    groups.some((g) => !['album', 'single', 'appears_on', 'compilation'].includes(g))
  )
    throw new TypeError('invalid Spotify album groups');
  if (groups.length) query.set('include_groups', groups.join(','));
  return { path: '/artists/' + id(input.artistId) + '/albums', query };
}
export const albumTrackPage: Shape<models.AlbumTrackPage> = {
  resource: 'track',
  page: true,
  empty: () => ({ albumId: '', tracks: [], limit: 0, offset: 0, total: 0 }),
  decode: (value, path) => {
    const { pagination, items } = pageFields(value, 50, trackSummary);
    return { ...pagination, tracks: items, albumId: path.split('/')[2]! };
  },
};

export function getTrackTarget(input: models.GetTrackInput): CatalogTarget {
  return { path: '/tracks/' + id(input.trackId), query: marketQuery(input.market) };
}
export function searchTracksTarget(input: models.SearchTracksInput): CatalogTarget {
  return searchTarget('track', input);
}
export const track: Shape<models.TrackSummary> = {
  resource: 'track',
  page: false,
  empty: () => ({ id: '', name: '', artists: [], durationMilliseconds: 0 }),
  decode: trackSummary,
};
export const trackPage: Shape<models.TrackSummaryPage> = {
  resource: 'track',
  page: true,
  empty: () => ({ tracks: [], limit: 0, offset: 0, total: 0 }),
  decode: (value) => {
    const { items, pagination } = pageFields(value, 10, trackSummary);
    return { ...pagination, tracks: items };
  },
};

export function getArtistTarget(input: models.GetArtistInput): CatalogTarget {
  return { path: '/artists/' + id(input.artistId), query: marketQuery() };
}
export function searchArtistsTarget(input: models.SearchArtistsInput): CatalogTarget {
  return searchTarget('artist', input);
}
export const artist: Shape<models.ArtistSummary> = {
  resource: 'artist',
  page: false,
  empty: () => ({ id: '', name: '', genres: [] }),
  decode: artistSummary,
};
export const artistPage: Shape<models.ArtistSummaryPage> = {
  resource: 'artist',
  page: true,
  empty: () => ({ artists: [], limit: 0, offset: 0, total: 0 }),
  decode: (value) => {
    const { items, pagination } = pageFields(value, 10, artistSummary);
    return { ...pagination, artists: items };
  },
};

export function getAlbumTarget(input: models.GetAlbumInput): CatalogTarget {
  return { path: '/albums/' + id(input.albumId), query: marketQuery(input.market) };
}
export function searchAlbumsTarget(input: models.SearchAlbumsInput): CatalogTarget {
  return searchTarget('album', input);
}
export const album: Shape<models.AlbumSummary> = {
  resource: 'album',
  page: false,
  empty: () => ({ id: '', name: '', artists: [], totalTracks: 0 }),
  decode: albumSummary,
};
export const albumPage: Shape<models.AlbumSummaryPage> = {
  resource: 'album',
  page: true,
  empty: () => ({ albums: [], limit: 0, offset: 0, total: 0 }),
  decode: (value, path) => {
    const { items, pagination } = pageFields(value, path === '/search' ? 10 : 50, albumSummary);
    return { ...pagination, albums: items };
  },
};

export function getPlaylistTarget(input: models.GetPlaylistInput): CatalogTarget {
  return { path: '/playlists/' + id(input.playlistId), query: marketQuery() };
}
export function searchPlaylistsTarget(input: models.SearchPlaylistsInput): CatalogTarget {
  return searchTarget('playlist', input);
}
export const playlist: Shape<models.PlaylistSummary> = {
  resource: 'playlist',
  page: false,
  empty: () => ({ id: '', name: '', ownerUserId: '', snapshotId: '', spotifyUrl: '' }),
  decode: playlistSummary,
};
export const playlistPage: Shape<models.PlaylistSummaryPage> = {
  resource: 'playlist',
  page: true,
  empty: () => ({ playlists: [], limit: 0, offset: 0, total: 0 }),
  decode: (value) => {
    const { items, pagination } = pageFields(value, 50, playlistSummary);
    return { ...pagination, playlists: items };
  },
};
