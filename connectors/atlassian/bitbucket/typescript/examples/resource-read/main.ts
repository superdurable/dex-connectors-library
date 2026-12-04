// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-atlassian-bitbucket';
import { ConnectionName, ResourceReadFlow } from './flow/workflow.js';
import * as flows from './operations.js';
import { runResourceReadWorker } from './worker-runtime.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);

try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const flowsRegistry = new Registry([
    new ResourceReadFlow(connection),
    new flows.ListBranchesFlow(connection),
    new flows.GetBranchFlow(connection),
    new flows.CreateBranchFlow(connection),
    new flows.DeleteBranchFlow(connection),
    new flows.ListPullRequestCommentsFlow(connection),
    new flows.GetPullRequestCommentFlow(connection),
    new flows.CreatePullRequestCommentFlow(connection),
    new flows.UpdatePullRequestCommentFlow(connection),
    new flows.DeletePullRequestCommentFlow(connection),
    new flows.ResolvePullRequestCommentFlow(connection),
    new flows.UnresolvePullRequestCommentFlow(connection),
    new flows.CreatePullRequestFlow(connection),
    new flows.MergePullRequestFlow(connection),
    new flows.DeclinePullRequestFlow(connection),
    new flows.CreateRepositoryFlow(connection),
    new flows.UpdateRepositoryFlow(connection),
    new flows.DeleteRepositoryFlow(connection),
    new flows.GetRepositoryFlow(connection),
    new flows.GetPullRequestFlow(connection),
    new flows.UpdatePullRequestTitleFlow(connection),
  ]);
  await runResourceReadWorker(flowsRegistry, stop.signal);
} catch {
  console.error('Bitbucket resource Worker could not start or stopped with an error.');
  process.exitCode = 1;
} finally {
  process.off('SIGINT', handleSignal);
  process.off('SIGTERM', handleSignal);
}
