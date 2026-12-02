// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

export * from './generated/models.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection, newConnection, newConnectionWithOperations } from './generated/connection.js';
export { newProjectConnection } from './project.js';
export { ProductboardClient, ListFeaturesOperation, type ProductboardClientOptions } from './client.js';
export {
  GetFeatureOperation,
  CreateFeatureOperation,
  RenameFeatureOperation,
  DeleteFeatureOperation,
  ListNotesOperation,
  GetNoteOperation,
  CreateTextNoteOperation,
  RenameNoteOperation,
  ArchiveNoteOperation,
  DeleteNoteOperation,
} from './resources.js';
