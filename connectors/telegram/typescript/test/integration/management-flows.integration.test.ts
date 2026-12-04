// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, loadScenarios, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';
import * as telegram from '../../src/index.js';
import { ConnectionName } from '../../examples/provider-operations/chat-lookup-flow.js';
import * as flows from '../../examples/provider-operations/operations.js';

it('runs Telegram operations through Dex and caps media sends', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/telegram/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture, { exactIntegerInputs: true }).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'telegram', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { botToken: new SecretString('123456:fake_test_token') }]]);
  const provider = new telegram.TelegramClient({ baseUrl: 'http://127.0.0.1:8848' }, credentials, {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = telegram.newConnection(provider, reference);
  const editMessageText = new flows.EditMessageTextFlow(connection);
  const deleteMessage = new flows.DeleteMessageFlow(connection);
  const pinChatMessage = new flows.PinChatMessageFlow(connection);
  const unpinChatMessage = new flows.UnpinChatMessageFlow(connection);
  const sendChatAction = new flows.SendChatActionFlow(connection);
  const answerCallbackQuery = new flows.AnswerCallbackQueryFlow(connection);
  const answerInlineQuery = new flows.AnswerInlineQueryFlow(connection);
  const getFile = new flows.GetFileFlow(connection);
  const getChatAdministrators = new flows.GetChatAdministratorsFlow(connection);
  const getChatMember = new flows.GetChatMemberFlow(connection);
  const leaveChat = new flows.LeaveChatFlow(connection);
  const setChatDescription = new flows.SetChatDescriptionFlow(connection);
  const setChatTitle = new flows.SetChatTitleFlow(connection);
  const sendAnimation = new flows.SendAnimationFlow(connection);
  const sendAudio = new flows.SendAudioFlow(connection);
  const sendDocument = new flows.SendDocumentFlow(connection);
  const sendPhoto = new flows.SendPhotoFlow(connection);
  const sendSticker = new flows.SendStickerFlow(connection);
  const sendVideo = new flows.SendVideoFlow(connection);
  const sendLocation = new flows.SendLocationFlow(connection);
  const sendMediaGroup = new flows.SendMediaGroupFlow(connection);
  const registry = new Registry([
    editMessageText,
    deleteMessage,
    pinChatMessage,
    unpinChatMessage,
    sendChatAction,
    answerCallbackQuery,
    answerInlineQuery,
    getFile,
    getChatAdministrators,
    getChatMember,
    leaveChat,
    setChatDescription,
    setChatTitle,
    sendAnimation,
    sendAudio,
    sendDocument,
    sendPhoto,
    sendSticker,
    sendVideo,
    sendLocation,
    sendMediaGroup,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-telegram-management-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(client, editMessageText, telegram.EditMessageTextInputSchema.parse, byName.get('editMessageText-success')!);
    await verify(client, deleteMessage, telegram.MessageReferenceInputSchema.parse, byName.get('deleteMessage-success')!);
    await verify(client, pinChatMessage, telegram.MessageReferenceInputSchema.parse, byName.get('pinChatMessage-success')!);
    await verify(client, unpinChatMessage, telegram.MessageReferenceInputSchema.parse, byName.get('unpinChatMessage-success')!);
    await verify(client, sendChatAction, telegram.SendChatActionInputSchema.parse, byName.get('sendChatAction-success')!);
    await verify(client, answerCallbackQuery, telegram.AnswerCallbackQueryInputSchema.parse, byName.get('answerCallbackQuery-success')!);
    await verify(client, answerInlineQuery, telegram.AnswerInlineQueryInputSchema.parse, byName.get('answerInlineQuery-success')!);
    await verify(client, getFile, telegram.GetFileInputSchema.parse, byName.get('getFile-success')!);
    await verify(client, getChatAdministrators, telegram.GetChatInputSchema.parse, byName.get('getChatAdministrators-success')!);
    await verify(client, getChatMember, telegram.GetChatMemberInputSchema.parse, byName.get('getChatMember-success')!);
    await verify(client, leaveChat, telegram.GetChatInputSchema.parse, byName.get('leaveChat-success')!);
    await verify(client, setChatDescription, telegram.SetChatDescriptionInputSchema.parse, byName.get('setChatDescription-success')!);
    await verify(client, setChatTitle, telegram.SetChatTitleInputSchema.parse, byName.get('setChatTitle-success')!);
    await verify(client, sendAnimation, telegram.SendAnimationInputSchema.parse, byName.get('sendAnimation-sent')!);
    await verify(client, sendAudio, telegram.SendAudioInputSchema.parse, byName.get('sendAudio-sent')!);
    await verify(client, sendDocument, telegram.SendDocumentInputSchema.parse, byName.get('sendDocument-sent')!);
    await verify(client, sendPhoto, telegram.SendPhotoInputSchema.parse, byName.get('sendPhoto-sent')!);
    await verify(client, sendSticker, telegram.SendStickerInputSchema.parse, byName.get('sendSticker-sent')!);
    await verify(client, sendVideo, telegram.SendVideoInputSchema.parse, byName.get('sendVideo-sent')!);
    await verify(client, sendLocation, telegram.SendLocationInputSchema.parse, byName.get('sendLocation-sent')!);
    await verify(client, sendMediaGroup, telegram.SendMediaGroupInputSchema.parse, byName.get('sendMediaGroup-sent')!);
    await verify(client, getChatMember, telegram.GetChatMemberInputSchema.parse, byName.get('getChatMember-exact-int64')!);
    await verify(client, editMessageText, telegram.EditMessageTextInputSchema.parse, byName.get('editMessageText-exact-int64')!);
    await verify(client, sendMediaGroup, telegram.SendMediaGroupInputSchema.parse, byName.get('sendMediaGroup-exact-int64-and-caption')!);
    await verify(client, sendLocation, telegram.SendLocationInputSchema.parse, byName.get('sendLocation-small-coordinates')!);

    const sent = byName.get('sendPhoto-sent')!;
    const unavailable = { ...byName.get('sendPhoto-serverError')!.exchanges[0]!, status: 503 };
    await verify(client, sendPhoto, telegram.SendPhotoInputSchema.parse, {
      ...sent, name: 'sendPhoto-retried', exchanges: [unavailable, ...sent.exchanges],
      expected: { ...sent.expected, requestCount: 2 },
    });
    await verifyUncertain(client, sendPhoto, telegram.SendPhotoInputSchema.parse, byName.get('sendPhoto-uncertain')!);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '');
    const id = `telegram-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    const expected = scenario.recordedOutputJSON
      ? telegram.parseExactIntegerJSON(scenario.recordedOutputJSON) : scenario.expected.output;
    expect(result.singleOutput(telegram.exactIntegerJSONCodec<unknown>())).toEqual(expected);
  }

  async function verifyUncertain<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input,
    scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '');
    const id = `telegram-uncertain-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status).toBe('failed');
    expect(result.errorMessage).toMatch(/uncertain/i);
  }
}, 120_000);
