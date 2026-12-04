// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

function providerFields(value: unknown): Record<string, unknown> {
  if (value === null || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('Expected a Todoist object');
  return Object.fromEntries(Object.entries(value).map(([key, field]) => [key.toLowerCase(), field]));
}

function commandText(fields: Record<string, unknown>, key: string): string {
  const value = fields[key];
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('Invalid Todoist command status');
  return value;
}

/** Confirm that a complete Todoist error explicitly refused the attempted write. */
export function confirmsWriteRefusal(body: Uint8Array): boolean {
  try {
    const fields = providerFields(JSON.parse(Buffer.from(body).toString()));
    const error = commandText(fields, 'error');
    const code = commandText(fields, 'error_code');
    return !commandText(fields, 'id') && Boolean(error || code);
  } catch { return false; }
}

/** Read the outcome of this UUID from Todoist's Sync envelope. */
export function closeCommandStatus(body: Uint8Array, commandID: string): 'closed' | 'notFound' | 'providerRejected' | undefined {
  try {
    // Go accepts only the literal "ok" and decodes http_code into a signed integer.
    const envelope: unknown = JSON.parse(Buffer.from(body).toString(), (key: string, value: unknown, context?: {source?: string}) => {
      if (key === commandID && value === 'ok' && context?.source !== '"ok"') return null;
      if (key.toLowerCase() === 'http_code' && typeof value === 'number') {
        const token = context?.source ?? '';
        if (token.length > 20 || !/^-?\d+$/.test(token)) return NaN;
        const code = BigInt(token);
        if (code < -(1n << 63n) || code >= (1n << 63n)) return NaN;
      }
      return value;
    });
    const statuses = providerFields(envelope).sync_status;
    if (statuses === null || typeof statuses !== 'object' || Array.isArray(statuses)) return undefined;
    const status: unknown = (statuses as Record<string, unknown>)[commandID];
    if (status === 'ok') return 'closed';
    const fields = providerFields(status);
    const error = commandText(fields, 'error'), code = commandText(fields, 'error_code'), http = fields.http_code;
    if (http != null && !Number.isInteger(http)) return undefined;
    if (http === 404 || error.toLowerCase() === 'item_not_found' || code.toLowerCase() === 'item_not_found')
      return 'notFound';
    if ((http === 400 || http === 401 || http === 403) && (error || code))
      return 'providerRejected';
  } catch { return undefined; }
  return undefined;
}
