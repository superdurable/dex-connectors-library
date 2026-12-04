// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { exactIntegerJSONCodec, newProjectConnection, type OrganizationsPage } from '../../src/index.js';
import { ConnectionName, OrganizationInspectionFlow } from './flow.js';

const page = Number(process.argv[2] || '1');
if (!Number.isSafeInteger(page) || page < 1) throw new TypeError('usage: npm run example:start -- [positive page number]');
const project = await loadFromEnvironment();
const connection = newProjectConnection(project, ConnectionName);
const flow = new OrganizationInspectionFlow(connection);
const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-eventbrite-ts-blobs'), maxBytes: 1 << 30 });
const client = new Client(new Registry([flow]), blobCache, { serverAddress: process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801' });
try {
  const flowId = `eventbrite-organizations-${randomUUID()}`;
  await client.startFlow(flow, flowId, { page });
  const result = await client.waitForFlow(flowId, 60_000);
  console.log(JSON.stringify({ flowId, status: result.status, output: result.status === 'completed' ? result.singleOutput(exactIntegerJSONCodec<OrganizationsPage>()) : undefined }));
} finally { await client.close(); blobCache.close(); }
