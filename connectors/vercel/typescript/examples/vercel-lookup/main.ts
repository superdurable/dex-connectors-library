// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-vercel';
import { ConnectionName, VercelLookupFlow } from './flow/workflow.js';
import { runVercelWorker } from './worker-runtime.js';
import { CancelDeploymentFlow, DeleteDeploymentFlow, ListProjectsFlow, GetProjectFlow, CreateProjectFlow, UpdateProjectFlow, DeleteProjectFlow, ListProjectDomainsFlow, GetProjectDomainFlow, AddProjectDomainFlow, UpdateProjectDomainFlow, RemoveProjectDomainFlow, VerifyProjectDomainFlow } from './operations.js';

const shutdown = new AbortController();
process.once('SIGINT', () => shutdown.abort());
process.once('SIGTERM', () => shutdown.abort());
try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new VercelLookupFlow(connection),
    new CancelDeploymentFlow(connection),
    new DeleteDeploymentFlow(connection),
    new ListProjectsFlow(connection),
    new GetProjectFlow(connection),
    new CreateProjectFlow(connection),
    new UpdateProjectFlow(connection),
    new DeleteProjectFlow(connection),
    new ListProjectDomainsFlow(connection),
    new GetProjectDomainFlow(connection),
    new AddProjectDomainFlow(connection),
    new UpdateProjectDomainFlow(connection),
    new RemoveProjectDomainFlow(connection),
    new VerifyProjectDomainFlow(connection)
  ]);
  await runVercelWorker(registry, shutdown.signal);
} catch {
  console.error('Vercel lookup Worker could not start or stopped with an error.');
  process.exitCode = 1;
}
