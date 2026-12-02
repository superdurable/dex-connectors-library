// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

export * from './generated/models.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection, newConnection, newConnectionWithOperations } from './generated/connection.js';
export { newProjectConnection } from './project.js';
export { BrevoClient, type BrevoClientOptions, type BrevoRequestSender } from './client.js';
export { CreateOrUpdateContactOperation, GetContactOperation } from './operations.js';
export { CreateContactOperation, ListContactsOperation, UpdateContactOperation, DeleteContactOperation, ListAttributesOperation, CreateAttributeOperation, UpdateAttributeOperation, DeleteAttributeOperation, ListSendersOperation, CreateSenderOperation, UpdateSenderOperation, DeleteSenderOperation, SendEmailOperation, SendTemplateEmailOperation } from './management.js';
