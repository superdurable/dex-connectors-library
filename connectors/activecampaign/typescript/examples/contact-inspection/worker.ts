// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { AccountContactInspectionFlow } from './account-contact-inspection.js';
import { CommerceConnectionInspectionFlow } from './commerce-connection-inspection.js';
import { ContactAudienceFlow } from './contact-audience.js';
import { ResourceUpdateFlow } from './resource-update.js';
import { ContactMembershipFlow } from './contact-membership.js';
import { ResourceCreationFlow } from './resource-creation.js';
import { StoreOrderFlow } from './store-order.js';
import { ResourceDeletionFlow } from './resource-deletion.js';
import { DealInspectionFlow } from './deal-inspection.js';
import { EcommerceCustomerInspectionFlow } from './ecommerce-customer-inspection.js';
import { EcommerceOrderInspectionFlow } from './ecommerce-order-inspection.js';
import { EcommerceOrderProductInspectionFlow } from './ecommerce-order-product-inspection.js';
import { AccountInspectionFlow } from './account-inspection.js';
import { TagInspectionFlow } from './tag-inspection.js';
import { ListInspectionFlow } from './list-inspection.js';
import { DealNoteInspectionFlow } from './deal-note-inspection.js';
import { ConnectionName, ContactInspectionFlow } from './flow.js';

/** Run the ActiveCampaign example with its static project connection. */
export async function runActiveCampaignWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new ContactInspectionFlow(connection),
    new AccountContactInspectionFlow(connection),
    new CommerceConnectionInspectionFlow(connection),
    new ContactAudienceFlow(connection),
    new DealInspectionFlow(connection),
    new ResourceDeletionFlow(connection),
    new ResourceUpdateFlow(connection),
    new ContactMembershipFlow(connection),
    new ResourceCreationFlow(connection),
    new StoreOrderFlow(connection),
    new EcommerceCustomerInspectionFlow(connection),
    new EcommerceOrderInspectionFlow(connection),
    new EcommerceOrderProductInspectionFlow(connection),
    new AccountInspectionFlow(connection),
    new TagInspectionFlow(connection),
    new ListInspectionFlow(connection),
    new DealNoteInspectionFlow(connection),
  ]);
  const blobCache = openBlobCache({
    directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-activecampaign-ts-blobs'),
    maxBytes: 1 << 30,
  });
  const worker = new Worker(registry, blobCache, {
    serverAddress: process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801',
  });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000, signal });
    if (!signal.aborted)
      await new Promise<void>((resolve) => signal.addEventListener('abort', () => resolve(), { once: true }));
  } finally {
    await worker.close();
    blobCache.close();
  }
}

if (process.argv[1]?.endsWith('/worker.ts')) {
  const shutdown = new AbortController();
  process.once('SIGINT', () => shutdown.abort());
  process.once('SIGTERM', () => shutdown.abort());
  runActiveCampaignWorker(shutdown.signal).catch((error) => {
    console.error('ActiveCampaign Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
