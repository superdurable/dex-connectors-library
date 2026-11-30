// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { parseTree, type Node, type ParseError } from 'jsonc-parser';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';

type Fields = Record<string, unknown>;
const schemas: Record<string, Record<string, string>> = {
  envelope: { code: '?int', result: 'result' },
  result: { totalcount: 'int', data: '[]device' },
  device: {
    did: 'string', parentdid: 'string', positionid: 'string', model: 'string', modeltype: 'int',
    state: '?int', firmwareversion: 'string', devicename: 'string', timezone: 'string',
  },
};

function fold(name: string): string {
  return name.replace(/[A-ZſK]/g, (c) => (c === 'ſ' ? 's' : c === 'K' ? 'k' : c.toLowerCase()));
}
function members(node: Node): Array<[string, Node]> {
  if (node.type === 'null') return [];
  if (node.type !== 'object') throw new TypeError('invalid Aqara object');
  return (node.children ?? []).map((property) => {
    const [key, value] = property.children ?? [];
    if (typeof key?.value !== 'string' || !value) throw new TypeError('invalid Aqara field');
    return [fold(key.value), value];
  });
}

/** Read recognized provider fields in order and preserve every signed integer token. */
export function deviceResponse(body: Uint8Array): Fields {
  const text = Buffer.from(body).toString('utf8');
  const errors: ParseError[] = [];
  const root = parseTree(text, errors, { disallowComments: true, allowTrailingComma: false });
  if (!root || errors.length) throw new TypeError('invalid Aqara JSON');
  return readFields(text, 'envelope', root, {});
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
    if (node.type !== 'array') throw new TypeError('invalid Aqara array');
    return (node.children ?? []).map((item, index) =>
      readValue(text, shape.slice(2), item, Array.isArray(previous) ? previous[index] : undefined),
    );
  }
  if (node.type === 'null') return previous;
  if (shape === 'int') {
    if (node.type !== 'number') throw new TypeError('invalid Aqara integer');
    return decodeSignedInteger(parseJSONNumberTokens(text.slice(node.offset, node.offset + node.length)));
  }
  if (shape === 'string') {
    if (typeof node.value !== 'string') throw new TypeError('invalid Aqara string');
    return Buffer.from(node.value).toString();
  }
  return readFields(text, shape, node, (previous ?? {}) as Fields);
}
