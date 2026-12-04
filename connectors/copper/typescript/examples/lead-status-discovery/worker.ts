// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import * as operations from './operations.js';
import * as limitedFlows from './limited-flows.js';
import * as safeFlows from './safe-flows.js';
import { ConnectionName, LeadStatusDiscoveryFlow } from './flow.js';

/** Run the Copper example with its static project connection. */
export async function runCopperWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new LeadStatusDiscoveryFlow(connection),
    new operations.GetCompanyFlow(connection),
    new operations.ListCompaniesFlow(connection),
    new operations.GetPersonFlow(connection),
    new operations.ListPeopleFlow(connection),
    new operations.ListCustomerSourcesFlow(connection),
    new operations.ListUsersFlow(connection),
    new operations.ListTasksFlow(connection),
    new operations.GetTaskFlow(connection),
    new operations.ListProjectsFlow(connection),
    new operations.GetProjectFlow(connection),
    new operations.ListOpportunitiesFlow(connection),
    new operations.GetOpportunityFlow(connection),
    new operations.ListLeadsFlow(connection),
    new safeFlows.UpdateCompanyFlow(connection),
    new safeFlows.DeleteCompanyFlow(connection),
    new safeFlows.UpdatePersonFlow(connection),
    new safeFlows.DeletePersonFlow(connection),
    new safeFlows.UpdateTaskFlow(connection),
    new safeFlows.DeleteTaskFlow(connection),
    new safeFlows.UpdateProjectFlow(connection),
    new safeFlows.DeleteProjectFlow(connection),
    new safeFlows.UpdateOpportunityFlow(connection),
    new safeFlows.DeleteOpportunityFlow(connection),
    new safeFlows.UpdateLeadFlow(connection),
    new safeFlows.DeleteLeadFlow(connection),
    new limitedFlows.CreateCompanyFlow(connection),
    new limitedFlows.CreatePersonFlow(connection),
    new limitedFlows.CreateTaskFlow(connection),
    new limitedFlows.CreateProjectFlow(connection),
    new limitedFlows.CreateOpportunityFlow(connection),
    new limitedFlows.CreateLeadFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-copper-ts-blobs'), maxBytes: 1 << 30 });
  const worker = new Worker(registry, blobCache, { serverAddress: process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801' });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000, signal });
    if (!signal.aborted) await new Promise<void>(resolve => signal.addEventListener('abort', () => resolve(), { once: true }));
  } finally { await worker.close(); blobCache.close(); }
}

if (process.argv[1]?.endsWith('/worker.ts')) {
  const shutdown = new AbortController();
  process.once('SIGINT', () => shutdown.abort());
  process.once('SIGTERM', () => shutdown.abort());
  runCopperWorker(shutdown.signal).catch(error => { console.error('Copper Worker stopped', error instanceof Error ? error.name : 'unknown error'); process.exitCode = 1; });
}
