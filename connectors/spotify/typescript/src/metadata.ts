// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { PlaylistArtist, PlaylistAlbum } from './generated/models.js';
const spotifyId = /^[A-Za-z0-9]{22}$/;
const textEncoder = new TextEncoder();
export function stringField(object: Record<string, unknown>, key: string, fallback = ''): string {
  const value = object[key];
  if (value === undefined || value === null) return fallback;
  if (typeof value !== 'string') throw new TypeError('invalid Spotify string');
  return value;
}
export function record(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== 'object' || Array.isArray(value))
    throw new TypeError('invalid Spotify object');
  return value as Record<string, unknown>;
}
export function metadata(value: string, required = false): string {
  if ((required && !value) || textEncoder.encode(value).length > 4096 || /\p{Cc}/u.test(value))
    throw new TypeError('invalid Spotify metadata');
  return value;
}
export function spotifyURL(value: string): string {
  if (!value) return '';
  if (textEncoder.encode(value).length > 2048) throw new TypeError('invalid Spotify URL');
  const parsed = new URL(value);
  if (
    parsed.protocol !== 'https:' ||
    parsed.hostname.toLowerCase() !== 'open.spotify.com' ||
    parsed.username ||
    parsed.password
  )
    throw new TypeError('invalid Spotify URL');
  return parsed.toString();
}
export function spotifyURI(value: string): string {
  if (
    value &&
    (textEncoder.encode(value).length > 2048 || !value.startsWith('spotify:') || /\p{Cc}/u.test(value))
  )
    throw new TypeError('invalid Spotify URI');
  return value;
}
export function artists(value: unknown): PlaylistArtist[] {
  if (!Array.isArray(value)) throw new TypeError('missing Spotify artists');
  return value.map((item) => {
    const artist = record(item);
    const id = stringField(artist, 'id');
    if (id && !spotifyId.test(id)) throw new TypeError('invalid Spotify artist ID');
    const result: PlaylistArtist = { name: metadata(stringField(artist, 'name'), true) };
    const uri = spotifyURI(stringField(artist, 'uri'));
    const url = spotifyURL(stringField(record(artist.external_urls ?? {}), 'spotify'));
    if (id) result.id = id;
    if (uri) result.uri = uri;
    if (url) result.spotifyUrl = url;
    return result;
  });
}
export function album(value: unknown): PlaylistAlbum {
  const source = record(value);
  const id = stringField(source, 'id');
  if (id && !spotifyId.test(id)) throw new TypeError('invalid Spotify album ID');
  const result: PlaylistAlbum = {
    name: metadata(stringField(source, 'name'), true),
    artists: artists(source.artists),
  };
  const uri = spotifyURI(stringField(source, 'uri'));
  const url = spotifyURL(stringField(record(source.external_urls ?? {}), 'spotify'));
  const releaseDate = metadata(stringField(source, 'release_date'));
  const precision = stringField(source, 'release_date_precision');
  if (precision && !['year', 'month', 'day'].includes(precision))
    throw new TypeError('invalid Spotify release precision');
  if (id) result.id = id;
  if (uri) result.uri = uri;
  if (url) result.spotifyUrl = url;
  if (releaseDate) result.releaseDate = releaseDate;
  if (precision) result.releaseDatePrecision = precision;
  return result;
}
