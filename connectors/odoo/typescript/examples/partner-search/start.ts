// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { exactIntegerJSONCodec, newProjectConnection, type PartnerSearchPage } from '../../src/index.js';
import { ConnectionName, PartnerSearchFlow } from './flow.js';

const namePattern = process.argv[2];
const limit = Number(process.argv[3] ?? '20');
if (!namePattern || !Number.isInteger(limit) || limit < 1 || limit > 100) throw new TypeError('usage: npm run example:start -- <name pattern> [limit 1..100]');
const project = await loadFromEnvironment();
const connection = newProjectConnection(project, ConnectionName);
const flow = new PartnerSearchFlow(connection);
const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-odoo-ts-blobs'), maxBytes: 1 << 30 });
const client = new Client(new Registry([flow]), blobCache, { serverAddress: process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801' });
try {
  const flowId = `odoo-partner-search-${randomUUID()}`;
  await client.startFlow(flow, flowId, { namePattern, limit });
  const result = await client.waitForFlow(flowId, 60_000);
  console.log(JSON.stringify({ flowId, status: result.status, output: result.status === 'completed' ? result.singleOutput(exactIntegerJSONCodec<PartnerSearchPage>()) : undefined }));
} finally { await client.close(); blobCache.close(); }
