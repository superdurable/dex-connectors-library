// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString } from '@superdurable/connectors-sdk';
import { createHmac, randomUUID } from 'node:crypto';
import { Client } from '@superdurable/dex';
import {
  type TriggerLogAttributes,
  type TriggerLogLevel,
  type TriggerLogger,
} from '@superdurable/connectors-sdk';
import {
  ConnectionStore,
  CredentialMaterial,
  InMemoryObjectStore,
  LoadedProject,
} from '@superdurable/connectors-sdk/projectconfig';
import { expect, it } from 'vitest';
import { runRepositoryEventApp } from '../../examples/repository-event/app.js';
import { BindingName, ConnectionName, resolveFlowId } from '../../examples/repository-event/flow/workflow.js';
import { repositoryEventCodec, type RepositoryEvent } from '../../src/index.js';

const secret = 'SENTINEL-BITBUCKET-SIGNING-SECRET';
const inboxKey = {
  connectorId: 'bitbucket',
  connectionName: ConnectionName,
  triggerName: 'repositoryEventReceived',
  bindingName: BindingName,
};

function dexAddress(): string {
  if (!process.env.DEX_FLOW_SERVICE_ADDRESS)
    throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  return process.env.DEX_FLOW_SERVICE_ADDRESS;
}

function logger(): TriggerLogger & {
  records: Array<{ level: TriggerLogLevel; message: string; attributes: TriggerLogAttributes }>;
} {
  const records: Array<{ level: TriggerLogLevel; message: string; attributes: TriggerLogAttributes }> = [];
  return {
    records,
    isEnabled: () => true,
    log: (level, message, attributes) => {
      records.push({ level, message, attributes });
    },
  };
}

async function projectFor(restartedObjects?: InMemoryObjectStore) {
  const scope = { projectId: 'bitbucket-ts-integration', kind: 'live' } as const;
  const objects = restartedObjects ?? new InMemoryObjectStore();
  if (!restartedObjects)
    await new ConnectionStore(objects, scope).replaceCredential(
      { connectorId: 'bitbucket', connectionName: ConnectionName },
      0,
      new CredentialMaterial({ access_token: 'inert-oauth-token' }, undefined, 'oauth2'),
    );
  const project = new LoadedProject(
    {
      schemaVersion: 'connectors.dex.dev/project-configuration/v1alpha2',
      scope,
      revision: 1,
      operationConfigurations: [],
      connections: [
        {
          connectorId: 'bitbucket',
          connectionName: ConnectionName,
          modulePath: 'bitbucket',
          provider: 'bitbucket',
          configuration: {},
        },
      ],
      triggerBindings: [
        {
          connectorId: 'bitbucket',
          connectionName: ConnectionName,
          triggerName: 'repositoryEventReceived',
          bindingName: BindingName,
          configuration: { eventKeys: ['pullrequest:comment_created'] },
        },
      ],
    },
    undefined,
    objects,
    undefined,
    undefined,
  );
  return { project, objects };
}

function startApp(project: LoadedProject, serverAddress: string) {
  const stop = new AbortController();
  const records = logger();
  let listeningResolve!: (url: string) => void;
  let readyResolve!: (ready: { client: Client }) => void;
  const listening = new Promise<string>((resolve) => {
    listeningResolve = resolve;
  });
  const ready = new Promise<{ client: Client }>((resolve) => {
    readyResolve = resolve;
  });
  const running = runRepositoryEventApp(
    project,
    {
      serverAddress,
      webhookHost: '127.0.0.1',
      webhookPort: 0,
      logger: records,
      bitbucketOptions: { webhookSecret: new SecretString(secret) },
      onListening: listeningResolve,
      onReady: readyResolve,
    },
    stop.signal,
  );
  return { stop, records, listening, ready, running };
}

function bodyFor(requestId: string): string {
  return JSON.stringify({
    repository: { uuid: 'repo-uuid', full_name: 'workspace/demo' },
    pullrequest: { id: 13 },
    comment: { id: 29, content: { raw: 'private' } },
    debug: requestId,
  }).replace('"id":29', '"id":9223372036854775807');
}
async function deliver(url: string, body: string, signatureBody = body): Promise<number> {
  const signature = createHmac('sha256', secret).update(signatureBody).digest('hex');
  const requestId = (JSON.parse(body) as { debug: string }).debug;
  const response = await fetch(url, {
    method: 'POST',
    body,
    headers: {
      'X-Hub-Signature': 'sha256=' + signature,
      'X-Request-UUID': requestId,
      'X-Event-Key': 'pullrequest:comment_created',
    },
  });
  await response.text();
  return response.status;
}

