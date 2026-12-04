// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { parseTree, type Node, type ParseError } from 'jsonc-parser';
import { decodeSignedInteger, parseJSONNumberTokens, type SignedInteger } from './generated/models.js';

export type CatalogResource = 'track' | 'album' | 'artist' | 'playlist';
type Fields = Record<string, unknown>;
const attribution = { id: 'string', uri: 'string', name: 'string', external_urls: 'links' };
const schemas: Record<string, Record<string, string>> = {
  playlistItems: { limit: 'int', offset: 'int', total: 'int', next: '?string', items: '[]playlistItem' },
  playlistItem: { added_at: '?string', added_by: '?owner', is_local: 'bool', item: '?track' },
  links: { spotify: 'string' },
  owner: { id: 'string' },
  artist: { ...attribution, genres: '[]string' },
  album: {
    ...attribution,
    release_date: 'string',
    release_date_precision: 'string',
    artists: '[]artist',
    total_tracks: 'int',
  },
  track: {
    ...attribution,
    type: 'string',
    artists: '[]artist',
    album: '?album',
    duration_ms: 'int',
    explicit: 'bool',
    is_playable: '?bool',
    is_local: 'bool',
    disc_number: 'int',
    track_number: 'int',
  },
  playlist: {
    id: 'string',
    name: 'string',
    description: 'string',
    owner: 'owner',
    external_urls: 'links',
    snapshot_id: 'string',
    public: '?bool',
  },
};
for (const resource of ['track', 'artist', 'album', 'playlist'])
  schemas[resource + 'Page'] = { limit: 'int', offset: 'int', total: 'int', items: '[]' + resource };

function fold(name: string): string {
  return name.replace(/[A-ZſK]/g, (c) => (c === 'ſ' ? 's' : c === 'K' ? 'k' : c.toLowerCase()));
}
function members(node: Node): Array<[string, Node]> {
  if (node.type === 'null') return [];
  if (node.type !== 'object') throw new TypeError('invalid Spotify object');
  return (node.children ?? []).map((property) => {
    const [key, value] = property.children ?? [];
    if (typeof key?.value !== 'string' || !value) throw new TypeError('invalid Spotify field');
    return [fold(key.value), value];
  });
}

/** Read recognized provider fields in order and preserve every signed integer token. */
export function catalogResponse(
  body: Uint8Array,
  resource: CatalogResource | 'playlistItems',
  page: boolean,
  search: boolean,
): Fields {
  const text = Buffer.from(body).toString('utf8');
  const errors: ParseError[] = [];
  const root = parseTree(text, errors, { disallowComments: true, allowTrailingComma: false });
  if (!root || errors.length) throw new TypeError('invalid Spotify JSON');
  let source = root;
  if (search) {
    const match = members(root)
      .reverse()
      .find(([key]) => key === resource + 's');
    if (!match) throw new TypeError('missing Spotify search results');
    source = match[1];
  }
  return readFields(text, resource + (page ? 'Page' : ''), source, {});
}
function readFields(text: string, shape: string, node: Node, record: Fields): Fields {
  const schema = schemas[shape]!;
  for (const [key, member] of members(node)) {
    if (Object.hasOwn(schema, key)) record[key] = readValue(text, schema[key]!, member, record[key]);
  }
  return record;
}
function readValue(text: string, shape: string, node: Node, previous: unknown): unknown {
  if (shape.startsWith('?'))
    return node.type === 'null' ? null : readValue(text, shape.slice(1), node, previous);
  if (shape.startsWith('[]')) {
    if (node.type === 'null') return null;
    if (node.type !== 'array') throw new TypeError('invalid Spotify array');
    return (node.children ?? []).map((item, index) =>
      readValue(text, shape.slice(2), item, Array.isArray(previous) ? previous[index] : undefined),
    );
  }
  if (node.type === 'null') return previous;
  if (shape === 'int') {
    if (node.type !== 'number') throw new TypeError('invalid Spotify integer');
    return decodeSignedInteger(parseJSONNumberTokens(text.slice(node.offset, node.offset + node.length)));
  }
  if (shape === 'string') {
    if (typeof node.value !== 'string') throw new TypeError('invalid Spotify string');
    return Buffer.from(node.value).toString();
  }
  if (shape === 'bool') {
    if (node.type !== 'boolean') throw new TypeError('invalid Spotify boolean');
    return node.value;
  }
  return readFields(text, shape, node, (previous ?? {}) as Fields);
}

export function integer(source: Fields, field: string): SignedInteger {
  return decodeSignedInteger(source[field] ?? 0);
}
export function wide(value: SignedInteger): bigint {
  return BigInt(typeof value === 'number' ? value : value.rawJSON);
}
