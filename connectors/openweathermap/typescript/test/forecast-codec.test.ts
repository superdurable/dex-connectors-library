// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { expect, it } from 'vitest';
import { forecastJSONCodec, type ForecastOutput } from '../src/index.js';

it('keeps timestamps exact without treating a floating-point temperature as an integer field', () => {
  const codec = forecastJSONCodec<ForecastOutput>();
  const data = '{"city":"","entries":[{"timestamp":9223372036854775807,"temperature":10000000000000000}]}';
  const forecast = codec.decode({ kind: 'json', data });
  expect(forecast.entries?.[0]?.temperature).toBe(1e16);
  expect(codec.encode(forecast).data).toBe(data);
  expect(() => codec.encode({ city: '', entries: [{ timestamp: 2 ** 63, temperature: 0 }] })).toThrow();
});
