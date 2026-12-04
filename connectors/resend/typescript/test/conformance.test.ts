// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { CreateEventInputSchema, UpdateEventInputSchema } from '../src/event-schema.js';
import {
  createContactInputWithDefaults,
  CreateAutomationInputSchema,
  UpdateAutomationInputSchema,
  UpdateContactTopicsInputSchema,
} from '../src/index.js';
import * as models from '../src/generated/models.js';
import { expect, it } from 'vitest';
import {
  RetryError,
  runMutation,
  SecretString,
  type Call,
  type Mutation,
} from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import {
  answerRecordedRequest,
  ExchangeRecorder,
  invokeProductionMutation,
  loadScenarios,
  replay,
  scenarioCall,
  type Scenario,
  type HeartbeatContext,
} from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { ResendClient } from '../src/client.js';
import { GetEmailInputSchema, SendEmailInputSchema, type SendEmailInput } from '../src/generated/models.js';

const manifest = JSON.parse(readFileSync(new URL('../dex-connector.json', import.meta.url), 'utf8')) as {
  factories: { operationId: string }[];
};
const declared = new Set(manifest.factories.map((factory) => factory.operationId));
const scenarios = loadScenarios(
  new URL('../../../../conformance/connectors/resend/scenarios.json', import.meta.url),
  {
    exactIntegerInputs: (operation) =>
      ['updateAutomation', 'updateTemplate', 'createTemplate', 'createAutomation'].includes(
        operation,
      ),
  },
).filter((scenario) => declared.has(scenario.operation));
it('replays every declared factory', () =>
  expect(new Set(scenarios.map((scenario) => scenario.operation))).toEqual(declared));
const noProgress = {
  reportProgress() {},
  writeText() {},
  hasProgressStream: () => false,
  hasTextStream: () => false,
};

it.each(scenarios)('matches Go conformance: $name', (scenario) => replay(scenario, invokeResend));

it('detects a one-unit change to a Go-recorded integer outside the JavaScript safe range', async () => {
  const scenario = scenarios.find((row) => row.name === 'getLog-null-user-agent');
  if (!scenario) throw new Error('missing maximum status recording');
  const adjacent = models.parseJSONNumberTokens('9223372036854775806');
  await expect(
    replay(structuredClone(scenario), async (row, recorder, context) => {
      const attempt = await invokeResend(row, recorder, context);
      if (attempt.kind !== 'branch') throw new Error('expected the recorded branch');
      return { ...attempt, value: { ...attempt.value, response_status: adjacent } };
    }),
  ).rejects.toThrow(/attempt output .* differs from/);
});

