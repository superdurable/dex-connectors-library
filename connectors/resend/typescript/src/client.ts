// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  BodyTooLargeError,
  isHeaderSafeCredential,
  sendProviderRequest,
  validateBaseURL,
  type ProviderRequest,
  type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import {
  ReauthorizationRequiredError,
  SecretString,
  type Call,
  type CredentialProvider,
} from '@superdurable/connectors-sdk';
import {
  ConnectionNotSelectedError,
  CredentialBrokerRejectedError,
  ObjectNotFoundError,
} from '@superdurable/connectors-sdk/projectconfig';
import { z } from 'zod';
import { isCredentialMaterialError, type Config, type Credentials } from './generated/models.js';
import {
  ResendResourceMutation,
  ResendLimitedWrite,
  ResendResourceQuery,
  GetEmailOperation,
  SendBatchEmailsOperation,
  SendEmailOperation,
} from './operations.js';

import type * as Models from './generated/models.js';
import * as definitions from './generated/definitions.js';
import * as inboxFields from './inbox-message-fields.js';
import * as routes from './resource-paths.js';
import * as updates from './update-fields.js';
import * as lookups from './resource-lookups.js';
import * as records from './resource-fields.js';
import type { Mutation, Query } from '@superdurable/connectors-sdk';

const publicEndpoint = 'https://api.resend.com';

/** Provider sender, injectable for deterministic tests. */
export type ResendRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;

/** HTTP dependencies supplied at construction. */
export interface ResendClientOptions {
  /** Override the transport for tests and compatible gateways. */
  send?: ResendRequestSender;
}

/** One bounded Resend response, including a body-size classification. */
export interface ResendResponse extends ProviderResponse {
  /** True when a successful response exceeded the configured byte limit. */
  isTooLarge: boolean;
}

/** Resend client that resolves current credentials for every operation attempt. */
export class ResendClient {
  private readonly endpoint: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: ResendRequestSender;

