// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

export * from './generated/models.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection } from './generated/connection.js';
export { newConnection, newConnectionWithOperations } from './connection.js';
export { newProjectConnection } from './project.js';
export {
  CustomerioClient,
  GetCustomersByEmailOperation,
  GetCampaignOperation,
  ListCampaignsOperation,
  GetCampaignMetricsOperation,
  type CustomerioClientOptions,
} from './client.js';
