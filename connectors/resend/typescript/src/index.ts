// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { UpdateContactTopicsInputSchema as contactTopicsInput } from './generated/models.js';

/** Accepts omitted or null subscriptions as an empty replacement, matching the Go input. */
export const UpdateContactTopicsInputSchema = contactTopicsInput.extend({
  topics: contactTopicsInput.shape.topics.default([]),
});

export * from './generated/models.js';
export { UpdateEventInputSchema } from './event-schema.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection } from './generated/connection.js';
export { newConnection, newConnectionWithOperations } from './connection.js';
export { newProjectConnection } from './project.js';
export { ResendClient, type ResendClientOptions, type ResendRequestSender } from './client.js';
export { SendEmailOperation, GetEmailOperation } from './operations.js';
