// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { parseTree, type Node, type ParseError } from 'jsonc-parser';

type Fields = Record<string, unknown>;
const schemas: Record<string, Record<string, string>> = {
  "project": {
    "id": "int",
    "name": "string"
  },
  "projectDetails": {
    "id": "int",
    "name": "string",
    "dock": "[]dock"
  },
  "dock": {
    "id": "int",
    "name": "string"
  },
  "todo": {
    "id": "int",
    "content": "string",
    "completed": "bool"
  },
  "todoDetails": {
    "id": "int",
    "content": "string",
    "completed": "bool",
    "description": "string",
    "due_on": "string",
    "starts_on": "string",
    "assignees": "[]identity",
    "completion_subscribers": "[]identity"
  },
  "identity": {
    "id": "int"
  },
  "message": {
    "id": "int",
    "title": "string",
    "content": "string",
    "status": "string"
  },
  "todoList": {
    "id": "int",
    "title": "string",
    "description": "string"
  },
  "enrollment": {"id":"int", "name":"string","email_address":"string","status":"string"},
  "person": {
    "id": "int",
    "name": "string",
    "email_address": "string"
  },
  "scheduleEntry": {
    "id": "int",
    "summary": "string",
    "description": "string",
    "starts_at": "string",
    "ends_at": "string",
    "status": "string",
    "all_day": "bool"
  }
};

function fold(name: string): string {
  return name.replace(/[A-ZſK]/g, (c) => (c === 'ſ' ? 's' : c === 'K' ? 'k' : c.toLowerCase()));
}
function members(node: Node): Array<[string, Node]> {
  if (node.type === 'null') return [];
  if (node.type !== 'object') throw new TypeError('invalid Basecamp object');
  return (node.children ?? []).map((property) => {
    const [key, value] = property.children ?? [];
    if (typeof key?.value !== 'string' || !value) throw new TypeError('invalid Basecamp field');
    return [fold(key.value), value];
  });
}

/** Read recognized provider fields in order and validate the syntax and range of each signed integer. */
export function resourceRecords(body: Uint8Array, shape: string, page: boolean): Fields[] {
  const text = Buffer.from(body).toString('utf8');
  const errors: ParseError[] = [];
  const root = parseTree(text, errors, { disallowComments: true, allowTrailingComma: false });
  if (!root || errors.length) throw new TypeError('invalid Basecamp JSON');
  if (!page) return [readFields(text, shape, root, {})];
  if (root.type !== 'array') throw new TypeError('invalid Basecamp page');
  return (root.children ?? []).map(item => readFields(text, shape, item, {}));
}
function readFields(text: string, shape: string, node: Node, record: Fields): Fields {
  const schema = schemas[shape]!;
  for (const [key, member] of members(node)) {
    if (Object.hasOwn(schema, key)) record[key] = readValue(text, schema[key]!, member, record[key]);
  }
  return record;
}
function readValue(text: string, shape: string, node: Node, previous: unknown): unknown {
  if (shape.startsWith('[]')) {
    if (node.type === 'null') return null;
    if (node.type !== 'array') throw new TypeError('invalid Basecamp array');
    return (node.children ?? []).map((item, index) =>
      readValue(text, shape.slice(2), item, Array.isArray(previous) ? previous[index] : undefined),
    );
  }
  if (node.type === 'null') return previous ?? (Object.hasOwn(schemas, shape) ? {} : undefined);
  if (shape === 'int') {
    if (node.type !== 'number') throw new TypeError('invalid Basecamp integer');
    const token = text.slice(node.offset, node.offset + node.length);
    if (token.length > 20 || !/^-?\d+$/.test(token)) throw new TypeError('invalid Basecamp integer');
    const value = BigInt(token);
    if (value < -(1n << 63n) || value >= 1n << 63n) throw new RangeError('invalid Basecamp integer');
    return value;
  }
  if (shape === 'bool') {
    if (node.type !== 'boolean') throw new TypeError('invalid Basecamp boolean');
    return node.value;
  }
  if (shape === 'string') {
    if (typeof node.value !== 'string') throw new TypeError('invalid Basecamp string');
    return Buffer.from(node.value).toString();
  }
  return readFields(text, shape, node, (previous ?? {}) as Fields);
}
