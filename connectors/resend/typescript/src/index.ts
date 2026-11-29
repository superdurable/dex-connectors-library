// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { z } from 'zod';
import {
  AutomationStepSchema,
  CreateContactInputSchema,
  type CreateContactInput,
  CreateAutomationInputSchema as createAutomationInput,
  UpdateAutomationInputSchema as automationInput,
  UpdateContactTopicsInputSchema as contactTopicsInput,
} from './generated/models.js';

const contactProfile = CreateContactInputSchema.extend({
  firstName: CreateContactInputSchema.shape.firstName.default(''),
  lastName: CreateContactInputSchema.shape.lastName.default(''),
  unsubscribed: CreateContactInputSchema.shape.unsubscribed.default(false),
});

/** Build a complete operation input from an email and optional profile fields. Invalid field types throw a validation error. */
export function createContactInputWithDefaults(profile: unknown): CreateContactInput {
  return contactProfile.parse(profile);
}

/** Accepts omitted or null subscriptions as an empty replacement, matching the Go input. */
export const UpdateContactTopicsInputSchema = contactTopicsInput.extend({
  topics: contactTopicsInput.shape.topics.default([]),
});

// Omitted configuration reaches the operation's validation branch. Explicit JSON null is a valid configuration.
const automationStep = AutomationStepSchema.extend({ config: z.unknown().optional() }).transform((step) => ({
  ...step,
  config: step.config,
}));

/** Preserve missing step configurations for validation in the createAutomation operation. */
export const CreateAutomationInputSchema = createAutomationInput.extend({
  steps: z.array(automationStep).nullable(),
});

/** Validates automation updates while preserving omitted and explicitly null step configurations. */
export const UpdateAutomationInputSchema = automationInput.extend({
  steps: z.array(automationStep).nullable().optional(),
});

export * from './generated/models.js';
export { CreateEventInputSchema, UpdateEventInputSchema } from './event-schema.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection } from './generated/connection.js';
export { newConnection, newConnectionWithOperations } from './connection.js';
export { newProjectConnection } from './project.js';
export { ResendClient, type ResendClientOptions, type ResendRequestSender } from './client.js';
export { SendEmailOperation, GetEmailOperation } from './operations.js';
