// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

export * from './generated/models.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection, newConnection, newConnectionWithOperations } from './generated/connection.js';
export { newProjectConnection } from './project.js';
export { WordPressClient, CreatePostOperation, GetPostOperation, ListPostsOperation, type WordPressClientOptions } from './client.js';
export {
  UpdatePostOperation,
  DeletePostOperation,
  CreatePageOperation,
  GetPageOperation,
  ListPagesOperation,
  UpdatePageOperation,
  DeletePageOperation,
  GetUserOperation,
  ListUsersOperation,
  UpdateUserOperation,
} from './resources.js';
