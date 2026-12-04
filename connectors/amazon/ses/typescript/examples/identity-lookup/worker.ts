// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, IdentityLookupFlow } from './flow.js';
import { CreateEmailIdentityFlow, ListEmailIdentitiesFlow, DeleteEmailIdentityFlow, SendEmailFlow, CreateEmailTemplateFlow, GetEmailTemplateFlow, ListEmailTemplatesFlow, UpdateEmailTemplateFlow, DeleteEmailTemplateFlow, SendTemplatedEmailFlow, CreateCustomVerificationEmailTemplateFlow, GetCustomVerificationEmailTemplateFlow, ListCustomVerificationEmailTemplatesFlow, UpdateCustomVerificationEmailTemplateFlow, DeleteCustomVerificationEmailTemplateFlow, SendCustomVerificationEmailFlow } from './operations.js';

/** Serve the identity lookup Flow with its static project connection. */
export async function runAmazonSESWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new IdentityLookupFlow(connection),
    new CreateEmailIdentityFlow(connection),
    new ListEmailIdentitiesFlow(connection),
    new DeleteEmailIdentityFlow(connection),
    new SendEmailFlow(connection),
    new CreateEmailTemplateFlow(connection),
    new GetEmailTemplateFlow(connection),
    new ListEmailTemplatesFlow(connection),
    new UpdateEmailTemplateFlow(connection),
    new DeleteEmailTemplateFlow(connection),
    new SendTemplatedEmailFlow(connection),
    new CreateCustomVerificationEmailTemplateFlow(connection),
    new GetCustomVerificationEmailTemplateFlow(connection),
    new ListCustomVerificationEmailTemplatesFlow(connection),
    new UpdateCustomVerificationEmailTemplateFlow(connection),
    new DeleteCustomVerificationEmailTemplateFlow(connection),
    new SendCustomVerificationEmailFlow(connection)
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-ses-ts-blobs'), maxBytes: 1 << 30 });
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
  runAmazonSESWorker(shutdown.signal).catch(error => {
    console.error('Amazon SES Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
