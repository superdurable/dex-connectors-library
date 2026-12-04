// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createPrivateKey, randomUUID, sign } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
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
import { runSNSNotificationApp } from '../../examples/notification/app.js';
import { BindingName, ConnectionName, resolveFlowId } from '../../examples/notification/flow/workflow.js';
import { type SNSNotification } from '../../src/index.js';

const topicARN = 'arn:aws:sns:eu-west-1:123456789012:alerts';
const certificateURL =
  'https://sns.eu-west-1.amazonaws.com/SimpleNotificationService-' + '1'.repeat(32) + '.pem';

const confirmationURL =
  'https://sns.eu-west-1.amazonaws.com/?Action=ConfirmSubscription&TopicArn=' +
  topicARN +
  '&Token=inert-confirmation';
function signingAuthority() {
  const directory = mkdtempSync(join(tmpdir(), 'sns-test-ca-'));
  function openssl(args: string[]) {
    execFileSync('openssl', args, { cwd: directory, stdio: 'pipe' });
  }
  try {
    writeFileSync(
      join(directory, 'root.cnf'),
      '[req]\ndistinguished_name=dn\nx509_extensions=ca\n[dn]\n[ca]\nbasicConstraints=critical,CA:TRUE\nkeyUsage=critical,keyCertSign\nsubjectKeyIdentifier=hash\n',
    );
    openssl([
      'req',
      '-x509',
      '-newkey',
      'rsa:2048',
      '-nodes',
      '-days',
      '1',
      '-config',
      'root.cnf',
      '-subj',
      '/CN=Test SNS Root',
      '-keyout',
      'root.key',
      '-out',
      'root.pem',
    ]);
    openssl([
      'req',
      '-new',
      '-newkey',
      'rsa:2048',
      '-nodes',
      '-subj',
      '/O=Amazon SNS Test',
      '-keyout',
      'signer.key',
      '-out',
      'signer.csr',
    ]);
    writeFileSync(
      join(directory, 'signer.cnf'),
      '[leaf]\nbasicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nsubjectKeyIdentifier=hash\nauthorityKeyIdentifier=issuer:always\n',
    );
    openssl([
      'x509',
      '-sha256',
      '-extfile',
      'signer.cnf',
      '-extensions',
      'leaf',
      '-req',
      '-in',
      'signer.csr',
      '-CA',
      'root.pem',
      '-CAkey',
      'root.key',
      '-set_serial',
      '2',
      '-days',
      '1',
      '-out',
      'signer.pem',
    ]);
    return {
      root: readFileSync(join(directory, 'root.pem'), 'utf8'),
      pem: readFileSync(join(directory, 'signer.pem'), 'utf8'),
      key: createPrivateKey(readFileSync(join(directory, 'signer.key'))),
    };
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
}
const authority = signingAuthority();
const inboxKey = {
  connectorId: 'amazon-sns',
  connectionName: ConnectionName,
  triggerName: 'notificationReceived',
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

async function projectFor(restartedObjects?: InMemoryObjectStore, hasBinding = true) {
  const scope = { projectId: 'amazon-sns-ts-integration', kind: 'live' } as const;
  const objects = restartedObjects ?? new InMemoryObjectStore();
  if (!restartedObjects)
    await new ConnectionStore(objects, scope).replaceCredential(
      { connectorId: 'amazon-sns', connectionName: ConnectionName },
      0,
      new CredentialMaterial(
        { access_key_id: 'inert-test-id', secret_access_key: 'inert-test-secret' },
        undefined,
        'api_key',
      ),
    );
  const project = new LoadedProject(
    {
      schemaVersion: 'connectors.dex.dev/project-configuration/v1alpha2',
      scope,
      revision: 1,
      operationConfigurations: [],
      connections: [
        {
          connectorId: 'amazon-sns',
          connectionName: ConnectionName,
          modulePath: 'amazon-sns',
          provider: 'amazon-sns',
          configuration: { region: 'eu-west-1' },
        },
      ],
      triggerBindings: hasBinding
        ? [
            {
              connectorId: 'amazon-sns',
              connectionName: ConnectionName,
              triggerName: 'notificationReceived',
              bindingName: BindingName,
              configuration: { topicARN },
            },
          ]
        : [],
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
  const confirmations: string[] = [];
  let listeningResolve!: (url: string) => void;
  let readyResolve!: (ready: { client: Client }) => void;
  const listening = new Promise<string>((resolve) => {
    listeningResolve = resolve;
  });
  const ready = new Promise<{ client: Client }>((resolve) => {
    readyResolve = resolve;
  });
  const running = runSNSNotificationApp(
    project,
    {
      serverAddress,
      webhookHost: '127.0.0.1',
      webhookPort: 0,
      logger: records,
      snsOptions: {
        certificateAuthorities: [authority.root],
        webhookFetch: async (url) => {
          if (String(url) === confirmationURL) {
            confirmations.push(String(url));
            return new Response('confirmed');
          }
          if (String(url) !== certificateURL) throw new Error('Unexpected SNS URL');
          return new Response(authority.pem);
        },
      },
      onListening: listeningResolve,
      onReady: readyResolve,
    },
    stop.signal,
  );
  return { stop, records, confirmations, listening, ready, running };
}

function bodyFor(requestId: string, confirm = false): string {
  const envelope = {
    Message: 'Report ready',
    MessageId: requestId,
    ...(confirm ? { SubscribeURL: confirmationURL } : {}),
    Timestamp: '2026-01-02T02:04:05.123456789Z',
    ...(confirm ? { Token: 'inert-confirmation' } : {}),
    TopicArn: topicARN,
    Type: confirm ? 'SubscriptionConfirmation' : 'Notification',
  };
  const canonical = Object.entries(envelope)
    .map(([field, value]) => field + '\n' + value + '\n')
    .join('');
  return JSON.stringify({
    ...envelope,
    SignatureVersion: '2',
    SigningCertURL: certificateURL,
    Signature: sign('RSA-SHA256', Buffer.from(canonical), authority.key).toString('base64'),
  });
}
async function deliver(url: string, body: string): Promise<number> {
  const envelope = JSON.parse(body) as { MessageId: string; Type: string };
  const response = await fetch(url, {
    method: 'POST',
    body,
    headers: {
      'X-Amz-Sns-Topic-Arn': topicARN,
      'X-Amz-Sns-Message-Id': envelope.MessageId,
      'X-Amz-Sns-Message-Type': envelope.Type,
    },
  });
  await response.text();
  return response.status;
}
async function waitReady(url: string): Promise<void> {
  await expect
    .poll(async () => (await fetch(url.replace('/sns/notifications', '/readyz'))).status, {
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

it('delivers one signed SNS notification to a real Dex Flow and deduplicates redelivery', async () => {
  const { project } = await projectFor();
  const app = startApp(project, dexAddress());
  try {
    const url = await app.listening;
    await waitReady(url);
    const { client } = await app.ready;
    const confirmation = bodyFor(randomUUID(), true);
    expect(await deliver(url, confirmation.replace('Report ready', 'changed'))).toBe(400);
    expect(app.confirmations).toEqual([]);
    expect(await deliver(url, confirmation)).toBe(200);
    expect(app.confirmations).toEqual([confirmationURL]);
    expect(await project.triggerInbox(inboxKey).pending()).toEqual([]);
    const requestId = randomUUID().replaceAll('-', '').slice(0, 16);
    const body = bodyFor(requestId);
    expect(await deliver(url, body.replace('Report ready', 'Report changed'))).toBe(400);
    expect(await deliver(url, body)).toBe(200);
    const eventId = requestId;
    const flowId = resolveFlowId({ id: eventId, occurredAt: new Date(), payload: {} as SNSNotification });
    await waitForFlow(client, flowId);
    const completed = await client.waitForFlow(flowId, 60_000);
    expect(completed.status, completed.errorMessage).toBe('completed');
    expect(completed.singleOutput<SNSNotification>()).toEqual({
      messageID: requestId,
      topicARN,
      message: 'Report ready',
      publishedAt: '2026-01-02T02:04:05.123456789Z',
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
    expect(JSON.stringify(app.records.records)).not.toContain('inert-test-secret');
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
    expect(Buffer.from(pending[0]!.event).toString()).toContain('2026-01-02T02:04:05.123456789Z');
    expect(pending.map((event) => event.id)).toEqual([requestId]);
  } finally {
    offline.stop.abort();
    await offline.running.catch(() => undefined);
  }
  const restarted = await projectFor(objects);
  const online = startApp(restarted.project, dexAddress());
  try {
    const { client } = await online.ready;
    const flowId = resolveFlowId({
      id: requestId,
      occurredAt: new Date(),
      payload: {} as SNSNotification,
    });
    await waitForFlow(client, flowId);
    const completed = await client.waitForFlow(flowId, 60_000);
    expect(completed.status, completed.errorMessage).toBe('completed');
    expect(completed.singleOutput<SNSNotification>().publishedAt).toBe('2026-01-02T02:04:05.123456789Z');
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

it('registers the Worker for setup while the topic binding is absent', async () => {
  const { project } = await projectFor(undefined, false);
  const app = startApp(project, dexAddress());
  try {
    const url = await app.listening;
    await app.ready;
    expect((await fetch(url.replace('/sns/notifications', '/readyz'))).status).toBe(503);
    expect(await deliver(url, bodyFor(randomUUID()))).toBe(503);
  } finally {
    app.stop.abort();
    await app.running;
  }
}, 60_000);
