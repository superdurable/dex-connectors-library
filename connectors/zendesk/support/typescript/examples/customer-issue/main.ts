// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { CustomerIssueFlow, ConnectionName } from './flow.js';
import * as flows from './operations.js';
import { runCustomerIssueWorker } from './worker.js';

const shutdown = new AbortController();
process.once('SIGINT', () => shutdown.abort());
process.once('SIGTERM', () => shutdown.abort());

try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new CustomerIssueFlow(connection),
    new flows.ListTicketsFlow(connection),
    new flows.DeleteTicketFlow(connection),
    new flows.RecoverSuspendedTicketFlow(connection),
    new flows.ListTicketFieldsFlow(connection),
    new flows.GetTicketFieldFlow(connection),
    new flows.ListUsersFlow(connection),
    new flows.GetUserFlow(connection),
    new flows.SearchUsersFlow(connection),
    new flows.CreateUserFlow(connection),
    new flows.UpdateUserFlow(connection),
    new flows.DeleteUserFlow(connection),
    new flows.ListOrganizationsFlow(connection),
    new flows.CountOrganizationsFlow(connection),
    new flows.GetOrganizationFlow(connection),
    new flows.GetOrganizationRelatedFlow(connection),
    new flows.ListUserOrganizationsFlow(connection),
    new flows.GetUserRelatedFlow(connection),
    new flows.CreateOrganizationFlow(connection),
    new flows.UpdateOrganizationFlow(connection),
    new flows.DeleteOrganizationFlow(connection),
  ]);
  await runCustomerIssueWorker(registry, shutdown.signal,
    process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801',
    process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-zendesk-customer-issue-blobs'));
} catch (error) {
  console.error('Zendesk Support customer-issue Worker stopped', error instanceof Error ? error.name : 'unknown error');
  process.exitCode = 1;
}
