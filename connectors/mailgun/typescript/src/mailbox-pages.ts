// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { parseTree, type Node, type ParseError } from 'jsonc-parser';
import {
  decodeSignedInteger,
  parseJSONNumberTokens,
  type Domain,
  type Event,
  type DomainsOutput,
  type EventsOutput,
  type SignedInteger,
} from './generated/models.js';

function fields(node: Node): Array<[string, Node]> {
  if (node.type !== 'object') throw new TypeError('Expected a Mailgun object');
  return (node.children ?? []).map((property) => {
    const [name, value] = property.children ?? [];
    if (!name || typeof name.value !== 'string' || !value) throw new TypeError('Invalid Mailgun field');
    return [
      name.value.replace(/[A-ZſK]/g, (c: string) => (c === 'ſ' ? 's' : c === 'K' ? 'k' : c.toLowerCase())),
      value,
    ];
  });
}
function page<T>(bytes: Uint8Array, decode: (node: Node) => T, counted: boolean) {
  const text = Buffer.from(bytes).toString('utf8');
  const errors: ParseError[] = [];
  const root = parseTree(text, errors, { disallowComments: true });
  if (errors.length || !root) throw new TypeError('Invalid Mailgun response');
  let items: T[] | undefined;
  let totalCount: SignedInteger | undefined;
  for (const [name, member] of fields(root)) {
    if (name === 'items') {
      if (member.type === 'null') {
        items = undefined;
        continue;
      }
      if (member.type !== 'array') throw new TypeError('Invalid Mailgun page');
      items = (member.children ?? []).map(decode);
    } else if (counted && name === 'total_count') {
      totalCount =
        member.type === 'null'
          ? undefined
          : decodeSignedInteger(
              parseJSONNumberTokens(text.slice(member.offset, member.offset + member.length)),
            );
    }
  }
  if (!items) throw new TypeError('Missing Mailgun page');
  return { items, totalCount };
}
function stringField(node: Node): string {
  if (node.type !== 'string') throw new TypeError('Invalid Mailgun string');
  return node.value as string;
}
/** Decode one events page with the provider’s typed JSON field rules. */
export function eventsPage(bytes: Uint8Array): EventsOutput {
  const { items } = page(
    bytes,
    (item): Event => {
      const event = { id: '', event: '', timestamp: 0 };
      if (item.type !== 'null')
        for (const [key, member] of fields(item)) {
          if (member.type === 'null') continue;
          if (key === 'id' || key === 'event') event[key] = stringField(member);
          else if (key === 'timestamp') {
            if (member.type !== 'number' || !Number.isFinite(member.value))
              throw new TypeError('Invalid event timestamp');
            event.timestamp = member.value as number;
          }
        }
      return event;
    },
    false,
  );
  return { events: items };
}
/** Decode one domains page and retain the exact signed account count. */
export function domainsPage(bytes: Uint8Array): DomainsOutput {
  const { items, totalCount } = page(
    bytes,
    (item): Domain => {
      const domain = { name: '', state: '' };
      if (item.type !== 'null')
        for (const [key, member] of fields(item)) {
          if (member.type !== 'null' && (key === 'name' || key === 'state'))
            domain[key] = stringField(member);
        }
      return domain;
    },
    true,
  );
  if (totalCount === undefined) throw new TypeError('Missing domain count');
  return { domains: items, totalCount };
}
