// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { definiteRefusalStatuses, rejectionKind, validChatID, type TelegramClient, type TelegramExchange } from './client.js';
import * as definitions from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens, type SignedInteger } from './generated/models.js';
import type * as models from './generated/models.js';

type Document = Record<string, unknown>;
type Parameters = Record<string, string>;
type DecodedMessage<Output> = { result: Output; providerId: string };
const nativeJSON = JSON as typeof JSON & { isRawJSON(value: unknown): boolean };
const formHeaders = { Accept: 'application/json', 'Content-Type': 'application/x-www-form-urlencoded' };
const notFoundDetails = ['not found', 'participant', 'wrong file identifier'];
const memberStatuses = new Set(['creator', 'administrator', 'member', 'restricted', 'left', 'kicked']);
const chatActions = new Set(['typing', 'upload_photo', 'record_video', 'upload_video', 'record_voice',
  'upload_voice', 'upload_document', 'choose_sticker', 'find_location', 'record_video_note', 'upload_video_note']);
const emptyMessage: models.SentMessage = { chatId: 0, messageId: 0, date: 0 };
const emptyMessageAction: models.MessageActionResult = { chatId: '', messageId: 0 };
const emptyChatAction: models.ChatActionResult = { chatId: '' };
const emptyAnswer: models.AnsweredQuery = { answered: false };

interface Envelope {
  ok: boolean;
  result: unknown;
  hasResult: boolean;
  errorCode: SignedInteger;
  description: string;
}

abstract class Operation<Output> {
  protected abstract readonly operation: string;
  protected abstract readonly empty: Output;

  /** Bind the Telegram client. */
  constructor(protected readonly client: TelegramClient) {
    if (!client) throw new TypeError('Telegram client is required');
  }

  protected failure(kind: Failure['kind'], message: string): Failure {
    return { kind, provider: 'telegram', operation: this.operation, message };
  }

  protected request(call: Call, token: string, method: 'GET' | 'POST', parameters: Parameters,
    signal?: AbortSignal): Promise<TelegramExchange> {
    const url = `${this.client.baseUrl}/bot${token}/${this.operation}`;
    const data = Object.keys(parameters).sort().map(key => `${escapeForm(key)}=${escapeForm(parameters[key]!)}`).join('&');
    if (method === 'GET') return this.client.exchange(call, 'GET', url + '?' + data, { Accept: 'application/json' });
    return this.client.exchange(call, 'POST', url, formHeaders, Buffer.from(data), signal);
  }

  protected retryProblem(response: TelegramExchange): Failure | undefined {
    if (response.status === 429) return this.failure('RATE_LIMIT', 'Telegram rate limited the request');
    if (response.status === 408 || response.status >= 500) return this.failure('AVAILABILITY', 'Telegram is unavailable');
    if (response.error === 'request' || response.error === 'read') return this.failure('TRANSPORT', 'Bot API request failed');
    return undefined;
  }
}

abstract class TelegramQuery<Input, Output> extends Operation<Output> implements Query<Input, Output> {
  protected abstract readonly contract: QueryDefinition;
  /** Return the generated Query contract. */
  definition(): QueryDefinition { return this.contract; }
  /** Execute one Query inside a Dex Step. */
  abstract invoke(call: Call, input: Input): Promise<QueryAttempt<Output>>;

  protected defect(): QueryAttempt<Output> {
    return newQueryBranch('defect', this.empty, {}, this.failure('VALIDATION', 'Bot API lookup input invalid'));
  }