  /** Validate local configuration without calling Resend. */
  constructor(
    config: Config,
    credentials: CredentialProvider<Credentials>,
    options: ResendClientOptions = {},
  ) {
    if (!config || !credentials) throw new TypeError('Resend configuration and credentials are required');
    this.endpoint = validateBaseURL(config.baseUrl || publicEndpoint);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (
      !Number.isSafeInteger(this.timeoutMs) ||
      this.timeoutMs < 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) ||
      this.maxResponseBytes < 0
    ) {
      throw new TypeError('Resend timeout and response limit must be nonnegative integers');
    }
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the listEmails query to this client. */
  listEmails(): Query<Models.ListEmailsInput, Models.EmailPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListEmailsDefinition,
      'listed',
      routes.listEmails,
      records.decodeEmailPage,
    );
  }
  /** Bind the getTopic query to this client. */
  getTopic(): Query<Models.GetTopicInput, Models.Topic> {
    return new ResendResourceQuery(
      this,
      definitions.GetTopicDefinition,
      'found',
      routes.getTopic,
      records.decodeTopic,
      ['id', 'name'],
    );
  }
  /** Bind the listTopics query to this client. */
  listTopics(): Query<Models.ListTopicsInput, Models.TopicPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListTopicsDefinition,
      'listed',
      routes.listTopics,
      records.decodeTopicPage,
    );
  }
  /** Bind the getSegment query to this client. */
  getSegment(): Query<Models.GetSegmentInput, Models.Segment> {
    return new ResendResourceQuery(
      this,
      definitions.GetSegmentDefinition,
      'found',
      routes.getSegment,
      records.decodeSegment,
      ['id', 'name'],
    );
  }
  /** Bind the listSegments query to this client. */
  listSegments(): Query<Models.ListSegmentsInput, Models.SegmentPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListSegmentsDefinition,
      'listed',
      routes.listSegments,
      records.decodeSegmentPage,
    );
  }
  /** Bind the listSegmentContacts query to this client. */
  listSegmentContacts(): Query<Models.ListSegmentContactsInput, Models.ContactPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListSegmentContactsDefinition,
      'listed',
      routes.listSegmentContacts,
      records.decodeContactPage,
    );
  }
  /** Bind the listContactSegments query to this client. */
  listContactSegments(): Query<Models.ListContactSegmentsInput, Models.SegmentPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListContactSegmentsDefinition,
      'listed',
      routes.listContactSegments,
      records.decodeSegmentPage,
    );
  }
  /** Bind the getContactTopics query to this client. */
  getContactTopics(): Query<Models.GetContactTopicsInput, Models.ContactTopicPage> {
    return new ResendResourceQuery(
      this,
      definitions.GetContactTopicsDefinition,
      'found',
      routes.getContactTopics,
      records.decodeContactTopicPage,
    );
  }
  /** Bind the getBroadcast query to this client. */
  getBroadcast(): Query<Models.GetBroadcastInput, Models.Broadcast> {
    return new ResendResourceQuery(
      this,
      definitions.GetBroadcastDefinition,
      'found',
      routes.getBroadcast,
      records.decodeBroadcast,
      ['id'],
    );
  }
  /** Bind the listBroadcasts query to this client. */
  listBroadcasts(): Query<Models.ListBroadcastsInput, Models.BroadcastPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListBroadcastsDefinition,
      'listed',
      routes.listBroadcasts,
      records.decodeBroadcastPage,
    );
  }
  /** Bind the getContact query to this client. */
  getContact(): Query<Models.GetContactInput, Models.Contact> {
    return new ResendResourceQuery(
      this,
      definitions.GetContactDefinition,
      'found',
      routes.getContact,
      records.decodeContact,
      ['id', 'email'],
    );
  }
  /** Bind the listContacts query to this client. */
  listContacts(): Query<Models.ListContactsInput, Models.ContactPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListContactsDefinition,
      'listed',
      routes.listContacts,
      records.decodeContactPage,
    );
  }
  /** Bind the getDomain query to this client. */
  getDomain(): Query<Models.GetDomainInput, Models.Domain> {
    return new ResendResourceQuery(
      this,
      definitions.GetDomainDefinition,
      'found',
      routes.getDomain,
      records.decodeDomain,
      ['id', 'name'],
    );
  }
  /** Bind the listDomains query to this client. */
  listDomains(): Query<Models.ListDomainsInput, Models.DomainPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListDomainsDefinition,
      'listed',
      routes.listDomains,
      records.decodeDomainPage,
    );
  }
  /** Bind the getTemplate query to this client. */
  getTemplate(): Query<Models.GetTemplateInput, Models.Template> {
    return new ResendResourceQuery(
      this,
      definitions.GetTemplateDefinition,
      'found',
      routes.getTemplate,
      records.decodeTemplate,
      ['id'],
    );
  }
  /** Bind the listTemplates query to this client. */
  listTemplates(): Query<Models.ListTemplatesInput, Models.TemplatePage> {
    return new ResendResourceQuery(
      this,
      definitions.ListTemplatesDefinition,
      'listed',
      routes.listTemplates,
      records.decodeTemplatePage,
    );
  }
  /** Bind the listSuppressions query to this client. */
  listSuppressions(): Query<Models.ListSuppressionsInput, Models.SuppressionPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListSuppressionsDefinition,
      'listed',
      routes.listSuppressions,
      records.decodeSuppressionPage,
    );
  }
  /** Bind the getSuppression query to this client. */
  getSuppression(): Query<Models.GetSuppressionInput, Models.Suppression> {
    return new ResendResourceQuery(
      this,
      definitions.GetSuppressionDefinition,
      'found',
      routes.getSuppression,
      records.decodeSuppression,
      ['id', 'email'],
    );
  }
  /** Bind the getWebhook query to this client. */
  getWebhook(): Query<Models.GetWebhookInput, Models.Webhook> {
    return new ResendResourceQuery(
      this,
      definitions.GetWebhookDefinition,
      'found',
      routes.getWebhook,
      records.decodeWebhook,
      ['id'],
    );
  }
  /** Bind the listWebhooks query to this client. */
  listWebhooks(): Query<Models.ListWebhooksInput, Models.WebhookPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListWebhooksDefinition,
      'listed',
      routes.listWebhooks,
      records.decodeWebhookPage,
    );
  }
  /** Bind the listWebhookEvents query to this client. */
  listWebhookEvents(): Query<Models.ListWebhookEventsInput, Models.WebhookEventPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListWebhookEventsDefinition,
      'listed',
      routes.listWebhookEvents,
      records.decodeWebhookEventPage,
    );
  }
  /** Bind the getWebhookEvent query to this client. */
  getWebhookEvent(): Query<Models.GetWebhookEventInput, Models.WebhookEvent> {
    return new ResendResourceQuery(
      this,
      definitions.GetWebhookEventDefinition,
      'found',
      routes.getWebhookEvent,
      records.decodeWebhookEvent,
      ['id'],
    );
  }
  /** Bind the getAutomation query to this client. */
  getAutomation(): Query<Models.GetAutomationInput, Models.Automation> {
    return new ResendResourceQuery(
      this,
      definitions.GetAutomationDefinition,
      'found',
      routes.getAutomation,
      records.decodeAutomation,
      ['id'],
    );
  }
  /** Bind the listAutomations query to this client. */
  listAutomations(): Query<Models.ListAutomationsInput, Models.AutomationPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListAutomationsDefinition,
      'listed',
      routes.listAutomations,
      records.decodeAutomationPage,
    );
  }
  /** Bind the listAutomationRuns query to this client. */
  listAutomationRuns(): Query<Models.ListAutomationRunsInput, Models.AutomationRunPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListAutomationRunsDefinition,
      'listed',
      routes.listAutomationRuns,
      records.decodeAutomationRunPage,
    );
  }
  /** Bind the getAutomationRun query to this client. */
  getAutomationRun(): Query<Models.GetAutomationRunInput, Models.AutomationRun> {
    return new ResendResourceQuery(
      this,
      definitions.GetAutomationRunDefinition,
      'found',
      routes.getAutomationRun,
      records.decodeAutomationRun,
      ['id'],
    );
  }
  /** Bind the getInboxAgent query to this client. */
  getInboxAgent(): Query<Models.GetInboxAgentInput, Models.InboxAgentSettings> {
    return new ResendResourceQuery(
      this,
      definitions.GetInboxAgentDefinition,
      'found',
      routes.getInboxAgent,
      records.decodeInboxAgentSettings,
    );
  }
  /** Bind the listInboxLabels query to this client. */
  listInboxLabels(): Query<Models.ListInboxLabelsInput, Models.InboxLabelList> {
    return new ResendResourceQuery(
      this,
      definitions.ListInboxLabelsDefinition,
      'listed',
      routes.listInboxLabels,
      records.decodeInboxLabelList,
    );
  }
  /** Bind the getInboxThread query to this client. */
  getInboxThread(): Query<Models.GetInboxThreadInput, Models.InboxThreadReference> {
    return new ResendResourceQuery(
      this,
      definitions.GetInboxThreadDefinition,
      'found',
      routes.getInboxThread,
      records.decodeInboxThreadReference,
      ['id'],
    );
  }
  /** Bind the getDomainClaim query to this client. */
  getDomainClaim(): Query<Models.GetDomainClaimInput, Models.DomainClaim> {
    return new ResendResourceQuery(
      this,
      definitions.GetDomainClaimDefinition,
      'found',
      routes.getDomainClaim,
      records.decodeDomainClaim,
      ['id', 'name'],
    );
  }
  /** Bind the listEmailAttachments query to this client. */
  listEmailAttachments(): Query<Models.ListEmailAttachmentsInput, Models.EmailAttachmentPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListEmailAttachmentsDefinition,
      'listed',
      routes.listEmailAttachments,
      records.decodeEmailAttachmentPage,
    );
  }
  /** Bind the getEmailAttachment query to this client. */
  getEmailAttachment(): Query<Models.GetEmailAttachmentInput, Models.EmailAttachment> {
    return new ResendResourceQuery(
      this,
      definitions.GetEmailAttachmentDefinition,
      'found',
      routes.getEmailAttachment,
      records.decodeEmailAttachment,
      ['id'],
    );
  }
  /** Bind the listReceivedEmails query to this client. */
  listReceivedEmails(): Query<Models.ListReceivedEmailsInput, Models.ReceivedEmailPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListReceivedEmailsDefinition,
      'listed',
      routes.listReceivedEmails,
      records.decodeReceivedEmailPage,
    );
  }
  /** Bind the getReceivedEmail query to this client. */
  getReceivedEmail(): Query<Models.GetReceivedEmailInput, Models.ReceivedEmail> {
    return new ResendResourceQuery(
      this,
      definitions.GetReceivedEmailDefinition,
      'found',
      routes.getReceivedEmail,
      records.decodeReceivedEmail,
      ['id', 'from'],
    );
  }
  /** Bind the listReceivedEmailAttachments query to this client. */
  listReceivedEmailAttachments(): Query<
    Models.ListReceivedEmailAttachmentsInput,
    Models.EmailAttachmentPage
  > {
    return new ResendResourceQuery(
      this,
      definitions.ListReceivedEmailAttachmentsDefinition,
      'listed',
      routes.listReceivedEmailAttachments,
      records.decodeEmailAttachmentPage,
    );
  }
  /** Bind the getReceivedEmailAttachment query to this client. */
  getReceivedEmailAttachment(): Query<Models.GetReceivedEmailAttachmentInput, Models.EmailAttachment> {
    return new ResendResourceQuery(
      this,
      definitions.GetReceivedEmailAttachmentDefinition,
      'found',
      routes.getReceivedEmailAttachment,
      records.decodeEmailAttachment,
      ['id'],
    );
  }
  /** Bind the listContactImports query to this client. */
  listContactImports(): Query<Models.ListContactImportsInput, Models.ContactImportPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListContactImportsDefinition,
      'listed',
      routes.listContactImports,
      records.decodeContactImportPage,
    );
  }
  /** Bind the getContactImport query to this client. */
  getContactImport(): Query<Models.GetContactImportInput, Models.ContactImport> {
    return new ResendResourceQuery(
      this,
      definitions.GetContactImportDefinition,
      'found',
      routes.getContactImport,
      records.decodeContactImport,
      ['id', 'status'],
    );
  }
  /** Bind the listBroadcastClickedLinks query to this client. */
  listBroadcastClickedLinks(): Query<Models.ListBroadcastClickedLinksInput, Models.BroadcastClickedLinkPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListBroadcastClickedLinksDefinition,
      'listed',
      routes.listBroadcastClickedLinks,
      records.decodeBroadcastClickedLinkPage,
    );
  }
  /** Bind the listLogs query to this client. */
  listLogs(): Query<Models.ListLogsInput, Models.RequestLogPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListLogsDefinition,
      'listed',
      routes.listLogs,
      records.decodeRequestLogPage,
    );
  }
  /** Bind the listInboxThreads query to this client. */
  listInboxThreads(): Query<Models.ListInboxThreadsInput, Models.InboxThreadPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListInboxThreadsDefinition,
      'listed',
      routes.listInboxThreads,
      records.decodeInboxThreadPage,
    );
  }
  /** Bind the searchInboxThreads query to this client. */
  searchInboxThreads(): Query<Models.SearchInboxThreadsInput, Models.InboxThreadPage> {
    return new ResendResourceQuery(
      this,
      definitions.SearchInboxThreadsDefinition,
      'listed',
      routes.searchInboxThreads,
      records.decodeInboxThreadPage,
    );
  }
  /** Bind the listInboxThreadEmails query to this client. */
  listInboxThreadEmails(): Query<Models.ListInboxThreadEmailsInput, Models.InboxThreadEmailPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListInboxThreadEmailsDefinition,
      'listed',
      routes.listInboxThreadEmails,
      records.decodeInboxThreadEmailPage,
    );
  }
  /** Bind the getInboxThreadEmail query to this client. */
  getInboxThreadEmail(): Query<Models.GetInboxThreadEmailInput, Models.InboxThreadEmail> {
    return new ResendResourceQuery(
      this,
      definitions.GetInboxThreadEmailDefinition,
      'found',
      routes.getInboxThreadEmail,
      records.decodeInboxThreadEmail,
      ['id'],
    );
  }
  /** Bind the listInboxDrafts query to this client. */
  listInboxDrafts(): Query<Models.ListInboxDraftsInput, Models.InboxDraftPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListInboxDraftsDefinition,
      'listed',
      routes.listInboxDrafts,
      records.decodeInboxDraftPage,
    );
  }
  /** Bind the getInboxDraft query to this client. */
  getInboxDraft(): Query<Models.GetInboxDraftInput, Models.InboxDraft> {
    return new ResendResourceQuery(
      this,
      definitions.GetInboxDraftDefinition,
      'found',
      routes.getInboxDraft,
      records.decodeInboxDraft,
      ['id'],
    );
  }
  /** Bind the listBroadcastRecipients query to this client. */
  listBroadcastRecipients(): Query<Models.ListBroadcastRecipientsInput, Models.BroadcastRecipientPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListBroadcastRecipientsDefinition,
      'listed',
      routes.listBroadcastRecipients,
      records.decodeBroadcastRecipientPage,
    );
  }
  /** Bind the getContactProperty query to this client. */
  getContactProperty(): Query<Models.GetContactPropertyInput, Models.ContactProperty> {
    return new ResendResourceQuery(
      this,
      definitions.GetContactPropertyDefinition,
      'found',
      routes.getContactProperty,
      records.decodeContactProperty,
      ['id', 'key', 'type'],
    );
  }
  /** Bind the listContactProperties query to this client. */
  listContactProperties(): Query<Models.ListContactPropertiesInput, Models.ContactPropertyPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListContactPropertiesDefinition,
      'listed',
      routes.listContactProperties,
      records.decodeContactPropertyPage,
    );
  }
  /** Bind the getEvent query to this client. */
  getEvent(): Query<Models.GetEventInput, Models.Event> {
    return new ResendResourceQuery(
      this,
      definitions.GetEventDefinition,
      'found',
      routes.getEvent,
      records.decodeEvent,
      ['id'],
    );
  }
  /** Bind the listEvents query to this client. */
  listEvents(): Query<Models.ListEventsInput, Models.EventPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListEventsDefinition,
      'listed',
      routes.listEvents,
      records.decodeEventPage,
    );
  }
  /** Bind the getUsage query to this client. */
  getUsage(): Query<Models.GetUsageInput, Models.AccountUsage> {
    return new ResendResourceQuery(
      this,
      definitions.GetUsageDefinition,
      'found',
      routes.getUsage,
      records.decodeAccountUsage,
      [],
      records.emptyAccountUsage,
      records.selectUsagePeriod,
    );
  }
  /** Bind the getEmailMetrics query to this client. */
  getEmailMetrics(): Query<Models.GetEmailMetricsInput, Models.EmailMetrics> {
    return new ResendResourceQuery(
      this,
      definitions.GetEmailMetricsDefinition,
      'found',
      routes.getEmailMetrics,
      records.decodeEmailMetrics,
      [],
      records.emptyEmailMetrics,
    );
  }
  /** Bind the deleteContact mutation to this client. */
  deleteContact(): Mutation<Models.DeleteContactInput, Models.DeletedContact> {
    return new ResendResourceMutation(
      this,
      definitions.DeleteContactDefinition,
      routes.deleteContact,
      records.decodeDeletedContact,
      () => ({ contact: '', deleted: false }),
    );
  }
  /** Bind the deleteDomain mutation to this client. */
  deleteDomain(): Mutation<Models.DeleteDomainInput, Models.DeletedDomain> {
    return new ResendResourceMutation(
      this,
      definitions.DeleteDomainDefinition,
      routes.deleteDomain,
      records.decodeDeletedDomain,
      () => ({ id: '', deleted: false }),
    );
  }
  /** Bind the deleteTopic mutation to this client. */
  deleteTopic(): Mutation<Models.DeleteTopicInput, Models.DeletedTopic> {
    return new ResendResourceMutation(
      this,
      definitions.DeleteTopicDefinition,
      routes.deleteTopic,
      records.decodeDeletedTopic,
      () => ({ id: '', deleted: false }),
    );
  }
  /** Bind the deleteSegment mutation to this client. */
  deleteSegment(): Mutation<Models.DeleteSegmentInput, Models.DeletedSegment> {
    return new ResendResourceMutation(
      this,
      definitions.DeleteSegmentDefinition,
      routes.deleteSegment,
      records.decodeDeletedSegment,
      () => ({ id: '', deleted: false }),
    );
  }
  /** Bind the deleteContactProperty mutation to this client. */
  deleteContactProperty(): Mutation<Models.DeleteContactPropertyInput, Models.DeletedContactProperty> {
    return new ResendResourceMutation(
      this,
      definitions.DeleteContactPropertyDefinition,
      routes.deleteContactProperty,
      records.decodeDeletedContactProperty,
      () => ({ id: '', deleted: false }),
    );
  }
  /** Bind the deleteBroadcast mutation to this client. */
  deleteBroadcast(): Mutation<Models.DeleteBroadcastInput, Models.DeletedBroadcast> {
    return new ResendResourceMutation(
      this,
      definitions.DeleteBroadcastDefinition,
      routes.deleteBroadcast,
      records.decodeDeletedBroadcast,
      () => ({ id: '', deleted: false }),
    );
  }
  /** Bind the deleteTemplate mutation to this client. */
  deleteTemplate(): Mutation<Models.DeleteTemplateInput, Models.DeletedTemplate> {
    return new ResendResourceMutation(
      this,
      definitions.DeleteTemplateDefinition,
      routes.deleteTemplate,
      records.decodeDeletedTemplate,
      () => ({ id: '', deleted: false }),
    );
  }
  /** Bind the deleteSuppression mutation to this client. */
  deleteSuppression(): Mutation<Models.DeleteSuppressionInput, Models.DeletedSuppression> {
    return new ResendResourceMutation(
      this,
      definitions.DeleteSuppressionDefinition,
      routes.deleteSuppression,
      records.decodeDeletedSuppression,
      () => ({ id: '', deleted: false }),
    );
  }
  /** Bind the deleteWebhook mutation to this client. */
  deleteWebhook(): Mutation<Models.DeleteWebhookInput, Models.DeletedWebhook> {
    return new ResendResourceMutation(
      this,
      definitions.DeleteWebhookDefinition,
      routes.deleteWebhook,
      records.decodeDeletedWebhook,
      () => ({ id: '', deleted: false }),
    );
  }
  /** Bind the deleteEvent mutation to this client. */
  deleteEvent(): Mutation<Models.DeleteEventInput, Models.DeletedEvent> {
    return new ResendResourceMutation(
      this,
      definitions.DeleteEventDefinition,
      routes.deleteEvent,
      records.decodeDeletedEvent,
      () => ({ id: '', deleted: false }),
    );
  }
  /** Bind the deleteAutomation mutation to this client. */
  deleteAutomation(): Mutation<Models.DeleteAutomationInput, Models.DeletedAutomation> {
    return new ResendResourceMutation(
      this,
      definitions.DeleteAutomationDefinition,
      routes.deleteAutomation,
      records.decodeDeletedAutomation,
      () => ({ id: '', deleted: false }),
    );
  }
  /** Bind the deleteInbox mutation to this client. */
  deleteInbox(): Mutation<Models.DeleteInboxInput, Models.DeletedInbox> {
    return new ResendResourceMutation(
      this,
      definitions.DeleteInboxDefinition,
      routes.deleteInbox,
      records.decodeDeletedInbox,
      () => ({ id: '', deleted: false }),
    );
  }
  /** Bind the deleteInboxLabel mutation to this client. */
  deleteInboxLabel(): Mutation<Models.DeleteInboxLabelInput, Models.DeletedInboxLabel> {
    return new ResendResourceMutation(
      this,
      definitions.DeleteInboxLabelDefinition,
      routes.deleteInboxLabel,
      records.decodeDeletedInboxLabel,
      () => ({ id: '', deleted: false }),
    );
  }
  /** Bind the deleteInboxThread mutation to this client. */
  deleteInboxThread(): Mutation<Models.DeleteInboxThreadInput, Models.DeletedInboxThread> {
    return new ResendResourceMutation(
      this,
      definitions.DeleteInboxThreadDefinition,
      routes.deleteInboxThread,
      records.decodeDeletedInboxThread,
      () => ({ id: '', deleted: false }),
    );
  }
  /** Bind the deleteInboxDraft mutation to this client. */
  deleteInboxDraft(): Mutation<Models.DeleteInboxDraftInput, Models.DeletedInboxDraft> {
    return new ResendResourceMutation(
      this,
      definitions.DeleteInboxDraftDefinition,
      routes.deleteInboxDraft,
      records.decodeDeletedInboxDraft,
      () => ({ id: '', deleted: false }),
    );
  }
  /** Bind the stopAutomation mutation to this client. */
  stopAutomation(): Mutation<Models.StopAutomationInput, Models.AutomationStatus> {
    return new ResendResourceMutation(
      this,
      definitions.StopAutomationDefinition,
      routes.stopAutomation,
      records.decodeAutomationStatus,
      () => ({ id: '', status: '' }),
      'POST',
      'stopped',
    );
  }
  /** Bind the publishTemplate mutation to this client. */
  publishTemplate(): Mutation<Models.PublishTemplateInput, Models.TemplateReference> {
    return new ResendResourceMutation(
      this,
      definitions.PublishTemplateDefinition,
      routes.publishTemplate,
      records.decodeTemplateReference,
      () => ({ id: '' }),
      'POST',
      'published',
    );
  }
  /** Bind the cancelBroadcast mutation to this client. */
  cancelBroadcast(): Mutation<Models.CancelBroadcastInput, Models.BroadcastReference> {
    return new ResendResourceMutation(
      this,
      definitions.CancelBroadcastDefinition,
      routes.cancelBroadcast,
      records.decodeBroadcastReference,
      () => ({ id: '' }),
      'POST',
      'cancelled',
    );
  }
  /** Bind the verifyDomain mutation to this client. */
  verifyDomain(): Mutation<Models.VerifyDomainInput, Models.DomainReference> {
    return new ResendResourceMutation(
      this,
      definitions.VerifyDomainDefinition,
      routes.verifyDomain,
      records.decodeDomainReference,
      () => ({ id: '' }),
      'POST',
      'verificationStarted',
    );
  }
  /** Bind the cancelScheduledEmail mutation to this client. */
  cancelScheduledEmail(): Mutation<Models.CancelScheduledEmailInput, Models.EmailReference> {
    return new ResendResourceMutation(
      this,
      definitions.CancelScheduledEmailDefinition,
      routes.cancelScheduledEmail,
      records.decodeEmailReference,
      () => ({ id: '' }),
      'POST',
      'cancelled',
    );
  }
  /** Bind the verifyDomainClaim mutation to this client. */
  verifyDomainClaim(): Mutation<Models.VerifyDomainClaimInput, Models.DomainClaim> {
    return new ResendResourceMutation(
      this,
      definitions.VerifyDomainClaimDefinition,
      routes.verifyDomainClaim,
      records.decodeVerifiedDomainClaim,
      () => records.decodeDomainClaim({}),
      'POST',
      'verificationStarted',
    );
  }
  /** Bind the addContactToSegment mutation to this client. */
  addContactToSegment(): Mutation<Models.ContactSegmentInput, Models.ContactSegmentReference> {
    return new ResendResourceMutation(
      this,
      definitions.AddContactToSegmentDefinition,
      routes.contactSegment,
      records.decodeContactSegmentReference,
      () => ({ contact_id: '', segment_id: '' }),
      'POST',
      'added',
    );
  }
  /** Bind the removeContactFromSegment mutation to this client. */
  removeContactFromSegment(): Mutation<Models.ContactSegmentInput, Models.RemovedContactSegment> {
    return new ResendResourceMutation(
      this,
      definitions.RemoveContactFromSegmentDefinition,
      routes.contactSegment,
      records.decodeRemovedContactSegment,
      () => ({ contact_id: '', segment_id: '', deleted: false }),
      'DELETE',
      'removed',
    );
  }
  /** Bind the updateContact mutation to this client. */
  updateContact(): Mutation<Models.UpdateContactInput, Models.ContactReference> {
    return new ResendResourceMutation(
      this,
      definitions.UpdateContactDefinition,
      routes.updateContact,
      records.decodeContactReference,
      () => ({ id: '' }),
      'PATCH',
      'updated',
      updates.updateContact,
    );
  }
  /** Bind the updateDomain mutation to this client. */
  updateDomain(): Mutation<Models.UpdateDomainInput, Models.DomainReference> {
    return new ResendResourceMutation(
      this,
      definitions.UpdateDomainDefinition,
      routes.updateDomain,
      records.decodeDomainReference,
      () => ({ id: '' }),
      'PATCH',
      'updated',
      updates.updateDomain,
    );
  }
  /** Bind the updateSegment mutation to this client. */
  updateSegment(): Mutation<Models.UpdateSegmentInput, Models.SegmentReference> {
    return new ResendResourceMutation(
      this,
      definitions.UpdateSegmentDefinition,
      routes.updateSegment,
      records.decodeSegmentReference,
      () => ({ id: '' }),
      'PATCH',
      'updated',
      updates.updateSegment,
    );
  }
  /** Bind the updateTopic mutation to this client. */
  updateTopic(): Mutation<Models.UpdateTopicInput, Models.TopicReference> {
    return new ResendResourceMutation(
      this,
      definitions.UpdateTopicDefinition,
      routes.updateTopic,
      records.decodeTopicReference,
      () => ({ id: '' }),
      'PATCH',
      'updated',
      updates.updateTopic,
    );
  }
  /** Bind the updateInboxLabel mutation to this client. */
  updateInboxLabel(): Mutation<Models.UpdateInboxLabelInput, Models.InboxLabelReference> {
    return new ResendResourceMutation(
      this,
      definitions.UpdateInboxLabelDefinition,
      routes.updateInboxLabel,
      records.decodeInboxLabelReference,
      () => ({ id: '' }),
      'PATCH',
      'updated',
      updates.updateInboxLabel,
    );
  }
  /** Bind the updateInbox mutation to this client. */
  updateInbox(): Mutation<Models.UpdateInboxInput, Models.InboxReference> {
    return new ResendResourceMutation(
      this,
      definitions.UpdateInboxDefinition,
      routes.updateInbox,
      records.decodeInboxReference,
      () => ({ id: '' }),
      'PATCH',
      'updated',
      updates.updateInbox,
    );
  }
  /** Bind the updateInboxThread mutation to this client. */
  updateInboxThread(): Mutation<Models.UpdateInboxThreadInput, Models.InboxThreadReference> {
    return new ResendResourceMutation(
      this,
      definitions.UpdateInboxThreadDefinition,
      routes.updateInboxThread,
      records.decodeUpdatedThread,
      () => ({ id: '', folder: '', read: false }),
      'PATCH',
      'updated',
      updates.updateInboxThread,
    );
  }
  /** Bind the addInboxThreadLabels mutation to this client. */
  addInboxThreadLabels(): Mutation<Models.ChangeInboxThreadLabelsInput, Models.InboxThreadLabelList> {
    return new ResendResourceMutation(
      this,
      definitions.AddInboxThreadLabelsDefinition,
      routes.changeInboxThreadLabels,
      records.decodeThreadLabels,
      () => ({ data: [] }),
      'POST',
      'updated',
      updates.addInboxThreadLabels,
    );
  }
  /** Bind the setInboxThreadLabels mutation to this client. */
  setInboxThreadLabels(): Mutation<Models.ChangeInboxThreadLabelsInput, Models.InboxThreadLabelList> {
    return new ResendResourceMutation(
      this,
      definitions.SetInboxThreadLabelsDefinition,
      routes.changeInboxThreadLabels,
      records.decodeThreadLabels,
      () => ({ data: [] }),
      'PUT',
      'updated',
      updates.setInboxThreadLabels,
    );
  }
  /** Bind the removeInboxThreadLabel mutation to this client. */
  removeInboxThreadLabel(): Mutation<Models.RemoveInboxThreadLabelInput, Models.InboxThreadLabelList> {
    return new ResendResourceMutation(
      this,
      definitions.RemoveInboxThreadLabelDefinition,
      routes.removeInboxThreadLabel,
      records.decodeThreadLabels,
      () => ({ data: [] }),
      'DELETE',
      'updated',
    );
  }
  /** Bind the updateInboxAgent mutation to this client. */
  updateInboxAgent(): Mutation<Models.UpdateInboxAgentInput, Models.InboxAgentReference> {
    return new ResendResourceMutation(
      this,
      definitions.UpdateInboxAgentDefinition,
      routes.updateInboxAgent,
      records.decodeInboxAgentReference,
      () => ({ id: '' }),
      'PATCH',
      'updated',
      updates.updateInboxAgent,
    );
  }
  /** Bind the updateBroadcast mutation to this client. */
  updateBroadcast(): Mutation<Models.UpdateBroadcastInput, Models.BroadcastReference> {
    return new ResendResourceMutation(
      this,
      definitions.UpdateBroadcastDefinition,
      routes.updateBroadcast,
      records.decodeBroadcastReference,
      () => ({ id: '' }),
      'PATCH',
      'updated',
      updates.updateBroadcast,
    );
  }
  /** Bind the updateWebhook mutation to this client. */
  updateWebhook(): Mutation<Models.UpdateWebhookInput, Models.WebhookReference> {
    return new ResendResourceMutation(
      this,
      definitions.UpdateWebhookDefinition,
      routes.updateWebhook,
      records.decodeWebhookReference,
      () => ({ id: '' }),
      'PATCH',
      'updated',
      updates.updateWebhook,
    );
  }
  /** Bind the updateInboxDraft mutation to this client. */
  updateInboxDraft(): Mutation<Models.UpdateInboxDraftInput, Models.InboxDraftReference> {
    return new ResendResourceMutation(
      this,
      definitions.UpdateInboxDraftDefinition,
      routes.updateInboxDraft,
      records.decodeInboxDraftReference,
      () => ({ id: '' }),
      'PATCH',
      'updated',
      updates.updateInboxDraft,
    );
  }
  /** Bind the updateEvent mutation to this client. */
  updateEvent(): Mutation<Models.UpdateEventInput, Models.EventReference> {
    return new ResendResourceMutation(
      this,
      definitions.UpdateEventDefinition,
      routes.updateEvent,
      records.decodeEventReference,
      () => ({ id: '' }),
      'PATCH',
      'updated',
      updates.updateEvent,
    );
  }
  /** Bind the updateScheduledEmail mutation to this client. */
  updateScheduledEmail(): Mutation<Models.UpdateScheduledEmailInput, Models.EmailReference> {
    return new ResendResourceMutation(
      this,
      definitions.UpdateScheduledEmailDefinition,
      routes.updateScheduledEmail,
      records.decodeEmailReference,
      () => ({ id: '' }),
      'PATCH',
      'updated',
      updates.updateScheduledEmail,
    );
  }
  /** Bind the updateContactProperty mutation to this client. */
  updateContactProperty(): Mutation<Models.UpdateContactPropertyInput, Models.ContactPropertyReference> {
    return new ResendResourceMutation(
      this,
      definitions.UpdateContactPropertyDefinition,
      routes.updateContactProperty,
      records.decodeContactPropertyReference,
      () => ({ id: '' }),
      'PATCH',
      'updated',
      updates.updateContactProperty,
    );
  }
  /** Bind the updateContactTopics mutation to this client. */
  updateContactTopics(): Mutation<Models.UpdateContactTopicsInput, Models.UpdatedContactTopics> {
    return new ResendResourceMutation(
      this,
      definitions.UpdateContactTopicsDefinition,
      routes.updateContactTopics,
      records.decodeUpdatedContactTopics,
      () => ({ contact_id: '', topics: [] }),
      'PATCH',
      'updated',
      updates.updateContactTopics,
    );
  }
  /** Bind the updateTemplate mutation to this client. */
  updateTemplate(): Mutation<Models.UpdateTemplateInput, Models.TemplateReference> {
    return new ResendResourceMutation(
      this,
      definitions.UpdateTemplateDefinition,
      routes.updateTemplate,
      records.decodeTemplateReference,
      () => ({ id: '' }),
      'PATCH',
      'updated',
      updates.updateTemplate,
    );
  }

  /** Bind the updateAutomation mutation to this client. */
  updateAutomation(): Mutation<Models.UpdateAutomationInput, Models.AutomationReference> {
    return new ResendResourceMutation(
      this,
      definitions.UpdateAutomationDefinition,
      routes.updateAutomation,
      records.decodeAutomationReference,
      () => ({ id: '' }),
      'PATCH',
      'updated',
      updates.updateAutomation,
    );
  }

  /** Bind the batchRemoveSuppressions mutation to this client. */
  batchRemoveSuppressions(): Mutation<Models.BatchRemoveSuppressionsInput, Models.RemovedSuppressionBatch> {
    return new ResendResourceMutation(
      this,
      definitions.BatchRemoveSuppressionsDefinition,
      () => '/suppressions/batch/remove',
      records.decodeRemovedSuppressionBatch,
      () => ({ data: [] }),
      'POST',
      'removed',
      updates.batchRemoveSuppressions,
    );
  }

  /** Bind replyInboxThreadEmail with the Dex call ID as its provider key. */
  replyInboxThreadEmail(): Mutation<Models.ReplyInboxThreadEmailInput, Models.SentInboxThreadEmail> {
    return new ResendResourceMutation(
      this,
      definitions.ReplyInboxThreadEmailDefinition,
      routes.replyInboxThreadEmail,
      records.decodeSentInboxThreadEmail,
      () => ({ id: '' }),
      'POST',
      'sent',
      inboxFields.replyInboxThreadEmail,
      true,
    );
  }

  /** Bind forwardInboxThreadEmail with the Dex call ID as its provider key. */
  forwardInboxThreadEmail(): Mutation<Models.ForwardInboxThreadEmailInput, Models.SentInboxThreadEmail> {
    return new ResendResourceMutation(
      this,
      definitions.ForwardInboxThreadEmailDefinition,
      routes.forwardInboxThreadEmail,
      records.decodeSentInboxThreadEmail,
      () => ({ id: '' }),
      'POST',
      'sent',
      inboxFields.forwardInboxThreadEmail,
      true,
    );
  }

  /** Bind createInboxDraft with the Dex call ID as its provider key. */
  createInboxDraft(): Mutation<Models.CreateInboxDraftInput, Models.InboxDraftReference> {
    return new ResendResourceMutation(
      this,
      definitions.CreateInboxDraftDefinition,
      routes.createInboxDraft,
      records.decodeInboxDraftReference,
      () => ({ id: '' }),
      'POST',
      'created',
      inboxFields.createInboxDraft,
      true,
    );
  }

  /** Bind sendInboxDraft with the Dex call ID as its provider key. */
  sendInboxDraft(): Mutation<Models.SendInboxDraftInput, Models.SentInboxDraft> {
    return new ResendResourceMutation(
      this,
      definitions.SendInboxDraftDefinition,
      routes.sendInboxDraft,
      records.decodeSentInboxDraft,
      () => ({ id: '' }),
      'POST',
      'sent',
      undefined,
      true,
    );
  }

  /** Bind duplicateAutomation with the Step's durable limit on possible sends. */
  duplicateAutomation(): Mutation<Models.DuplicateAutomationInput, Models.AutomationReference> {
    return new ResendLimitedWrite(
      this,
      definitions.DuplicateAutomationDefinition,
      routes.duplicateAutomation,
      records.decodeAutomationReference,
      () => ({ id: '' }),
      'duplicated',
    );
  }

  /** Bind duplicateBroadcast with the Step's durable limit on possible sends. */
  duplicateBroadcast(): Mutation<Models.DuplicateBroadcastInput, Models.BroadcastReference> {
    return new ResendLimitedWrite(
      this,
      definitions.DuplicateBroadcastDefinition,
      routes.duplicateBroadcast,
      records.decodeBroadcastReference,
      () => ({ id: '' }),
      'duplicated',
    );
  }

  /** Bind duplicateTemplate with the Step's durable limit on possible sends. */
  duplicateTemplate(): Mutation<Models.DuplicateTemplateInput, Models.TemplateReference> {
    return new ResendLimitedWrite(
      this,
      definitions.DuplicateTemplateDefinition,
      routes.duplicateTemplate,
      records.decodeTemplateReference,
      () => ({ id: '' }),
      'duplicated',
    );
  }

  /** Bind replayWebhookEvent with the Step's durable limit on possible sends. */
  replayWebhookEvent(): Mutation<Models.ReplayWebhookEventInput, Models.WebhookEvent> {
    return new ResendLimitedWrite(
      this,
      definitions.ReplayWebhookEventDefinition,
      routes.replayWebhookEvent,
      records.decodeReplayedWebhookEvent,
      () => ({ id: '', type: '', status: '', created_at: '', next_attempt_at: '' }),
      'replayed',
    );
  }

  /** Bind sendEvent with the Step's durable limit on possible sends. */
  sendEvent(): Mutation<Models.SendEventInput, Models.EventSendReference> {
    return new ResendLimitedWrite(
      this,
      definitions.SendEventDefinition,
      () => '/events/send',
      records.decodeEventSendReference,
      () => ({ event: '' }),
      'sent',
      records.eventDeliveryFields,
    );
  }

  /** Bind createContact with provider read-back and a bounded resend policy. */
  createContact(): Mutation<Models.CreateContactInput, Models.ContactReference> {
    return new ResendLimitedWrite(
      this,
      definitions.CreateContactDefinition,
      () => '/contacts',
      records.decodeContactReference,
      () => ({ id: '' }),
      'created',
      updates.createContact,
      lookups.createContact,
    );
  }

  /** Bind createInbox with provider read-back and a bounded resend policy. */
  createInbox(): Mutation<Models.CreateInboxInput, Models.InboxReference> {
    return new ResendLimitedWrite(
      this,
      definitions.CreateInboxDefinition,
      () => '/inboxes',
      records.decodeInboxReference,
      () => ({ id: '' }),
      'created',
      updates.createInbox,
      lookups.createInbox,
    );
  }

  /** Bind createSuppression with provider read-back and a bounded resend policy. */
  createSuppression(): Mutation<Models.CreateSuppressionInput, Models.SuppressionReference> {
    return new ResendLimitedWrite(
      this,
      definitions.CreateSuppressionDefinition,
      () => '/suppressions',
      records.decodeSuppressionReference,
      () => ({ id: '' }),
      'created',
      updates.createSuppression,
      lookups.createSuppression,
    );
  }

  /** Bind batchAddSuppressions with provider read-back and a bounded resend policy. */
  batchAddSuppressions(): Mutation<Models.BatchAddSuppressionsInput, Models.SuppressionBatch> {
    return new ResendLimitedWrite(
      this,
      definitions.BatchAddSuppressionsDefinition,
      () => '/suppressions/batch/add',
      records.decodeSuppressionBatch,
      () => ({ data: [] }),
      'added',
      updates.batchAddSuppressions,
      lookups.batchAddSuppressions,
    );
  }

  /** Bind sendBroadcast with provider read-back and a bounded resend policy. */
  sendBroadcast(): Mutation<Models.SendBroadcastInput, Models.BroadcastReference> {
    return new ResendLimitedWrite(
      this,
      definitions.SendBroadcastDefinition,
      (x) => routes.getBroadcast({ id: x.id }) + '/send',
      records.decodeBroadcastReference,
      () => ({ id: '' }),
      'sent',
      updates.sendBroadcast,
      lookups.sendBroadcast,
      (value, result) => value.id === result.id,
    );
  }

  /** Bind createDomain with provider read-back and a bounded resend policy. */
  createDomain(): Mutation<Models.CreateDomainInput, Models.DomainReference> {
    return new ResendLimitedWrite(
      this,
      definitions.CreateDomainDefinition,
      () => '/domains',
      records.decodeDomainReference,
      () => ({ id: '' }),
      'created',
      updates.createDomain,
      lookups.createDomain,
    );
  }

  /** Bind createDomainClaim with provider read-back and a bounded resend policy. */
  createDomainClaim(): Mutation<Models.CreateDomainClaimInput, Models.DomainClaim> {
    return new ResendLimitedWrite(
      this,
      definitions.CreateDomainClaimDefinition,
      () => '/domains/claim',
      records.decodeVerifiedDomainClaim,
      () => records.decodeDomainClaim({}),
      'created',
      updates.createDomainClaim,
      lookups.createDomainClaim,
    );
  }

  /** Bind createInboxLabel with provider read-back and a bounded resend policy. */
  createInboxLabel(): Mutation<Models.CreateInboxLabelInput, Models.InboxLabelReference> {
    return new ResendLimitedWrite(
      this,
      definitions.CreateInboxLabelDefinition,
      routes.listInboxLabels,
      records.decodeInboxLabelReference,
      () => ({ id: '' }),
      'created',
      updates.createInboxLabel,
      lookups.createInboxLabel,
    );
  }

  /** Bind createSegment with provider read-back and a bounded resend policy. */
  createSegment(): Mutation<Models.CreateSegmentInput, Models.SegmentReference> {
    return new ResendLimitedWrite(
      this,
      definitions.CreateSegmentDefinition,
      () => '/segments',
      records.decodeSegmentReference,
      () => ({ id: '' }),
      'created',
      updates.createSegment,
      lookups.createSegment,
    );
  }

  /** Bind createTopic with provider read-back and a bounded resend policy. */
  createTopic(): Mutation<Models.CreateTopicInput, Models.TopicReference> {
    return new ResendLimitedWrite(
      this,
      definitions.CreateTopicDefinition,
      () => '/topics',
      records.decodeTopicReference,
      () => ({ id: '' }),
      'created',
      updates.createTopic,
      lookups.createTopic,
    );
  }

  /** Bind createContactProperty with provider read-back and a bounded resend policy. */
  createContactProperty(): Mutation<
    Models.CreateContactPropertyInput,
    Models.ContactPropertyReference
  > {
    return new ResendLimitedWrite(
      this,
      definitions.CreateContactPropertyDefinition,
      () => '/contact-properties',
      records.decodeContactPropertyReference,
      () => ({ id: '' }),
      'created',
      updates.createContactProperty,
      lookups.createContactProperty,
    );
  }

  /** Bind createWebhook with provider read-back and a bounded resend policy. */
  createWebhook(): Mutation<Models.CreateWebhookInput, Models.WebhookReference> {
    return new ResendLimitedWrite(
      this,
      definitions.CreateWebhookDefinition,
      () => '/webhooks',
      records.decodeWebhookReference,
      () => ({ id: '' }),
      'created',
      updates.createWebhook,
      lookups.createWebhook,
    );
  }

  /** Bind createEvent with provider read-back and a bounded resend policy. */
  createEvent(): Mutation<Models.CreateEventInput, Models.EventReference> {
    return new ResendLimitedWrite(
      this,
      definitions.CreateEventDefinition,
      () => '/events',
      records.decodeEventReference,
      () => ({ id: '' }),
      'created',
      updates.createEvent,
      lookups.createEvent,
    );
  }

  /** Bind createBroadcast with provider read-back and a bounded resend policy. */
  createBroadcast(): Mutation<Models.CreateBroadcastInput, Models.BroadcastReference> {
    return new ResendLimitedWrite(
      this,
      definitions.CreateBroadcastDefinition,
      () => '/broadcasts',
      records.decodeBroadcastReference,
      () => ({ id: '' }),
      'created',
      updates.createBroadcast,
      lookups.createBroadcast,
    );
  }

  /** Bind createTemplate with provider read-back and a bounded resend policy. */
  createTemplate(): Mutation<Models.CreateTemplateInput, Models.TemplateReference> {
    return new ResendLimitedWrite(
      this,
      definitions.CreateTemplateDefinition,
      () => '/templates',
      records.decodeTemplateReference,
      () => ({ id: '' }),
      'created',
      updates.createTemplate,
      lookups.createTemplate,
    );
  }

  /** Bind createAutomation with provider read-back and a bounded resend policy. */
  createAutomation(): Mutation<Models.CreateAutomationInput, Models.AutomationReference> {
    return new ResendLimitedWrite(
      this,
      definitions.CreateAutomationDefinition,
      () => '/automations',
      records.decodeAutomationReference,
      () => ({ id: '' }),
      'created',
      updates.createAutomation,
      lookups.createAutomation,
    );
  }

  /** Bind the getLog query to this client. */
  getLog(): Query<Models.GetLogInput, Models.RequestLog> {
    return new ResendResourceQuery(
      this,
      definitions.GetLogDefinition,
      'found',
      routes.getLog,
      records.decodeRequestLog,
      ['id'],
    );
  }
  /** Bind the listWebhookEventAttempts query to this client. */
  listWebhookEventAttempts(): Query<Models.ListWebhookEventAttemptsInput, Models.WebhookEventAttemptPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListWebhookEventAttemptsDefinition,
      'listed',
      routes.listWebhookEventAttempts,
      records.decodeWebhookEventAttemptPage,
    );
  }
  /** Bind the getInbox query to this client. */
  getInbox(): Query<Models.GetInboxInput, Models.Inbox> {
    return new ResendResourceQuery(
      this,
      definitions.GetInboxDefinition,
      'found',
      routes.getInbox,
      records.decodeInbox,
      ['id', 'email_address'],
    );
  }
  /** Bind the listInboxes query to this client. */
  listInboxes(): Query<Models.ListInboxesInput, Models.InboxPage> {
    return new ResendResourceQuery(
      this,
      definitions.ListInboxesDefinition,
      'listed',
      routes.listInboxes,
      records.decodeInboxPage,
    );
  }
  /** Bind delivery of an ordered batch under one provider key. */
  sendBatchEmails(): SendBatchEmailsOperation {
    return new SendBatchEmailsOperation(this);
  }
  /** Bind delivery of one message under a stable provider key. */
  sendEmail(): SendEmailOperation {
    return new SendEmailOperation(this);
  }
  /** Bind the email lookup query. */
  getEmail(): GetEmailOperation {
    return new GetEmailOperation(this);
  }

  /** Resolve a safe API key; invalid and unavailable credentials are terminal. */
  async resolveAPIKey(call: Call): Promise<string | undefined> {
    return (await this.resolveAPIKeyResolution(call)).apiKey;
  }

  /**
   * Resolve a safe API key, or report whether the failure may clear on a later attempt. Only reauthorization,
   * a missing or unselected connection, a broker refusal, and unusable material are terminal.
   */
  async resolveAPIKeyResolution(call: Call): Promise<{ apiKey?: string; isTransient: boolean }> {
    let credentials: Credentials;
    try {
      credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
    } catch (error) {
      return { isTransient: !isTerminalCredentialError(error) };
    }
    if (!(credentials?.apiKey instanceof SecretString)) return { isTransient: false };
    const key = credentials.apiKey.reveal();
    return key.trim() && isHeaderSafeCredential(key)
      ? { apiKey: key, isTransient: false }
      : { isTransient: false };
  }

  /** Send one no-redirect request with Resend's authentication and content headers. */
  async exchange(
    call: Call,
    apiKey: string,
    method: 'GET' | 'POST' | 'DELETE' | 'PATCH' | 'PUT',
    path: string,
    body?: Uint8Array,
    sendIdempotencyKey = method === 'POST',
    signal = call.context.cancellationSignal,
  ): Promise<ResendResponse> {
    const headers: Record<string, string> = {
      Authorization: `Bearer ${apiKey}`,
      Accept: 'application/json',
      'User-Agent': 'superdurable-resend/0.1',
    };
    if (body) headers['Content-Type'] = 'application/json';
    if (sendIdempotencyKey) headers['Idempotency-Key'] = call.idempotencyKey ?? '';
    const request: ProviderRequest = {
      url: this.endpoint + path,
      method,
      headers,
      maxResponseBytes: this.maxResponseBytes,
      addressPolicy: this.endpoint === publicEndpoint ? 'publicHTTPS' : 'privateNetworkHTTP',
      timeoutMs: this.timeoutMs,
      signal,
      ...(body ? { body } : {}),
    };
    try {
      const response = await this.send(request);
      if (response.body.byteLength > this.maxResponseBytes)
        return { ...response, body: new Uint8Array(), isTooLarge: true };
      return { ...response, isTooLarge: false };
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined && error.headers !== undefined) {
        return { status: error.status, headers: error.headers, body: new Uint8Array(), isTooLarge: true };
      }
      throw error;
    }
  }
}

/** Report a resolve failure no later attempt clears; a ZodError is stored material the decoder rejected. */
function isTerminalCredentialError(error: unknown): boolean {
  return (
    error instanceof ReauthorizationRequiredError ||
    error instanceof ObjectNotFoundError ||
    error instanceof ConnectionNotSelectedError ||
    error instanceof CredentialBrokerRejectedError ||
    error instanceof z.ZodError ||
    isCredentialMaterialError(error)
  );
}
