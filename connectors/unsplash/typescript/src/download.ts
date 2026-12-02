// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
} from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { newFence, CheckpointError, DispatchNotAllowedError, InsufficientTimeError, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { failure, goString, httpsURL, isObject, rejectionKind, type Client } from './client.js';
import { TrackPhotoDownloadDefinition } from './generated/definitions.js';
import type { TrackedPhotoDownload, TrackPhotoDownloadInput } from './generated/models.js';
import { resourceID } from './resources.js';

const operation = 'trackPhotoDownload';
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
type Attempt = MutationAttempt<TrackedPhotoDownload>;
type Observation = Pick<ProviderResponse, 'status' | 'headers'> & { body?: Uint8Array };

/** Record a download-like action and return the provider's HTTPS image URL. */
export class TrackPhotoDownloadOperation implements Mutation<TrackPhotoDownloadInput, TrackedPhotoDownload> {
  /** Bind the operation to an authenticated provider client. */
  constructor(private readonly client: Client) {
    if (!client) throw new TypeError('Unsplash client is required');
  }

  /** Return the manifest contract and default send cap. */
  definition(): MutationDefinition { return TrackPhotoDownloadDefinition; }

  /** Return the Dex call identity for the receipt. Unsplash does not deduplicate it. */
  idempotencyKey(callId: string): string { return callId; }

  /** Track the download once per attempt, subject to the Step's send cap. */
  async invoke(call: Call, input: TrackPhotoDownloadInput): Promise<Attempt> {
    let path: string;
    try { path = '/photos/' + resourceID(input.id) + '/download'; }
    catch { return branch('defect', 'VALIDATION', 'photo ID is invalid'); }

    const definition = this.definition();
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(definition);
    let fence: Fence;
    try { fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
    catch { return branch('defect', 'LOCAL_DEFECT', 'download tracking fence could not start'); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return retry('AVAILABILITY', 'download tracking checkpoint unavailable');
    if (decision.kind === 'readBackRequired') return uncertain('TRANSPORT', 'download tracking outcome cannot be confirmed');
    const priorSends = decision.priorSendUpperBound ?? 0;
    const key = await this.client.accessKey(call);
    if (!key) {
      if (priorSends) return retry('AUTHENTICATION', 'earlier download tracking outcome cannot be confirmed');
      try { await fence.recordNotSent(); }
      catch { return retry('TRANSPORT', 'download tracking checkpoint is unavailable'); }
      return branch('defect', 'AUTHENTICATION', 'Unsplash credentials are unavailable or invalid');
    }

    let response: Observation;
    try {
      response = await fence.dispatch(async signal => {
        try { return await this.client.sendAuthorized(path, key, signal); }
        catch (error) {
          if ((error instanceof BodyTooLargeError || error instanceof ProviderTransportError) && error.status !== undefined) {
            return { status: error.status, headers: error.headers ?? {} };
          }
          throw error;
        }
      });
    } catch (error) {
      if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError || error instanceof AggregateError) {
        return retry('TRANSPORT', 'download tracking dispatch checkpoint is unavailable');
      }
      return unknown(priorSends, maxSends, 'TRANSPORT', 'download tracking outcome is unknown');
    }

    const { status, body } = response;
    const after = this.client.retryAfter(response.headers);
    if (status === 429 || status === 503) {
      if (!await recordCanResend(fence)) return retry('TRANSPORT', 'download tracking retry checkpoint is unavailable', after);
      return retry(status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Unsplash is temporarily unavailable', after);
    }
    if (!priorSends && refusalStatuses.has(status) && isDefiniteRefusal(body)) {
      await recordCanResend(fence);
      if (status === 404) return branch('notFound', 'NOT_FOUND', 'Unsplash photo was not found');
      return branch('providerRejected', rejectionKind(status), 'Unsplash rejected download tracking with HTTP ' + status);
    }
    if (status !== 200) return unknown(priorSends, maxSends, 'AVAILABILITY', 'download tracking outcome is unknown', after);
    if (!body) return unknown(priorSends, maxSends, 'PROTOCOL', 'Unsplash download response could not be read');
    try {
      const document = parseBody(body);
      const url = goString(document.url);
      if (!httpsURL(url)) throw new Error('invalid download URL');
      return newMutationBranch('tracked', { url }, {});
    } catch {
      return unknown(priorSends, maxSends, 'PROTOCOL', 'Unsplash download response has an invalid URL');
    }
  }
}

function parseBody(body: Uint8Array): Record<string, unknown> {
  const document: unknown = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(body));
  if (!isObject(document)) throw new Error('expected a JSON object');
  return document;
}

function isDefiniteRefusal(body: Uint8Array | undefined): boolean {
  if (!body) return false;
  try {
    const document = parseBody(body);
    return Array.isArray(document.errors) && document.errors.length > 0
      && document.errors.every((entry: unknown) => entry === null || typeof entry === 'string')
      && !goString(document.url);
  } catch { return false; }
}

async function recordCanResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); } catch { return false; }
  return true;
}

function branch(name: string, kind: Failure['kind'], message: string): Attempt {
  return newMutationBranch(name, { url: '' }, {}, failure(operation, kind, message));
}

function retry(kind: Failure['kind'], message: string, after = 0): Attempt {
  return newMutationRetry(failure(operation, kind, message), after);
}

function uncertain(kind: Failure['kind'], message: string): Attempt {
  return newMutationUncertain({ url: '' }, failure(operation, kind, message));
}

function unknown(priorSends: number, maxSends: number, kind: Failure['kind'], message: string, after = 0): Attempt {
  return priorSends + 1 < maxSends ? retry(kind, message, after) : uncertain(kind, message);
}
