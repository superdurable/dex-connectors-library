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
    const independentChecks: (() => Promise<void>)[] = [];
    function check<I>(operation: string, flow: Flow<I>, schema: { parse(value: unknown): I }): void {
      independentChecks.push(() => verify(operation, flow, schema));
    }
    check('listEmailAttachments', flows.listEmailAttachments, models.ListEmailAttachmentsInputSchema);
    check('getEmailAttachment', flows.getEmailAttachment, models.GetEmailAttachmentInputSchema);
    check('listReceivedEmails', flows.listReceivedEmails, models.ListReceivedEmailsInputSchema);
    check('getReceivedEmail', flows.getReceivedEmail, models.GetReceivedEmailInputSchema);
    check(
      'listReceivedEmailAttachments',
      flows.listReceivedEmailAttachments,
      models.ListReceivedEmailAttachmentsInputSchema,
    );
    check(
      'getReceivedEmailAttachment',
      flows.getReceivedEmailAttachment,
      models.GetReceivedEmailAttachmentInputSchema,
    );
    check('listContactImports', flows.listContactImports, models.ListContactImportsInputSchema);
    check('getContactImport', flows.getContactImport, models.GetContactImportInputSchema);
    check(
      'listBroadcastClickedLinks',
      flows.listBroadcastClickedLinks,
      models.ListBroadcastClickedLinksInputSchema,
    );
    check('listLogs', flows.listLogs, models.ListLogsInputSchema);
    check('listInboxThreads', flows.listInboxThreads, models.ListInboxThreadsInputSchema);
    check('searchInboxThreads', flows.searchInboxThreads, models.SearchInboxThreadsInputSchema);
    check(
      'listInboxThreadEmails',
      flows.listInboxThreadEmails,
      models.ListInboxThreadEmailsInputSchema,
    );
    check('getInboxThreadEmail', flows.getInboxThreadEmail, models.GetInboxThreadEmailInputSchema);
    check('listInboxDrafts', flows.listInboxDrafts, models.ListInboxDraftsInputSchema);
    check('getInboxDraft', flows.getInboxDraft, models.GetInboxDraftInputSchema);
    check(
      'listBroadcastRecipients',
      flows.listBroadcastRecipients,
      models.ListBroadcastRecipientsInputSchema,
    );
    check('getContactProperty', flows.getContactProperty, models.GetContactPropertyInputSchema);
    check(
      'listContactProperties',
      flows.listContactProperties,
      models.ListContactPropertiesInputSchema,
    );
    check('getEvent', flows.getEvent, models.GetEventInputSchema);
    check('listEvents', flows.listEvents, models.ListEventsInputSchema);
    check('getUsage', flows.getUsage, models.GetUsageInputSchema);
    check('getEmailMetrics', flows.getEmailMetrics, models.GetEmailMetricsInputSchema);
    check('deleteContact', flows.deleteContact, models.DeleteContactInputSchema);
    check('deleteDomain', flows.deleteDomain, models.DeleteDomainInputSchema);
    check('deleteTopic', flows.deleteTopic, models.DeleteTopicInputSchema);
    check('deleteSegment', flows.deleteSegment, models.DeleteSegmentInputSchema);
    check(
      'deleteContactProperty',
      flows.deleteContactProperty,
      models.DeleteContactPropertyInputSchema,
    );
    check('deleteBroadcast', flows.deleteBroadcast, models.DeleteBroadcastInputSchema);
    check('deleteTemplate', flows.deleteTemplate, models.DeleteTemplateInputSchema);
    check('deleteSuppression', flows.deleteSuppression, models.DeleteSuppressionInputSchema);
    check('deleteWebhook', flows.deleteWebhook, models.DeleteWebhookInputSchema);
    check('deleteEvent', flows.deleteEvent, models.DeleteEventInputSchema);
    check('deleteAutomation', flows.deleteAutomation, models.DeleteAutomationInputSchema);
    check('deleteInbox', flows.deleteInbox, models.DeleteInboxInputSchema);
    check('deleteInboxLabel', flows.deleteInboxLabel, models.DeleteInboxLabelInputSchema);
    check('deleteInboxThread', flows.deleteInboxThread, models.DeleteInboxThreadInputSchema);
    check('deleteInboxDraft', flows.deleteInboxDraft, models.DeleteInboxDraftInputSchema);
    check('stopAutomation', flows.stopAutomation, models.StopAutomationInputSchema);
    check('publishTemplate', flows.publishTemplate, models.PublishTemplateInputSchema);
    check('cancelBroadcast', flows.cancelBroadcast, models.CancelBroadcastInputSchema);
    check('verifyDomain', flows.verifyDomain, models.VerifyDomainInputSchema);
    check('cancelScheduledEmail', flows.cancelScheduledEmail, models.CancelScheduledEmailInputSchema);
    check('verifyDomainClaim', flows.verifyDomainClaim, models.VerifyDomainClaimInputSchema);
    check('addContactToSegment', flows.addContactToSegment, models.ContactSegmentInputSchema);
    check(
      'removeContactFromSegment',
      flows.removeContactFromSegment,
      models.ContactSegmentInputSchema,
    );
    check('updateContact', flows.updateContact, models.UpdateContactInputSchema);
    check('updateDomain', flows.updateDomain, models.UpdateDomainInputSchema);
    check('updateSegment', flows.updateSegment, models.UpdateSegmentInputSchema);
    check('updateTopic', flows.updateTopic, models.UpdateTopicInputSchema);
    check('updateInboxLabel', flows.updateInboxLabel, models.UpdateInboxLabelInputSchema);
    check('updateInbox', flows.updateInbox, models.UpdateInboxInputSchema);
    check('updateInboxThread', flows.updateInboxThread, models.UpdateInboxThreadInputSchema);
    check(
      'addInboxThreadLabels',
      flows.addInboxThreadLabels,
      models.ChangeInboxThreadLabelsInputSchema,
    );
    check(
      'setInboxThreadLabels',
      flows.setInboxThreadLabels,
      models.ChangeInboxThreadLabelsInputSchema,
    );
    check(
      'removeInboxThreadLabel',
      flows.removeInboxThreadLabel,
      models.RemoveInboxThreadLabelInputSchema,
    );
    check('updateInboxAgent', flows.updateInboxAgent, models.UpdateInboxAgentInputSchema);
    check('updateBroadcast', flows.updateBroadcast, models.UpdateBroadcastInputSchema);
    check('updateWebhook', flows.updateWebhook, models.UpdateWebhookInputSchema);
    check('updateInboxDraft', flows.updateInboxDraft, models.UpdateInboxDraftInputSchema);
    check('sendBatchEmails', flows.sendBatchEmails, models.SendBatchEmailsInputSchema);
    check('updateEvent', flows.updateEvent, models.UpdateEventInputSchema);
    check('updateScheduledEmail', flows.updateScheduledEmail, models.UpdateScheduledEmailInputSchema);
    check(
      'updateContactProperty',
      flows.updateContactProperty,
      models.UpdateContactPropertyInputSchema,
    );
    check('updateContactTopics', flows.updateContactTopics, models.UpdateContactTopicsInputSchema);
    check('updateTemplate', flows.updateTemplate, models.UpdateTemplateInputSchema);
    check('updateAutomation', flows.updateAutomation, models.UpdateAutomationInputSchema);
    check(
      'batchRemoveSuppressions',
      flows.batchRemoveSuppressions,
      models.BatchRemoveSuppressionsInputSchema,
    );
    check(
      'replyInboxThreadEmail',
      flows.replyInboxThreadEmail,
      models.ReplyInboxThreadEmailInputSchema,
    );
    check(
      'forwardInboxThreadEmail',
      flows.forwardInboxThreadEmail,
      models.ForwardInboxThreadEmailInputSchema,
    );
    check('createInboxDraft', flows.createInboxDraft, models.CreateInboxDraftInputSchema);
    check('sendInboxDraft', flows.sendInboxDraft, models.SendInboxDraftInputSchema);
    check('duplicateAutomation', flows.duplicateAutomation, models.DuplicateAutomationInputSchema);
    check('duplicateBroadcast', flows.duplicateBroadcast, models.DuplicateBroadcastInputSchema);
    check('duplicateTemplate', flows.duplicateTemplate, models.DuplicateTemplateInputSchema);
    check('replayWebhookEvent', flows.replayWebhookEvent, models.ReplayWebhookEventInputSchema);
    check('sendEvent', flows.sendEvent, models.SendEventInputSchema);
    check('createContact', flows.createContact, models.CreateContactInputSchema.pick({ email: true }));
    check('createInbox', flows.createInbox, models.CreateInboxInputSchema);
    check('createSuppression', flows.createSuppression, models.CreateSuppressionInputSchema);
    check(
      'batchAddSuppressions',
      flows.batchAddSuppressions,
      models.BatchAddSuppressionsInputSchema,
    );
    check('sendBroadcast', flows.sendBroadcast, models.SendBroadcastInputSchema);
    check('createDomain', flows.createDomain, models.CreateDomainInputSchema);
    check('createDomainClaim', flows.createDomainClaim, models.CreateDomainClaimInputSchema);
    check('createInboxLabel', flows.createInboxLabel, models.CreateInboxLabelInputSchema);
    check('createSegment', flows.createSegment, models.CreateSegmentInputSchema);
    check('createTopic', flows.createTopic, models.CreateTopicInputSchema);
    check(
      'createContactProperty',
      flows.createContactProperty,
      models.CreateContactPropertyInputSchema,
    );
    check('createWebhook', flows.createWebhook, models.CreateWebhookInputSchema);
    check('createEvent', flows.createEvent, models.CreateEventInputSchema);
    check('createBroadcast', flows.createBroadcast, models.CreateBroadcastInputSchema);
    check('createTemplate', flows.createTemplate, models.CreateTemplateInputSchema);
    check('createAutomation', flows.createAutomation, models.CreateAutomationInputSchema);
    check('getLog', flows.getLog, models.GetLogInputSchema);
    check(
      'listWebhookEventAttempts',
      flows.listWebhookEventAttempts,
      models.ListWebhookEventAttemptsInputSchema,
    );
    check('getInbox', flows.getInbox, models.GetInboxInputSchema);
    check('listInboxes', flows.listInboxes, models.ListInboxesInputSchema);
    check('getEmail', flows.getEmail, models.GetEmailInputSchema);
    check('listEmails', flows.listEmails, models.ListEmailsInputSchema);
    check('getTopic', flows.getTopic, models.GetTopicInputSchema);
    check('listTopics', flows.listTopics, models.ListTopicsInputSchema);
    check('getSegment', flows.getSegment, models.GetSegmentInputSchema);
    check('listSegments', flows.listSegments, models.ListSegmentsInputSchema);
    check('listSegmentContacts', flows.listSegmentContacts, models.ListSegmentContactsInputSchema);
    check('listContactSegments', flows.listContactSegments, models.ListContactSegmentsInputSchema);
    check('getContactTopics', flows.getContactTopics, models.GetContactTopicsInputSchema);
    check('getBroadcast', flows.getBroadcast, models.GetBroadcastInputSchema);
    check('listBroadcasts', flows.listBroadcasts, models.ListBroadcastsInputSchema);
    check('getContact', flows.getContact, models.GetContactInputSchema);
    check('listContacts', flows.listContacts, models.ListContactsInputSchema);
    check('getDomain', flows.getDomain, models.GetDomainInputSchema);
    check('listDomains', flows.listDomains, models.ListDomainsInputSchema);
    check('getTemplate', flows.getTemplate, models.GetTemplateInputSchema);
    check('listTemplates', flows.listTemplates, models.ListTemplatesInputSchema);
    check('listSuppressions', flows.listSuppressions, models.ListSuppressionsInputSchema);
    check('getSuppression', flows.getSuppression, models.GetSuppressionInputSchema);
    check('getWebhook', flows.getWebhook, models.GetWebhookInputSchema);
    check('listWebhooks', flows.listWebhooks, models.ListWebhooksInputSchema);
    check('listWebhookEvents', flows.listWebhookEvents, models.ListWebhookEventsInputSchema);
    check('getWebhookEvent', flows.getWebhookEvent, models.GetWebhookEventInputSchema);
    check('getAutomation', flows.getAutomation, models.GetAutomationInputSchema);
    check('listAutomations', flows.listAutomations, models.ListAutomationsInputSchema);
    check('listAutomationRuns', flows.listAutomationRuns, models.ListAutomationRunsInputSchema);
    check('getAutomationRun', flows.getAutomationRun, models.GetAutomationRunInputSchema);
    check('getInboxAgent', flows.getInboxAgent, models.GetInboxAgentInputSchema);
    check('listInboxLabels', flows.listInboxLabels, models.ListInboxLabelsInputSchema);
    check('getInboxThread', flows.getInboxThread, models.GetInboxThreadInputSchema);
    check('getDomainClaim', flows.getDomainClaim, models.GetDomainClaimInputSchema);
    for (let offset = 0; offset < independentChecks.length; offset += 6) {
      await Promise.all(independentChecks.slice(offset, offset + 6).map(run => run()));
    }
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
    await verifyPaginatedRecovery(
      'createBroadcast',
      flows.createBroadcast,
      models.CreateBroadcastInputSchema,
    );
    await verifyPaginatedRecovery(
      'createTemplate',
      flows.createTemplate,
      models.CreateTemplateInputSchema,
    );
    await verifyPaginatedRecovery(
      'createAutomation',
      flows.createAutomation,
      models.CreateAutomationInputSchema,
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
