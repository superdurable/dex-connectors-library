// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { text as readRequestBody } from 'node:stream/consumers';
import { isDeepStrictEqual } from 'node:util';
import { it, expect } from 'vitest';
import { newProjectConnection } from '@superdurable/connector-resend';
import * as models from '@superdurable/connector-resend';
import { DuplicateTemplateFlow } from '../../examples/resource-queries/duplicate-template.js';
import { resourceFlows } from '../../examples/resource-queries/flows.js';

interface RecordedRead {
  name: string;
  operation: string;
  input: unknown;
  expected: { output: unknown };
  exchanges: {
    status: number;
    method: string;
    path: string;
    query?: Record<string, string[]>;
    body: string;
    keyMode: string;
    requestBody?: unknown;
  }[];
}
function key(method: string, path: string, pairs: Iterable<[string, string]>): string {
  return JSON.stringify([
    method,
    path,
    [...pairs].sort(([a, x], [b, y]) => a.localeCompare(b) || x.localeCompare(y)),
  ]);
}
it('retries every resource operation over HTTP and returns its recorded Go output through Dex', async () => {
  const fixture =
    process.env.CONNECTOR_CONFORMANCE_FIXTURE ??
    new URL('../../../../../conformance/connectors/resend/scenarios.json', import.meta.url);
  const rows = models
    .exactIntegerJSONCodec<{ scenarios: RecordedRead[] }>()
    .decode({ kind: 'json', data: await readFile(fixture, 'utf8') }).scenarios;
  const cases = new Map(
    rows.filter((row) => row.name === row.operation + '-success').map((row) => [row.operation, row]),
  );
  for (const name of [
    'getLog-null-user-agent',
    'createContact-minimal-fields',
    'listInboxThreads-signedCount',
    'listBroadcastRecipients-largeCount',
  ]) {
    const scenario = rows.find((row) => row.name === name);
    if (!scenario) throw new Error('missing Worker scenario ' + name);
    cases.set(scenario.operation, scenario);
  }
  for (const row of rows) if (row.name.endsWith('-workerUpdate')) cases.set(row.operation, row);
  let recordedExchanges: RecordedRead['exchanges'] | undefined;
  const recoveryRequests: string[] = [];
  const unknownTemplate = key('POST', '/templates/unconfirmed/duplicate', []);
  const replies = new Map<string, string>();
  const expectedBodies = new Map<string, unknown>();
  const deliveryKeys = new Map<string, string | undefined>();
  const attempts = new Map<string, number>();
  const server = createServer(async (request, response) => {
    const uri = new URL(request.url ?? '/', 'http://localhost');
    const route = key(request.method ?? '', decodeURIComponent(uri.pathname), uri.searchParams);
    if (recordedExchanges) {
      const exchange = recordedExchanges.shift();
      const query = Object.entries(exchange?.query ?? {}).flatMap(([name, values]) =>
        values.map((value) => [name, value] as [string, string]),
      );
      const body = await readRequestBody(request);
      if (
        !exchange ||
        route !== key(exchange.method, exchange.path, query) ||
        request.headers.authorization !== 'Bearer test-secret-token' ||
        request.headers['idempotency-key'] !== undefined ||
        !isDeepStrictEqual(
          body ? models.parseExactIntegerJSON(body) : undefined,
          exchange.requestBody,
        )
      ) {
        response.writeHead(422).end();
        return;
      }
      response
        .writeHead(exchange.status, { 'Content-Type': 'application/json' })
        .end(exchange.body);
      return;
    }
    const reply = replies.get(route);
    if (!reply || request.headers.authorization !== 'Bearer test-secret-token') {
      response.writeHead(400).end();
      return;
    }
    const sentKey = request.headers['idempotency-key'];
    if (deliveryKeys.has(route)) {
      if (
        typeof sentKey !== 'string' ||
        !sentKey ||
        sentKey.length > 256 ||
        (deliveryKeys.get(route) !== undefined && deliveryKeys.get(route) !== sentKey)
      ) {
        response.writeHead(422).end();
        return;
      }
      deliveryKeys.set(route, sentKey);
    } else if (sentKey !== undefined) {
      response.writeHead(422).end();
      return;
    }
    if (expectedBodies.has(route)) {
      let actual: unknown;
      try {
        actual = models.parseExactIntegerJSON(await readRequestBody(request));
      } catch {
        actual = undefined;
      }
      if (!isDeepStrictEqual(expectedBodies.get(route), actual)) {
        response.writeHead(422).end('{"name":"unexpected_request_body"}');
        return;
      }
    }
    const count = (attempts.get(route) ?? 0) + 1;
    attempts.set(route, count);
    const status = route === unknownTemplate ? 500 : 200;
    if (uri.pathname.startsWith('/broadcasts/recovery-broadcast')) {
      recoveryRequests.push(request.method!);
      response
        .writeHead(count === 1 ? (request.method === 'POST' ? 500 : 503) : 200, {
          'Content-Type': 'application/json',
        })
        .end(reply);
      return;
    }
    response
      .writeHead(count === 1 ? 503 : status, { 'content-type': 'application/json' })
      .end(reply);
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (typeof address !== 'object' || !address) throw new Error('missing provider address');
  const directory = await mkdtemp(join(tmpdir(), 'resend-ts-'));
  const settings = join(directory, 'connections.json');
  await writeFile(
    settings,
    JSON.stringify({
      schemaVersion: 'connectors.dex.dev/local-connections/v1alpha1',
      connections: [
        {
          connectorId: 'resend',
          provider: 'resend',
          connectionName: 'resend',
          modulePath: 'github.com/superdurable/dex-connectors-library/connectors/resend/go',
          configuration: { baseUrl: 'http://127.0.0.1:' + address.port },
          credentials: { api_key: 'test-secret-token' },
        },
      ],
    }),
    { mode: 0o600 },
  );
  const project = await loadFromEnvironment({ DEX_CONNECTOR_CONFIG_FILE: settings });
  const connection = newProjectConnection(project, 'resend');
  const flows = resourceFlows(connection);
  flows.duplicateTemplate = new DuplicateTemplateFlow(connection, 2);
  for (const op of Object.keys(flows)) {
    const exchange = cases.get(op)?.exchanges[0];
    if (!exchange) throw new Error('missing ' + op);
    const path = key(
      exchange.method,
      exchange.path,
      Object.entries(exchange.query ?? {}).flatMap(([k, values]) =>
        values.map((v) => [k, v] as [string, string]),
      ),
    );
    expect(replies.has(path)).toBe(false);
    if (exchange.keyMode === 'derived') deliveryKeys.set(path, undefined);
    replies.set(path, exchange.body);
    if (exchange.requestBody !== undefined) expectedBodies.set(path, exchange.requestBody);
  }
  const cache = openBlobCache({ directory, maxBytes: 1 << 24 });
  const registry = new Registry(Object.values(flows));
  const options = { serverAddress: process.env.DEX_FLOW_SERVICE_ADDRESS ?? '127.0.0.1:8801' };
  const worker = new Worker(registry, cache, options);
  const client = new Client(registry, cache, options);
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    async function verify<I>(op: string, flow: Flow<I>, schema: { parse(value: unknown): I }): Promise<void> {
      const row = cases.get(op);
      if (!row) throw new Error('missing ' + op);
      const id = 'resend-typescript-' + op + '-' + randomUUID();
      await client.startFlow(flow, id, schema.parse(row.input));
      const result = await client.waitForFlow(id, 30_000);
      expect(result.status, op + ': ' + result.errorMessage).toBe('completed');
      expect(result.singleOutput(models.exactIntegerJSONCodec<unknown>())).toEqual(row.expected.output);
    }
    await verify('listEmailAttachments', flows.listEmailAttachments, models.ListEmailAttachmentsInputSchema);
    await verify('getEmailAttachment', flows.getEmailAttachment, models.GetEmailAttachmentInputSchema);
    await verify('listReceivedEmails', flows.listReceivedEmails, models.ListReceivedEmailsInputSchema);
    await verify('getReceivedEmail', flows.getReceivedEmail, models.GetReceivedEmailInputSchema);
    await verify(
      'listReceivedEmailAttachments',
      flows.listReceivedEmailAttachments,
      models.ListReceivedEmailAttachmentsInputSchema,
    );
    await verify(
      'getReceivedEmailAttachment',
      flows.getReceivedEmailAttachment,
      models.GetReceivedEmailAttachmentInputSchema,
    );
    await verify('listContactImports', flows.listContactImports, models.ListContactImportsInputSchema);
    await verify('getContactImport', flows.getContactImport, models.GetContactImportInputSchema);
    await verify(
      'listBroadcastClickedLinks',
      flows.listBroadcastClickedLinks,
      models.ListBroadcastClickedLinksInputSchema,
    );
    await verify('listLogs', flows.listLogs, models.ListLogsInputSchema);
    await verify('listInboxThreads', flows.listInboxThreads, models.ListInboxThreadsInputSchema);
    await verify('searchInboxThreads', flows.searchInboxThreads, models.SearchInboxThreadsInputSchema);
    await verify(
      'listInboxThreadEmails',
      flows.listInboxThreadEmails,
      models.ListInboxThreadEmailsInputSchema,
    );
    await verify('getInboxThreadEmail', flows.getInboxThreadEmail, models.GetInboxThreadEmailInputSchema);
    await verify('listInboxDrafts', flows.listInboxDrafts, models.ListInboxDraftsInputSchema);
    await verify('getInboxDraft', flows.getInboxDraft, models.GetInboxDraftInputSchema);
    await verify(
      'listBroadcastRecipients',
      flows.listBroadcastRecipients,
      models.ListBroadcastRecipientsInputSchema,
    );
    await verify('getContactProperty', flows.getContactProperty, models.GetContactPropertyInputSchema);
    await verify(
      'listContactProperties',
      flows.listContactProperties,
      models.ListContactPropertiesInputSchema,
    );
    await verify('getEvent', flows.getEvent, models.GetEventInputSchema);
    await verify('listEvents', flows.listEvents, models.ListEventsInputSchema);
    await verify('getUsage', flows.getUsage, models.GetUsageInputSchema);
    await verify('getEmailMetrics', flows.getEmailMetrics, models.GetEmailMetricsInputSchema);
    await verify('deleteContact', flows.deleteContact, models.DeleteContactInputSchema);
    await verify('deleteDomain', flows.deleteDomain, models.DeleteDomainInputSchema);
    await verify('deleteTopic', flows.deleteTopic, models.DeleteTopicInputSchema);
    await verify('deleteSegment', flows.deleteSegment, models.DeleteSegmentInputSchema);
    await verify(
      'deleteContactProperty',
      flows.deleteContactProperty,
      models.DeleteContactPropertyInputSchema,
    );
    await verify('deleteBroadcast', flows.deleteBroadcast, models.DeleteBroadcastInputSchema);
    await verify('deleteTemplate', flows.deleteTemplate, models.DeleteTemplateInputSchema);
    await verify('deleteSuppression', flows.deleteSuppression, models.DeleteSuppressionInputSchema);
    await verify('deleteWebhook', flows.deleteWebhook, models.DeleteWebhookInputSchema);
    await verify('deleteEvent', flows.deleteEvent, models.DeleteEventInputSchema);
    await verify('deleteAutomation', flows.deleteAutomation, models.DeleteAutomationInputSchema);
    await verify('deleteInbox', flows.deleteInbox, models.DeleteInboxInputSchema);
    await verify('deleteInboxLabel', flows.deleteInboxLabel, models.DeleteInboxLabelInputSchema);
    await verify('deleteInboxThread', flows.deleteInboxThread, models.DeleteInboxThreadInputSchema);
    await verify('deleteInboxDraft', flows.deleteInboxDraft, models.DeleteInboxDraftInputSchema);
    await verify('stopAutomation', flows.stopAutomation, models.StopAutomationInputSchema);
    await verify('publishTemplate', flows.publishTemplate, models.PublishTemplateInputSchema);
    await verify('cancelBroadcast', flows.cancelBroadcast, models.CancelBroadcastInputSchema);
    await verify('verifyDomain', flows.verifyDomain, models.VerifyDomainInputSchema);
    await verify('cancelScheduledEmail', flows.cancelScheduledEmail, models.CancelScheduledEmailInputSchema);
    await verify('verifyDomainClaim', flows.verifyDomainClaim, models.VerifyDomainClaimInputSchema);
    await verify('addContactToSegment', flows.addContactToSegment, models.ContactSegmentInputSchema);
    await verify(
      'removeContactFromSegment',
      flows.removeContactFromSegment,
      models.ContactSegmentInputSchema,
    );
    await verify('updateContact', flows.updateContact, models.UpdateContactInputSchema);
    await verify('updateDomain', flows.updateDomain, models.UpdateDomainInputSchema);
    await verify('updateSegment', flows.updateSegment, models.UpdateSegmentInputSchema);
    await verify('updateTopic', flows.updateTopic, models.UpdateTopicInputSchema);
    await verify('updateInboxLabel', flows.updateInboxLabel, models.UpdateInboxLabelInputSchema);
    await verify('updateInbox', flows.updateInbox, models.UpdateInboxInputSchema);
    await verify('updateInboxThread', flows.updateInboxThread, models.UpdateInboxThreadInputSchema);
    await verify(
      'addInboxThreadLabels',
      flows.addInboxThreadLabels,
      models.ChangeInboxThreadLabelsInputSchema,
    );
    await verify(
      'setInboxThreadLabels',
      flows.setInboxThreadLabels,
      models.ChangeInboxThreadLabelsInputSchema,
    );
    await verify(
      'removeInboxThreadLabel',
      flows.removeInboxThreadLabel,
      models.RemoveInboxThreadLabelInputSchema,
    );
    await verify('updateInboxAgent', flows.updateInboxAgent, models.UpdateInboxAgentInputSchema);
    await verify('updateBroadcast', flows.updateBroadcast, models.UpdateBroadcastInputSchema);
    await verify('updateWebhook', flows.updateWebhook, models.UpdateWebhookInputSchema);
    await verify('updateInboxDraft', flows.updateInboxDraft, models.UpdateInboxDraftInputSchema);
    await verify('sendBatchEmails', flows.sendBatchEmails, models.SendBatchEmailsInputSchema);
    await verify('updateEvent', flows.updateEvent, models.UpdateEventInputSchema);
    await verify('updateScheduledEmail', flows.updateScheduledEmail, models.UpdateScheduledEmailInputSchema);
    await verify(
      'updateContactProperty',
      flows.updateContactProperty,
      models.UpdateContactPropertyInputSchema,
    );
    await verify('updateContactTopics', flows.updateContactTopics, models.UpdateContactTopicsInputSchema);
    await verify('updateTemplate', flows.updateTemplate, models.UpdateTemplateInputSchema);
    await verify('updateAutomation', flows.updateAutomation, models.UpdateAutomationInputSchema);
    await verify(
      'batchRemoveSuppressions',
      flows.batchRemoveSuppressions,
      models.BatchRemoveSuppressionsInputSchema,
    );
    await verify(
      'replyInboxThreadEmail',
      flows.replyInboxThreadEmail,
      models.ReplyInboxThreadEmailInputSchema,
    );
    await verify(
      'forwardInboxThreadEmail',
      flows.forwardInboxThreadEmail,
      models.ForwardInboxThreadEmailInputSchema,
    );
    await verify('createInboxDraft', flows.createInboxDraft, models.CreateInboxDraftInputSchema);
    await verify('sendInboxDraft', flows.sendInboxDraft, models.SendInboxDraftInputSchema);
    await verify('duplicateAutomation', flows.duplicateAutomation, models.DuplicateAutomationInputSchema);
    await verify('duplicateBroadcast', flows.duplicateBroadcast, models.DuplicateBroadcastInputSchema);
    await verify('duplicateTemplate', flows.duplicateTemplate, models.DuplicateTemplateInputSchema);
    await verify('replayWebhookEvent', flows.replayWebhookEvent, models.ReplayWebhookEventInputSchema);
    await verify('sendEvent', flows.sendEvent, models.SendEventInputSchema);
    await verify('createContact', flows.createContact, models.CreateContactInputSchema.pick({ email: true }));
    await verify('createInbox', flows.createInbox, models.CreateInboxInputSchema);
    await verify('createSuppression', flows.createSuppression, models.CreateSuppressionInputSchema);
    await verify(
      'batchAddSuppressions',
      flows.batchAddSuppressions,
      models.BatchAddSuppressionsInputSchema,
    );
    await verify('sendBroadcast', flows.sendBroadcast, models.SendBroadcastInputSchema);
    await verify('createDomain', flows.createDomain, models.CreateDomainInputSchema);
    await verify('createDomainClaim', flows.createDomainClaim, models.CreateDomainClaimInputSchema);
    await verify('createInboxLabel', flows.createInboxLabel, models.CreateInboxLabelInputSchema);
    await verify('createSegment', flows.createSegment, models.CreateSegmentInputSchema);
    await verify('createTopic', flows.createTopic, models.CreateTopicInputSchema);
    await verify(
      'createContactProperty',
      flows.createContactProperty,
      models.CreateContactPropertyInputSchema,
    );
    await verify('createWebhook', flows.createWebhook, models.CreateWebhookInputSchema);
    await verify('createEvent', flows.createEvent, models.CreateEventInputSchema);
    await verify('getLog', flows.getLog, models.GetLogInputSchema);
    await verify(
      'listWebhookEventAttempts',
      flows.listWebhookEventAttempts,
      models.ListWebhookEventAttemptsInputSchema,
    );
    await verify('getInbox', flows.getInbox, models.GetInboxInputSchema);
    await verify('listInboxes', flows.listInboxes, models.ListInboxesInputSchema);
    await verify('getEmail', flows.getEmail, models.GetEmailInputSchema);
    await verify('listEmails', flows.listEmails, models.ListEmailsInputSchema);
    await verify('getTopic', flows.getTopic, models.GetTopicInputSchema);
    await verify('listTopics', flows.listTopics, models.ListTopicsInputSchema);
    await verify('getSegment', flows.getSegment, models.GetSegmentInputSchema);
    await verify('listSegments', flows.listSegments, models.ListSegmentsInputSchema);
    await verify('listSegmentContacts', flows.listSegmentContacts, models.ListSegmentContactsInputSchema);
    await verify('listContactSegments', flows.listContactSegments, models.ListContactSegmentsInputSchema);
    await verify('getContactTopics', flows.getContactTopics, models.GetContactTopicsInputSchema);
    await verify('getBroadcast', flows.getBroadcast, models.GetBroadcastInputSchema);
    await verify('listBroadcasts', flows.listBroadcasts, models.ListBroadcastsInputSchema);
    await verify('getContact', flows.getContact, models.GetContactInputSchema);
    await verify('listContacts', flows.listContacts, models.ListContactsInputSchema);
    await verify('getDomain', flows.getDomain, models.GetDomainInputSchema);
    await verify('listDomains', flows.listDomains, models.ListDomainsInputSchema);
    await verify('getTemplate', flows.getTemplate, models.GetTemplateInputSchema);
    await verify('listTemplates', flows.listTemplates, models.ListTemplatesInputSchema);
    await verify('listSuppressions', flows.listSuppressions, models.ListSuppressionsInputSchema);
    await verify('getSuppression', flows.getSuppression, models.GetSuppressionInputSchema);
    await verify('getWebhook', flows.getWebhook, models.GetWebhookInputSchema);
    await verify('listWebhooks', flows.listWebhooks, models.ListWebhooksInputSchema);
    await verify('listWebhookEvents', flows.listWebhookEvents, models.ListWebhookEventsInputSchema);
    await verify('getWebhookEvent', flows.getWebhookEvent, models.GetWebhookEventInputSchema);
    await verify('getAutomation', flows.getAutomation, models.GetAutomationInputSchema);
    await verify('listAutomations', flows.listAutomations, models.ListAutomationsInputSchema);
    await verify('listAutomationRuns', flows.listAutomationRuns, models.ListAutomationRunsInputSchema);
    await verify('getAutomationRun', flows.getAutomationRun, models.GetAutomationRunInputSchema);
    await verify('getInboxAgent', flows.getInboxAgent, models.GetInboxAgentInputSchema);
    await verify('listInboxLabels', flows.listInboxLabels, models.ListInboxLabelsInputSchema);
    await verify('getInboxThread', flows.getInboxThread, models.GetInboxThreadInputSchema);
    await verify('getDomainClaim', flows.getDomainClaim, models.GetDomainClaimInputSchema);
    expect(attempts).toEqual(new Map([...replies.keys()].map((k) => [k, 2])));
    async function verifyPaginatedRecovery<I>(
      op: string,
      flow: Flow<I>,
      schema: { parse(value: unknown): I },
    ): Promise<void> {
      const recovery = rows.find((row) => row.name === op + '-restart-paginated-lookup')!;
      recordedExchanges = [...recovery.exchanges];
      cases.set(op, recovery);
      await verify(op, flow, schema);
      expect(recordedExchanges).toEqual([]);
    }
    await verifyPaginatedRecovery(
      'createSegment',
      flows.createSegment,
      models.CreateSegmentInputSchema,
    );
    await verifyPaginatedRecovery('createEvent', flows.createEvent, models.CreateEventInputSchema);
    await verifyPaginatedRecovery(
      'createWebhook',
      flows.createWebhook,
      models.CreateWebhookInputSchema,
    );
    recordedExchanges = undefined;
    replies.set(
      key('POST', '/broadcasts/recovery-broadcast/send', []),
      '{"id":"recovery-broadcast"}',
    );
    replies.set(
      key('GET', '/broadcasts/recovery-broadcast', []),
      '{"id":"recovery-broadcast","status":"draft"}',
    );
    const recoveredId = 'resend-readback-' + randomUUID();
    await client.startFlow(flows.sendBroadcast, recoveredId, { id: 'recovery-broadcast' });
    const recovered = await client.waitForFlow(recoveredId, 30000);
    expect(recovered.status).toBe('completed');
    expect(recovered.singleOutput(models.exactIntegerJSONCodec<unknown>())).toEqual({ id: 'recovery-broadcast' });
    expect(recoveryRequests).toEqual(['POST', 'GET', 'GET', 'POST']);
    replies.set(unknownTemplate, '{}');
    const flowId = 'resend-unknown-template-' + randomUUID();
    await client.startFlow(flows.duplicateTemplate, flowId, { id: 'unconfirmed' });
    const failed = await client.waitForFlow(flowId, 30_000);
    expect(failed.status).toBe('failed');
    expect(failed.errorMessage).toMatch(/uncertain/i);
    expect(attempts.get(unknownTemplate)).toBe(3);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 240_000);
