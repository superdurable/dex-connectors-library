// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type * as Models from './generated/models.js';
import * as routes from './resource-paths.js';
import * as records from './resource-fields.js';
import simpleFoldClasses from './unicode-simple-fold.json' with { type: 'json' };

const simpleFoldMap = new Map<string, string>();
for (const group of simpleFoldClasses) {
  const characters = Array.from(group);
  for (const character of characters) simpleFoldMap.set(character, characters[0]!);
}

type Lookup = (path: string) => Promise<unknown>;

export async function createContact(
  lookup: Lookup,
  input: Models.CreateContactInput,
): Promise<void> {
  const value = await lookup(routes.getContact({ idOrEmail: input.email }));
  if (value !== undefined) {
    const record = records.decodeContact(value);
    if (!record.id || !record.email) throw new TypeError('missing resource identity');
  }
}
export async function createInbox(lookup: Lookup, input: Models.CreateInboxInput): Promise<void> {
  const value = await lookup(routes.getInbox({ id: input.emailAddress }));
  if (value !== undefined) {
    const record = records.decodeInbox(value);
    if (!record.id || !record.email_address) throw new TypeError('missing resource identity');
  }
}
export async function createSuppression(
  lookup: Lookup,
  input: Models.CreateSuppressionInput,
): Promise<void> {
  const value = await lookup(routes.getSuppression({ suppression: input.email }));
  if (value !== undefined) {
    const record = records.decodeSuppression(value);
    if (!record.id || !record.email) throw new TypeError('missing resource identity');
  }
}
export async function batchAddSuppressions(
  lookup: Lookup,
  input: Models.BatchAddSuppressionsInput,
): Promise<void> {
  for (const email of input.emails ?? []) {
    const value = await lookup(routes.getSuppression({ suppression: email }));
    if (value === undefined) return;
    const record = records.decodeSuppression(value);
    if (!record.id || !record.email) throw new TypeError('missing suppression identity');
    const stored = record.email;
    if (!sameFoldedText(stored, email)) return;
  }
}
export async function sendBroadcast(
  lookup: Lookup,
  input: Models.SendBroadcastInput,
): Promise<void> {
  const value = await lookup(routes.getBroadcast({ id: input.id }));
  if (value !== undefined && records.decodeBroadcast(value).id !== input.id)
    throw new TypeError('broadcast identifier differs');
}
function sameFoldedText(left: string, right: string): boolean {
  return Array.from(left, foldCharacter).join('') === Array.from(right, foldCharacter).join('');
}

function foldCharacter(character: string): string {
  return simpleFoldMap.get(character) ?? character;
}
