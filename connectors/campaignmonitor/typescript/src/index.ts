// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

export * from './generated/models.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection, newConnection, newConnectionWithOperations } from './generated/connection.js';
export { newProjectConnection } from './project.js';
export { CampaignMonitorClient, ListClientsOperation, type CampaignMonitorClientOptions } from './client.js';
export { ListCampaignsOperation, GetCampaignSummaryOperation, CreateDraftCampaignOperation, SendCampaignOperation, SendCampaignPreviewOperation, UnscheduleCampaignOperation, DeleteCampaignOperation, ListSegmentsOperation, GetSegmentOperation, CreateSegmentOperation, UpdateSegmentOperation, DeleteSegmentOperation, GetListOperation, CreateListOperation, UpdateListOperation, DeleteListOperation, ListSubscribersOperation, ListSubscriberListsOperation, GetSubscriberOperation, UpsertSubscriberOperation, UpdateSubscriberOperation, DeleteSubscriberOperation, UnsubscribeSubscriberOperation } from './management.js';
