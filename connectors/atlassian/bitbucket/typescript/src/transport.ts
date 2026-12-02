// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/** One bounded Bitbucket exchange or sanitized request failure. */
export interface WriteExchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'transport' | 'tooLarge' | 'read';
}

/** Internal transport for Bitbucket Mutations. */
export const prepareWrite = Symbol('prepareWrite');
