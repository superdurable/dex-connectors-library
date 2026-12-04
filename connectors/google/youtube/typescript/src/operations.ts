// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash } from 'node:crypto';
import { definitionMaxSends, newQueryBranch, newQueryRetry, newMutationBranch, newMutationRetry, newMutationUncertain, zeroReceipt, type Call, type CallID, type IdempotencyKey, type MutationDefinition, type QueryDefinition, type Failure, type Query, type Mutation, type QueryAttempt, type MutationAttempt, type ReceiptDraft } from '@superdurable/connectors-sdk';
import { SearchVideosDefinition, GetVideoDefinition, GetChannelDefinition, ListPlaylistItemsDefinition, AddPlaylistItemDefinition } from './generated/definitions.js';
import type { SearchVideosInput, VideoSearchPage, VideoSearchResult, GetVideoInput, Video, GetChannelInput, Channel, ListPlaylistItemsInput, PlaylistItemPage, PlaylistItem, AddPlaylistItemInput, AddedPlaylistItem } from './generated/models.js';
import * as managementContracts from './generated/definitions.js';
import * as managementModels from './generated/models.js';
import { Fence } from '@superdurable/connectors-sdk/singledispatch';
import { YouTubeExchangeError, insertedItemID, type YouTubeClient, type YouTubeResponse } from './client.js';

const videoID = /^[A-Za-z0-9_-]{11}(?![\s\S])/;
const channelID = /^UC[A-Za-z0-9_-]{22}(?![\s\S])/;
const playlistID = /^[A-Za-z0-9_-]{2,64}(?![\s\S])/;
const handle = /^@?[A-Za-z0-9._-]{3,30}(?![\s\S])/;
const pageToken = /^[A-Za-z0-9_-]+(?![\s\S])/;
const zeroSearch: VideoSearchPage = { results: [], totalResults: 0 };
const zeroVideo: Video = { id: '', channelId: '', channelTitle: '', title: '', description: '', publishedAt: '0001-01-01T00:00:00Z', privacyStatus: '' };
const zeroChannel: Channel = { id: '', title: '', description: '', publishedAt: '0001-01-01T00:00:00Z', uploadsPlaylistId: '' };
const zeroPage: PlaylistItemPage = { items: [], totalResults: 0 };
const zeroItem: PlaylistItem = { id: '', playlistId: '', videoId: '', title: '', position: 0, addedAt: '0001-01-01T00:00:00Z' };
const zeroAdded: AddedPlaylistItem = { item: zeroItem, wasAlreadyPresent: false };

function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { kind, provider: 'youtube', operation, message }; }
function receipt(call: Call, objectID: string, response?: YouTubeResponse): ReceiptDraft {
  const headers = response?.headers;
  const requestIDValue = headers?.['x-goog-request-id'];
  const requestID = Array.isArray(requestIDValue) ? requestIDValue[0] : requestIDValue;
  return { callId: call.id, ...(call.idempotencyKey ? { idempotencyKey: call.idempotencyKey } : {}), provider: 'youtube', providerObjectId: objectID, observedAt: new Date().toISOString(), ...(requestID && requestID.length <= 128 && pageToken.test(requestID) ? { providerRequestId: requestID } : {}) };
}
function queryError<T>(operation: string, error: unknown, empty: T, call: Call, objectID: string, notFound = false): QueryAttempt<T> {
  if (!(error instanceof YouTubeExchangeError)) throw error;
  const detail = failure(operation, error.kind as Failure['kind'], error.message);
  if (error.disposition === 'retry') return newQueryRetry(detail, error.retryAfterMs);
  return newQueryBranch(error.disposition === 'notFound' && !notFound ? 'providerRejected' : error.disposition, empty, error.response ? receipt(call, objectID, error.response) : zeroReceipt(), detail);
}
function mutationError(operation: string, error: unknown, call: Call, objectID: string): MutationAttempt<AddedPlaylistItem> {
  if (!(error instanceof YouTubeExchangeError)) throw error;
  const detail = failure(operation, error.kind as Failure['kind'], error.message);
  if (error.disposition === 'retry') return newMutationRetry(detail, error.retryAfterMs);
  return newMutationBranch(error.disposition, zeroAdded, error.response || error.message.startsWith('addPlaylistItem requires') ? receipt(call, objectID, error.response) : zeroReceipt(), detail);
}
/** Retry a possibly applied insert while the send cap allows another insert. */
function resendOrSelectUncertain(canResendUnknownOutcome: boolean, detail: Failure, retryAfterMs: number, draft: ReceiptDraft): MutationAttempt<AddedPlaylistItem> {
  // The claim stays the last marker, so the next attempt reads back and counts this insert.
  if (canResendUnknownOutcome) return newMutationRetry(detail, retryAfterMs);
  return newMutationUncertain(zeroAdded, { ...detail, message: `${detail.message}; the send cap is reached, so check the playlist before adding the video again` }, draft);
}
/** Select the error's branch only when no earlier insert of this call may have taken effect. */
function rejectOrSelectUncertain(hasPossibleEarlierSend: boolean, operation: string, error: unknown, call: Call, objectID: string, uncertainPrefix: string): MutationAttempt<AddedPlaylistItem> {
  if (!(error instanceof YouTubeExchangeError) || error.disposition === 'retry' || !hasPossibleEarlierSend) return mutationError(operation, error, call, objectID);
  const draft = error.response || error.message.startsWith('addPlaylistItem requires') ? receipt(call, objectID, error.response) : zeroReceipt();
  return newMutationUncertain(zeroAdded, failure(operation, error.kind as Failure['kind'], `${uncertainPrefix}${error.message}`), draft);
}
/** After a possible earlier insert, a failure before this insert retries; only a revoked or refused credential is uncertain. */
function failBeforeInsertOrSelectUncertain(hasPossibleEarlierSend: boolean, operation: string, error: unknown, call: Call, objectID: string, uncertainPrefix: string): MutationAttempt<AddedPlaylistItem> {
  if (!(error instanceof YouTubeExchangeError) || error.disposition === 'retry' || !hasPossibleEarlierSend) return mutationError(operation, error, call, objectID);
  if (error.disposition === 'providerRejected' && error.kind === 'AUTHENTICATION') return rejectOrSelectUncertain(true, operation, error, call, objectID, uncertainPrefix);
  return newMutationRetry(failure(operation, error.kind as Failure['kind'], `${uncertainPrefix}${error.message}`), error.retryAfterMs);
}
// The checkpoint provider ID of an insert YouTube accepted without a usable item ID; a saved
// provider ID makes later attempts only list the playlist, never insert.
const acceptedInsertWithoutItemID = 'dex:acceptedWithoutItemId';
function defect<T>(operation: string, empty: T, message: string): QueryAttempt<T> { return newQueryBranch('defect', empty, zeroReceipt(), failure(operation, 'VALIDATION', message)); }
function invalid<T>(operation: string, empty: T, message: string, call: Call, objectID: string, response: YouTubeResponse): QueryAttempt<T> { return newQueryBranch('invalidResponse', empty, receipt(call, objectID, response), failure(operation, 'PROTOCOL', message)); }
function object(value: unknown): Record<string, unknown> { if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('invalid provider object'); return value as Record<string, unknown>; }
function field(source: Record<string, unknown>, name: string): string { const value = source[name]; if (value === undefined || value === null) return ''; if (typeof value !== 'string') throw new TypeError(`invalid provider ${name}`); return value; }
function integer(source: Record<string, unknown>, name: string): number { const value = source[name]; if (value === undefined || value === null) return 0; if (!Number.isSafeInteger(value)) throw new TypeError(`invalid provider ${name}`); return value as number; }
function optionalCount(source: Record<string, unknown>, name: string): number | undefined { const value = source[name]; if (value === undefined || value === null) return undefined; if (typeof value !== 'string' || !/^[+-]?\d+$/.test(value)) throw new TypeError('invalid statistic'); const count = Number(value); if (!Number.isSafeInteger(count) || count < 0) throw new TypeError('invalid statistic'); return count; }
function timestamp(value: string): string {
  if (!value.trim()) throw new TypeError('missing timestamp');
  const match = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:[.,](\d+))?(Z|[+-]\d{2}:\d{2})$/.exec(value);
  if (!match) throw new TypeError('invalid timestamp');
  const year = Number(match[1]), month = Number(match[2]), day = Number(match[3]), hour = Number(match[4]), minute = Number(match[5]), second = Number(match[6]);
  const leap = year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0);
  const days = [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31, 30];
  if (month < 1 || month > 12 || day < 1 || day > days[month - 1]! || hour > 23 || minute > 59 || second > 59 || (match[8] !== 'Z' && Number(match[8]!.slice(-2)) > 59)) throw new TypeError('invalid timestamp');
  const fraction = (match[7] ?? '').slice(0, 9).replace(/0+$/, '');
  const calendar = new Date(`${value.slice(0, 19)}Z`);
  if (Number.isNaN(calendar.getTime())) throw new TypeError('invalid timestamp');
  const offset = match[8]!;
  const minutes = offset === 'Z' ? 0 : (Number(offset.slice(1, 3)) * 60 + Number(offset.slice(4, 6))) * (offset[0] === '+' ? 1 : -1);
  const parsed = new Date(calendar.getTime() - minutes * 60_000);
  const milliseconds = parsed.toISOString().slice(0, 19);
  return `${milliseconds}${fraction ? `.${fraction}` : ''}Z`;
}
function optionalTimestamp(value: string): string | undefined { return value.trim() ? timestamp(value) : undefined; }
function decoded(response: YouTubeResponse): Record<string, unknown> { return object(JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(response.body))); }
function pageFields(source: Record<string, unknown>): { nextPageToken?: string; totalResults: number; items: unknown[] } {
  if (!Array.isArray(source.items) || !source.pageInfo) throw new TypeError('incomplete page');
  const next = field(source, 'nextPageToken');
  if (next && (next.length > 256 || !pageToken.test(next))) throw new TypeError('invalid nextPageToken');
  return { ...(next ? { nextPageToken: next } : {}), totalResults: integer(object(source.pageInfo), 'totalResults'), items: source.items };
}
function validatePage(query: Record<string, string>, maxResults: number | undefined, token: string | undefined): string | undefined {
  const size = maxResults ?? 0;
  if (!Number.isSafeInteger(size) || size < 0 || size > 50) return "maxResults must be from 1 through 50, or zero for YouTube's default of 5";
  if (size) query.maxResults = String(size);
  if (token) { if (token.length > 256 || !pageToken.test(token)) return 'pageToken must be a nextPageToken returned by YouTube'; query.pageToken = token; }
  return undefined;
}
function playlistQuery(input: ListPlaylistItemsInput): { query?: Record<string, string>; error?: string } {
  if (!playlistID.test(input.playlistId)) return { error: 'playlistId must be a YouTube playlist ID' };
  const query: Record<string, string> = { part: 'snippet,contentDetails', playlistId: input.playlistId };
  if (input.videoId) { if (!videoID.test(input.videoId)) return { error: 'videoId must be an 11-character YouTube video ID' }; query.videoId = input.videoId; }
  const error = validatePage(query, input.maxResults, input.pageToken);
  return error ? { error } : { query };
}
function playlistItem(value: unknown, playlist: string): PlaylistItem {
  const item = object(value), snippet = object(item.snippet ?? {}), resource = object(snippet.resourceId ?? {}), content = object(item.contentDetails ?? {});
  const id = field(item, 'id'), video = field(resource, 'videoId'), position = integer(snippet, 'position');
  if (!id || id.length > 128 || !pageToken.test(id)) throw new TypeError('invalid item ID');
  if (field(snippet, 'playlistId') !== playlist || field(resource, 'kind') !== 'youtube#video' || !videoID.test(video) || position < 0) throw new TypeError('invalid playlist item');
  const result: PlaylistItem = { id, playlistId: playlist, videoId: video, title: field(snippet, 'title'), position, addedAt: timestamp(field(snippet, 'publishedAt')) };
  const published = optionalTimestamp(field(content, 'videoPublishedAt'));
  if (published) result.videoPublishedAt = published;
  return result;
}
function playlistPage(response: YouTubeResponse, input: ListPlaylistItemsInput): PlaylistItemPage {
  const fields = pageFields(decoded(response));
  if (fields.items.length > 50) throw new TypeError('too many items');
  const items = fields.items.map(value => playlistItem(value, input.playlistId));
  if (input.videoId && items.some(item => item.videoId !== input.videoId)) throw new TypeError('wrong video');
  return { items, totalResults: fields.totalResults, ...(fields.nextPageToken ? { nextPageToken: fields.nextPageToken } : {}) };
}