  protected async read(call: Call, parameters: Parameters, decode: (value: unknown) => Output, hasNotFound = false): Promise<QueryAttempt<Output>> {
    const token = await this.client.botToken(call);
    if (!token) return newQueryBranch('defect', this.empty, {}, this.failure('AUTHENTICATION', 'bot token unavailable'));
    const response = await this.request(call, token, 'GET', parameters);
    const problem = this.retryProblem(response);
    if (problem) return newQueryRetry(problem, response.retryAfterMs);
    if (response.error === 'tooLarge') return newQueryBranch('invalidResponse', this.empty, {},
      this.failure('RESPONSE_TOO_LARGE', 'Bot API response exceeded limit'));
    try {
      const envelope = decodeEnvelope(response.body);
      if (!envelope.ok) {
        if (hasNotFound && response.status === 400 && notFoundDetails.some(detail => envelope.description.toLowerCase().includes(detail))) {
          return newQueryBranch('notFound', this.empty, {}, this.failure('NOT_FOUND', 'Telegram resource not found'));
        }
        return newQueryBranch('providerRejected', this.empty, {},
          this.failure(rejectionKind(response.status), 'Telegram rejected lookup'));
      }
      if (response.status !== 200) throw new Error('Bot API status inconsistent');
      return newQueryBranch('found', decode(envelope.result), {});
    } catch { return newQueryBranch('invalidResponse', this.empty, {}, this.failure('PROTOCOL', 'Bot API response invalid')); }
  }
}

abstract class TelegramMutation<Input, Output> extends Operation<Output> implements Mutation<Input, Output> {
  protected abstract readonly contract: MutationDefinition;
  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return this.contract; }
  /** Correlate retries without a Telegram idempotency header. */
  idempotencyKey(callId: string): string { return callId; }
  /** Execute one Mutation inside a Dex Step. */
  abstract invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;

  protected defect(): MutationAttempt<Output> {
    return newMutationBranch('defect', this.empty, {}, this.failure('VALIDATION', 'Bot API action input invalid'));
  }

  protected retry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }

  protected async action(call: Call, parameters: Parameters, branch: string, result: Output,
    isConfirmed: (value: unknown) => boolean, alreadyDone = ''): Promise<MutationAttempt<Output>> {
    const token = await this.client.botToken(call);
    if (!token) return newMutationBranch('defect', this.empty, {}, this.failure('AUTHENTICATION', 'bot token unavailable'));
    const response = await this.request(call, token, 'POST', parameters);
    const problem = this.retryProblem(response);
    if (problem) return newMutationRetry(problem, response.retryAfterMs);
    if (response.error === 'tooLarge') return this.retry('RESPONSE_TOO_LARGE', 'Bot API response exceeded limit');
    try {
      const envelope = decodeEnvelope(response.body);
      if (!envelope.ok) {
        if (alreadyDone && response.status === 400 && envelope.description.toLowerCase().includes(alreadyDone)) {
          return newMutationBranch(branch, result, {});
        }
        if (definiteRefusal(response.status, envelope)) {
          return newMutationBranch('providerRejected', this.empty, {}, this.failure(rejectionKind(response.status), 'Telegram rejected action'));
        }
        return this.retry('AVAILABILITY', 'Telegram action outcome unknown');
      }
      if (response.status !== 200 || !isConfirmed(envelope.result)) throw new Error('Telegram did not confirm the action');
      return newMutationBranch(branch, result, {});
    } catch { return this.retry('PROTOCOL', 'Bot API confirmation invalid'); }
  }
}

