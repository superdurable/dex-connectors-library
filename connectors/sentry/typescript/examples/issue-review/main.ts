// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-sentry';
import { ConnectionName, IssueReviewFlow } from './flow/workflow.js';
import * as operations from './operations.js';
import { runIssueReviewWorker } from './worker-runtime.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);

try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new IssueReviewFlow(connection),
    new operations.CreateTeamFlow(connection),
    new operations.GetTeamFlow(connection),
    new operations.ListTeamsFlow(connection),
    new operations.UpdateTeamFlow(connection),
    new operations.DeleteTeamFlow(connection),
    new operations.CreateReleaseFlow(connection),
    new operations.GetReleaseFlow(connection),
    new operations.ListReleasesFlow(connection),
    new operations.UpdateReleaseFlow(connection),
    new operations.DeleteReleaseFlow(connection),
    new operations.CreateProjectFlow(connection),
    new operations.AssignIssueFlow(connection),
    new operations.DeleteIssueFlow(connection),
    new operations.RenameProjectFlow(connection),
    new operations.DeleteProjectFlow(connection),
    new operations.ListIssueEventsFlow(connection),
    new operations.GetIssueEventFlow(connection),
    new operations.ListProjectsFlow(connection),
    new operations.GetProjectFlow(connection),
    new operations.ListOrganizationsFlow(connection),
    new operations.CreateOrganizationFlow(connection),
    new operations.GetOrganizationFlow(connection),
    new operations.UpdateOrganizationFlow(connection),
    new operations.UpdateIssueFlow(connection),
    new operations.UpdateProjectFlow(connection),
    new operations.ListProjectEventsFlow(connection),
    new operations.GetProjectEventFlow(connection),
  ]);
  await runIssueReviewWorker(registry, stop.signal);
} catch {
  console.error('Sentry list Worker could not start or stopped with an error.');
  process.exitCode = 1;
} finally {
  process.off('SIGINT', handleSignal);
  process.off('SIGTERM', handleSignal);
}