/** Search one YouTube video page. */
export class SearchVideosOperation implements Query<SearchVideosInput, VideoSearchPage> {
  /** Bind a client. */ constructor(private readonly client: YouTubeClient) {}
  /** Return manifest definition. */ definition() { return SearchVideosDefinition; }
  /** Invoke the search query. */ async invoke(call: Call, input: SearchVideosInput): Promise<QueryAttempt<VideoSearchPage>> {
    const operation = 'searchVideos', query: Record<string, string> = { part: 'snippet', type: 'video' };
    if (!input.query?.trim() && !input.channelId) return defect(operation, zeroSearch, 'query or channelId must be set');
    if ([...(input.query ?? '')].length > 500) return defect(operation, zeroSearch, 'query must be valid UTF-8 of at most 500 characters');
    if (input.query?.trim()) query.q = input.query;
    if (input.channelId) { if (!channelID.test(input.channelId)) return defect(operation, zeroSearch, 'channelId must be a YouTube channel ID: UC followed by 22 characters'); query.channelId = input.channelId; }
    if (input.order) { if (!['relevance', 'date', 'viewCount', 'rating', 'title'].includes(input.order)) return defect(operation, zeroSearch, 'order must be relevance, date, viewCount, rating, or title'); query.order = input.order; }
    if (input.publishedAfter) query.publishedAfter = new Date(input.publishedAfter).toISOString().replace('.000Z', 'Z');
    const error = validatePage(query, input.maxResults, input.pageToken); if (error) return defect(operation, zeroSearch, error);
    let response: YouTubeResponse;
    try { response = await this.client.exchange(call, operation, '/search', query); } catch (cause) { return queryError(operation, cause, zeroSearch, call, input.channelId ?? ''); }
    try {
      const fields = pageFields(decoded(response));
      if (fields.items.length > Math.max(input.maxResults ?? 0, 5) && fields.items.length > 50) throw new TypeError('too many results');
      const results: VideoSearchResult[] = fields.items.map(value => { const item = object(value), id = object(item.id ?? {}), snippet = object(item.snippet ?? {}); if (field(id, 'kind') !== 'youtube#video' || !videoID.test(field(id, 'videoId')) || !channelID.test(field(snippet, 'channelId'))) throw new TypeError('invalid video'); return { videoId: field(id, 'videoId'), channelId: field(snippet, 'channelId'), channelTitle: field(snippet, 'channelTitle'), title: field(snippet, 'title'), description: field(snippet, 'description'), publishedAt: timestamp(field(snippet, 'publishedAt')) }; });
      return newQueryBranch('searched', { results, totalResults: fields.totalResults, ...(fields.nextPageToken ? { nextPageToken: fields.nextPageToken } : {}) }, receipt(call, input.channelId ?? '', response));
    } catch { return invalid(operation, zeroSearch, 'YouTube returned an incomplete search page', call, input.channelId ?? '', response); }
  }
}