abstract class TelegramMediaSend<Input, Output> extends TelegramMutation<Input, Output> {
  protected async send(call: Call, parameters: Parameters, decode: (value: unknown) => DecodedMessage<Output>): Promise<MutationAttempt<Output>> {
    const token = await this.client.botToken(call);
    if (!token) return newMutationBranch('defect', this.empty, {}, this.failure('AUTHENTICATION', 'bot token unavailable'));
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
    catch { return newMutationBranch('defect', this.empty, {}, this.failure('LOCAL_DEFECT', 'Telegram dispatch checkpoint unavailable')); }
    const decision = await fence.decide();
    if (decision.kind === 'failClosed') return this.retry('AVAILABILITY', 'Telegram dispatch checkpoint unavailable');
    if (decision.kind === 'readBackRequired') return this.uncertain('AVAILABILITY', 'Telegram send could not be confirmed');
    const prior = decision.priorSendUpperBound ?? 0;
    const canRetry = prior + 1 < maxSends;
    let response: TelegramExchange;
    try { response = await fence.dispatch(signal => this.request(call, token, 'POST', parameters, signal)); }
    catch { return this.retry('TRANSPORT', 'Telegram dispatch was not started'); }
    const { status, error } = response;
    if (status === 429 || status === 503) return this.retryRefusal(fence, status === 429, response.retryAfterMs);
    if (error && !response.requestSent && await recordResend(fence)) return this.retry('TRANSPORT', 'Telegram was unreachable before send');
    const delay = response.headerRetryAfterMs ?? response.retryAfterMs;
    if (error) return this.unknown(canRetry, 'TRANSPORT', delay);
    if (status === 408 || status >= 500) return this.unknown(canRetry, 'AVAILABILITY', delay);
    let envelope: Envelope;
    try { envelope = decodeEnvelope(response.body); }
    catch { return this.unknown(canRetry, status >= 400 ? 'AVAILABILITY' : 'PROTOCOL', delay); }
    const rejection = status >= 400 ? status : envelope.ok ? 0 : Number(integerText(envelope.errorCode));
    if (rejection) {
      if (status < 400 && (rejection === 429 || rejection === 503)) return this.retryRefusal(fence, true, delay);
      if (!prior && rejection >= 400 && rejection < 500 && !envelope.ok && definiteRefusal(rejection, envelope)) {
        await recordResend(fence);
        return newMutationBranch('providerRejected', this.empty, {}, this.failure('PROVIDER_REJECTION', 'Telegram rejected the send'));
      }
      return this.unknown(canRetry, rejection >= 400 ? 'AVAILABILITY' : 'PROTOCOL', delay);
    }
    if (!envelope.ok || status !== 200) return this.unknown(canRetry, 'PROTOCOL', delay);
    let message: DecodedMessage<Output>;
    try { message = decode(envelope.result); }
    catch { return this.unknown(canRetry, 'PROTOCOL', delay); }
    try { await fence.recordProviderId(message.providerId); }
    catch { return newMutationBranch('defect', this.empty, {}, this.failure('LOCAL_DEFECT', 'Telegram confirmation checkpoint unavailable')); }
    return newMutationBranch('sent', message.result, {});
  }

  private async retryRefusal(fence: Fence, isRateLimit: boolean, delay: number): Promise<MutationAttempt<Output>> {
    if (!await recordResend(fence)) return this.retry('AVAILABILITY', 'retry checkpoint unavailable');
    return this.retry(isRateLimit ? 'RATE_LIMIT' : 'AVAILABILITY', 'Telegram did not process the send', delay);
  }

  private unknown(canRetry: boolean, kind: Failure['kind'], delay: number): MutationAttempt<Output> {
    const message = 'Telegram send outcome unknown';
    return canRetry ? this.retry(kind, message, delay) : this.uncertain(kind, message);
  }

  private uncertain(kind: Failure['kind'], message: string): MutationAttempt<Output> {
    return newMutationUncertain(this.empty, this.failure(kind, message));
  }
}

async function recordResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); return true; }
  catch { return false; }
}

function decodeEnvelope(body: Uint8Array): Envelope {
  const row = record(parseJSONNumberTokens(Buffer.from(body).toString('utf8')));
  const ok = row.ok ?? false;
  if (typeof ok !== 'boolean') throw new Error('Bot API ok flag invalid');
  const hasResult = Object.hasOwn(row, 'result');
  if (ok && !hasResult) throw new Error('Bot API result missing');
  return { ok, hasResult, result: row.result, errorCode: integer(row.error_code), description: text(row.description) };
}

function definiteRefusal(status: number, envelope: Envelope): boolean {
  return definiteRefusalStatuses.has(status) && envelope.errorCode === status && !!envelope.description && !envelope.hasResult;
}

function record(value: unknown): Document {
  if (value == null) return {};
  if (typeof value !== 'object' || Array.isArray(value) || nativeJSON.isRawJSON(value)) {
    throw new Error('Bot API object invalid');
  }
  return value as Document;
}

function text(value: unknown): string {
  if (value == null) return '';
  if (typeof value !== 'string') throw new Error('Bot API string invalid');
  return value;
}

function integer(value: unknown): SignedInteger { return decodeSignedInteger(value ?? 0); }
function integerText(value: SignedInteger): string { return typeof value === 'number' ? String(value) : value.rawJSON; }
function positive(value: SignedInteger): boolean {
  try { return BigInt(integerText(decodeSignedInteger(value))) > 0n; }
  catch { return false; }
}

function confirmed(value: unknown): boolean { return value === true; }

