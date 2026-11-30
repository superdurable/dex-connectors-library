// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { parseTree, type Node, type ParseError } from 'jsonc-parser';
import {
  decodeSignedInteger,
  parseJSONNumberTokens,
  type SignedInteger,
  type GetDailyPushReportOutput,
} from './generated/models.js';

function document(body: Uint8Array | undefined): { text: string; root: Node } {
  const text = Buffer.from(body ?? []).toString('utf8');
  const errors: ParseError[] = [];
  const root = parseTree(text, errors, { disallowComments: true });
  if (errors.length || !root || root.type !== 'object') throw new TypeError('Invalid Getui envelope');
  return { text, root };
}
function fields(node: Node): Array<[string, Node]> {
  if (node.type === 'null') return [];
  if (node.type !== 'object') throw new TypeError('Expected a Getui object');
  return (node.children ?? []).map((property) => {
    const [name, value] = property.children ?? [];
    if (!name || typeof name.value !== 'string' || !value) throw new TypeError('Invalid Getui field');
    return [name.value, value];
  });
}
function key(name: string) {
  return name.replace(/[A-ZſK]/g, (c) => (c === 'ſ' ? 's' : c === 'K' ? 'k' : c.toLowerCase()));
}
function integer(text: string, node: Node): SignedInteger | undefined {
  if (node.type === 'null') return undefined;
  if (node.type !== 'number') throw new TypeError('Invalid Getui integer');
  return decodeSignedInteger(parseJSONNumberTokens(text.slice(node.offset, node.offset + node.length)));
}
function string(node: Node): string {
  if (node.type !== 'string') throw new TypeError('Invalid Getui token field');
  return node.value as string;
}
/** Read the auth result, including the exact decimal token expiry. */
export function tokenReply(body: Uint8Array | undefined) {
  const { text, root } = document(body);
  let code: SignedInteger | undefined;
  let token = '',
    expiry = '';
  for (const [name, member] of fields(root)) {
    if (key(name) === 'code') code = integer(text, member);
    if (key(name) === 'data')
      for (const [label, value] of fields(member)) {
        if (value.type === 'null') continue;
        if (key(label) === 'token') token = string(value);
        if (key(label) === 'expire_time') expiry = string(value);
      }
  }
  if (code === undefined) throw new TypeError('Missing Getui status');
  return { code, token, expiry };
}
const counters = ['request_num', 'msg_num', 'target_num', 'receive_num', 'display_num', 'click_num'];
/** Decode one day of signed 64-bit counters, including the unavailable display count. */
export function reportReply(
  body: Uint8Array | undefined,
  date: string,
): { code: SignedInteger; output?: GetDailyPushReportOutput } {
  const { text, root } = document(body);
  let code: SignedInteger | undefined;
  const days = new Map<string, Map<string, SignedInteger | undefined>>();
  for (const [name, member] of fields(root)) {
    if (key(name) === 'code') code = integer(text, member);
    if (key(name) !== 'data') continue;
    if (member.type === 'null') days.clear();
    for (const [day, entry] of fields(member)) {
      const totals = new Map<string, SignedInteger | undefined>();
      for (const [label, total] of fields(entry)) {
        if (key(label) !== 'total') continue;
        for (const [counter, value] of fields(total)) {
          const id = key(counter);
          if (counters.includes(id)) totals.set(id, integer(text, value));
        }
      }
      days.set(day, totals);
    }
  }
  if (code === undefined) throw new TypeError('Missing Getui status');
  const day = days.get(date);
  if (days.size !== 1 || !day) return { code };
  if (code !== 0) return { code };
  const count = (name: string): SignedInteger => {
    const value = day.get(name);
    if (
      value === undefined ||
      BigInt(typeof value === 'number' ? value : value.rawJSON) < (name === 'display_num' ? -1n : 0n)
    )
      throw new TypeError('Invalid daily total');
    return value;
  };
  return {
    code,
    output: {
      date,
      requestCount: count('request_num'),
      eligibleMessageCount: count('msg_num'),
      sentCount: count('target_num'),
      receivedCount: count('receive_num'),
      displayedCount: count('display_num'),
      clickedCount: count('click_num'),
    },
  };
}