/** Read one video. */
export class GetVideoOperation implements Query<GetVideoInput, Video> {
  /** Bind a client. */ constructor(private readonly client: YouTubeClient) {}
  /** Return manifest definition. */ definition() { return GetVideoDefinition; }
  /** Invoke the video query. */ async invoke(call: Call, input: GetVideoInput): Promise<QueryAttempt<Video>> {
    const operation = 'getVideo'; if (!videoID.test(input.videoId)) return defect(operation, zeroVideo, 'videoId must be an 11-character YouTube video ID');
    let response: YouTubeResponse;
    try { response = await this.client.exchange(call, operation, '/videos', { id: input.videoId, part: 'snippet,contentDetails,status,statistics' }); } catch (cause) { return queryError(operation, cause, zeroVideo, call, input.videoId, true); }
    let items: unknown[];
    try { const parsed = decoded(response); if (!Array.isArray(parsed.items)) throw new TypeError(); items = parsed.items; } catch { return invalid(operation, zeroVideo, 'YouTube returned a malformed video list', call, input.videoId, response); }
    if (!items.length) return newQueryBranch('notFound', zeroVideo, receipt(call, input.videoId, response), failure(operation, 'NOT_FOUND', 'no visible YouTube video has the ID'));
    try {
      if (items.length !== 1) throw new TypeError();
      const result = convertVideo(items[0], input.videoId);
      return newQueryBranch('found', result, receipt(call, input.videoId, response));
    } catch { return invalid(operation, zeroVideo, 'YouTube returned a different or invalid video', call, input.videoId, response); }
  }
}

function convertVideo(raw: unknown, id: string): Video {
  const item = object(raw), snippet = object(item.snippet ?? {}), content = object(item.contentDetails ?? {}), status = object(item.status ?? {}), stats = object(item.statistics ?? {});
  if (field(item, 'id') !== id || !channelID.test(field(snippet, 'channelId'))) throw new TypeError();
  const result: Video = { id: id, channelId: field(snippet, 'channelId'), channelTitle: field(snippet, 'channelTitle'), title: field(snippet, 'title'), description: field(snippet, 'description'), publishedAt: timestamp(field(snippet, 'publishedAt')), privacyStatus: field(status, 'privacyStatus') };
  const duration = field(content, 'duration'); if (duration) result.duration = duration;
  for (const [source, destination] of [['viewCount', 'viewCount'], ['likeCount', 'likeCount'], ['commentCount', 'commentCount']] as const) { const count = exactVideoCount(stats, source); if (count !== undefined) result[destination] = count; }
  return result;
}

function exactVideoCount(source: Record<string, unknown>, key: string): managementModels.SignedInteger | undefined {
  const value = source[key];
  if (value == null) return undefined;
  if (typeof value !== 'string' || !/^[+-]?[0-9]+$/.test(value)) throw new TypeError('invalid statistic');
  const count = BigInt(value);
  if (count < 0n || count >= (1n << 63n)) throw new TypeError('invalid statistic');
  return managementModels.decodeSignedInteger(managementModels.parseExactIntegerJSON(count.toString()));
}

/** Read one channel. */
export class GetChannelOperation implements Query<GetChannelInput, Channel> {
  /** Bind a client. */ constructor(private readonly client: YouTubeClient) {}
  /** Return manifest definition. */ definition() { return GetChannelDefinition; }
  /** Invoke the channel query. */ async invoke(call: Call, input: GetChannelInput): Promise<QueryAttempt<Channel>> {
    const operation = 'getChannel', query: Record<string, string> = { part: 'snippet,contentDetails,statistics' };
    let objectID = ''; let selectors = 0;
    if (input.channelId) { selectors++; if (!channelID.test(input.channelId)) return defect(operation, zeroChannel, 'channelId must be a YouTube channel ID: UC followed by 22 characters'); query.id = input.channelId; objectID = input.channelId; }
    if (input.handle) { selectors++; if (!handle.test(input.handle)) return defect(operation, zeroChannel, 'handle must be a YouTube handle of 3 to 30 letters, digits, periods, hyphens, or underscores'); objectID = `@${input.handle.replace(/^@/, '')}`; query.forHandle = objectID; }
    if (input.mine) { selectors++; query.mine = 'true'; }
    if (selectors !== 1) return defect(operation, zeroChannel, 'set exactly one of channelId, handle, and mine');
    let response: YouTubeResponse;
    try { response = await this.client.exchange(call, operation, '/channels', query); } catch (cause) { return queryError(operation, cause, zeroChannel, call, objectID, true); }
    try {
      const parsed = decoded(response), items = parsed.items === undefined || parsed.items === null ? [] : parsed.items;
      if (!Array.isArray(items)) throw new TypeError();
      if (!items.length) return newQueryBranch('notFound', zeroChannel, receipt(call, objectID, response), failure(operation, 'NOT_FOUND', 'no YouTube channel matches the request'));
      if (items.length !== 1) throw new TypeError();
      const item = object(items[0]), snippet = object(item.snippet ?? {}), content = object(item.contentDetails ?? {}), related = object(content.relatedPlaylists ?? {}), stats = object(item.statistics ?? {}), id = field(item, 'id'), uploads = field(related, 'uploads');
      if (!channelID.test(id) || (input.channelId && id !== input.channelId) || !playlistID.test(uploads)) throw new TypeError();
      const result: Channel = { id, title: field(snippet, 'title'), description: field(snippet, 'description'), publishedAt: timestamp(field(snippet, 'publishedAt')), uploadsPlaylistId: uploads };
      const custom = field(snippet, 'customUrl'); if (custom) result.customUrl = custom;
      const hidden = stats.hiddenSubscriberCount; if (hidden !== undefined && hidden !== null && typeof hidden !== 'boolean') throw new TypeError();
      if (!hidden) { const count = optionalCount(stats, 'subscriberCount'); if (count !== undefined) result.subscriberCount = count; }
      for (const key of ['videoCount', 'viewCount'] as const) { const count = optionalCount(stats, key); if (count !== undefined) result[key] = count; }
      return newQueryBranch('found', result, receipt(call, id, response));
    } catch { return invalid(operation, zeroChannel, 'YouTube returned a different channel or an invalid channel ID', call, objectID, response); }
  }
}

/** List one playlist page. */
export class ListPlaylistItemsOperation implements Query<ListPlaylistItemsInput, PlaylistItemPage> {
  /** Bind a client. */ constructor(private readonly client: YouTubeClient) {}
  /** Return manifest definition. */ definition() { return ListPlaylistItemsDefinition; }
  /** Invoke the playlist query. */ async invoke(call: Call, input: ListPlaylistItemsInput): Promise<QueryAttempt<PlaylistItemPage>> {
    const operation = 'listPlaylistItems', encoded = playlistQuery(input);
    if (encoded.error) return defect(operation, zeroPage, encoded.error);
    let response: YouTubeResponse;
    try { response = await this.client.exchange(call, operation, '/playlistItems', encoded.query!); } catch (cause) { return queryError(operation, cause, zeroPage, call, input.playlistId, true); }
    try { return newQueryBranch('listed', playlistPage(response, input), receipt(call, input.playlistId, response)); }
    catch { return invalid(operation, zeroPage, 'YouTube returned an incomplete playlist page', call, input.playlistId, response); }
  }
}

