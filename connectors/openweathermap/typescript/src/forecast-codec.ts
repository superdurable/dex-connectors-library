// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { Codec } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { decodeSignedInteger, type ForecastOutput } from './generated/models.js';

const nativeJSON = JSON as typeof JSON & {
  rawJSON(source: string): Readonly<{ rawJSON: string }>;
};

/** Retain signed 64-bit forecast timestamps and floating-point temperatures across a Dex Step boundary. */
export function forecastJSONCodec<T extends ForecastOutput | QueryResult<ForecastOutput>>(): Codec<T> {
  return {
    typeName: 'json', wireKind: 'json',
    encode(value) {
      const data = JSON.stringify(value, (name, field: unknown) =>
        name === 'timestamp' ? decodeSignedInteger(field) : field);
      return { kind: 'json', data };
    },
    decode(wire) {
      if (wire.kind !== 'json' || typeof wire.data !== 'string') throw new TypeError('expected Dex JSON wire data');
      return JSON.parse(wire.data, (name, field: unknown, context?: { source?: string }) => {
        if (name !== 'timestamp') return field;
        if (typeof field !== 'number' || context?.source === undefined) throw new TypeError('expected a JSON timestamp');
        return decodeSignedInteger(nativeJSON.rawJSON(context.source));
      }) as T;
    },
  };
}
