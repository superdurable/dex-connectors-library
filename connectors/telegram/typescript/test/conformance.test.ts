// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { TelegramClient } from '../src/index.js';
import * as models from '../src/generated/models.js';
import {
  answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall,
  type ExchangeRecorder, type HeartbeatContext, type Scenario,
} from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/telegram/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'telegram', name: 'telegram' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeTelegram));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeTelegram(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new TelegramClient({ baseUrl: 'http://127.0.0.1:12345' },
    { resolve: async () => ({ botToken: new SecretString('123456:fake_test_token') }) },
    { send: sender });
  const call = scenarioCall(scenario, connection, 'telegram', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'sendMessage') return productionMutation(client.sendMessage(), call, models.SendMessageInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getChat') return client.getChat().invoke(call, models.GetChatInputSchema.parse(scenario.input));
  if (scenario.operation === 'editMessageText') return productionMutation(client.editMessageText(), call, models.EditMessageTextInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteMessage') return productionMutation(client.deleteMessage(), call, models.MessageReferenceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'pinChatMessage') return productionMutation(client.pinChatMessage(), call, models.MessageReferenceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'unpinChatMessage') return productionMutation(client.unpinChatMessage(), call, models.MessageReferenceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendChatAction') return productionMutation(client.sendChatAction(), call, models.SendChatActionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'answerCallbackQuery') return productionMutation(client.answerCallbackQuery(), call, models.AnswerCallbackQueryInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'answerInlineQuery') return productionMutation(client.answerInlineQuery(), call, models.AnswerInlineQueryInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getFile') return client.getFile().invoke(call, models.GetFileInputSchema.parse(scenario.input));
  if (scenario.operation === 'getChatAdministrators') return client.getChatAdministrators().invoke(call, models.GetChatInputSchema.parse(scenario.input));
  if (scenario.operation === 'getChatMember') return client.getChatMember().invoke(call, models.GetChatMemberInputSchema.parse(scenario.input));
  if (scenario.operation === 'leaveChat') return productionMutation(client.leaveChat(), call, models.GetChatInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'setChatDescription') return productionMutation(client.setChatDescription(), call, models.SetChatDescriptionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'setChatTitle') return productionMutation(client.setChatTitle(), call, models.SetChatTitleInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendAnimation') return productionMutation(client.sendAnimation(), call, models.SendAnimationInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendAudio') return productionMutation(client.sendAudio(), call, models.SendAudioInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendDocument') return productionMutation(client.sendDocument(), call, models.SendDocumentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendPhoto') return productionMutation(client.sendPhoto(), call, models.SendPhotoInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendSticker') return productionMutation(client.sendSticker(), call, models.SendStickerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendVideo') return productionMutation(client.sendVideo(), call, models.SendVideoInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendLocation') return productionMutation(client.sendLocation(), call, models.SendLocationInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendMediaGroup') return productionMutation(client.sendMediaGroup(), call, models.SendMediaGroupInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Telegram operation ${scenario.operation}`);
}