/** Add a video once after checking playlist membership. */
/**
 * Add a video after checking the playlist for it. YouTube has no idempotency key and its listing can lag behind
 * an insert, so a single-dispatch fence counts the inserts that may have reached YouTube. After an unknown
 * outcome a later attempt lists the playlist first and inserts again only while possible inserts stay below the
 * send cap; at the cap, or after an accepted insert, it only reads the playlist back.
 */
export class AddPlaylistItemOperation implements Mutation<AddPlaylistItemInput, AddedPlaylistItem> {
  /** Bind a client. */ constructor(private readonly client: YouTubeClient) {}
  /** Return manifest definition. */ definition() { return AddPlaylistItemDefinition; }
  /** Use the stable Call ID as the Dex idempotency key; YouTube does not accept it. */ idempotencyKey(callID: string) { return callID; }
  /** Check membership and insert; an unknown insert outcome is resent below the send cap. */ async invoke(call: Call, input: AddPlaylistItemInput): Promise<MutationAttempt<AddedPlaylistItem>> {
    const operation = 'addPlaylistItem', listInput = { playlistId: input.playlistId, videoId: input.videoId, maxResults: 1 }, encoded = playlistQuery(listInput);
    if (encoded.error || !input.videoId) return newMutationBranch('defect', zeroAdded, zeroReceipt(), failure(operation, 'VALIDATION', encoded.error ?? 'videoId must be an 11-character YouTube video ID'));
    const operationMaxSends = definitionMaxSends(AddPlaylistItemDefinition);
    let fence: Fence;
    try { fence = new Fence(call, AddPlaylistItemDefinition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends: operationMaxSends }); }
    catch { return newMutationBranch('defect', zeroAdded, zeroReceipt(), failure(operation, 'LOCAL_DEFECT', 'the YouTube dispatch fence is unavailable')); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return newMutationRetry(failure(operation, 'AVAILABILITY', 'the YouTube dispatch checkpoint is unreadable; nothing was inserted in this attempt'));
    // YouTube returns an item ID only for an insert it accepted, so a saved one is never resent.
    if (decision.kind === 'readBackRequired' || decision.marker?.providerId)
      return this.confirmEarlierInsert(call, listInput, encoded.query!, decision.kind === 'readBackRequired');
    const priorSendUpperBound = decision.priorSendUpperBound ?? 0;
    // This attempt's insert is the last one the cap allows when no further send remains.
    const canResendUnknownOutcome = priorSendUpperBound + 1 < (operationMaxSends >= 2 ? call.maxSendsOverride ?? operationMaxSends : 1);
    // An earlier insert may have taken effect, so no refusal or local failure can prove nothing changed.
    const hasPossibleEarlierSend = priorSendUpperBound > 0;
    const readBackPrefix = 'an earlier attempt may have added the video, and the playlist could not be read back: ';
    let response: YouTubeResponse;
    // Every attempt lists first, so after any possible earlier insert this listing is the read-back.
    try { response = await this.client.exchange(call, operation, '/playlistItems', encoded.query!, true); }
    catch (cause) {
      const isRetryable = cause instanceof YouTubeExchangeError && (cause.disposition === 'retry' || cause.isTransientCredentialFailure);
      if (isRetryable && decision.kind === 'sendAllowed' && !hasPossibleEarlierSend) {
        try { await fence.recordNotSent(); } catch { /* A lost notSent marker makes the next attempt count one more possible insert. */ }
      }
      if (isRetryable) return newMutationRetry(failure(operation, cause.kind as Failure['kind'], cause.message), cause.retryAfterMs);
      return failBeforeInsertOrSelectUncertain(hasPossibleEarlierSend, operation, cause, call, input.playlistId, readBackPrefix);
    }
    let page: PlaylistItemPage;
    try { page = playlistPage(response, listInput); }
    catch { return failBeforeInsertOrSelectUncertain(hasPossibleEarlierSend, operation, new YouTubeExchangeError('invalidResponse', 'PROTOCOL', 'YouTube returned an incomplete playlist page', response), call, input.playlistId, readBackPrefix); }
    if (page.items?.length) return newMutationBranch('added', { item: page.items[0]!, wasAlreadyPresent: true }, receipt(call, page.items[0]!.id, response));
    const body = JSON.stringify({ snippet: { playlistId: input.playlistId, resourceId: { kind: 'youtube#video', videoId: input.videoId } } });
    try { response = await this.client.exchange(call, operation, '/playlistItems', { part: 'snippet,contentDetails' }, true, body, fence); }
    catch (cause) {
      if (cause instanceof YouTubeExchangeError && cause.disposition === 'retryUnprocessed') {
        try { await fence.recordCanResend(); } catch { /* A lost canResend marker makes the next attempt count this insert. */ }
        return newMutationRetry(failure(operation, cause.kind as Failure['kind'], cause.message), cause.retryAfterMs);
      }
      if (cause instanceof YouTubeExchangeError && cause.disposition === 'writeUnconfirmed')
        return resendOrSelectUncertain(canResendUnknownOutcome, failure(operation, cause.kind as Failure['kind'], cause.message), cause.retryAfterMs, receipt(call, input.playlistId, cause.response));
      if (cause instanceof YouTubeExchangeError && cause.disposition === 'acceptedUnreadable')
        return this.confirmAcceptedInsert(call, fence, listInput, encoded.query!, failure(operation, cause.kind as Failure['kind'], cause.message), insertedItemID(cause.response?.body));
      if (cause instanceof YouTubeExchangeError && cause.isTransientCredentialFailure) {
        // A 401 or an unstarted insert changed nothing, and the next attempt lists first.
        if (decision.kind === 'sendAllowed' && !hasPossibleEarlierSend) {
          try { await fence.recordNotSent(); } catch { /* After a dispatched 401 the Fence refuses notSent; canResend below covers it. */ }
        }
        try { await fence.recordCanResend(); } catch { /* Before dispatch the Fence refuses canResend; a lost marker only overcounts. */ }
        return newMutationRetry(failure(operation, cause.kind as Failure['kind'], cause.message));
      }
      if (cause instanceof YouTubeExchangeError && cause.disposition !== 'retry' && !hasPossibleEarlierSend) {
        try { await fence.recordCanResend(); } catch { /* The refusal ends the Step, so a lost checkpoint cannot cause another insert. */ }
      }
      return rejectOrSelectUncertain(hasPossibleEarlierSend, operation, cause, call, input.playlistId, 'an earlier attempt may have added the video, and YouTube refused the resend: ');
    }
    let inserted: Record<string, unknown>;
    try { inserted = decoded(response); }
    catch { return this.confirmAcceptedInsert(call, fence, listInput, encoded.query!, failure(operation, 'PROTOCOL', 'YouTube returned a malformed insert response'), insertedItemID(response.body)); }
    let item: PlaylistItem;
    try {
      item = playlistItem(inserted, input.playlistId);
      if (item.videoId !== input.videoId) throw new TypeError('YouTube returned an item for a different video');
    } catch { return this.confirmAcceptedInsert(call, fence, listInput, encoded.query!, failure(operation, 'PROTOCOL', 'YouTube returned an invalid or different inserted item'), insertedItemID(response.body)); }
    try { await fence.recordProviderId(item.id); } catch { /* A lost provider ID marker still counts this insert, so the cap still holds. */ }
    return newMutationBranch('added', { item, wasAlreadyPresent: false }, receipt(call, item.id, response));
  }