async function waitReady(url: string): Promise<void> {
  await expect
    .poll(async () => (await fetch(url.replace('/webhooks/bitbucket', '/readyz'))).status, {
      timeout: 30_000,
    })
    .toBe(200);
}

async function waitForFlow(client: Client, flowId: string): Promise<void> {
  await expect
    .poll(
      async () => {
        try {
          await client.describeFlow(flowId);
          return true;
        } catch {
          return false;
        }
      },
      { timeout: 30_000 },
    )
    .toBe(true);
}

it('delivers one signed pull request comment to a real Dex Flow and deduplicates redelivery', async () => {
  const { project } = await projectFor();
  const app = startApp(project, dexAddress());
  try {
    const url = await app.listening;
    await waitReady(url);
    const { client } = await app.ready;
    const requestId = randomUUID().replaceAll('-', '').slice(0, 16);
    const body = bodyFor(requestId);
    expect(await deliver(url, body, body + ' ')).toBe(400);
    expect(await deliver(url, body)).toBe(200);
    const eventId = `${requestId}:pullrequest:comment_created`;
    const flowId = resolveFlowId({ id: eventId, occurredAt: new Date(), payload: {} as RepositoryEvent });
    await waitForFlow(client, flowId);
    const completed = await client.waitForFlow(flowId, 60_000);
    expect(completed.status, completed.errorMessage).toBe('completed');
    expect(JSON.stringify(completed.singleOutput(repositoryEventCodec).commentId)).toBe(
      '9223372036854775807',
    );
    expect(completed.singleOutput(repositoryEventCodec)).toMatchObject({
      eventKey: 'pullrequest:comment_created',
      pullRequestId: 13,
    });
    expect(await deliver(url, body)).toBe(200);
    await expect
      .poll(
        () =>
          app.records.records.filter(
            (record) => record.message === 'trigger event delivered' && record.attributes.duplicate === true,
          ).length,
        { timeout: 30_000 },
      )
      .toBe(1);
    expect(JSON.stringify(app.records.records)).not.toContain(secret);
    await expect
      .poll(async () => (await project.triggerInbox(inboxKey).pending()).length, { timeout: 30_000 })
      .toBe(0);
  } finally {
    app.stop.abort();
    await app.running;
  }
}, 120_000);

it('records while Dex is unavailable and replays the event to a real Flow after restart', async () => {
  const { project, objects } = await projectFor();
  const requestId = randomUUID().replaceAll('-', '').slice(0, 16);
  const body = bodyFor(requestId);
  const offline = startApp(project, '127.0.0.1:9');
  try {
    const url = await offline.listening;
    await waitReady(url);
    expect(await deliver(url, body)).toBe(200);
    const pending = await project.triggerInbox(inboxKey).pending();
    expect(Buffer.from(pending[0]!.event).toString()).toContain('"commentId":9223372036854775807');
    expect(pending.map((event) => event.id)).toEqual([`${requestId}:pullrequest:comment_created`]);
  } finally {
    offline.stop.abort();
    await offline.running.catch(() => undefined);
  }
  const restarted = await projectFor(objects);
  const online = startApp(restarted.project, dexAddress());
  try {
    const { client } = await online.ready;
    const flowId = resolveFlowId({
      id: requestId + ':pullrequest:comment_created',
      occurredAt: new Date(),
      payload: {} as RepositoryEvent,
    });
    await waitForFlow(client, flowId);
    const completed = await client.waitForFlow(flowId, 60_000);
    expect(completed.status, completed.errorMessage).toBe('completed');
    expect(JSON.stringify(completed.singleOutput(repositoryEventCodec).commentId)).toBe(
      '9223372036854775807',
    );
    await expect
      .poll(async () => (await restarted.project.triggerInbox(inboxKey).pending()).length, {
        timeout: 30_000,
      })
      .toBe(0);
  } finally {
    online.stop.abort();
    await online.running;
  }
}, 120_000);
