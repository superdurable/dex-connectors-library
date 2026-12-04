// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { ContactMetadata } from './generated/models.js';

/** UUID syntax shared by the provider contact, list, and activity IDs. */
export const contactIDPattern = /^[a-fA-F0-9]{8}-(?:[a-fA-F0-9]{4}-){3}[a-fA-F0-9]{12}$(?![\s\S])/;

function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}
function optionalString(value: unknown): string | undefined {
  return value === undefined || value === null || value === '' ? undefined : typeof value === 'string' ? value : undefined;
}
/** Decode only the selected contact fields from a provider object. */
export function decodeContactDocument(raw: unknown): ContactMetadata | undefined {
  if (!isObject(raw) || typeof raw.contact_id !== 'string' || !contactIDPattern.test(raw.contact_id)) return undefined;
  const email: unknown = raw.email_address ?? {};
  if (!isObject(email)) return undefined;
  const fields = [raw.first_name, raw.last_name, email.address, email.permission_to_send];
  if (fields.some(value => value !== undefined && value !== null && typeof value !== 'string')) return undefined;
  const result: ContactMetadata = { contactId: raw.contact_id };
  const address = optionalString(email.address);
  const firstName = optionalString(raw.first_name);
  const lastName = optionalString(raw.last_name);
  const permission = optionalString(email.permission_to_send);
  if (address) result.emailAddress = address;
  if (firstName) result.firstName = firstName;
  if (lastName) result.lastName = lastName;
  if (permission) result.emailPermission = permission;
  return result;
}