  /**
   * List the playlist after YouTube accepted this insert with an unusable body; it is never resent. A saved item ID,
   * or the saved acceptance itself, makes later attempts list again up to the send cap; uncertain is selected here
   * only when neither could be saved.
   */
  private async confirmAcceptedInsert(call: Call, fence: Fence, listInput: ListPlaylistItemsInput, query: Record<string, string>, acceptance: Failure, acceptedItemID: string): Promise<MutationAttempt<AddedPlaylistItem>> {
    // Saved before the listing, so an attempt that ends during it never inserts again.
    let isAcceptanceSaved = true;
    try { await fence.recordProviderId(acceptedItemID || acceptedInsertWithoutItemID); }
    catch { isAcceptanceSaved = false; }
    let readBackReceipt = receipt(call, listInput.playlistId);
    try {
      const response = await this.client.exchange(call, 'addPlaylistItem', '/playlistItems', query, true);
      readBackReceipt = receipt(call, listInput.playlistId, response);
      const page = playlistPage(response, listInput);
      if (page.items?.length) {
        try { await fence.recordProviderId(page.items[0]!.id); }
        catch { /* The listed item is authoritative even if this extra checkpoint is lost. */ }
        return newMutationBranch('added', { item: page.items[0]!, wasAlreadyPresent: false }, receipt(call, page.items[0]!.id, response));
      }
    } catch (cause) {
      // Any read-back failure leaves the accepted insert unconfirmed, and it is never resent.
      if (cause instanceof YouTubeExchangeError && cause.response) readBackReceipt = receipt(call, listInput.playlistId, cause.response);
    }
    if (isAcceptanceSaved)
      return newMutationRetry({ ...acceptance, message: `${acceptance.message}; YouTube accepted the insert, so it is not sent again, and the playlist listing does not show it yet; the next attempt lists again` });
    // Without a saved acceptance a later attempt could insert again, so select uncertain.
    return newMutationUncertain(zeroAdded, { ...acceptance, message: `${acceptance.message}; YouTube accepted the insert, so it is not sent again, the playlist listing does not show it, and its acceptance checkpoint failed; check the playlist` }, readBackReceipt);
  }

  /**
   * List the playlist after an attempt that may have inserted, and never insert. Only a shown item confirms it;
   * otherwise it retries below the cap, where a saved item ID brings the next attempt back here, and selects uncertain at the cap.
   */
  private async confirmEarlierInsert(call: Call, listInput: ListPlaylistItemsInput, query: Record<string, string>, isAtSendCap: boolean): Promise<MutationAttempt<AddedPlaylistItem>> {
    const operation = 'addPlaylistItem';
    const retryOrSelectUncertain = (detail: Failure, draft: ReceiptDraft): MutationAttempt<AddedPlaylistItem> => isAtSendCap ? newMutationUncertain(zeroAdded, detail, draft) : newMutationRetry(detail);
    let response: YouTubeResponse;
    try { response = await this.client.exchange(call, operation, '/playlistItems', query, true); }
    catch (cause) {
      if (!(cause instanceof YouTubeExchangeError)) throw cause;
      if (cause.disposition === 'retry') return newMutationRetry(failure(operation, cause.kind as Failure['kind'], cause.message), cause.retryAfterMs);
      const readBackReceipt = cause.response || cause.message.startsWith('addPlaylistItem requires') ? receipt(call, listInput.playlistId, cause.response) : zeroReceipt();
      return retryOrSelectUncertain(failure(operation, cause.kind as Failure['kind'], `an earlier attempt may have added the video, and the playlist could not be read back: ${cause.message}`), readBackReceipt);
    }
    let page: PlaylistItemPage;
    try { page = playlistPage(response, listInput); }
    catch { return retryOrSelectUncertain(failure(operation, 'PROTOCOL', 'an earlier attempt may have added the video, and the playlist could not be read back: YouTube returned an incomplete playlist page'), receipt(call, listInput.playlistId, response)); }
    if (page.items?.length) return newMutationBranch('added', { item: page.items[0]!, wasAlreadyPresent: true }, receipt(call, page.items[0]!.id, response));
    return retryOrSelectUncertain(failure(operation, 'TRANSPORT', 'an earlier attempt may have added the video, and the playlist listing does not show it yet; check the playlist before adding the video again'), receipt(call, listInput.playlistId, response));
  }
}

const regionCode = /^[A-Z]{2}(?![\s\S])/;
const categoryID = /^[0-9]{1,12}(?![\s\S])/;
const playlistParts = 'snippet,status';
const videoParts = 'snippet,contentDetails,status,statistics';
const emptyPlaylist: managementModels.Playlist = { id: '', title: '', description: '', privacyStatus: '' };

type ProviderObject = Record<string, unknown>;

abstract class ManagementQuery<Input, Output> implements Query<Input, Output> {
  protected abstract readonly operation: string;
  protected abstract readonly contract: QueryDefinition;

  /** Bind the provider client. */
  constructor(protected readonly client: YouTubeClient) {}
  abstract invoke(call: Call, input: Input): Promise<QueryAttempt<Output>>;

  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition { return this.contract; }

  protected async read(call: Call, path: string, query: Record<string, string>, empty: Output, branch: string,
    decode: (value: ProviderObject) => Output | undefined, objectID = ''): Promise<QueryAttempt<Output>> {
    let response: YouTubeResponse;
    try { response = await this.client.exchange(call, this.operation, path, query); }
    catch (error) { return queryError(this.operation, error, empty, call, objectID, true); }
    try {
      const value = decode(decoded(response));
      if (value === undefined) return newQueryBranch('notFound', empty, receipt(call, objectID, response),
        failure(this.operation, 'NOT_FOUND', 'resource is not visible'));
      return newQueryBranch(branch, value, receipt(call, objectID, response));
    } catch { return invalid(this.operation, empty, 'YouTube returned an invalid resource response', call, objectID, response); }
  }
}

interface ManagementWrite<Output> {
  method: 'PUT' | 'POST' | 'DELETE';
  path: string;
  query: Record<string, string>;
  objectID: string;
  empty: Output;
  branch: string;
  decode: (response: YouTubeResponse) => Output;
  body?: object;
  expectedStatus?: number;
}

abstract class ManagementMutation<Input, Output> implements Mutation<Input, Output> {
  protected abstract readonly operation: string;
  protected abstract readonly contract: MutationDefinition;

  /** Bind the provider client. */
  constructor(protected readonly client: YouTubeClient) {}
  abstract invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;

  /** Return the manifest-generated Mutation definition. */
  definition(): MutationDefinition { return this.contract; }

  /** Use the stable call ID for repeated attempts. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  protected mutationDefect(empty: Output, message: string): MutationAttempt<Output> {
    return newMutationBranch('defect', empty, zeroReceipt(), failure(this.operation, 'VALIDATION', message));
  }

  protected protocolRetry(): MutationAttempt<Output> {
    return newMutationRetry(failure(this.operation, 'PROTOCOL', 'YouTube returned invalid or different fields'));
  }

  protected safeOutcome(call: Call, error: unknown, objectID: string, empty: Output): MutationAttempt<Output> {
    if (!(error instanceof YouTubeExchangeError)) throw error;
    if (error.disposition === 'retry' || error.disposition === 'invalidResponse' || error.isUnknownWriteOutcome)
      return newMutationRetry(exchangeFailure(this.operation, error), error.retryAfterMs);
    return newMutationBranch(error.disposition, empty, exchangeReceipt(call, objectID, error),
      exchangeFailure(this.operation, error));
  }

  protected async write(call: Call, request: ManagementWrite<Output>): Promise<MutationAttempt<Output>> {
    let response: YouTubeResponse;
    try {
      const payload = request.body === undefined ? undefined : JSON.stringify(request.body);
      response = await this.client.exchange(call, this.operation, request.path, request.query,
        true, payload, undefined, request.method);
    } catch (error) { return this.safeOutcome(call, error, request.objectID, request.empty); }
    try {
      if (request.expectedStatus !== undefined && response.status !== request.expectedStatus) return this.protocolRetry();
      return newMutationBranch(request.branch, request.decode(response), receipt(call, request.objectID, response));
    } catch { return this.protocolRetry(); }
  }
}

/** List one page of the connected account's channels. */
export class ListChannelsOperation extends ManagementQuery<managementModels.ListChannelsInput, managementModels.ChannelsPage> {
  protected readonly operation = 'listChannels';
  protected readonly contract = managementContracts.ListChannelsDefinition;

