// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { AcrobatSignClient } from '../../src/client.js';
import { newConnection, type AgreementStatus, type Credentials, type AgreementPage, type AgreementVisibility, type CreatedAgreementReminder, type CancelledAgreement } from '../../src/index.js';
import { ConnectionName, AgreementInspectionFlow } from '../../examples/agreement-inspection/flow.js';
import { AgreementCancellationFlow, AgreementListingFlow, AgreementVisibilityFlow, SigningReminderFlow } from '../../examples/agreement-inspection/management.js';

it('retries a provider 503 and persists the agreement through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const agreementId = '3AAABLblqZNOTREALAGREEMENTID5_BjiH';
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Bearer sample-acrobat-sign-integration-key') { response.writeHead(401).end(); return; }
    attempts++;
    if (request.url === '/api/rest/v6/baseUris') {
      if (attempts === 1) { response.writeHead(503).end(); return; }
      const serverAddress = server.address();
      if (!serverAddress || typeof serverAddress === 'string') throw new Error('fixture port unavailable');
      response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ apiAccessPoint: `http://127.0.0.1:${serverAddress.port}/` }));
      return;
    }
    if (request.url !== `/api/rest/v6/agreements/${encodeURIComponent(agreementId)}`) { response.writeHead(404).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({
      id: agreementId, name: 'Example agreement', status: 'SIGNED',
    }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('AcrobatSign fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-adobe-acrobat-sign-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { integrationKey: new SecretString('sample-acrobat-sign-integration-key') };
  const provider = new AcrobatSignClient({ baseUrl: `http://127.0.0.1:${address.port}/api/rest/v6` }, {
    resolve: async () => credentials,
  });
  const connection = newConnection(provider, { provider: 'adobe-acrobat-sign', name: ConnectionName });
  const flow = new AgreementInspectionFlow(connection);
  const managementRequests: string[] = [];
  const agreement = { id: agreementId, name: 'Example agreement', status: 'OUT_FOR_SIGNATURE' };
  const path = `/api/rest/v6/agreements/${agreementId}`;
  let reminderAttempts = 0;
  let cancelled = false;
  const management = new AcrobatSignClient({ baseUrl: 'http://127.0.0.1:12345/api/rest/v6' }, { resolve: async () => credentials }, {
    async send(request) {
      expect(request.headers?.Authorization).toBe('Bearer sample-acrobat-sign-integration-key');
      const url = new URL(request.url);
      const reply = (status: number, data?: unknown) => ({ status, headers: {}, body: Buffer.from(data === undefined ? '' : JSON.stringify(data)) });
      if (url.pathname.endsWith('/baseUris')) return reply(200, { apiAccessPoint: 'http://127.0.0.1:12345/' });
      managementRequests.push(request.method);
      const payload = request.body && JSON.parse(Buffer.from(request.body).toString());
      if (url.pathname === '/api/rest/v6/agreements') {
        expect(url.searchParams.get('pageSize')).toBe('2');
        return reply(200, { userAgreementList: [agreement], page: { nextCursor: 'next==' } });
      }
      if (url.pathname === path + '/me/visibility') {
        expect(request.method).toBe('PUT');
        expect(payload).toEqual({ visibility: 'HIDE' });
        return reply(204);
      }
      if (url.pathname === path + '/reminders') {
        expect(request.method).toBe('POST');
        expect(payload).toEqual({ recipientParticipantIds: ['test-participant'], status: 'ACTIVE' });
        return ++reminderAttempts === 1 ? reply(503) : reply(201, { id: 'test-reminder' });
      }
      if (url.pathname === path + '/state') {
        expect(request.method).toBe('PUT');
        expect(payload).toEqual({ state: 'CANCELLED' });
        cancelled = true;
        return reply(204);
      }
      expect(url.pathname).toBe(path);
      expect(request.method).toBe('GET');
      return reply(200, { ...agreement, status: cancelled ? 'CANCELLED' : 'OUT_FOR_SIGNATURE' });
    },
  });
  const managementConnection = newConnection(management, { provider: 'adobe-acrobat-sign', name: ConnectionName });
  const listing = new AgreementListingFlow(managementConnection);
  const visibility = new AgreementVisibilityFlow(managementConnection);
  const reminder = new SigningReminderFlow(managementConnection);
  const cancellation = new AgreementCancellationFlow(managementConnection);
  const registry = new Registry([flow, listing, visibility, reminder, cancellation]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `adobe-acrobat-sign-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { agreementId });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<AgreementStatus>().id).toBe(agreementId);
    expect(result.singleOutput<AgreementStatus>().status).toBe('SIGNED');
    expect(attempts).toBe(3);

    const listingId = `adobe-listing-${randomUUID()}`;
    await client.startFlow(listing, listingId, { pageSize: 2 });
    const listed = await client.waitForFlow(listingId, 60_000);
    expect(listed.status, listed.errorMessage).toBe('completed');
    expect(listed.singleOutput<AgreementPage>()).toEqual({ agreements: [agreement], nextCursor: 'next==' });

    const visibilityId = `adobe-visibility-${randomUUID()}`;
    await client.startFlow(visibility, visibilityId, { agreementId, visibility: 'HIDE' });
    const updated = await client.waitForFlow(visibilityId, 60_000);
    expect(updated.status, updated.errorMessage).toBe('completed');
    expect(updated.singleOutput<AgreementVisibility>()).toEqual({ agreementId, visibility: 'HIDE' });

    const reminderId = `adobe-reminder-${randomUUID()}`;
    await client.startFlow(reminder, reminderId, { agreementId, recipientParticipantIds: ['test-participant'] });
    const reminded = await client.waitForFlow(reminderId, 60_000);
    expect(reminded.status, reminded.errorMessage).toBe('completed');
    expect(reminded.singleOutput<CreatedAgreementReminder>()).toEqual({ reminderId: 'test-reminder' });
    expect(reminderAttempts).toBe(2);

    for (const expectedMethods of [['GET', 'PUT'], ['GET']]) {
      const start = managementRequests.length;
      const cancellationId = `adobe-cancellation-${randomUUID()}`;
      await client.startFlow(cancellation, cancellationId, { agreementId });
      const completed = await client.waitForFlow(cancellationId, 60_000);
      expect(completed.status, completed.errorMessage).toBe('completed');
      expect(completed.singleOutput<CancelledAgreement>()).toEqual({ agreementId, status: 'CANCELLED' });
      expect(managementRequests.slice(start)).toEqual(expectedMethods);
    }
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
