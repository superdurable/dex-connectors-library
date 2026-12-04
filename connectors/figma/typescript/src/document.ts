// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { jsonCodec, type Codec } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import type { File, FileNodes } from './generated/models.js';

/** Parse a Figma document without rounding or rewriting its JSON numbers. */
export function parseDocumentNumbers(text: string): unknown {
  const { rawJSON } = JSON as typeof JSON & { rawJSON(source: string): unknown };
  return JSON.parse(text, (_key, value: unknown, context?: { source?: string }) =>
    typeof value === 'number' && context?.source !== undefined ? rawJSON(context.source) : value);
}

/** Preserve raw JSON number tokens when Dex restores a file or selected-node Query result. */
export function figmaDocumentResultCodec<T extends File | FileNodes>(): Codec<QueryResult<T>> {
  return {
    ...jsonCodec<QueryResult<T>>(),
    decode(wire) {
      if (wire.kind !== 'json') throw new TypeError('expected a Figma JSON result');
      return parseDocumentNumbers(wire.data) as QueryResult<T>;
    },
  };
}
