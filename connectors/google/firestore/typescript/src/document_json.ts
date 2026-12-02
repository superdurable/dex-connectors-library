// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

const jsonToken = /"(?:[^"\\]|\\.)*"|[{}[\]:,]|[^"{}[\]:, \t\r\n]+/g;
const htmlEscapes: Record<string, string> = {
  '<': '\\u003c', '>': '\\u003e', '&': '\\u0026', '\u2028': '\\u2028', '\u2029': '\\u2029',
};

/** Remove JSON whitespace without changing the encoding of field names or numbers. */
export function compact(source: string): string { return (source.match(jsonToken) ?? []).join(''); }

/** Encode sorted object keys and compact JSON values. */
export function encodeObject(fields: ReadonlyMap<string, string>): string {
  const entries = [...fields].sort(([left], [right]) => Buffer.compare(Buffer.from(left), Buffer.from(right)));
  return ('{' + entries.map(([key, value]) => JSON.stringify(key) + ':' + compact(value)).join(',') + '}')
    .replace(/[<>&\u2028\u2029]/g, character => htmlEscapes[character]!);
}

function valueEnd(tokens: readonly string[], start: number): number {
  if (tokens[start] !== '{' && tokens[start] !== '[') return start + 1;
  let depth = 0;
  for (let index = start; index < tokens.length; index++) {
    const token = tokens[index];
    if (token === '{' || token === '[') depth++;
    if (token === '}' || token === ']') depth--;
    if (depth === 0) return index + 1;
  }
  throw new TypeError('invalid JSON value');
}

/** Return raw values of a validated object, accepting a null object as empty. */
export function rawFields(source: string): Map<string, string> {
  const document: unknown = JSON.parse(source);
  if (document === null) return new Map();
  if (!isObject(document)) throw new TypeError('expected a JSON object');
  const tokens = source.match(jsonToken) ?? [];
  const result = new Map<string, string>();
  for (let index = 1; index < tokens.length - 1;) {
    const key = JSON.parse(tokens[index]!) as string;
    const start = index + 2;
    const end = valueEnd(tokens, start);
    result.set(key, tokens.slice(start, end).join(''));
    index = end + 1;
  }
  return result;
}

/** Return the raw values in a JSON array within the configured page bound. */
export function rawItems(source: string, maximum: number): string[] {
  const document: unknown = JSON.parse(source);
  if (document === null) return [];
  if (!Array.isArray(document) || document.length > maximum) throw new TypeError('invalid array');
  const tokens = source.match(jsonToken) ?? [];
  const result: string[] = [];
  for (let index = 1; index < tokens.length - 1;) {
    const end = valueEnd(tokens, index);
    result.push(tokens.slice(index, end).join(''));
    index = end + 1;
  }
  return result;
}

/** Report whether the decoded value is a JSON object. */
export function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}
