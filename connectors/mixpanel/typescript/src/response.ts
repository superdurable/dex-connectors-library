// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

const nativeJSON = JSON as JSON & { isRawJSON(value: unknown): value is Readonly<{rawJSON: string}> };

/** Identify numeric tokens before inspecting their exact JSON spelling. */
export function isRawNumber(value: unknown): value is Readonly<{rawJSON: string}> { return nativeJSON.isRawJSON(value); }

/** Read a provider object using Go-compatible case-insensitive field names. */
export function providerObject(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== 'object' || Array.isArray(value) || nativeJSON.isRawJSON(value)) throw new TypeError();
  return Object.fromEntries(Object.entries(value).map(([key, field]) => [key.toLowerCase(), field]));
}
