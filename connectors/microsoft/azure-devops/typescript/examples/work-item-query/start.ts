// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-microsoft-azure-devops';
import { ConnectionName, WorkItemQueryFlow } from './flow.js';

const project = await loadFromEnvironment();
const connection = newProjectConnection(project, ConnectionName);
const flow = new WorkItemQueryFlow(connection);
const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-azure-devops-ts-blobs'), maxBytes: 1 << 30 });
const client = new Client(new Registry([flow]), blobCache, { serverAddress: process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801' });
try {
  const projectName = process.env.AZURE_DEVOPS_PROJECT;
  if (!projectName) throw new TypeError('Set AZURE_DEVOPS_PROJECT to a project name or ID');
  const flowId = `azure-devops-work-item-ids-${randomUUID()}`;
  await client.startFlow(flow, flowId, { project: projectName, wiql: 'SELECT [System.Id] FROM WorkItems', top: 20 });
  const result = await client.waitForFlow(flowId, 60_000);
  console.log(JSON.stringify({ flowId, status: result.status, output: result.status === 'completed' ? result.singleOutput() : undefined }));
} finally { await client.close(); blobCache.close(); }
