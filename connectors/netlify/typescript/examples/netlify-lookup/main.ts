// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-netlify';
import { ConnectionName, NetlifyLookupFlow } from './flow/workflow.js';
import { runNetlifyLookupWorker } from './worker-runtime.js';

import { GetSiteFlow } from './flow/getSite.js';
import { GetDeployFlow } from './flow/getDeploy.js';
import { DeleteSiteFlow } from './flow/deleteSite.js';
import { CancelDeployFlow } from './flow/cancelDeploy.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);

try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  await runNetlifyLookupWorker(new Registry([
    new NetlifyLookupFlow(connection),
    new GetSiteFlow(connection),
    new GetDeployFlow(connection),
    new DeleteSiteFlow(connection),
    new CancelDeployFlow(connection),
  ]), stop.signal);
} catch {
  console.error('Netlify Worker could not start or stopped with an error.');
  process.exitCode = 1;
} finally {
  process.off('SIGINT', handleSignal);
  process.off('SIGTERM', handleSignal);
}