  /** Read channel identities and display fields. */
  override async invoke(call: Call, input: managementModels.ListChannelsInput): Promise<QueryAttempt<managementModels.ChannelsPage>> {
    const empty: managementModels.ChannelsPage = { channels: [], nextPageToken: '' };
    const query = { part: 'snippet', mine: 'true' };
    if (validatePage(query, input.maxResults, input.pageToken)) return defect(this.operation, empty, 'channel page is invalid');
    return this.read(call, '/channels', query, empty, 'listed', raw => {
      const { items, nextPageToken } = managementPage(raw);
      const channels = items.map(value => {
        const item = object(value), snippet = object(item.snippet ?? {});
        const id = field(item, 'id'), title = field(snippet, 'title');
        if (!channelID.test(id) || !title) throw new TypeError('invalid channel');
        return { id, title, description: field(snippet, 'description') };
      });
      return { channels, nextPageToken };
    });
  }
}

/** Replace an owned channel's description while preserving its other branding fields. */
export class UpdateChannelOperation extends ManagementMutation<managementModels.UpdateChannelInput, managementModels.UpdatedChannelDescription> {
  protected readonly operation = 'updateChannel';
  protected readonly contract = managementContracts.UpdateChannelDefinition;

  /** Read current branding, replace the description, and verify the response. */
  override async invoke(call: Call, input: managementModels.UpdateChannelInput): Promise<MutationAttempt<managementModels.UpdatedChannelDescription>> {
    const empty = { id: '', description: '' };
    if (!channelID.test(input.channelId)) return this.mutationDefect(empty, 'channel ID is invalid');
    const query = { part: 'brandingSettings' };
    let current: YouTubeResponse;
    try { current = await this.client.exchange(call, this.operation, '/channels', { ...query, id: input.channelId }, true); }
    catch (error) { return this.safeOutcome(call, error, input.channelId, empty); }
    let branding: ProviderObject;
    let channel: ProviderObject;
    try {
      const body = new TextDecoder('utf-8', { fatal: true }).decode(current.body);
      const item = singleItem(object(managementModels.parseExactIntegerJSON(body)));
      if (!item) return newMutationBranch('notFound', empty, receipt(call, input.channelId, current),
        failure(this.operation, 'NOT_FOUND', 'channel is not visible'));
      if (field(item, 'id') !== input.channelId) return this.protocolRetry();
      branding = object(item.brandingSettings);
      channel = object(branding.channel);
    } catch { return this.protocolRetry(); }
    return this.write(call, {
      method: 'PUT', path: '/channels', query, objectID: input.channelId, empty, branch: 'updated',
      body: { id: input.channelId, brandingSettings: { ...branding, channel: { ...channel, description: input.description } } },
      decode: response => {
        const raw = decoded(response), settings = object(raw.brandingSettings ?? {});
        const description = field(object(settings.channel ?? {}), 'description');
        if (field(raw, 'id') !== input.channelId || description !== input.description) throw new TypeError('unexpected channel branding');
        return { id: input.channelId, description };
      },
    });
  }
}

/** List popular videos for one region. */
export class ListVideosOperation extends ManagementQuery<managementModels.ListVideosInput, managementModels.VideosPage> {
  protected readonly operation = 'listVideos';
  protected readonly contract = managementContracts.ListVideosDefinition;

  /** Read one bounded page of popular videos. */
  override async invoke(call: Call, input: managementModels.ListVideosInput): Promise<QueryAttempt<managementModels.VideosPage>> {
    const empty: managementModels.VideosPage = { videos: [], nextPageToken: '' };
    const query = { part: videoParts, chart: 'mostPopular', regionCode: input.regionCode };
    if (!regionCode.test(input.regionCode) || validatePage(query, input.maxResults, input.pageToken))
      return defect(this.operation, empty, 'regionCode or page is invalid');
    return this.read(call, '/videos', query, empty, 'listed', raw => {
      const { items, nextPageToken } = managementPage(raw);
      return { videos: items.map(item => convertVideo(item, field(object(item), 'id'))), nextPageToken };
    });
  }
}

/** List video category IDs accepted in one region. */
export class ListVideoCategoriesOperation extends ManagementQuery<managementModels.ListVideoCategoriesInput, managementModels.VideoCategoriesPage> {
  protected readonly operation = 'listVideoCategories';
  protected readonly contract = managementContracts.ListVideoCategoriesDefinition;

  /** Read category titles and assignability. */
  override async invoke(call: Call, input: managementModels.ListVideoCategoriesInput): Promise<QueryAttempt<managementModels.VideoCategoriesPage>> {
    const empty: managementModels.VideoCategoriesPage = { categories: [] };
    if (!regionCode.test(input.regionCode)) return defect(this.operation, empty, 'regionCode must be a two-letter uppercase country code');
    return this.read(call, '/videoCategories', { part: 'snippet', regionCode: input.regionCode }, empty, 'listed', raw => {
      const items = responseItems(raw);
      if (items.length > 100) throw new TypeError('too many categories');
      return { categories: items.map(value => {
        const item = object(value), snippet = object(item.snippet ?? {});
        const id = field(item, 'id'), title = field(snippet, 'title'), assignable = snippet.assignable ?? false;
        if (!categoryID.test(id) || !title || typeof assignable !== 'boolean') throw new TypeError('invalid category');
        return { id, title, assignable };
      }) };
    });
  }
}

/** Replace the connected account's rating on one video. */
export class RateVideoOperation extends ManagementMutation<managementModels.RateVideoInput, managementModels.RatedVideo> {
  protected readonly operation = 'rateVideo';
  protected readonly contract = managementContracts.RateVideoDefinition;

  /** Set the requested rating and require an empty acknowledgement. */
  override async invoke(call: Call, input: managementModels.RateVideoInput): Promise<MutationAttempt<managementModels.RatedVideo>> {
    const empty = { videoId: '', rating: '' };
    if (!videoID.test(input.videoId) || !['like', 'dislike', 'none'].includes(input.rating))
      return this.mutationDefect(empty, 'videoId or rating is invalid');
    return this.write(call, { method: 'POST', path: '/videos/rate', query: { id: input.videoId, rating: input.rating },
      objectID: input.videoId, empty, branch: 'rated', expectedStatus: 204, decode: () => ({ videoId: input.videoId, rating: input.rating }) });
  }
}

/** Delete a video owned by the connected channel. */
export class DeleteVideoOperation extends ManagementMutation<managementModels.GetVideoInput, managementModels.DeletedVideo> {
  protected readonly operation = 'deleteVideo';
  protected readonly contract = managementContracts.DeleteVideoDefinition;

  /** Delete the requested video and require an empty acknowledgement. */
  override async invoke(call: Call, input: managementModels.GetVideoInput): Promise<MutationAttempt<managementModels.DeletedVideo>> {
    const empty = { videoId: '' };
    if (!videoID.test(input.videoId)) return this.mutationDefect(empty, 'videoId is invalid');
    return this.write(call, { method: 'DELETE', path: '/videos', query: { id: input.videoId }, objectID: input.videoId,
      empty, branch: 'deleted', expectedStatus: 204, decode: () => ({ videoId: input.videoId }) });
  }
}

/** Replace a video's snippet and privacy setting. */
export class UpdateVideoOperation extends ManagementMutation<managementModels.UpdateVideoInput, managementModels.UpdatedVideo> {
  protected readonly operation = 'updateVideo';
  protected readonly contract = managementContracts.UpdateVideoDefinition;

