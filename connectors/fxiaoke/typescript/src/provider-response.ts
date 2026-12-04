// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { parseTree, type Node, type ParseError } from 'jsonc-parser';

type Fields = Record<string, unknown>;
const schemas: Record<string, Record<string, string>> = {
  envelope: { errorcode: '?int', data: '?catalog' },
  catalog: { objects: '[]object' },
  token: { errorcode: '?int', accesstoken: 'string', expiresin: 'int', ea: 'string' },
  object: { describeapiname: 'string', describedisplayname: 'string', isactive: '?bool' },
};

function fold(name: string): string {
  return name.replace(/[A-ZſK]/g, (c) => (c === 'ſ' ? 's' : c === 'K' ? 'k' : c.toLowerCase()));
}
function members(node: Node): Array<[string, Node]> {
  if (node.type === 'null') return [];
  if (node.type !== 'object') throw new TypeError('invalid FXiaoke object');
  return (node.children ?? []).map((property) => {
    const [key, value] = property.children ?? [];
    if (typeof key?.value !== 'string' || !value) throw new TypeError('invalid FXiaoke field');
    return [fold(key.value), value];
  });
}

/** Read recognized provider fields in order and validate the syntax and range of each signed integer. */
export function providerResponse(body: Uint8Array, shape: 'envelope' | 'token'): Fields {
  const text = Buffer.from(body).toString('utf8');
  const errors: ParseError[] = [];
  const root = parseTree(text, errors, { disallowComments: true, allowTrailingComma: false });
  if (!root || errors.length) throw new TypeError('invalid FXiaoke JSON');
  return readFields(text, shape, root, {});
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
    if (node.type !== 'array') throw new TypeError('invalid FXiaoke array');
    return (node.children ?? []).map((item, index) =>
      readValue(text, shape.slice(2), item, Array.isArray(previous) ? previous[index] : undefined),
    );
  }
  if (node.type === 'null') return previous;
  if (shape === 'int') {
    if (node.type !== 'number') throw new TypeError('invalid FXiaoke integer');
    const token = text.slice(node.offset, node.offset + node.length);
    if (token.length > 20 || !/^-?\d+$/.test(token)) throw new TypeError('invalid FXiaoke integer');
    const value = BigInt(token);
    if (value < -(1n << 63n) || value >= 1n << 63n) throw new RangeError('invalid FXiaoke integer');
    // Only small status codes and token lifetimes affect the public outcome.
    return Number(value);
  }
  if (shape === 'bool') {
    if (node.type !== 'boolean') throw new TypeError('invalid FXiaoke boolean');
    return node.value;
  }
  if (shape === 'string') {
    if (typeof node.value !== 'string') throw new TypeError('invalid FXiaoke string');
    return Buffer.from(node.value).toString();
  }
  return readFields(text, shape, node, (previous ?? {}) as Fields);
}
