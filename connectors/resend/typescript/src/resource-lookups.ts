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

type Lookup = (path: string, allowNullDetail?: boolean) => Promise<unknown>;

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

async function* collectionRecords<T extends { id: string }>(
  lookup: Lookup,
  route: (page: { limit: number; after: string }) => string,
  decode: (value: unknown) => { data: T[] | null; has_more: boolean },
): AsyncGenerator<T> {
  let after = '';
  for (let pageNumber = 0; pageNumber < 100; pageNumber++) {
    const value = await lookup(route({ limit: 100, after }));
    const page = decode(value);
    if (!page.data) throw new TypeError('missing resource collection');
    yield* page.data;
    if (!page.has_more) return;
    const last = page.data.at(-1);
    if (!last || last.id === after) throw new TypeError('collection cursor did not advance');
    after = last.id;
  }
  throw new TypeError('collection exceeded read-back page limit');
}

export async function createSegment(
  lookup: Lookup,
  input: Models.CreateSegmentInput,
): Promise<void> {
  for await (const segment of collectionRecords(
    lookup,
    routes.listSegments,
    records.decodeSegmentPage,
  )) {
    if (sameFoldedText(segment.name, input.name)) return;
  }
}

export async function createTopic(lookup: Lookup, input: Models.CreateTopicInput): Promise<void> {
  for await (const topic of collectionRecords(lookup, routes.listTopics, records.decodeTopicPage)) {
    if (sameFoldedText(topic.name, input.name)) return;
  }
}

export async function createContactProperty(
  lookup: Lookup,
  input: Models.CreateContactPropertyInput,
): Promise<void> {
  for await (const property of collectionRecords(
    lookup,
    routes.listContactProperties,
    records.decodeContactPropertyPage,
  )) {
    if (property.key === input.key) return;
  }
}

export async function createDomain(lookup: Lookup, input: Models.CreateDomainInput): Promise<void> {
  const value = await lookup('/domains');
  if (value === undefined) return;
  const page = records.decodeDomainPage(value);
  if (
    page.has_more &&
    !page.data?.some((domain) => domain.id && sameFoldedText(domain.name, input.name))
  )
    throw new TypeError('domain lookup is incomplete');
}

export async function createDomainClaim(
  lookup: Lookup,
  input: Models.CreateDomainClaimInput,
): Promise<void> {
  const value = await lookup('/domains');
  if (value === undefined) return;
  const page = records.decodeDomainPage(value);
  const domain = page.data?.find((item) => sameFoldedText(item.name, input.name));
  if (domain) {
    const claim = await lookup(routes.getDomainClaim({ domainId: domain.id }));
    if (claim !== undefined) records.decodeVerifiedDomainClaim(claim);
  } else if (page.has_more) throw new TypeError('domain lookup is incomplete');
}

export async function createInboxLabel(
  lookup: Lookup,
  input: Models.CreateInboxLabelInput,
): Promise<void> {
  const value = await lookup(routes.listInboxLabels(input));
  if (value !== undefined) records.decodeInboxLabelList(value);
}

export async function createWebhook(
  lookup: Lookup,
  input: Models.CreateWebhookInput,
): Promise<void> {
  let confirmedId = '';
  for await (const webhook of collectionRecords(
    lookup,
    routes.listWebhooks,
    records.decodeWebhookPage,
  )) {
    if (
      webhook.endpoint === input.endpoint &&
      webhook.events?.length === input.events?.length &&
      webhook.events?.every((event, i) => event === input.events?.[i])
    ) {
      if (confirmedId) return;
      confirmedId = webhook.id;
    }
  }
}

export async function createEvent(lookup: Lookup, input: Models.CreateEventInput): Promise<void> {
  let confirmedId = '';
  for await (const event of collectionRecords(lookup, routes.listEvents, (page) =>
    records.decodeEventPage(page, true),
  )) {
    if (event.name !== input.name || !sameSchema(event.schema, input.schema)) continue;
    if (confirmedId) return;
    confirmedId = event.id;
  }
}

function sameSchema(
  stored: Models.Event['schema'],
  requested: Models.CreateEventInput['schema'],
): boolean {
  if (stored == null || requested == null) return stored == null && requested == null;
  return (
    Object.keys(stored).length === Object.keys(requested).length &&
    Object.entries(requested).every(
      ([key, value]) => Object.hasOwn(stored, key) && stored[key] === value,
    )
  );
}

async function lookupDetail(lookup: Lookup, collection: string, id: string): Promise<unknown> {
  const document = await lookup(routes.detailPath(collection, id), true);
  if (document === undefined) throw new TypeError('resource detail unavailable');
  return document;
}

export async function createBroadcast(
  lookup: Lookup,
  input: Models.CreateBroadcastInput,
): Promise<void> {
  for await (const broadcast of collectionRecords(
    lookup,
    routes.listBroadcasts,
    records.decodeBroadcastPage,
  )) {
    if (broadcast.name === input.name) {
      records.validateBroadcastDetail(await lookupDetail(lookup, '/broadcasts', broadcast.id));
      return;
    }
  }
}

export async function createTemplate(
  lookup: Lookup,
  input: Models.CreateTemplateInput,
): Promise<void> {
  let confirmedId = '';
  for await (const candidate of collectionRecords(
    lookup,
    routes.listTemplates,
    records.decodeTemplatePage,
  )) {
    if (candidate.name !== input.name || (input.alias && candidate.alias !== input.alias)) continue;
    if (
      records.templateDetailsMatch(await lookupDetail(lookup, '/templates', candidate.id), input)
    ) {
      if (confirmedId) return;
      confirmedId = candidate.id;
    }
  }
}

export async function createAutomation(
  lookup: Lookup,
  input: Models.CreateAutomationInput,
): Promise<void> {
  let confirmedId = '';
  for await (const candidate of collectionRecords(
    lookup,
    routes.listAutomations,
    records.decodeAutomationPage,
  )) {
    if (candidate.name !== input.name || candidate.status !== (input.status || 'disabled'))
      continue;
    if (
      records.automationDetailsMatch(
        await lookupDetail(lookup, '/automations', candidate.id),
        input,
      )
    ) {
      if (confirmedId) return;
      confirmedId = candidate.id;
    }
  }
}