  /** Submit complete editable values and verify the returned video. */
  override async invoke(call: Call, input: managementModels.UpdateVideoInput): Promise<MutationAttempt<managementModels.UpdatedVideo>> {
    const empty = { videoId: '', title: '', description: '', categoryId: '', privacyStatus: '' };
    if (!videoID.test(input.videoId) || !input.title.trim() || !categoryID.test(input.categoryId) || !isPrivacy(input.privacyStatus))
      return this.mutationDefect(empty, 'video ID, title, category, or privacy is invalid');
    const settings = playlistSettings(input.title, input.description, input.privacyStatus);
    const body = { id: input.videoId, ...settings, snippet: { ...settings.snippet, categoryId: input.categoryId } };
    return this.write(call, {
      method: 'PUT', path: '/videos', query: { part: playlistParts }, objectID: input.videoId, empty, branch: 'updated', body,
      decode: response => {
        const raw = decoded(response), snippet = object(raw.snippet ?? {}), status = object(raw.status ?? {});
        const output = { videoId: field(raw, 'id'), title: field(snippet, 'title'), description: field(snippet, 'description'),
          categoryId: field(snippet, 'categoryId'), privacyStatus: field(status, 'privacyStatus') };
        if (output.videoId !== input.videoId || output.title !== input.title || output.description !== input.description ||
          output.categoryId !== input.categoryId || output.privacyStatus !== input.privacyStatus) throw new TypeError('video fields differ');
        return output;
      },
    });
  }
}

/** Create a playlist with bounded dispatch and marker-based read-back. */
export class CreatePlaylistOperation extends ManagementMutation<managementModels.CreatePlaylistInput, managementModels.Playlist> {
  protected readonly operation = 'createPlaylist';
  protected readonly contract = managementContracts.CreatePlaylistDefinition;