function member(value: unknown): models.ChatMemberSummary {
  const row = record(value);
  const userId = integer(record(row.user).id), status = text(row.status);
  if (!positive(userId) || !memberStatuses.has(status)) throw new Error('Bot API member identity invalid');
  return { userId, status };
}

function administrators(value: unknown): models.ChatAdministrators {
  if (!Array.isArray(value)) throw new Error('Bot API administrator list invalid');
  const administrators = value.map(member);
  if (administrators.some(entry => entry.status !== 'creator' && entry.status !== 'administrator')) {
    throw new Error('Bot API administrator status invalid');
  }
  return { administrators };
}

function file(value: unknown): models.TelegramFile {
  const row = record(value);
  const fileId = text(row.file_id), fileUniqueId = text(row.file_unique_id);
  const fileSize = integer(row.file_size), filePath = text(row.file_path);
  if (!fileId || !fileUniqueId || BigInt(integerText(fileSize)) < 0n || filePath.startsWith('/')
    || ['..', '://', '?'].some(marker => filePath.includes(marker))) throw new Error('Bot API file metadata invalid');
  return { fileId, fileUniqueId, fileSize, filePath };
}

function sent(value: unknown): DecodedMessage<models.SentMessage> {
  const row = record(value);
  const messageId = integer(row.message_id), date = integer(row.date), chatId = integer(record(row.chat).id);
  if (!positive(messageId) || !positive(date) || chatId === 0) throw new Error('Bot API message identity invalid');
  return { result: { chatId, messageId, date }, providerId: integerText(messageId) };
}

function album(value: unknown): DecodedMessage<models.SentMessages> {
  if (!Array.isArray(value) || value.length < 2 || value.length > 10) throw new Error('Bot API album invalid');
  const messages = value.map(item => sent(item).result);
  return { result: { messages }, providerId: integerText(messages[0]!.messageId) };
}

function validText(value: string, limit: number): boolean {
  return [...value].length <= limit && !/[\uD800-\uDFFF]/u.test(value);
}

function identifier(value: string): boolean {
  return !!value.trim() && validText(value, 512) && Buffer.byteLength(value) <= 512;
}

