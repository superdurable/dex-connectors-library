// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { isIP } from 'node:net';
import { createHash } from 'node:crypto';
import { newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry, type Call, type Failure, type Mutation, type MutationAttempt, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, parseRetryAfter } from '@superdurable/connectors-sdk/providerhttp';
import { InvalidKlaviyoCredentialError, UnavailableKlaviyoCredentialError, type KlaviyoClient } from './client.js';
import { CreateEventDefinition, GetProfileDefinition, ListProfilesDefinition } from './generated/definitions.js';
import type { CreateEventInput, EventAcceptance, GetProfileInput, ListProfilesInput, Profile, ProfilesPage } from './generated/models.js';

const emptyProfile: Profile = { id: '' };
const emptyAcceptance: EventAcceptance = { accepted: false };

function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { kind, provider: 'klaviyo', operation, message }; }
function queryFailure(branch: string, kind: Failure['kind'], message: string): QueryAttempt<Profile> { return newQueryBranch(branch, emptyProfile, {}, failure('getProfile', kind, message)); }
function mutationFailure(branch: string, kind: Failure['kind'], message: string): MutationAttempt<EventAcceptance> { return newMutationBranch(branch, emptyAcceptance, {}, failure('createEvent', kind, message)); }
function isRetryStatus(status: number): boolean { return status === 408 || status === 409 || status === 429 || status >= 500; }
function rejectionKind(status: number): Failure['kind'] { return status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION'; }
function retryHeader(headers: Record<string, unknown>): string { const value = Object.entries(headers).find(([key]) => key.toLowerCase() === 'retry-after')?.[1]; return Array.isArray(value) ? String(value[0] ?? '') : typeof value === 'string' ? value : ''; }
function pathEscape(value: string): string { return Buffer.from(value, 'utf8').reduce((result, byte) => result + (/[A-Za-z0-9\-._~$&+=:@]/.test(String.fromCharCode(byte)) ? String.fromCharCode(byte) : `%${byte.toString(16).toUpperCase().padStart(2, '0')}`), ''); }
function validEmail(value: string): boolean {
  // Go's mail.ParseAddress returns a different Address for quoted local parts and display names.
  const atom = "[A-Za-z0-9!#$%&'*+/=?^_`{|}~\\-\\p{L}\\p{N}\\p{M}\\p{S}]+";
  return new RegExp(`^${atom}(?:\\.${atom})*@(?:${atom}(?:\\.${atom})*|\\[[0-9]+(?:\\.[0-9]+){3}\\])$`, 'u').test(value);
}

/** Read a profile by its opaque Klaviyo ID. */
export class GetProfileOperation implements Query<GetProfileInput, Profile> {
  /** Bind an authenticated client. */ constructor(private readonly client: KlaviyoClient) {}
  /** Return generated manifest metadata. */ definition() { return GetProfileDefinition; }
  /** Validate, send, and classify one lookup attempt. */
  async invoke(call: Call, input: GetProfileInput): Promise<QueryAttempt<Profile>> {
    if (!input.id.trim() || /[/?&#]/.test(input.id)) return queryFailure('defect', 'VALIDATION', 'profile ID is invalid');
    let response;
    try { response = await this.client.request(call, 'GET', `/profiles/${pathEscape(input.id)}`); }
    catch (error) {
      if (error instanceof UnavailableKlaviyoCredentialError) return newQueryRetry(failure('getProfile', 'AVAILABILITY', error.message));
      if (error instanceof InvalidKlaviyoCredentialError) return queryFailure('defect', 'AUTHENTICATION', 'Klaviyo credentials are unavailable or invalid');
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        if (isRetryStatus(error.status)) return newQueryRetry(failure('getProfile', 'AVAILABILITY', 'Klaviyo profile lookup is temporarily unavailable'), parseRetryAfter(retryHeader(error.headers ?? {}), this.client.now()));
        if (error.status === 404) return queryFailure('notFound', 'NOT_FOUND', 'Klaviyo profile was not found');
        if (error.status !== 200) return queryFailure('providerRejected', rejectionKind(error.status), `Klaviyo rejected profile lookup with HTTP ${error.status}`);
        return queryFailure('invalidResponse', 'RESPONSE_TOO_LARGE', 'Klaviyo profile response exceeded the limit');
      }
      return newQueryRetry(failure('getProfile', 'TRANSPORT', 'Klaviyo profile response is unavailable'));
    }
    if (isRetryStatus(response.status)) return newQueryRetry(failure('getProfile', 'AVAILABILITY', 'Klaviyo profile lookup is temporarily unavailable'), parseRetryAfter(retryHeader(response.headers), this.client.now()));
    if (response.status === 404) return queryFailure('notFound', 'NOT_FOUND', 'Klaviyo profile was not found');
    if (response.status !== 200) return queryFailure('providerRejected', rejectionKind(response.status), `Klaviyo rejected profile lookup with HTTP ${response.status}`);
    try {
      const wire: unknown = JSON.parse(Buffer.from(response.body).toString('utf8'));
      if (!wire || typeof wire !== 'object' || !('data' in wire) || !wire.data || typeof wire.data !== 'object') throw new Error('invalid profile');
      const data = wire.data as Record<string, unknown>;
      if (data.type !== 'profile' || typeof data.id !== 'string' || !data.id) throw new Error('invalid profile');
      const attributes = data.attributes && typeof data.attributes === 'object' ? data.attributes as Record<string, unknown> : {};
      return newQueryBranch('found', { id: data.id, ...(typeof attributes.email === 'string' && attributes.email ? { email: attributes.email } : {}) });
    } catch { return queryFailure('invalidResponse', 'PROTOCOL', 'Klaviyo returned an invalid profile'); }
  }
}

/** Read a bounded page of Klaviyo profile identities under the profiles:read scope. */
export class ListProfilesOperation implements Query<ListProfilesInput, ProfilesPage> {
  /** Reuse the transport and call-time credentials of the named client. */
  constructor(private readonly client: KlaviyoClient) {}

  /** Return the generated pagination contract. */
  definition() {
    return ListProfilesDefinition;
  }

  /** Read one page without following the provider's pagination URL. */
  async invoke(call: Call, input: ListProfilesInput): Promise<QueryAttempt<ProfilesPage>> {
    const { pageSize = 0, cursor = '', email = '' } = input;
    if (
      !Number.isInteger(pageSize) ||
      pageSize < 0 ||
      pageSize > 100 ||
      typeof cursor !== 'string' ||
      Buffer.byteLength(cursor) > 2048 ||
      cursor.includes('\0') ||
      cursor.includes('\r') ||
      cursor.includes('\n') ||
      typeof email !== 'string' ||
      (email && (Buffer.byteLength(email) > 320 || !validProfileEmail(email)))
    ) {
      return pageFailure('defect', 'VALIDATION', 'profile page or email filter is invalid');
    }
    const query = new URLSearchParams({ 'fields[profile]': 'email', 'page[size]': String(pageSize || 20) });
    if (cursor) query.set('page[cursor]', cursor);
    if (email) {
      const quoted = email.replace(/[^\p{L}\p{M}\p{N}\p{P}\p{S}]/gu, (char) => {
        const code = char.codePointAt(0)!;
        return code <= 0xffff
          ? '\\u' + code.toString(16).padStart(4, '0')
          : '\\U' + code.toString(16).padStart(8, '0');
      });
      query.set('filter', 'equals(email,"' + quoted + '")');
    }
    query.sort();
    let response;
    let oversized = false;
    try {
      response = await this.client.request(call, 'GET', '/profiles?' + query);
    } catch (error) {
      if (error instanceof InvalidKlaviyoCredentialError)
        return pageFailure('defect', 'AUTHENTICATION', error.message);
      if (error instanceof UnavailableKlaviyoCredentialError)
        return pageFailure('defect', 'AVAILABILITY', error.message);
      if (!(error instanceof BodyTooLargeError) || error.status === undefined) {
        return newQueryRetry(failure('listProfiles', 'TRANSPORT', 'Klaviyo profile list unavailable'));
      }
      response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
      oversized = true;
    }
    if (isRetryStatus(response.status)) {
      return newQueryRetry(
        failure('listProfiles', 'AVAILABILITY', 'Klaviyo profile list temporarily unavailable'),
        parseRetryAfter(retryHeader(response.headers), this.client.now()),
      );
    }
    if (response.status !== 200)
      return pageFailure(
        'providerRejected',
        rejectionKind(response.status),
        'Klaviyo rejected profile list with HTTP ' + response.status,
      );
    if (oversized) return pageFailure('invalidResponse', 'RESPONSE_TOO_LARGE', 'profile list too large');
    try {
      return newQueryBranch('listed', decodeProfilesPage(response.body));
    } catch {
      return pageFailure('invalidResponse', 'PROTOCOL', 'invalid Klaviyo profile list');
    }
  }
}

function validProfileEmail(email: string): boolean {
  const [local, domain, ...extra] = email.split('@');
  const atom = /^[A-Za-z0-9!#$%&'*+/=?^_`{|}~\-\u0080-\u{10ffff}]+$/u;
  if (!local || !domain || extra.length || !local.split('.').every((part) => atom.test(part))) return false;
  if (domain.startsWith('[') && domain.endsWith(']'))
    return !domain.includes('%') && isIP(domain.slice(1, -1)) !== 0;
  return domain.split('.').every((part) => atom.test(part));
}

function pageFailure(branch: string, kind: Failure['kind'], message: string): QueryAttempt<ProfilesPage> {
  return newQueryBranch(branch, { profiles: [], nextCursor: '' }, {}, failure('listProfiles', kind, message));
}

function pageObject(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('object required');
  return value as Record<string, unknown>;
}

function decodeProfilesPage(body: Uint8Array): ProfilesPage {
  const wire = pageObject(
    JSON.parse(Buffer.from(body).toString('utf8'), (_key: string, value: unknown) => {
      if (!value || typeof value !== 'object' || Array.isArray(value)) return value;
      return Object.fromEntries(Object.entries(value).map(([key, field]) => [key.toLowerCase(), field]));
    }),
  );
  if (!Array.isArray(wire.data)) throw new TypeError('profile list missing');
  const profiles = wire.data.map((row: unknown) => {
    const { type, id, attributes } = pageObject(row);
    const email = attributes == null ? undefined : pageObject(attributes).email;
    if (type !== 'profile' || typeof id !== 'string' || !id || (email != null && typeof email !== 'string'))
      throw new TypeError('invalid profile');
    return { id, ...(email ? { email } : {}) };
  });
  const link = wire.links == null ? undefined : pageObject(wire.links).next;
  if (link == null || link === '') return { profiles, nextCursor: '' };
  if (
    typeof link !== 'string' ||
    !/^https?:\/\/[^/?#]/i.test(link) ||
    Array.from(link).some((char) => char.charCodeAt(0) < 32 || char.charCodeAt(0) === 127)
  )
    throw new TypeError('invalid pagination link');
  const next = new URL(link);
  if (/%(?![\da-f]{2})/i.test(next.pathname)) throw new TypeError('invalid pagination link');
  const params = new URLSearchParams(
    next.search
      .slice(1)
      .split('&')
      .filter((pair) => !/;|%(?![\da-f]{2})/i.test(pair))
      .join('&'),
  );
  const nextCursor = params.get('page[cursor]');
  if (!nextCursor || Buffer.byteLength(nextCursor) > 2048) throw new TypeError('missing pagination cursor');
  return { profiles, nextCursor };
}

/** Submit one deduplicated Klaviyo event. */
export class CreateEventOperation implements Mutation<CreateEventInput, EventAcceptance> {
  /** Bind an authenticated client. */ constructor(private readonly client: KlaviyoClient) {}
  /** Return generated manifest metadata. */ definition() { return CreateEventDefinition; }
  /** Derive the provider unique ID from Dex's stable Call ID. */ idempotencyKey(callId: string): string { return createHash('sha256').update(callId).digest('hex'); }
  /** Validate, send, and classify one event submission attempt. */
  async invoke(call: Call, input: CreateEventInput): Promise<MutationAttempt<EventAcceptance>> {
    if (!validEmail(input.email) || !input.metricName.trim() || !call.idempotencyKey) return mutationFailure('defect', 'VALIDATION', 'email, metric name, and stable call identity are required');
    const payload = Buffer.from(JSON.stringify({ data: { type: 'event', attributes: { properties: input.properties ?? null, metric: { data: { type: 'metric', attributes: { name: input.metricName } } }, profile: { data: { type: 'profile', attributes: { email: input.email } } }, unique_id: call.idempotencyKey } } }), 'utf8');
    if (payload.length > 1 << 20) return mutationFailure('defect', 'VALIDATION', 'event payload is invalid or too large');
    let response;
    try { response = await this.client.request(call, 'POST', '/events', payload); }
    catch (error) {
      if (error instanceof UnavailableKlaviyoCredentialError) return newMutationRetry(failure('createEvent', 'AVAILABILITY', `${error.message}; nothing was sent`));
      if (error instanceof InvalidKlaviyoCredentialError) return mutationFailure('defect', 'AUTHENTICATION', 'Klaviyo credentials are unavailable or invalid');
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        if (isRetryStatus(error.status)) return newMutationRetry(failure('createEvent', 'AVAILABILITY', 'Klaviyo event submission is temporarily unavailable'), parseRetryAfter(retryHeader(error.headers ?? {}), this.client.now()));
        if (error.status === 202) return newMutationBranch('accepted', { accepted: true });
        if (definiteRefusalStatuses.has(error.status)) return mutationFailure('providerRejected', rejectionKind(error.status), `Klaviyo rejected event submission with HTTP ${error.status}`);
        return unknownEventOutcome(error.status);
      }
      return newMutationRetry(failure('createEvent', 'TRANSPORT', 'Klaviyo event response is unavailable'));
    }
    if (isRetryStatus(response.status)) return newMutationRetry(failure('createEvent', 'AVAILABILITY', 'Klaviyo event submission is temporarily unavailable'), parseRetryAfter(retryHeader(response.headers), this.client.now()));
    if (response.status === 202) return newMutationBranch('accepted', { accepted: true });
    if (!definiteRefusalStatuses.has(response.status)) return unknownEventOutcome(response.status);
    return mutationFailure('providerRejected', rejectionKind(response.status), `Klaviyo rejected event submission with HTTP ${response.status}`);
  }
}

const definiteRefusalStatuses: ReadonlySet<number> = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** Retry an answer that proves neither acceptance nor refusal; the unique_id deduplicates the resend. */
function unknownEventOutcome(status: number): MutationAttempt<EventAcceptance> {
  return newMutationRetry(failure('createEvent', 'AVAILABILITY', `Klaviyo answered event submission with HTTP ${status}, so its outcome is unknown`));
}
