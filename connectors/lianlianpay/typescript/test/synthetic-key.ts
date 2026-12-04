// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createPrivateKey } from 'node:crypto';

function inverse(value: bigint, modulus: bigint): bigint {
  let remainder = modulus, nextRemainder = value;
  let coefficient = 0n, nextCoefficient = 1n;
  while (nextRemainder !== 0n) {
    const quotient = remainder / nextRemainder;
    [remainder, nextRemainder] = [nextRemainder, remainder % nextRemainder];
    [coefficient, nextCoefficient] = [nextCoefficient, coefficient - quotient * nextCoefficient];
  }
  return (coefficient % modulus + modulus) % modulus;
}

function parameter(value: bigint): string {
  const hex = value.toString(16);
  return Buffer.from(hex.padStart(Math.ceil(hex.length / 2) * 2, '0'), 'hex').toString('base64url');
}

/** Reconstruct the synthetic RSA key used by the Go recording. */
export function syntheticMerchantKey(): string {
  const p = 0xd95674ae10520f2c3911db6026b0560bcb4905661ed758db2c9873b90b90346dc4d32d5817098a69fa8d6d7514b3f14093557b094157ef717161952a361250edn;
  const q = 0xd3083c06a05a7a1b98925fc3a98fdf424eb4fbf129ed86cb8061a2350abc262d9e25daca9088729976640e043a2a92885319470e2e1c9abf4b23eeee3a410c43n;
  const e = 65537n;
  const d = inverse(e, (p - 1n) * (q - 1n));
  return createPrivateKey({ format: 'jwk', key: {
    kty: 'RSA', n: parameter(p * q), e: parameter(e), d: parameter(d),
    p: parameter(p), q: parameter(q), dp: parameter(d % (p - 1n)),
    dq: parameter(d % (q - 1n)), qi: parameter(inverse(q, p)),
  } }).export({ format: 'pem', type: 'pkcs1' }).toString();
}
