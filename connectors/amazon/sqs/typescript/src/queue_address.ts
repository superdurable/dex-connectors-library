// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

const namePattern = /^[A-Za-z0-9_-]{1,80}$/;
const ownerPattern = /^[A-Za-z0-9_-]{1,64}$/;

/** Validate a standard or FIFO queue name. */
export function isValidQueueName(name: string): boolean {
  if (typeof name !== 'string' || name.length > 80 || /[\r\n]/.test(name)) return false;
  return namePattern.test(name.endsWith('.fifo') ? name.slice(0, -5) : name);
}

/** Parse the queue address that AWS or a compatible SQS service returned. */
export function parseQueueURL(queueUrl: string): { name: string; isFIFO: boolean; amazonRegion?: string } {
  if (typeof queueUrl !== 'string' || Buffer.byteLength(queueUrl) > 2048) throw new TypeError('queueUrl must be a queue URL');
  let parsed: URL;
  try { parsed = new URL(queueUrl); }
  catch { throw new TypeError('queueUrl must be a queue URL'); }
  if (!['https:', 'http:'].includes(parsed.protocol) || !parsed.hostname || parsed.username || parsed.password || parsed.search || parsed.hash || parsed.href !== queueUrl) {
    throw new TypeError('queueUrl must be a queue URL');
  }
  const match = /^\/([^/]+)\/([^/]+)$/.exec(parsed.pathname);
  if (!match || !ownerPattern.test(match[1] ?? '')) throw new TypeError('queueUrl must be a queue URL');
  const name = match[2] ?? '';
  if (!isValidQueueName(name)) {
    throw new TypeError('queueUrl must end with a queue name of 1 to 80 letters, digits, hyphens, and underscores, including any .fifo suffix');
  }
  const amazonRegion = /^sqs\.([a-z0-9-]+)\.amazonaws\.(?:com|com\.cn|eu)$/.exec(parsed.hostname)?.[1];
  return { name, isFIFO: name.endsWith('.fifo'), ...(amazonRegion ? { amazonRegion } : {}) };
}
