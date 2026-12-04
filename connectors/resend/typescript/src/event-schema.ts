// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { z } from 'zod';
import {
  CreateEventInputSchema as generatedCreate,
  UpdateEventInputSchema as generatedInput,
} from './generated/models.js';

// Event field names may include ordinary JSON keys omitted by Zod's record parser.
const eventFields = z
  .custom<Record<string, string>>((value: unknown) => {
    if (value === null || typeof value !== 'object' || Array.isArray(value)) return false;
    const prototype = Object.getPrototypeOf(value);
    return (
      (prototype === null || prototype === Object.prototype) &&
      Object.values(value).every((kind) => typeof kind === 'string')
    );
  })
  .transform((fields) => Object.fromEntries(Object.entries(fields)) as Record<string, string>);

/** Validates a schema replacement or removal while preserving every supplied event field name. */
export const UpdateEventInputSchema = generatedInput.extend({
  schema: eventFields.nullable().default(null),
});

/** Preserve user-defined field names and distinguish an empty schema from an omitted one. */
export const CreateEventInputSchema = generatedCreate.extend({ schema: eventFields.optional() });
