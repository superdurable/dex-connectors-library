// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, PinsFlow } from './flow.js';

import { GetBoardFlow } from './getBoard.js';
import { GetPinFlow } from './getPin.js';
import { ListBoardsFlow } from './listBoards.js';
import { ListBoardPinsFlow } from './listBoardPins.js';
import { ListBoardSectionsFlow } from './listBoardSections.js';
import { ListBoardSectionPinsFlow } from './listBoardSectionPins.js';

/** Run the Pins example with its static project connection. */
export async function runPinsWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new PinsFlow(connection),
    new GetBoardFlow(connection),
    new GetPinFlow(connection),
    new ListBoardsFlow(connection),
    new ListBoardPinsFlow(connection),
    new ListBoardSectionsFlow(connection),
    new ListBoardSectionPinsFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-pinterest-ts-blobs'), maxBytes: 1 << 30 });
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
  runPinsWorker(shutdown.signal).catch(error => { console.error('Pins Worker stopped', error instanceof Error ? error.name : 'unknown error'); process.exitCode = 1; });
}
