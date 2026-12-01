// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

export { TwilioClient, type TwilioClientOptions, type TwilioRequestSender } from './client.js';
export { DeleteMessageOperation, GetMessageOperation, ListMessagesOperation, RedactMessageOperation, SendMessageOperation } from './operations.js';
export { newConnection, newProjectConnection } from './project.js';
export { Connection, newConnectionWithOperations } from './generated/connection.js';
export { newDeleteMessageStep, newGetMessageStep, newListMessagesStep, newRedactMessageStep, newSendMessageStep } from './generated/steps.js';
export { DeleteMessageDefinition, DeleteMessageBranch, GetMessageDefinition, GetMessageBranch, ListMessagesDefinition, ListMessagesBranch, RedactMessageDefinition, RedactMessageBranch, SendMessageDefinition, SendMessageBranch } from './generated/definitions.js';
export { ConfigSchema, DeleteMessageInputSchema, DeletedMessageSchema, GetMessageInputSchema, ListMessagesInputSchema, MessagePageSchema, MessageSchema, RedactMessageInputSchema, SendMessageInputSchema, decodeCredentials } from './generated/models.js';
export type { Config, Credentials, DeleteMessageInput, DeletedMessage, GetMessageInput, ListMessagesInput, Message, MessagePage, RedactMessageInput, SendMessageInput } from './generated/models.js';
export { isE164PhoneNumber } from './client.js';
export {
  InboundMessageDirection, MessageStatusReceiving, MessageStatusReceived, UIUnitReceivingAddressInput, UIReceivingAddressInputPortTo,
  MessageReceivedTriggerConfigurationSchema, MessageReceivedEventSchema, MessageReceivedTriggerDefinition,
  defineMessageReceivedTriggerBinding, decodeMessageReceivedPayload, newMessageTriggerRunner, newProjectMessageTriggerRunner, newMessageReceivedTrigger,
  type MessageReceivedTriggerConfiguration, type MessageReceivedEvent, type MessageReceivedTriggerBindingConfig,
  type MessageReceivedTriggerRoute, type ProjectMessageReceivedTriggerRoute, type MessageReceivedTriggerConfig,
} from './trigger.js';
