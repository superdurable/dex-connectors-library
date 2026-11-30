// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import {
  exactIntegerJSONCodec,
  type UserVideosPage,
  newProjectConnection,
} from '@superdurable/connector-kuaishou';
import { ConnectionName, UserVideosFlow } from './flow.js';

const project = await loadFromEnvironment();
const flow = new UserVideosFlow(newProjectConnection(project, ConnectionName));
const blobCache = openBlobCache({
  directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-kuaishou-example-blobs'),
  maxBytes: 1 << 30,
});
const client = new Client(new Registry([flow]), blobCache, {
  serverAddress: process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801',
});
try {
  const flowId = `kuaishou-videos-${randomUUID()}`;
  await client.startFlow(flow, flowId, { cursor: '' });
  const result = await client.waitForFlow(flowId, 60_000);
  console.log(
    JSON.stringify({
      flowId,
      status: result.status,
      output:
        result.status === 'completed'
          ? result.singleOutput(exactIntegerJSONCodec<UserVideosPage>())
          : undefined,
    }),
  );
} finally {
  await client.close();
  blobCache.close();
}
