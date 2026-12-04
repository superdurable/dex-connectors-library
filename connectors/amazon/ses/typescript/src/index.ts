// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

export * from './generated/models.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection, newConnection, newConnectionWithOperations } from './generated/connection.js';
export { newProjectConnection } from './project.js';
export { AmazonSESClient, GetEmailIdentityOperation, type AmazonSESClientOptions } from './client.js';
export { CreateEmailIdentityOperation, ListEmailIdentitiesOperation, DeleteEmailIdentityOperation, SendEmailOperation, CreateEmailTemplateOperation, GetEmailTemplateOperation, ListEmailTemplatesOperation, UpdateEmailTemplateOperation, DeleteEmailTemplateOperation, SendTemplatedEmailOperation, CreateCustomVerificationEmailTemplateOperation, GetCustomVerificationEmailTemplateOperation, ListCustomVerificationEmailTemplatesOperation, UpdateCustomVerificationEmailTemplateOperation, DeleteCustomVerificationEmailTemplateOperation, SendCustomVerificationEmailOperation } from './management.js';
