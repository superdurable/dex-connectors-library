// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-amazon-s3';
import { ConnectionName, ReportArchiveFlow } from './flow/workflow.js';
import { ListBucketsFlow, DeleteBucketFlow, CreateFolderFlow, DeleteFolderFlow, ListFoldersFlow, GetObjectBytesFlow, DeleteObjectFlow, CreateBucketFlow, CopyObjectFlow } from './operations.js';
import { runReportArchiveWorker } from './worker-runtime.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);

try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new ReportArchiveFlow(connection),
    new ListBucketsFlow(connection),
    new DeleteBucketFlow(connection),
    new CreateFolderFlow(connection),
    new DeleteFolderFlow(connection),
    new ListFoldersFlow(connection),
    new GetObjectBytesFlow(connection),
    new DeleteObjectFlow(connection),
    new CreateBucketFlow(connection),
    new CopyObjectFlow(connection),
  ]);
  await runReportArchiveWorker(registry, stop.signal);
} catch {
  console.error('Amazon S3 report archive Worker could not start or stopped with an error.');
  process.exitCode = 1;
} finally {
  process.off('SIGINT', handleSignal);
  process.off('SIGTERM', handleSignal);
}