async function invokeResend(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) =>
    answerRecordedRequest(recorder, request, (before) => new ProviderTransportError(before));
  const client = new ResendClient(
    { baseUrl: 'http://127.0.0.1', maxResponseBytes: scenario.name.endsWith('-smallLimit') ? 16 : 0 },
    {
      resolve: async () => ({ apiKey: new SecretString('test-secret-token') }),
    },
    { send: sender },
  );
  const call = scenarioCall(
    scenario,
    { provider: 'resend', name: 'resend' },
    'resend',
    context,
    noProgress,
  ) as Call;
  if (scenario.operation === 'sendBatchEmails') {
    const operation = client.sendBatchEmails();
    return invokeProductionMutation(
      operation,
      scenario.idempotencyKey!,
      (recording) =>
        runMutation(
          recording as Mutation<models.SendBatchEmailsInput, models.SentEmailPage>,
          call,
          models.SendBatchEmailsInputSchema.parse(scenario.input),
        ),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'sendEmail') {
    const operation = client.sendEmail() as Mutation<SendEmailInput, { id: string }>;
    return invokeProductionMutation(
      operation,
      scenario.idempotencyKey!,
      (recording) =>
        runMutation(
          recording as Mutation<SendEmailInput, { id: string }>,
          call,
          SendEmailInputSchema.parse(scenario.input),
        ),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'getEmail')
    return client.getEmail().invoke(call, GetEmailInputSchema.parse(scenario.input));
  if (scenario.operation === 'listEmails')
    return client.listEmails().invoke(call, models.ListEmailsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getTopic')
    return client.getTopic().invoke(call, models.GetTopicInputSchema.parse(scenario.input));
  if (scenario.operation === 'listTopics')
    return client.listTopics().invoke(call, models.ListTopicsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getSegment')
    return client.getSegment().invoke(call, models.GetSegmentInputSchema.parse(scenario.input));
  if (scenario.operation === 'listSegments')
    return client.listSegments().invoke(call, models.ListSegmentsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listSegmentContacts')
    return client
      .listSegmentContacts()
      .invoke(call, models.ListSegmentContactsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContactSegments')
    return client
      .listContactSegments()
      .invoke(call, models.ListContactSegmentsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getContactTopics')
    return client.getContactTopics().invoke(call, models.GetContactTopicsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getBroadcast')
    return client.getBroadcast().invoke(call, models.GetBroadcastInputSchema.parse(scenario.input));
  if (scenario.operation === 'listBroadcasts')
    return client.listBroadcasts().invoke(call, models.ListBroadcastsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getContact')
    return client.getContact().invoke(call, models.GetContactInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContacts')
    return client.listContacts().invoke(call, models.ListContactsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getDomain')
    return client.getDomain().invoke(call, models.GetDomainInputSchema.parse(scenario.input));
  if (scenario.operation === 'listDomains')
    return client.listDomains().invoke(call, models.ListDomainsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getTemplate')
    return client.getTemplate().invoke(call, models.GetTemplateInputSchema.parse(scenario.input));
  if (scenario.operation === 'listTemplates')
    return client.listTemplates().invoke(call, models.ListTemplatesInputSchema.parse(scenario.input));
  if (scenario.operation === 'listSuppressions')
    return client.listSuppressions().invoke(call, models.ListSuppressionsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getSuppression')
    return client.getSuppression().invoke(call, models.GetSuppressionInputSchema.parse(scenario.input));
  if (scenario.operation === 'getWebhook')
    return client.getWebhook().invoke(call, models.GetWebhookInputSchema.parse(scenario.input));
  if (scenario.operation === 'listWebhooks')
    return client.listWebhooks().invoke(call, models.ListWebhooksInputSchema.parse(scenario.input));
  if (scenario.operation === 'listWebhookEvents')
    return client.listWebhookEvents().invoke(call, models.ListWebhookEventsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getWebhookEvent')
    return client.getWebhookEvent().invoke(call, models.GetWebhookEventInputSchema.parse(scenario.input));
  if (scenario.operation === 'getAutomation')
    return client.getAutomation().invoke(call, models.GetAutomationInputSchema.parse(scenario.input));
  if (scenario.operation === 'listAutomations')
    return client.listAutomations().invoke(call, models.ListAutomationsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listAutomationRuns')
    return client
      .listAutomationRuns()
      .invoke(call, models.ListAutomationRunsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getAutomationRun')
    return client.getAutomationRun().invoke(call, models.GetAutomationRunInputSchema.parse(scenario.input));
  if (scenario.operation === 'getInboxAgent')
    return client.getInboxAgent().invoke(call, models.GetInboxAgentInputSchema.parse(scenario.input));
  if (scenario.operation === 'listInboxLabels')
    return client.listInboxLabels().invoke(call, models.ListInboxLabelsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getInboxThread')
    return client.getInboxThread().invoke(call, models.GetInboxThreadInputSchema.parse(scenario.input));
  if (scenario.operation === 'getDomainClaim')
    return client.getDomainClaim().invoke(call, models.GetDomainClaimInputSchema.parse(scenario.input));
  if (scenario.operation === 'listEmailAttachments')
    return client
      .listEmailAttachments()
      .invoke(call, models.ListEmailAttachmentsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getEmailAttachment')
    return client
      .getEmailAttachment()
      .invoke(call, models.GetEmailAttachmentInputSchema.parse(scenario.input));
  if (scenario.operation === 'listReceivedEmails')
    return client
      .listReceivedEmails()
      .invoke(call, models.ListReceivedEmailsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getReceivedEmail')
    return client.getReceivedEmail().invoke(call, models.GetReceivedEmailInputSchema.parse(scenario.input));
  if (scenario.operation === 'listReceivedEmailAttachments')
    return client
      .listReceivedEmailAttachments()
      .invoke(call, models.ListReceivedEmailAttachmentsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getReceivedEmailAttachment')
    return client
      .getReceivedEmailAttachment()
      .invoke(call, models.GetReceivedEmailAttachmentInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContactImports')
    return client
      .listContactImports()
      .invoke(call, models.ListContactImportsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getContactImport')
    return client.getContactImport().invoke(call, models.GetContactImportInputSchema.parse(scenario.input));
  if (scenario.operation === 'listBroadcastClickedLinks')
    return client
      .listBroadcastClickedLinks()
      .invoke(call, models.ListBroadcastClickedLinksInputSchema.parse(scenario.input));
  if (scenario.operation === 'listLogs')
    return client.listLogs().invoke(call, models.ListLogsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listInboxThreads')
    return client.listInboxThreads().invoke(call, models.ListInboxThreadsInputSchema.parse(scenario.input));
  if (scenario.operation === 'searchInboxThreads')
    return client
      .searchInboxThreads()
      .invoke(call, models.SearchInboxThreadsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listInboxThreadEmails')
    return client
      .listInboxThreadEmails()
      .invoke(call, models.ListInboxThreadEmailsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getInboxThreadEmail')
    return client
      .getInboxThreadEmail()
      .invoke(call, models.GetInboxThreadEmailInputSchema.parse(scenario.input));
  if (scenario.operation === 'listInboxDrafts')
    return client.listInboxDrafts().invoke(call, models.ListInboxDraftsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getInboxDraft')
    return client.getInboxDraft().invoke(call, models.GetInboxDraftInputSchema.parse(scenario.input));
  if (scenario.operation === 'listBroadcastRecipients')
    return client
      .listBroadcastRecipients()
      .invoke(call, models.ListBroadcastRecipientsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getContactProperty')
    return client
      .getContactProperty()
      .invoke(call, models.GetContactPropertyInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContactProperties')
    return client
      .listContactProperties()
      .invoke(call, models.ListContactPropertiesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getEvent')
    return client.getEvent().invoke(call, models.GetEventInputSchema.parse(scenario.input));
  if (scenario.operation === 'listEvents')
    return client.listEvents().invoke(call, models.ListEventsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getUsage')
    return client.getUsage().invoke(call, models.GetUsageInputSchema.parse(scenario.input));
  if (scenario.operation === 'getEmailMetrics')
    return client.getEmailMetrics().invoke(call, models.GetEmailMetricsInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteContact')
    return client.deleteContact().invoke(call, models.DeleteContactInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteDomain')
    return client.deleteDomain().invoke(call, models.DeleteDomainInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteTopic')
    return client.deleteTopic().invoke(call, models.DeleteTopicInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteSegment')
    return client.deleteSegment().invoke(call, models.DeleteSegmentInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteContactProperty')
    return client
      .deleteContactProperty()
      .invoke(call, models.DeleteContactPropertyInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteBroadcast')
    return client.deleteBroadcast().invoke(call, models.DeleteBroadcastInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteTemplate')
    return client.deleteTemplate().invoke(call, models.DeleteTemplateInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteSuppression')
    return client.deleteSuppression().invoke(call, models.DeleteSuppressionInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteWebhook')
    return client.deleteWebhook().invoke(call, models.DeleteWebhookInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteEvent')
    return client.deleteEvent().invoke(call, models.DeleteEventInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteAutomation')
    return client.deleteAutomation().invoke(call, models.DeleteAutomationInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteInbox')
    return client.deleteInbox().invoke(call, models.DeleteInboxInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteInboxLabel')
    return client.deleteInboxLabel().invoke(call, models.DeleteInboxLabelInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteInboxThread')
    return client.deleteInboxThread().invoke(call, models.DeleteInboxThreadInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteInboxDraft')
    return client.deleteInboxDraft().invoke(call, models.DeleteInboxDraftInputSchema.parse(scenario.input));
  if (scenario.operation === 'stopAutomation')
    return client.stopAutomation().invoke(call, models.StopAutomationInputSchema.parse(scenario.input));
  if (scenario.operation === 'publishTemplate')
    return client.publishTemplate().invoke(call, models.PublishTemplateInputSchema.parse(scenario.input));
  if (scenario.operation === 'cancelBroadcast')
    return client.cancelBroadcast().invoke(call, models.CancelBroadcastInputSchema.parse(scenario.input));
  if (scenario.operation === 'verifyDomain')
    return client.verifyDomain().invoke(call, models.VerifyDomainInputSchema.parse(scenario.input));
  if (scenario.operation === 'cancelScheduledEmail')
    return client
      .cancelScheduledEmail()
      .invoke(call, models.CancelScheduledEmailInputSchema.parse(scenario.input));
  if (scenario.operation === 'verifyDomainClaim')
    return client.verifyDomainClaim().invoke(call, models.VerifyDomainClaimInputSchema.parse(scenario.input));
  if (scenario.operation === 'addContactToSegment')
    return client.addContactToSegment().invoke(call, models.ContactSegmentInputSchema.parse(scenario.input));
  if (scenario.operation === 'removeContactFromSegment')
    return client
      .removeContactFromSegment()
      .invoke(call, models.ContactSegmentInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateContact')
    return client.updateContact().invoke(call, models.UpdateContactInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateDomain')
    return client.updateDomain().invoke(call, models.UpdateDomainInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateSegment')
    return client.updateSegment().invoke(call, models.UpdateSegmentInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateTopic')
    return client.updateTopic().invoke(call, models.UpdateTopicInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateInboxLabel')
    return client.updateInboxLabel().invoke(call, models.UpdateInboxLabelInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateInbox')
    return client.updateInbox().invoke(call, models.UpdateInboxInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateInboxThread')
    return client.updateInboxThread().invoke(call, models.UpdateInboxThreadInputSchema.parse(scenario.input));
  if (scenario.operation === 'addInboxThreadLabels')
    return client
      .addInboxThreadLabels()
      .invoke(call, models.ChangeInboxThreadLabelsInputSchema.parse(scenario.input));
  if (scenario.operation === 'setInboxThreadLabels')
    return client
      .setInboxThreadLabels()
      .invoke(call, models.ChangeInboxThreadLabelsInputSchema.parse(scenario.input));
  if (scenario.operation === 'removeInboxThreadLabel')
    return client
      .removeInboxThreadLabel()
      .invoke(call, models.RemoveInboxThreadLabelInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateInboxAgent')
    return client.updateInboxAgent().invoke(call, models.UpdateInboxAgentInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateBroadcast')
    return client.updateBroadcast().invoke(call, models.UpdateBroadcastInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateWebhook')
    return client.updateWebhook().invoke(call, models.UpdateWebhookInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateInboxDraft')
    return client.updateInboxDraft().invoke(call, models.UpdateInboxDraftInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateEvent')
    return client.updateEvent().invoke(call, UpdateEventInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateScheduledEmail')
    return client
      .updateScheduledEmail()
      .invoke(call, models.UpdateScheduledEmailInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateContactProperty')
    return client
      .updateContactProperty()
      .invoke(call, models.UpdateContactPropertyInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateContactTopics')
    return client.updateContactTopics().invoke(call, UpdateContactTopicsInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateTemplate')
    return client.updateTemplate().invoke(call, models.UpdateTemplateInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateAutomation')
    return client.updateAutomation().invoke(call, UpdateAutomationInputSchema.parse(scenario.input));
  if (scenario.operation === 'batchRemoveSuppressions')
    return client
      .batchRemoveSuppressions()
      .invoke(call, models.BatchRemoveSuppressionsInputSchema.parse(scenario.input));
  if (scenario.operation === 'replyInboxThreadEmail')
    return replayMutation(
      client.replyInboxThreadEmail(),
      call,
      models.ReplyInboxThreadEmailInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'forwardInboxThreadEmail')
    return replayMutation(
      client.forwardInboxThreadEmail(),
      call,
      models.ForwardInboxThreadEmailInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'createInboxDraft')
    return replayMutation(
      client.createInboxDraft(),
      call,
      models.CreateInboxDraftInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'sendInboxDraft')
    return replayMutation(
      client.sendInboxDraft(),
      call,
      models.SendInboxDraftInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'duplicateAutomation')
    return replayMutation(
      client.duplicateAutomation(),
      call,
      models.DuplicateAutomationInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'duplicateBroadcast')
    return replayMutation(
      client.duplicateBroadcast(),
      call,
      models.DuplicateBroadcastInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'duplicateTemplate')
    return replayMutation(
      client.duplicateTemplate(),
      call,
      models.DuplicateTemplateInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'replayWebhookEvent')
    return replayMutation(
      client.replayWebhookEvent(),
      call,
      models.ReplayWebhookEventInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'sendEvent')
    return replayMutation(
      client.sendEvent(),
      call,
      models.SendEventInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'createContact')
    return replayMutation(
      client.createContact(),
      call,
      createContactInputWithDefaults(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'createInbox')
    return replayMutation(
      client.createInbox(),
      call,
      models.CreateInboxInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'createSuppression')
    return replayMutation(
      client.createSuppression(),
      call,
      models.CreateSuppressionInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'batchAddSuppressions')
    return replayMutation(
      client.batchAddSuppressions(),
      call,
      models.BatchAddSuppressionsInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'sendBroadcast')
    return replayMutation(
      client.sendBroadcast(),
      call,
      models.SendBroadcastInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'createDomain')
    return replayMutation(
      client.createDomain(),
      call,
      models.CreateDomainInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'createDomainClaim')
    return replayMutation(
      client.createDomainClaim(),
      call,
      models.CreateDomainClaimInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'createInboxLabel')
    return replayMutation(
      client.createInboxLabel(),
      call,
      models.CreateInboxLabelInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'createSegment')
    return replayMutation(
      client.createSegment(),
      call,
      models.CreateSegmentInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'createTopic')
    return replayMutation(
      client.createTopic(),
      call,
      models.CreateTopicInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'createContactProperty')
    return replayMutation(
      client.createContactProperty(),
      call,
      models.CreateContactPropertyInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'createWebhook')
    return replayMutation(
      client.createWebhook(),
      call,
      models.CreateWebhookInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'createEvent')
    return replayMutation(
      client.createEvent(),
      call,
      CreateEventInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'createBroadcast')
    return replayMutation(
      client.createBroadcast(),
      call,
      models.CreateBroadcastInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'createTemplate')
    return replayMutation(
      client.createTemplate(),
      call,
      models.CreateTemplateInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'createAutomation')
    return replayMutation(
      client.createAutomation(),
      call,
      CreateAutomationInputSchema.parse(scenario.input),
      scenario.idempotencyKey!,
    );
  if (scenario.operation === 'getLog')
    return client.getLog().invoke(call, models.GetLogInputSchema.parse(scenario.input));
  if (scenario.operation === 'listWebhookEventAttempts')
    return client
      .listWebhookEventAttempts()
      .invoke(call, models.ListWebhookEventAttemptsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getInbox')
    return client.getInbox().invoke(call, models.GetInboxInputSchema.parse(scenario.input));
  if (scenario.operation === 'listInboxes')
    return client.listInboxes().invoke(call, models.ListInboxesInputSchema.parse(scenario.input));
  throw new Error(`unknown Resend operation ${scenario.operation}`);
}

function replayMutation<I, O>(operation: Mutation<I, O>, call: Call, input: I, expectedKey: string) {
  return invokeProductionMutation(
    operation,
    expectedKey,
    (recording) => runMutation(recording as Mutation<I, O>, call, input),
    (error) => error instanceof RetryError,
  );
}
