// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, zeroReceipt, type Call, type Failure, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import type { MixpanelClient, MixpanelExchange } from './client.js';
import { ListSavedCohortsDefinition, QueryProfilesDefinition } from './generated/definitions.js';
import {
  decodeSignedInteger, parseJSONNumberTokens, type ListSavedCohortsInput, type QueriedProfiles,
  type QueryProfilesInput, type SavedCohort, type SavedCohorts, type SignedInteger,
} from './generated/models.js';

const nativeJSON = JSON as JSON & { isRawJSON(value: unknown): value is Readonly<{rawJSON: string}> };

/** Read up to one Mixpanel profile identity without persisting its properties. */
export class QueryProfilesOperation implements Query<QueryProfilesInput, QueriedProfiles> {
  /** Bind the authenticated Mixpanel client. */
  constructor(private readonly client: MixpanelClient) {}
  /** Return the manifest query identity, retry defaults, and branches. */
  definition() { return QueryProfilesDefinition; }

  /** Preserve the spelling of numeric identities supplied by the provider. */
  async invoke(call: Call, input: QueryProfilesInput): Promise<QueryAttempt<QueriedProfiles>> {
    const operation = 'queryProfiles';
    const empty: QueriedProfiles = { distinctIDs: [] };
    if (typeof input?.distinctID !== 'string' || !input.distinctID.trim()) {
      return failedQuery(operation, 'defect', empty, 'VALIDATION', 'distinctID is required');
    }
    const form = new URLSearchParams({ distinct_id: input.distinctID }).toString()
      .replace(/\*/g, '%2A').replace(/%7E/g, '~');
    const address = `${this.client.queryBaseUrl}/engage?project_id=${this.client.projectId}`;
    const reply = await this.client.exchange(call, operation, 'POST', address, new TextEncoder().encode(form));
    if ('failure' in reply || reply.status !== 200) return queryFailure(operation, 'profile', empty, reply);
    try {
      const envelope = providerObject(parseJSONNumberTokens(new TextDecoder().decode(reply.body)));
      const rows = envelope.results;
      if (envelope.status !== 'ok' || !Array.isArray(rows) || rows.length > 1) throw new TypeError();
      if (!rows.length) return newQueryBranch('queried', empty, zeroReceipt());
      const identity = providerObject(rows[0] ?? {})['$distinct_id'];
      const distinctID = nativeJSON.isRawJSON(identity) ? identity.rawJSON : identity;
      if (typeof distinctID !== 'string' || !distinctID) {
        return failedQuery(operation, 'invalidResponse', empty, 'PROTOCOL', 'Mixpanel returned an invalid profile identity');
      }
      return newQueryBranch('queried', { distinctIDs: [distinctID] }, zeroReceipt());
    } catch {
      return failedQuery(operation, 'invalidResponse', empty, 'PROTOCOL', 'Mixpanel returned an invalid profile query response');
    }
  }
}

/** Read cohort IDs, names, and member counts in provider order. */
export class ListSavedCohortsOperation implements Query<ListSavedCohortsInput, SavedCohorts> {
  /** Bind the authenticated Mixpanel client. */
  constructor(private readonly client: MixpanelClient) {}
  /** Return the manifest query identity, retry defaults, and branches. */
  definition() { return ListSavedCohortsDefinition; }

  /** Validate every cohort before applying the caller's limit. */
  async invoke(call: Call, input: ListSavedCohortsInput): Promise<QueryAttempt<SavedCohorts>> {
    const operation = 'listSavedCohorts';
    const empty: SavedCohorts = { cohorts: [] };
    if (!Number.isInteger(input?.limit) || input.limit < 1 || input.limit > 1000) {
      return failedQuery(operation, 'defect', empty, 'VALIDATION', 'limit must be from 1 through 1000');
    }
    const address = `${this.client.queryBaseUrl}/cohorts/list?project_id=${this.client.projectId}`;
    const reply = await this.client.exchange(call, operation, 'POST', address);
    if ('failure' in reply || reply.status !== 200) return queryFailure(operation, 'cohort', empty, reply);
    let cohorts: SavedCohort[];
    try {
      const rows = parseJSONNumberTokens(new TextDecoder().decode(reply.body));
      if (!Array.isArray(rows)) throw new TypeError();
      cohorts = rows.map(savedCohort);
    } catch {
      return failedQuery(operation, 'invalidResponse', empty, 'PROTOCOL', 'Mixpanel returned invalid saved cohorts');
    }
    if (cohorts.some(cohort => integerValue(cohort.id) <= 0n || !cohort.name || integerValue(cohort.count) < 0n)) {
      return failedQuery(operation, 'invalidResponse', empty, 'PROTOCOL', 'Mixpanel returned invalid cohort metadata');
    }
    return newQueryBranch('listed', { cohorts: cohorts.slice(0, input.limit) }, zeroReceipt());
  }
}

function providerObject(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== 'object' || Array.isArray(value) || nativeJSON.isRawJSON(value)) throw new TypeError();
  return Object.fromEntries(Object.entries(value).map(([key, field]) => [key.toLowerCase(), field]));
}

function savedCohort(raw: unknown): SavedCohort {
  const item = providerObject(raw ?? {});
  const name = item.name ?? '';
  if (typeof name !== 'string') throw new TypeError();
  return { id: decodeSignedInteger(item.id ?? 0), name, count: decodeSignedInteger(item.count ?? 0) };
}

function integerValue(value: SignedInteger): bigint {
  return BigInt(typeof value === 'number' ? value : value.rawJSON);
}

function queryFailure<Output>(operation: string, resource: string, empty: Output, reply: MixpanelExchange): QueryAttempt<Output> {
  if ('failure' in reply) {
    if (reply.disposition === 'retry') return newQueryRetry(reply.failure, reply.retryAfterMs);
    return newQueryBranch(reply.disposition, empty, zeroReceipt(), reply.failure);
  }
  const kind = reply.status === 401 ? 'AUTHENTICATION' : reply.status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION';
  return failedQuery(operation, 'providerRejected', empty, kind, `Mixpanel rejected ${resource} query with HTTP ${reply.status}`);
}

function failedQuery<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind'], message: string): QueryAttempt<Output> {
  return newQueryBranch(branch, empty, zeroReceipt(), {operation, kind, provider: 'mixpanel', message});
}
