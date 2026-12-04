// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

export * from './generated/models.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection, newConnection, newConnectionWithOperations } from './generated/connection.js';
export { newProjectConnection } from './project.js';
export { TikTokClient, ListCampaignsOperation, type TikTokClientOptions } from './client.js';
export { CreateAdOperation, UpdateAdOperation, CreateAdgroupOperation, UpdateAdgroupOperation, CreateCampaignOperation, UpdateCampaignOperation, UpdateCampaignStatusOperation, UpdateAdgroupStatusOperation, UpdateAdStatusOperation, ListAdgroupsOperation, ListAdsOperation } from './operations.js';