function media(value: string): boolean {
  if (!value || value.trim() !== value || !validText(value, 1024) || Buffer.byteLength(value) > 1024) return false;
  if (value.startsWith('https://')) {
    try {
      const url = new URL(value);
      const authority = value.slice('https://'.length).split(/[/?#]/u, 1)[0] ?? '';
      return !!authority && !authority.includes('@') && !!url.host && !url.search && !url.hash;
    } catch { return false; }
  }
  return !value.includes('://') && !/[ \t\r\n]/u.test(value);
}

function coordinate(value: number): string {
  if (Object.is(value, -0)) return '-0';
  const decimal = String(value);
  const [mantissa, exponent] = decimal.split('e-');
  if (!exponent || !mantissa) return decimal;
  const sign = mantissa.startsWith('-') ? '-' : '';
  return sign + '0.' + '0'.repeat(Number(exponent) - 1) + mantissa.replace(/[-.]/gu, '');
}

function mediaGroupJSON(items: readonly models.MediaGroupItem[]): string {
  return JSON.stringify(items.map(item => ({ type: item.type, media: item.media, ...(item.caption ? { caption: item.caption } : {}) })))
    .replace(/[<>&\u2028\u2029]/gu, character => '\\u' + character.charCodeAt(0).toString(16).padStart(4, '0'));
}

function inlineResults(value: string): boolean {
  if (!validText(value, 1 << 20) || Buffer.byteLength(value) > 1 << 20) return false;
  try {
    const records: unknown = JSON.parse(value);
    return Array.isArray(records) && records.length <= 50;
  } catch { return false; }
}

function escapeForm(value: string): string {
  return encodeURIComponent(value).replace(/[!'()*]/gu, character => '%' + character.charCodeAt(0).toString(16).toUpperCase())
    .replace(/%20/gu, '+');
}


/** Replace the plain text of a bot-editable chat message. */
export class EditMessageTextOperation extends TelegramMutation<models.EditMessageTextInput, models.MessageActionResult> {
  protected readonly operation = 'editMessageText';
  protected readonly contract = definitions.EditMessageTextDefinition;
  protected readonly empty: models.MessageActionResult = emptyMessageAction;

  /** Execute the edit message text operation inside a Dex Step. */
  async invoke(call: Call, input: models.EditMessageTextInput): Promise<MutationAttempt<models.MessageActionResult>> {
    if (!validChatID(input.chatId) || !positive(input.messageId) || !input.text.trim() || !validText(input.text, 4096)) return this.defect();
    const parameters = { chat_id: input.chatId, message_id: integerText(input.messageId), text: input.text };
    return this.action(call, parameters, 'edited', { chatId: input.chatId, messageId: input.messageId },
      value => integerText(integer(record(value).message_id)) === integerText(input.messageId), 'message is not modified');
  }
}


/** Delete a chat message within Telegram's deletion limits. */
export class DeleteMessageOperation extends TelegramMutation<models.MessageReferenceInput, models.MessageActionResult> {
  protected readonly operation = 'deleteMessage';
  protected readonly contract = definitions.DeleteMessageDefinition;
  protected readonly empty: models.MessageActionResult = emptyMessageAction;

  /** Execute the delete message operation inside a Dex Step. */
  async invoke(call: Call, input: models.MessageReferenceInput): Promise<MutationAttempt<models.MessageActionResult>> {
    if (!validChatID(input.chatId) || !positive(input.messageId)) return this.defect();
    const parameters = { chat_id: input.chatId, message_id: integerText(input.messageId) };
    return this.action(call, parameters, 'deleted', { chatId: input.chatId, messageId: input.messageId },
      confirmed, 'message to delete not found');
  }
}


/** Add a message to the chat's pinned messages. */
export class PinChatMessageOperation extends TelegramMutation<models.MessageReferenceInput, models.MessageActionResult> {
  protected readonly operation = 'pinChatMessage';
  protected readonly contract = definitions.PinChatMessageDefinition;
  protected readonly empty: models.MessageActionResult = emptyMessageAction;

  /** Execute the pin chat message operation inside a Dex Step. */
  async invoke(call: Call, input: models.MessageReferenceInput): Promise<MutationAttempt<models.MessageActionResult>> {
    if (!validChatID(input.chatId) || !positive(input.messageId)) return this.defect();
    const parameters = { chat_id: input.chatId, message_id: integerText(input.messageId) };
    return this.action(call, parameters, 'pinned', { chatId: input.chatId, messageId: input.messageId },
      confirmed, 'already pinned');
  }
}


/** Remove one selected message from the chat's pinned messages. */
export class UnpinChatMessageOperation extends TelegramMutation<models.MessageReferenceInput, models.MessageActionResult> {
  protected readonly operation = 'unpinChatMessage';
  protected readonly contract = definitions.UnpinChatMessageDefinition;
  protected readonly empty: models.MessageActionResult = emptyMessageAction;

  /** Execute the unpin chat message operation inside a Dex Step. */
  async invoke(call: Call, input: models.MessageReferenceInput): Promise<MutationAttempt<models.MessageActionResult>> {
    if (!validChatID(input.chatId) || !positive(input.messageId)) return this.defect();
    const parameters = { chat_id: input.chatId, message_id: integerText(input.messageId) };
    return this.action(call, parameters, 'unpinned', { chatId: input.chatId, messageId: input.messageId },
      confirmed, 'not pinned');
  }
}


/** Show a transient typing or upload status in a chat. */
export class SendChatActionOperation extends TelegramMutation<models.SendChatActionInput, models.ChatActionResult> {
  protected readonly operation = 'sendChatAction';
  protected readonly contract = definitions.SendChatActionDefinition;
  protected readonly empty: models.ChatActionResult = emptyChatAction;

  /** Execute the send chat action operation inside a Dex Step. */
  async invoke(call: Call, input: models.SendChatActionInput): Promise<MutationAttempt<models.ChatActionResult>> {
    if (!validChatID(input.chatId) || !(chatActions.has(input.action))) return this.defect();
    const parameters = { chat_id: input.chatId, action: input.action };
    return this.action(call, parameters, 'sent', { chatId: input.chatId }, confirmed);
  }
}


/** Acknowledge a callback query and optionally show a notification. */
export class AnswerCallbackQueryOperation extends TelegramMutation<models.AnswerCallbackQueryInput, models.AnsweredQuery> {
  protected readonly operation = 'answerCallbackQuery';
  protected readonly contract = definitions.AnswerCallbackQueryDefinition;
  protected readonly empty: models.AnsweredQuery = emptyAnswer;

  /** Execute the answer callback query operation inside a Dex Step. */
  async invoke(call: Call, input: models.AnswerCallbackQueryInput): Promise<MutationAttempt<models.AnsweredQuery>> {
    const message = input.text ?? '';
    if (!identifier(input.queryId) || !validText(message, 200)) return this.defect();
    const parameters = { callback_query_id: input.queryId, ...(message ? { text: message } : {}) };
    return this.action(call, parameters, 'answered', { answered: true }, confirmed);
  }
}


/** Send up to 50 JSON inline results for an inline query. */
export class AnswerInlineQueryOperation extends TelegramMutation<models.AnswerInlineQueryInput, models.AnsweredQuery> {
  protected readonly operation = 'answerInlineQuery';
  protected readonly contract = definitions.AnswerInlineQueryDefinition;
  protected readonly empty: models.AnsweredQuery = emptyAnswer;

  /** Execute the answer inline query operation inside a Dex Step. */
  async invoke(call: Call, input: models.AnswerInlineQueryInput): Promise<MutationAttempt<models.AnsweredQuery>> {
    if (!identifier(input.queryId) || !inlineResults(input.resultsJson)) return this.defect();
    return this.action(call, { inline_query_id: input.queryId, results: input.resultsJson },
      'answered', { answered: true }, confirmed);
  }
}


/** Read Telegram file metadata without constructing a token-bearing download URL. */
export class GetFileOperation extends TelegramQuery<models.GetFileInput, models.TelegramFile> {
  protected readonly operation = 'getFile';
  protected readonly contract = definitions.GetFileDefinition;
  protected readonly empty: models.TelegramFile = { fileId: '', fileUniqueId: '', fileSize: 0, filePath: '' };

  /** Execute the get file operation inside a Dex Step. */
  async invoke(call: Call, input: models.GetFileInput): Promise<QueryAttempt<models.TelegramFile>> {
    if (!(identifier(input.fileId))) return this.defect();
    return this.read(call, { file_id: input.fileId }, file, true);
  }
}


/** Read administrator user IDs and statuses without profile details. */
export class GetChatAdministratorsOperation extends TelegramQuery<models.GetChatInput, models.ChatAdministrators> {
  protected readonly operation = 'getChatAdministrators';
  protected readonly contract = definitions.GetChatAdministratorsDefinition;
  protected readonly empty: models.ChatAdministrators = { administrators: [] };

  /** Execute the get chat administrators operation inside a Dex Step. */
  async invoke(call: Call, input: models.GetChatInput): Promise<QueryAttempt<models.ChatAdministrators>> {
    if (!(validChatID(input.chatId))) return this.defect();
    return this.read(call, { chat_id: input.chatId }, administrators);
  }
}


/** Read a member's numeric user ID and status. */
export class GetChatMemberOperation extends TelegramQuery<models.GetChatMemberInput, models.ChatMemberSummary> {
  protected readonly operation = 'getChatMember';
  protected readonly contract = definitions.GetChatMemberDefinition;
  protected readonly empty: models.ChatMemberSummary = { userId: 0, status: '' };

  /** Execute the get chat member operation inside a Dex Step. */
  async invoke(call: Call, input: models.GetChatMemberInput): Promise<QueryAttempt<models.ChatMemberSummary>> {
    if (!(validChatID(input.chatId) && positive(input.userId))) return this.defect();
    return this.read(call, { chat_id: input.chatId, user_id: integerText(input.userId) }, member, true);
  }
}


/** Leave a group, supergroup, or channel accessible to the bot. */
export class LeaveChatOperation extends TelegramMutation<models.GetChatInput, models.ChatActionResult> {
  protected readonly operation = 'leaveChat';
  protected readonly contract = definitions.LeaveChatDefinition;
  protected readonly empty: models.ChatActionResult = emptyChatAction;

  /** Execute the leave chat operation inside a Dex Step. */
  async invoke(call: Call, input: models.GetChatInput): Promise<MutationAttempt<models.ChatActionResult>> {
    if (!validChatID(input.chatId)) return this.defect();
    const parameters = { chat_id: input.chatId };
    return this.action(call, parameters, 'left', { chatId: input.chatId }, confirmed);
  }
}


/** Replace a chat's description. */
export class SetChatDescriptionOperation extends TelegramMutation<models.SetChatDescriptionInput, models.ChatActionResult> {
  protected readonly operation = 'setChatDescription';
  protected readonly contract = definitions.SetChatDescriptionDefinition;
  protected readonly empty: models.ChatActionResult = emptyChatAction;

  /** Execute the set chat description operation inside a Dex Step. */
  async invoke(call: Call, input: models.SetChatDescriptionInput): Promise<MutationAttempt<models.ChatActionResult>> {
    if (!validChatID(input.chatId) || !(validText(input.description, 255))) return this.defect();
    const parameters = { chat_id: input.chatId, description: input.description };
    return this.action(call, parameters, 'updated', { chatId: input.chatId }, confirmed);
  }
}


/** Replace a chat's title. */
export class SetChatTitleOperation extends TelegramMutation<models.SetChatTitleInput, models.ChatActionResult> {
  protected readonly operation = 'setChatTitle';
  protected readonly contract = definitions.SetChatTitleDefinition;
  protected readonly empty: models.ChatActionResult = emptyChatAction;

  /** Execute the set chat title operation inside a Dex Step. */
  async invoke(call: Call, input: models.SetChatTitleInput): Promise<MutationAttempt<models.ChatActionResult>> {
    if (!validChatID(input.chatId) || !(input.title.trim() && validText(input.title, 128))) return this.defect();
    const parameters = { chat_id: input.chatId, title: input.title };
    return this.action(call, parameters, 'updated', { chatId: input.chatId }, confirmed);
  }
}


/** Send animation to one bot-accessible chat with a bounded resend cap. */
export class SendAnimationOperation extends TelegramMediaSend<models.SendAnimationInput, models.SentMessage> {
  protected readonly operation = 'sendAnimation';
  protected readonly contract = definitions.SendAnimationDefinition;
  protected readonly empty: models.SentMessage = emptyMessage;

  /** Execute the send animation operation inside a Dex Step. */
  async invoke(call: Call, input: models.SendAnimationInput): Promise<MutationAttempt<models.SentMessage>> {
    const caption = input.caption ?? '';
    if (!validChatID(input.chatId) || !media(input.media) || !validText(caption, 1024)) return this.defect();
    return this.send(call, { chat_id: input.chatId, animation: input.media, ...(caption ? { caption } : {}) }, sent);
  }
}


/** Send audio to one bot-accessible chat with a bounded resend cap. */
export class SendAudioOperation extends TelegramMediaSend<models.SendAudioInput, models.SentMessage> {
  protected readonly operation = 'sendAudio';
  protected readonly contract = definitions.SendAudioDefinition;
  protected readonly empty: models.SentMessage = emptyMessage;

  /** Execute the send audio operation inside a Dex Step. */
  async invoke(call: Call, input: models.SendAudioInput): Promise<MutationAttempt<models.SentMessage>> {
    const caption = input.caption ?? '';
    if (!validChatID(input.chatId) || !media(input.media) || !validText(caption, 1024)) return this.defect();
    return this.send(call, { chat_id: input.chatId, audio: input.media, ...(caption ? { caption } : {}) }, sent);
  }
}


/** Send document to one bot-accessible chat with a bounded resend cap. */
export class SendDocumentOperation extends TelegramMediaSend<models.SendDocumentInput, models.SentMessage> {
  protected readonly operation = 'sendDocument';
  protected readonly contract = definitions.SendDocumentDefinition;
  protected readonly empty: models.SentMessage = emptyMessage;

  /** Execute the send document operation inside a Dex Step. */
  async invoke(call: Call, input: models.SendDocumentInput): Promise<MutationAttempt<models.SentMessage>> {
    const caption = input.caption ?? '';
    if (!validChatID(input.chatId) || !media(input.media) || !validText(caption, 1024)) return this.defect();
    return this.send(call, { chat_id: input.chatId, document: input.media, ...(caption ? { caption } : {}) }, sent);
  }
}


/** Send photo to one bot-accessible chat with a bounded resend cap. */
export class SendPhotoOperation extends TelegramMediaSend<models.SendPhotoInput, models.SentMessage> {
  protected readonly operation = 'sendPhoto';
  protected readonly contract = definitions.SendPhotoDefinition;
  protected readonly empty: models.SentMessage = emptyMessage;

  /** Execute the send photo operation inside a Dex Step. */
  async invoke(call: Call, input: models.SendPhotoInput): Promise<MutationAttempt<models.SentMessage>> {
    const caption = input.caption ?? '';
    if (!validChatID(input.chatId) || !media(input.media) || !validText(caption, 1024)) return this.defect();
    return this.send(call, { chat_id: input.chatId, photo: input.media, ...(caption ? { caption } : {}) }, sent);
  }
}


/** Send sticker to one bot-accessible chat with a bounded resend cap. */
export class SendStickerOperation extends TelegramMediaSend<models.SendStickerInput, models.SentMessage> {
  protected readonly operation = 'sendSticker';
  protected readonly contract = definitions.SendStickerDefinition;
  protected readonly empty: models.SentMessage = emptyMessage;

  /** Execute the send sticker operation inside a Dex Step. */
  async invoke(call: Call, input: models.SendStickerInput): Promise<MutationAttempt<models.SentMessage>> {
    if (!validChatID(input.chatId) || !media(input.media)) return this.defect();
    return this.send(call, { chat_id: input.chatId, sticker: input.media }, sent);
  }
}


/** Send video to one bot-accessible chat with a bounded resend cap. */
export class SendVideoOperation extends TelegramMediaSend<models.SendVideoInput, models.SentMessage> {
  protected readonly operation = 'sendVideo';
  protected readonly contract = definitions.SendVideoDefinition;
  protected readonly empty: models.SentMessage = emptyMessage;

  /** Execute the send video operation inside a Dex Step. */
  async invoke(call: Call, input: models.SendVideoInput): Promise<MutationAttempt<models.SentMessage>> {
    const caption = input.caption ?? '';
    if (!validChatID(input.chatId) || !media(input.media) || !validText(caption, 1024)) return this.defect();
    return this.send(call, { chat_id: input.chatId, video: input.media, ...(caption ? { caption } : {}) }, sent);
  }
}


/** Send location to one bot-accessible chat with a bounded resend cap. */
export class SendLocationOperation extends TelegramMediaSend<models.SendLocationInput, models.SentMessage> {
  protected readonly operation = 'sendLocation';
  protected readonly contract = definitions.SendLocationDefinition;
  protected readonly empty: models.SentMessage = emptyMessage;

  /** Execute the send location operation inside a Dex Step. */
  async invoke(call: Call, input: models.SendLocationInput): Promise<MutationAttempt<models.SentMessage>> {
    if (!validChatID(input.chatId) || !Number.isFinite(input.latitude) || Math.abs(input.latitude) > 90
      || !Number.isFinite(input.longitude) || Math.abs(input.longitude) > 180) return this.defect();
    return this.send(call, { chat_id: input.chatId, latitude: coordinate(input.latitude),
      longitude: coordinate(input.longitude) }, sent);
  }
}


/** Send media group to one bot-accessible chat with a bounded resend cap. */
export class SendMediaGroupOperation extends TelegramMediaSend<models.SendMediaGroupInput, models.SentMessages> {
  protected readonly operation = 'sendMediaGroup';
  protected readonly contract = definitions.SendMediaGroupDefinition;
  protected readonly empty: models.SentMessages = { messages: [] };

  /** Execute the send media group operation inside a Dex Step. */
  async invoke(call: Call, input: models.SendMediaGroupInput): Promise<MutationAttempt<models.SentMessages>> {
    const items = input.media ?? [];
    if (!validChatID(input.chatId) || items.length < 2 || items.length > 10
      || items.some(item => (item.type !== 'photo' && item.type !== 'video') || !media(item.media)
        || !validText(item.caption ?? '', 1024))) return this.defect();
    return this.send(call, { chat_id: input.chatId, media: mediaGroupJSON(items) }, album);
  }
}
