// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

export * from './generated/models.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection, newConnection, newConnectionWithOperations } from './generated/connection.js';
export { newProjectConnection } from './project.js';
export { GitLabClient, pathEscape, type GitLabClientOptions, type GitLabRequestSender } from './client.js';
export { GetProjectOperation, ListIssuesOperation, UpdateIssueLabelsOperation } from './operations.js';
export { CreateIssueOperation, CreateIssueCommentOperation, GetIssueOperation, EditIssueOperation, LockIssueOperation, DeleteIssueOperation, CreateReleaseOperation, GetReleaseOperation, ListReleasesOperation, UpdateReleaseOperation, DeleteReleaseOperation, ListRepositoryTreeOperation, ListUserProjectsOperation } from './management.js';
