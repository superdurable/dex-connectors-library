// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/** Bounded provider response or sanitized transport failure. */
export interface Exchange {
  status: number;
  body: Uint8Array;
  delay: number;
  error?: 'credential' | 'request' | 'tooLarge' | 'interrupted';
}

/** Internal authenticated request entry points. */
export const prepareRequest = Symbol('prepareRequest');
export const requestProvider = Symbol('requestProvider');
