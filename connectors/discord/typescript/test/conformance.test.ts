// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { DiscordClient } from '../src/client.js';
import { BanGuildMemberInputSchema, CreateGuildChannelInputSchema, DeleteChannelInputSchema, DeleteMessageInputSchema, GetMessageInputSchema, GuildMemberRoleInputSchema, KickGuildMemberInputSchema, ListGuildChannelsInputSchema, ListGuildMembersInputSchema, TimeoutGuildMemberInputSchema, UnbanGuildMemberInputSchema, UpdateChannelInputSchema, AddReactionInputSchema, CreateMessageInputSchema, GetChannelInputSchema, ListChannelMessagesInputSchema } from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/discord/scenarios.json', import.meta.url));
const connection = { provider: 'discord', name: 'discord' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeDiscord));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeDiscord(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new DiscordClient({ endpoint: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ botToken: new SecretString('MTAxTESTbot.token-part.0123456789abcdef') }),
  }, { send: sender });
  // createMessage's single-dispatch fence reads each earlier attempt's heartbeat checkpoint.
  const call = scenarioCall(scenario, connection, 'discord', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'getChannel') return client.getChannel().invoke(call, GetChannelInputSchema.parse(scenario.input));
  if (scenario.operation === 'listChannelMessages') return client.listChannelMessages().invoke(call, ListChannelMessagesInputSchema.parse(scenario.input));
  if (scenario.operation === 'createMessage') return productionMutation(client.createMessage(), call, CreateMessageInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'addReaction') return productionMutation(client.addReaction(), call, AddReactionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listGuildMembers') return client.listGuildMembers().invoke(call, ListGuildMembersInputSchema.parse(scenario.input));
  if (scenario.operation === 'banGuildMember') return productionMutation(client.banGuildMember(), call, BanGuildMemberInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'kickGuildMember') return productionMutation(client.kickGuildMember(), call, KickGuildMemberInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'addGuildMemberRole') return productionMutation(client.addGuildMemberRole(), call, GuildMemberRoleInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'removeGuildMemberRole') return productionMutation(client.removeGuildMemberRole(), call, GuildMemberRoleInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'timeoutGuildMember') return productionMutation(client.timeoutGuildMember(), call, TimeoutGuildMemberInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'unbanGuildMember') return productionMutation(client.unbanGuildMember(), call, UnbanGuildMemberInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listGuildChannels') return client.listGuildChannels().invoke(call, ListGuildChannelsInputSchema.parse(scenario.input));
  if (scenario.operation === 'createGuildChannel') return productionMutation(client.createGuildChannel(), call, CreateGuildChannelInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateChannel') return productionMutation(client.updateChannel(), call, UpdateChannelInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteChannel') return productionMutation(client.deleteChannel(), call, DeleteChannelInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getMessage') return client.getMessage().invoke(call, GetMessageInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteMessage') return productionMutation(client.deleteMessage(), call, DeleteMessageInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Discord operation ${scenario.operation}`);
}
