// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-gitlab';
import { ConnectionName, GetProjectFlow } from './flow/workflow.js';
import { CreateIssueFlow, CreateIssueCommentFlow, GetIssueFlow, EditIssueFlow, LockIssueFlow, DeleteIssueFlow, CreateReleaseFlow, GetReleaseFlow, ListReleasesFlow, UpdateReleaseFlow, DeleteReleaseFlow, ListRepositoryTreeFlow, ListUserProjectsFlow } from './operations.js';
import { runGetProjectWorker } from './worker-runtime.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);

try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new GetProjectFlow(connection),
    new CreateIssueFlow(connection),
    new CreateIssueCommentFlow(connection),
    new GetIssueFlow(connection),
    new EditIssueFlow(connection),
    new LockIssueFlow(connection),
    new DeleteIssueFlow(connection),
    new CreateReleaseFlow(connection),
    new GetReleaseFlow(connection),
    new ListReleasesFlow(connection),
    new UpdateReleaseFlow(connection),
    new DeleteReleaseFlow(connection),
    new ListRepositoryTreeFlow(connection),
    new ListUserProjectsFlow(connection),
  ]);
  await runGetProjectWorker(registry, stop.signal);
} catch {
  console.error('GitLab lookup Worker could not start or stopped with an error.');
  process.exitCode = 1;
} finally {
  process.off('SIGINT', handleSignal);
  process.off('SIGTERM', handleSignal);
}
