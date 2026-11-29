// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import {
  RequestLogSchema,
  decodeSignedInteger,
  exactIntegerJSONCodec,
  parseJSONNumberTokens,
} from '../src/generated/models.js';

describe('Resend signed integer results', () => {
  const codec = exactIntegerJSONCodec(RequestLogSchema.parse);
  function log(status: string): string {
    return (
      '{"id":"log","created_at":"","endpoint":"/test","method":"GET","response_status":' +
      status +
      ',"user_agent":null}'
    );
  }

  it.each(['9223372036854775807', '-9223372036854775808', '9007199254740993', '-9007199254740993'])(
    'preserves %s as a JSON number through the typed codec',
    (status) => {
      const value = codec.decode({ kind: 'json', data: log(status) });
      expect(value.response_status).toEqual(parseJSONNumberTokens(status));
      expect(codec.encode(value).data).toBe(log(status));
    },
  );

  it.each(['-0', '0', '9007199254740991', '-9007199254740991'])('uses a number for %s', (status) => {
    expect(decodeSignedInteger(parseJSONNumberTokens(status))).toBe(Number(status) || 0);
  });

  it.each(['9223372036854775808', '-9223372036854775809', '2.0', '2e0', '0.5', '"10"', '{"rawJSON":"10"}'])(
    'rejects invalid provider integer %s',
    (status) => {
      expect(() => decodeSignedInteger(parseJSONNumberTokens(status))).toThrow();
    },
  );

  it('rejects a rounded JavaScript number when writing a result', () => {
    expect(() => exactIntegerJSONCodec<number>().encode(Number.MAX_SAFE_INTEGER + 1)).toThrow();
  });
});