  /** Create a playlist or reconcile a potentially accepted earlier request. */
  override async invoke(call: Call, input: managementModels.CreatePlaylistInput): Promise<MutationAttempt<managementModels.Playlist>> {
    if (!input.title.trim() || !isPrivacy(input.privacyStatus))
      return this.mutationDefect(emptyPlaylist, 'playlist title or privacy status is invalid');
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = new Fence(call, this.contract.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
    catch { return newMutationBranch('defect', emptyPlaylist, zeroReceipt(),
      failure(this.operation, 'LOCAL_DEFECT', 'playlist dispatch fence could not be constructed')); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed')
      return newMutationRetry(failure(this.operation, 'TRANSPORT', 'playlist dispatch checkpoint is unavailable'));
    const marker = createHash('sha256').update(call.id).digest('hex').slice(0, 32);
    const description = `${input.description}\n[dex-request:${marker}]`;
    if (decision.kind === 'readBackRequired' || decision.kind === 'readBackThenResendAllowed') {
      const recovered = await this.readBack(call, input, description, decision.kind === 'readBackRequired');
      if (recovered) return recovered;
    }
    let response: YouTubeResponse;
    try {
      const body = JSON.stringify(playlistSettings(input.title, description, input.privacyStatus));
      response = await this.client.exchange(call, this.operation, '/playlists', { part: playlistParts }, true, body, fence);
    } catch (error) {
      return this.dispatchFailure(call, fence, decision.priorSendUpperBound ?? 0, maxSends, error);
    }
    let playlist: managementModels.Playlist;
    try {
      playlist = convertPlaylist(decoded(response));
      if (!matchesPlaylist(playlist, input, description)) return this.protocolRetry();
    } catch { return this.protocolRetry(); }
    try { await fence.recordProviderId(playlist.id); }
    catch { /* The successful response already confirms acceptance. */ }
    return newMutationBranch('created', { ...playlist, description: input.description }, receipt(call, playlist.id, response));
  }

  private async readBack(call: Call, input: managementModels.CreatePlaylistInput, description: string,
    capReached: boolean): Promise<MutationAttempt<managementModels.Playlist> | undefined> {
    let response: YouTubeResponse;
    try {
      response = await this.client.exchange(call, this.operation, '/playlists', { part: playlistParts, mine: 'true', maxResults: '50' }, true);
    } catch (error) {
      if (!(error instanceof YouTubeExchangeError)) throw error;
      const detail = exchangeFailure(this.operation, error);
      if (error.disposition === 'retry' || !capReached) return newMutationRetry(detail, error.retryAfterMs);
      return newMutationUncertain(emptyPlaylist, detail, exchangeReceipt(call, '', error));
    }
    try {
      const raw = decoded(response);
      const matching = responseItems(raw).map(convertPlaylist).filter(item => matchesPlaylist(item, input, description));
      if (field(raw, 'nextPageToken') || matching.length > 1) throw new TypeError('incomplete or ambiguous read-back');
      const playlist = matching[0];
      if (playlist) return newMutationBranch('created', { ...playlist, description: input.description }, receipt(call, playlist.id, response));
    } catch {
      const detail = failure(this.operation, 'PROTOCOL', 'the playlist read-back is invalid or incomplete');
      return capReached ? newMutationUncertain(emptyPlaylist, detail, receipt(call, '', response)) : newMutationRetry(detail);
    }
    if (capReached) return newMutationUncertain(emptyPlaylist, failure(this.operation, 'TRANSPORT',
      'the send cap was reached and the playlist was not found'), receipt(call, '', response));
    return undefined;
  }

  private async dispatchFailure(call: Call, fence: Fence, priorSends: number, maxSends: number,
    error: unknown): Promise<MutationAttempt<managementModels.Playlist>> {
    if (!(error instanceof YouTubeExchangeError)) throw error;
    const detail = exchangeFailure(this.operation, error);
    const draft = exchangeReceipt(call, '', error);
    const { disposition } = error;
    const branch = disposition === 'notFound' ? 'providerRejected' : disposition;
    if (!error.response && (disposition === 'defect' || disposition === 'providerRejected'))
      return priorSends ? newMutationRetry(detail) : newMutationBranch(branch, emptyPlaylist, draft, detail);
    if (disposition === 'writeUnconfirmed' || disposition === 'acceptedUnreadable') return newMutationRetry(detail);
    if (disposition === 'retry') return newMutationRetry(detail, error.retryAfterMs);
    if (disposition !== 'retryUnprocessed' && priorSends) return priorSends + 1 < maxSends
      ? newMutationRetry(detail, error.retryAfterMs) : newMutationUncertain(emptyPlaylist, detail, draft);
    try { await fence.recordCanResend(); }
    catch { return newMutationRetry(failure(this.operation, 'AVAILABILITY', 'playlist checkpoint is unavailable')); }
    return disposition === 'retryUnprocessed' ? newMutationRetry(detail, error.retryAfterMs)
      : newMutationBranch(branch, emptyPlaylist, draft, detail);
  }
}

/** Read one playlist item by its stable ID. */
export class GetPlaylistItemOperation extends ManagementQuery<managementModels.PlaylistItemIDInput, PlaylistItem> {
  protected readonly operation = 'getPlaylistItem';
  protected readonly contract = managementContracts.GetPlaylistItemDefinition;

  /** Read and verify the requested playlist item. */
  override async invoke(call: Call, input: managementModels.PlaylistItemIDInput): Promise<QueryAttempt<PlaylistItem>> {
    if (!playlistID.test(input.playlistItemId)) return defect(this.operation, zeroItem, 'playlistItemId is invalid');
    return this.read(call, '/playlistItems', { part: 'snippet,contentDetails', id: input.playlistItemId },
      zeroItem, 'found', raw => {
        const item = singleItem(raw, true);
        if (!item) return undefined;
        const result = playlistItem(item, field(object(item.snippet ?? {}), 'playlistId'));
        if (result.id !== input.playlistItemId) throw new TypeError('unexpected playlist item ID');
        return result;
      }, input.playlistItemId);
  }
}

/** Remove one item from a playlist. */
export class DeletePlaylistItemOperation extends ManagementMutation<managementModels.PlaylistItemIDInput, managementModels.DeletedPlaylistItem> {
  protected readonly operation = 'deletePlaylistItem';
  protected readonly contract = managementContracts.DeletePlaylistItemDefinition;

  /** Delete the requested item and require an empty acknowledgement. */
  override async invoke(call: Call, input: managementModels.PlaylistItemIDInput): Promise<MutationAttempt<managementModels.DeletedPlaylistItem>> {
    const empty = { playlistItemId: '' };
    if (!playlistID.test(input.playlistItemId)) return this.mutationDefect(empty, 'playlistItemId is invalid');
    return this.write(call, { method: 'DELETE', path: '/playlistItems', query: { id: input.playlistItemId }, objectID: input.playlistItemId,
      empty, branch: 'deleted', expectedStatus: 204, decode: () => ({ playlistItemId: input.playlistItemId }) });
  }
}

/** Read one playlist's title, description, and privacy setting. */
export class GetPlaylistOperation extends ManagementQuery<managementModels.GetPlaylistInput, managementModels.Playlist> {
  protected readonly operation = 'getPlaylist';
  protected readonly contract = managementContracts.GetPlaylistDefinition;

  /** Read and verify the requested playlist. */
  override async invoke(call: Call, input: managementModels.GetPlaylistInput): Promise<QueryAttempt<managementModels.Playlist>> {
    if (!playlistID.test(input.playlistId)) return defect(this.operation, emptyPlaylist, 'playlistId is invalid');
    return this.read(call, '/playlists', { part: playlistParts, id: input.playlistId }, emptyPlaylist, 'found', raw => {
      const item = singleItem(raw);
      if (!item) return undefined;
      const playlist = convertPlaylist(item);
      if (playlist.id !== input.playlistId) throw new TypeError('unexpected playlist ID');
      return playlist;
    }, input.playlistId);
  }
}

/** List playlists owned by the connected account or by one channel. */
export class ListPlaylistsOperation extends ManagementQuery<managementModels.ListPlaylistsInput, managementModels.PlaylistsPage> {
  protected readonly operation = 'listPlaylists';
  protected readonly contract = managementContracts.ListPlaylistsDefinition;

  /** Read a bounded page of playlists for one owner. */
  override async invoke(call: Call, input: managementModels.ListPlaylistsInput): Promise<QueryAttempt<managementModels.PlaylistsPage>> {
    const empty: managementModels.PlaylistsPage = { playlists: [], nextPageToken: '' };
    const channel = input.channelId ?? '';
    const query: Record<string, string> = { part: playlistParts };
    if ((input.mine ?? false) === Boolean(channel) || (channel && !channelID.test(channel)) ||
      validatePage(query, input.maxResults, input.pageToken))
      return defect(this.operation, empty, 'select mine or one valid channelId and a valid page');
    if (input.mine) query.mine = 'true';
    else query.channelId = channel;
    return this.read(call, '/playlists', query, empty, 'listed', raw => {
      const { items, nextPageToken } = managementPage(raw);
      return { playlists: items.map(convertPlaylist), nextPageToken };
    }, channel);
  }
}

/** Replace the supplied playlist metadata and privacy setting. */
export class UpdatePlaylistOperation extends ManagementMutation<managementModels.UpdatePlaylistInput, managementModels.Playlist> {
  protected readonly operation = 'updatePlaylist';
  protected readonly contract = managementContracts.UpdatePlaylistDefinition;

  /** Submit the replacement and verify the returned playlist. */
  override async invoke(call: Call, input: managementModels.UpdatePlaylistInput): Promise<MutationAttempt<managementModels.Playlist>> {
    if (!playlistID.test(input.playlistId) || !input.title.trim() || !isPrivacy(input.privacyStatus))
      return this.mutationDefect(emptyPlaylist, 'playlist ID, title, or privacy status is invalid');
    return this.write(call, {
      method: 'PUT', path: '/playlists', query: { part: playlistParts }, objectID: input.playlistId,
      empty: emptyPlaylist, branch: 'updated', body: { id: input.playlistId, ...playlistSettings(input.title, input.description, input.privacyStatus) },
      decode: response => {
        const playlist = convertPlaylist(decoded(response));
        if (playlist.id !== input.playlistId || !matchesPlaylist(playlist, input, input.description))
          throw new TypeError('playlist values differ');
        return playlist;
      },
    });
  }
}

/** Delete a playlist owned by the connected account. */
export class DeletePlaylistOperation extends ManagementMutation<managementModels.GetPlaylistInput, managementModels.DeletedPlaylist> {
  protected readonly operation = 'deletePlaylist';
  protected readonly contract = managementContracts.DeletePlaylistDefinition;

  /** Delete the requested playlist and require an empty acknowledgement. */
  override async invoke(call: Call, input: managementModels.GetPlaylistInput): Promise<MutationAttempt<managementModels.DeletedPlaylist>> {
    const empty = { playlistId: '' };
    if (!playlistID.test(input.playlistId)) return this.mutationDefect(empty, 'playlistId is invalid');
    return this.write(call, { method: 'DELETE', path: '/playlists', query: { id: input.playlistId }, objectID: input.playlistId,
      empty, branch: 'deleted', expectedStatus: 204, decode: () => ({ playlistId: input.playlistId }) });
  }
}

function exchangeFailure(operation: string, error: YouTubeExchangeError): Failure {
  return failure(operation, error.kind as Failure['kind'], error.message);
}

function exchangeReceipt(call: Call, id: string, error: YouTubeExchangeError): ReceiptDraft {
  return error.response || error.kind === 'AUTHORIZATION' ? receipt(call, id, error.response) : zeroReceipt();
}

function responseItems(raw: ProviderObject, required = false): unknown[] {
  if (raw.items == null && !required) return [];
  if (!Array.isArray(raw.items)) throw new TypeError('items must be an array');
  return raw.items;
}

function singleItem(raw: ProviderObject, required = false): ProviderObject | undefined {
  const items = responseItems(raw, required);
  if (items.length > 1) throw new TypeError('unexpected number of resources');
  return items.length ? object(items[0]) : undefined;
}

function managementPage(raw: ProviderObject): { items: unknown[]; nextPageToken: string } {
  const items = responseItems(raw), nextPageToken = field(raw, 'nextPageToken');
  if (items.length > 50 || nextPageToken && (nextPageToken.length > 256 || !pageToken.test(nextPageToken)))
    throw new TypeError('invalid resource page');
  return { items, nextPageToken };
}

function isPrivacy(value: string): boolean {
  return value === 'private' || value === 'unlisted' || value === 'public';
}

function playlistSettings(title: string, description: string, privacyStatus: string) {
  return { snippet: { title, description }, status: { privacyStatus } };
}

function convertPlaylist(raw: unknown): managementModels.Playlist {
  const item = object(raw), snippet = object(item.snippet ?? {}), status = object(item.status ?? {});
  const id = field(item, 'id'), title = field(snippet, 'title'), privacyStatus = field(status, 'privacyStatus');
  if (!playlistID.test(id) || !title || !isPrivacy(privacyStatus)) throw new TypeError('invalid playlist');
  return { id, title, description: field(snippet, 'description'), privacyStatus };
}

function matchesPlaylist(playlist: managementModels.Playlist, input: managementModels.CreatePlaylistInput, description: string): boolean {
  return playlist.title === input.title && playlist.description === description && playlist.privacyStatus === input.privacyStatus;
}
