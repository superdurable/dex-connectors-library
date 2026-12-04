// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createRequire } from 'node:module';
import type * as Models from './generated/models.js';

function escape(value: string, query: boolean): string {
  let result = '';
  for (const byte of Buffer.from(value, 'utf8')) {
    const char = String.fromCharCode(byte);
    if (/[A-Za-z0-9_.~-]/.test(char) || (!query && '$&+:=@'.includes(char))) result += char;
    else if (query && byte === 32) result += '+';
    else result += `%${byte.toString(16).toUpperCase().padStart(2, '0')}`;
  }
  return result;
}
export function detailPath(collection: string, identifier: string): string {
  return collection + '/' + escape(identifier, false);
}

function segment(value: string, allowWhitespace = false): string {
  if (typeof value !== 'string' || !value || (!allowWhitespace && /^\p{White_Space}*$/u.test(value)))
    throw new TypeError('missing Resend identifier');
  return escape(value, false);
}
function page(
  limit = 0,
  after = '',
  cursorNeedsLimit = false,
  filter?: readonly [string, string | undefined],
): string {
  if (
    !Number.isInteger(limit) ||
    limit < 0 ||
    limit > 100 ||
    typeof after !== 'string' ||
    (filter !== undefined && filter[1] !== undefined && typeof filter[1] !== 'string') ||
    (cursorNeedsLimit && after && limit === 0)
  )
    throw new TypeError('invalid Resend pagination');
  const parts: string[] = [];
  if (after) parts.push('after=' + escape(after, true));
  if (limit) parts.push('limit=' + limit);
  if (filter && filter[1]) parts.push(filter[0] + '=' + escape(filter[1], true));
  return parts.length ? '?' + parts.join('&') : '';
}

/** Build the getEmail provider route. */
export function getEmail(input: Models.GetEmailInput): string {
  return `/emails/${segment(input.id, true)}`;
}

/** Build the listEmails provider route. */
export function listEmails(input: Models.ListEmailsInput): string {
  return `/emails` + page(input.limit, input.after);
}

/** Build the getTopic provider route. */
export function getTopic(input: Models.GetTopicInput): string {
  return `/topics/${segment(input.id)}`;
}

/** Build the listTopics provider route. */
export function listTopics(input: Models.ListTopicsInput): string {
  return `/topics` + page(input.limit, input.after);
}

/** Build the getSegment provider route. */
export function getSegment(input: Models.GetSegmentInput): string {
  return `/segments/${segment(input.id)}`;
}

/** Build the listSegments provider route. */
export function listSegments(input: Models.ListSegmentsInput): string {
  return `/segments` + page(input.limit, input.after);
}

/** Build the listSegmentContacts provider route. */
export function listSegmentContacts(input: Models.ListSegmentContactsInput): string {
  return `/segments/${segment(input.segmentId)}/contacts` + page(input.limit, input.after);
}

/** Build the listContactSegments provider route. */
export function listContactSegments(input: Models.ListContactSegmentsInput): string {
  return `/contacts/${segment(input.contactId)}/segments` + page(input.limit, input.after);
}

/** Build the getContactTopics provider route. */
export function getContactTopics(input: Models.GetContactTopicsInput): string {
  return `/contacts/${segment(input.contactId)}/topics` + page(input.limit, input.after);
}

/** Build the getBroadcast provider route. */
export function getBroadcast(input: Models.GetBroadcastInput): string {
  return `/broadcasts/${segment(input.id)}`;
}

/** Build the listBroadcasts provider route. */
export function listBroadcasts(input: Models.ListBroadcastsInput): string {
  return `/broadcasts` + page(input.limit, input.after);
}

/** Build the getContact provider route. */
export function getContact(input: Models.GetContactInput): string {
  return `/contacts/${segment(input.idOrEmail)}`;
}

/** Build the listContacts provider route. */
export function listContacts(input: Models.ListContactsInput): string {
  return `/contacts` + page(input.limit, input.after);
}

/** Build the getDomain provider route. */
export function getDomain(input: Models.GetDomainInput): string {
  return `/domains/${segment(input.id)}`;
}

/** Build the listDomains provider route. */
export function listDomains(input: Models.ListDomainsInput): string {
  return `/domains` + page(input.limit, input.after, true);
}

/** Build the getTemplate provider route. */
export function getTemplate(input: Models.GetTemplateInput): string {
  return `/templates/${segment(input.id)}`;
}

/** Build the listTemplates provider route. */
export function listTemplates(input: Models.ListTemplatesInput): string {
  return `/templates` + page(input.limit, input.after);
}

/** Build the listSuppressions provider route. */
export function listSuppressions(input: Models.ListSuppressionsInput): string {
  if (input.origin && !['bounce', 'complaint', 'manual'].includes(input.origin))
    throw new TypeError('invalid Resend origin');
  return `/suppressions` + page(input.limit, input.after, false, ['origin', input.origin]);
}

/** Build the getSuppression provider route. */
export function getSuppression(input: Models.GetSuppressionInput): string {
  return `/suppressions/${segment(input.suppression)}`;
}

/** Build the getWebhook provider route. */
export function getWebhook(input: Models.GetWebhookInput): string {
  return `/webhooks/${segment(input.id)}`;
}

/** Build the listWebhooks provider route. */
export function listWebhooks(input: Models.ListWebhooksInput): string {
  return `/webhooks` + page(input.limit, input.after);
}

/** Build the listWebhookEvents provider route. */
export function listWebhookEvents(input: Models.ListWebhookEventsInput): string {
  return `/webhooks/${segment(input.webhookId)}/events` + page(input.limit, input.after);
}

/** Build the getWebhookEvent provider route. */
export function getWebhookEvent(input: Models.GetWebhookEventInput): string {
  return `/webhooks/${segment(input.webhookId)}/events/${segment(input.eventId)}`;
}

/** Build the getAutomation provider route. */
export function getAutomation(input: Models.GetAutomationInput): string {
  return `/automations/${segment(input.id)}`;
}

/** Build the listAutomations provider route. */
export function listAutomations(input: Models.ListAutomationsInput): string {
  if (input.status && !['enabled', 'disabled'].includes(input.status))
    throw new TypeError('invalid Resend status');
  return `/automations` + page(input.limit, input.after, false, ['status', input.status]);
}

/** Build the listAutomationRuns provider route. */
export function listAutomationRuns(input: Models.ListAutomationRunsInput): string {
  if (
    input.status &&
    !input.status.split(',').every((value) => ['running', 'completed', 'failed', 'cancelled'].includes(value))
  )
    throw new TypeError('invalid Resend status');
  return (
    `/automations/${segment(input.automationId)}/runs` +
    page(input.limit, input.after, false, ['status', input.status])
  );
}

/** Build the getAutomationRun provider route. */
export function getAutomationRun(input: Models.GetAutomationRunInput): string {
  return `/automations/${segment(input.automationId)}/runs/${segment(input.runId)}`;
}

/** Build the getInboxAgent provider route. */
export function getInboxAgent(input: Models.GetInboxAgentInput): string {
  return `/inboxes/${segment(input.inboxId)}/agent`;
}

/** Build the listInboxLabels provider route. */
export function listInboxLabels(input: Models.ListInboxLabelsInput): string {
  return `/inboxes/${segment(input.inboxId)}/labels`;
}

/** Build the getInboxThread provider route. */
export function getInboxThread(input: Models.GetInboxThreadInput): string {
  return `/inboxes/${segment(input.inboxId)}/threads/${segment(input.threadId)}`;
}

/** Build the getDomainClaim provider route. */
export function getDomainClaim(input: Models.GetDomainClaimInput): string {
  return `/domains/${segment(input.domainId)}/claim`;
}

/** Build the listEmailAttachments provider route. */
export function listEmailAttachments(input: Models.ListEmailAttachmentsInput): string {
  return `/emails/${segment(input.emailId)}/attachments` + page(input.limit, input.after);
}

/** Build the getEmailAttachment provider route. */
export function getEmailAttachment(input: Models.GetEmailAttachmentInput): string {
  return `/emails/${segment(input.emailId)}/attachments/${segment(input.attachmentId)}`;
}

/** Build the listReceivedEmails provider route. */
export function listReceivedEmails(input: Models.ListReceivedEmailsInput): string {
  return `/emails/receiving` + page(input.limit, input.after);
}

/** Build the getReceivedEmail provider route. */
export function getReceivedEmail(input: Models.GetReceivedEmailInput): string {
  return `/emails/receiving/${segment(input.id)}`;
}

/** Build the listReceivedEmailAttachments provider route. */
export function listReceivedEmailAttachments(input: Models.ListReceivedEmailAttachmentsInput): string {
  return `/emails/receiving/${segment(input.emailId)}/attachments` + page(input.limit, input.after);
}

/** Build the getReceivedEmailAttachment provider route. */
export function getReceivedEmailAttachment(input: Models.GetReceivedEmailAttachmentInput): string {
  return `/emails/receiving/${segment(input.emailId)}/attachments/${segment(input.attachmentId)}`;
}

/** Build the listContactImports provider route. */
export function listContactImports(input: Models.ListContactImportsInput): string {
  if (input.status && !['queued', 'in_progress', 'completed', 'failed'].includes(input.status))
    throw new TypeError('invalid Resend status');
  return `/contacts/imports` + page(input.limit, input.after, false, ['status', input.status]);
}

/** Build the getContactImport provider route. */
export function getContactImport(input: Models.GetContactImportInput): string {
  return `/contacts/imports/${segment(input.id)}`;
}

/** Build the listBroadcastClickedLinks provider route. */
export function listBroadcastClickedLinks(input: Models.ListBroadcastClickedLinksInput): string {
  return `/broadcasts/${segment(input.id)}/clicked-links` + page(input.limit, input.after);
}

/** Build the listLogs provider route. */
export function listLogs(input: Models.ListLogsInput): string {
  return `/logs` + page(input.limit, input.after);
}

/** Build the getLog provider route. */
export function getLog(input: Models.GetLogInput): string {
  return `/logs/${segment(input.id)}`;
}

/** Build the listWebhookEventAttempts provider route. */
export function listWebhookEventAttempts(input: Models.ListWebhookEventAttemptsInput): string {
  return (
    `/webhooks/${segment(input.webhookId)}/events/${segment(input.eventId)}/attempts` +
    page(input.limit, input.after)
  );
}

/** Build the getInbox provider route. */
export function getInbox(input: Models.GetInboxInput): string {
  return `/inboxes/${segment(input.id)}`;
}

/** Build the listInboxes provider route. */
export function listInboxes(input: Models.ListInboxesInput): string {
  return `/inboxes` + page(input.limit, input.after);
}

function cursorFields(limit = 0, after = '', before = ''): Record<string, string> {
  if (!Number.isInteger(limit) || limit < 0 || limit > 100 || (after && before))
    throw new TypeError('invalid Resend pagination');
  return { limit: limit ? String(limit) : '', after, before };
}

function filteredPath(path: string, fields: Record<string, string>): string {
  const parts: string[] = [];
  for (const key of Object.keys(fields).sort()) {
    const value = fields[key];
    if (typeof value !== 'string') throw new TypeError('invalid Resend query parameter');
    if (value) parts.push(key + '=' + escape(value, true));
  }
  return parts.length ? path + '?' + parts.join('&') : path;
}

function optionalFlag(value?: boolean): string {
  if (value == null) return '';
  if (typeof value !== 'boolean') throw new TypeError('invalid Resend filter flag');
  return String(value);
}

function joinedFilter(values: string[] = [], maximum: number): string {
  if (
    !Array.isArray(values) ||
    values.length > maximum ||
    values.some((value) => typeof value !== 'string' || /^\p{White_Space}*$/u.test(value))
  )
    throw new TypeError('invalid Resend filter list');
  return values.join(',');
}

function threadFields(input: Models.ListInboxThreadsInput): Record<string, string> {
  const folders = input.folders ?? [];
  if (
    !Array.isArray(folders) ||
    folders.some((folder) => !['inbox', 'archive', 'spam', 'sent', 'trash'].includes(folder))
  )
    throw new TypeError('invalid inbox folder');
  return {
    ...cursorFields(input.limit, input.after, input.before),
    folders: folders.join(','),
    labels: joinedFilter(input.labels, 50),
    read: optionalFlag(input.read),
  };
}

/** Build the filtered thread listing. */
export function listInboxThreads(input: Models.ListInboxThreadsInput): string {
  return filteredPath('/inboxes/' + segment(input.inboxId) + '/threads', threadFields(input));
}

/** Build a search with thread, participant, time and attachment filters. */
export function searchInboxThreads(input: Models.SearchInboxThreadsInput): string {
  const query = input.query ?? '';
  if (typeof query !== 'string' || Buffer.byteLength(query) > 256)
    throw new TypeError('invalid inbox search query');
  // Go appends /search to URL.Path, then re-escapes the entire decoded path.
  const inbox = segment(input.inboxId).replace(/%2F/g, '/').replace(/%2C/g, ',').replace(/%3B/g, ';');
  return filteredPath('/inboxes/' + inbox + '/threads/search', {
    ...threadFields(input),
    query,
    from: joinedFilter(input.from, 20),
    to: joinedFilter(input.to, 20),
    cc: joinedFilter(input.cc, 20),
    bcc: joinedFilter(input.bcc, 20),
    has_attachment: optionalFlag(input.hasAttachment),
    start_date: input.startDate ?? '',
    end_date: input.endDate ?? '',
  });
}

/** Build a thread email page. */
export function listInboxThreadEmails(input: Models.ListInboxThreadEmailsInput): string {
  const path = '/inboxes/' + segment(input.inboxId) + '/threads/' + segment(input.threadId) + '/emails';
  return filteredPath(path, cursorFields(input.limit, input.after, input.before));
}

/** Build a single thread email lookup. */
export function getInboxThreadEmail(input: Models.GetInboxThreadEmailInput): string {
  return (
    '/inboxes/' +
    segment(input.inboxId) +
    '/threads/' +
    segment(input.threadId) +
    '/emails/' +
    segment(input.emailId)
  );
}

/** Build a draft page. */
export function listInboxDrafts(input: Models.ListInboxDraftsInput): string {
  return filteredPath(
    '/inboxes/' + segment(input.inboxId) + '/drafts',
    cursorFields(input.limit, input.after, input.before),
  );
}

/** Build a single draft lookup. */
export function getInboxDraft(input: Models.GetInboxDraftInput): string {
  return '/inboxes/' + segment(input.inboxId) + '/drafts/' + segment(input.draftId);
}

/** Build a recipient page for a broadcast event type. */
export function listBroadcastRecipients(input: Models.ListBroadcastRecipientsInput): string {
  if (
    ![
      'sent',
      'delivered',
      'opened',
      'clicked',
      'bounced',
      'complained',
      'unsubscribed',
      'suppressed',
    ].includes(input.type)
  )
    throw new TypeError('invalid broadcast event type');
  if (
    input.bounceType &&
    (input.type !== 'bounced' || !['permanent', 'transient', 'undetermined'].includes(input.bounceType))
  )
    throw new TypeError('invalid bounce filter');
  return filteredPath('/broadcasts/' + segment(input.id) + '/recipients', {
    ...cursorFields(input.limit, input.after),
    type: input.type,
    email: input.email ?? '',
    bounce_type: input.bounceType ?? '',
  });
}

/** Build the getContactProperty provider route. */
export function getContactProperty(input: Models.GetContactPropertyInput): string {
  return '/contact-properties/' + segment(input.id);
}

/** Build the listContactProperties provider route. */
export function listContactProperties(input: Models.ListContactPropertiesInput): string {
  return '/contact-properties' + page(input.limit, input.after);
}

/** Build the getEvent provider route. */
export function getEvent(input: Models.GetEventInput): string {
  return '/events/' + segment(input.identifier);
}

/** Build the listEvents provider route. */
export function listEvents(input: Models.ListEventsInput): string {
  return '/events' + page(input.limit, input.after);
}

const metricNames = new Set([
  'received',
  'delivered',
  'complained',
  'suppressed',
  'bounced',
  'bounced_transient',
  'bounced_permanent',
  'bounced_undetermined',
  'opened',
  'clicked',
  'unsubscribed',
  'delivery_delayed',
  'failed',
  'sent',
  'unique_opened',
  'unique_clicked',
  'delivery_rate',
  'open_rate',
  'click_rate',
  'bounce_rate',
  'complaint_rate',
  'unsubscribe_rate',
]);
const reportingTimezones = (createRequire(import.meta.url)('tzdata') as { zones: Record<string, unknown> })
  .zones;
const reportingDate =
  /^([0-9]{4})-([0-9]{2})-([0-9]{2})(?:T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2})))?$/;

function validReportingDate(value: string): boolean {
  if (!value) return true;
  const match = reportingDate.exec(value);
  if (!match || match[0] !== value) return false;
  const [year, month, day, hour, minute, second, offsetHour, offsetMinute] = match
    .slice(1)
    .map((n) => Number(n ?? 0)) as [number, number, number, number, number, number, number, number];
  const leap = year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0);
  const days = [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  return (
    day >= 1 &&
    day <= (days[month - 1] ?? 0) &&
    hour < 24 &&
    minute < 60 &&
    second < 60 &&
    offsetHour <= 24 &&
    offsetMinute <= 60
  );
}

/** Validate the account usage period. */
export function getUsage(input: Models.GetUsageInput): string {
  if (!['', 'all', 'daily', 'monthly'].includes(input.period ?? ''))
    throw new TypeError('invalid usage period');
  return '/usage';
}

/** Validate the reporting selections and encode the provider query. */
export function getEmailMetrics(input: Models.GetEmailMetricsInput): string {
  const {
    startDate = '',
    endDate = '',
    timezone = '',
    granularity = '',
    metrics = [],
    dimensions = [],
    domainIds = [],
    emailIds = [],
    broadcastIds = [],
  } = input;
  if (!validReportingDate(startDate) || !validReportingDate(endDate))
    throw new TypeError('invalid reporting date');
  if (timezone && timezone !== 'Local' && timezone !== 'UTC' && !Object.hasOwn(reportingTimezones, timezone))
    throw new TypeError('invalid reporting timezone');
  if (
    !['', 'hourly', 'daily', 'weekly', 'monthly'].includes(granularity) ||
    metrics.some((m) => !metricNames.has(m)) ||
    dimensions.some((d) => !['period', 'domain', 'email', 'broadcast'].includes(d))
  )
    throw new TypeError('invalid metrics selection');
  if (
    (emailIds.length || dimensions.includes('email')) &&
    (broadcastIds.length || dimensions.includes('broadcast'))
  )
    throw new TypeError('email and broadcast filters cannot be combined');
  const fields: Record<string, string> = {
    start_date: startDate,
    end_date: endDate,
    timezone,
    granularity,
    metrics: metrics.join(','),
    dimensions: dimensions.join(','),
  };
  for (const [name, ids] of [
    ['domain_id', domainIds],
    ['email_id', emailIds],
    ['broadcast_id', broadcastIds],
  ] as const) {
    if (
      ids.length > 100 ||
      ids.some((id) => typeof id !== 'string' || /^\p{White_Space}*$/u.test(id) || id.includes(','))
    )
      throw new TypeError('invalid metrics resource filter');
    fields[name] = ids.join(',');
  }
  return filteredPath('/emails/metrics', fields);
}

export function deleteContact(value: Models.DeleteContactInput): string {
  return `/contacts/${segment(value.idOrEmail)}`;
}

export function deleteDomain(value: Models.DeleteDomainInput): string {
  return `/domains/${segment(value.id)}`;
}

export function deleteTopic(value: Models.DeleteTopicInput): string {
  return `/topics/${segment(value.id)}`;
}

export function deleteSegment(value: Models.DeleteSegmentInput): string {
  return `/segments/${segment(value.id)}`;
}

export function deleteContactProperty(value: Models.DeleteContactPropertyInput): string {
  return `/contact-properties/${segment(value.id)}`;
}

export function deleteBroadcast(value: Models.DeleteBroadcastInput): string {
  return `/broadcasts/${segment(value.id)}`;
}

export function deleteTemplate(value: Models.DeleteTemplateInput): string {
  return `/templates/${segment(value.id)}`;
}

export function deleteSuppression(value: Models.DeleteSuppressionInput): string {
  return `/suppressions/${segment(value.suppression)}`;
}

export function deleteWebhook(value: Models.DeleteWebhookInput): string {
  return `/webhooks/${segment(value.id)}`;
}

export function deleteEvent(value: Models.DeleteEventInput): string {
  return `/events/${segment(value.identifier)}`;
}

export function deleteAutomation(value: Models.DeleteAutomationInput): string {
  return `/automations/${segment(value.id)}`;
}

export function deleteInbox(value: Models.DeleteInboxInput): string {
  return `/inboxes/${segment(value.id)}`;
}

export function deleteInboxLabel(value: Models.DeleteInboxLabelInput): string {
  return `/inboxes/${segment(value.inboxId)}/labels/${segment(value.labelId)}`;
}

export function deleteInboxThread(value: Models.DeleteInboxThreadInput): string {
  return `/inboxes/${segment(value.inboxId)}/threads/${segment(value.threadId)}`;
}

export function deleteInboxDraft(value: Models.DeleteInboxDraftInput): string {
  return `/inboxes/${segment(value.inboxId)}/drafts/${segment(value.draftId)}`;
}

export function stopAutomation(value: Models.StopAutomationInput): string {
  return `/automations/${segment(value.id)}/stop`;
}

export function publishTemplate(value: Models.PublishTemplateInput): string {
  return `/templates/${segment(value.id)}/publish`;
}

export function cancelBroadcast(value: Models.CancelBroadcastInput): string {
  return `/broadcasts/${segment(value.id)}/cancel`;
}

export function verifyDomain(value: Models.VerifyDomainInput): string {
  return `/domains/${segment(value.id)}/verify`;
}

export function cancelScheduledEmail(value: Models.CancelScheduledEmailInput): string {
  return `/emails/${segment(value.id)}/cancel`;
}

export function verifyDomainClaim(value: Models.VerifyDomainClaimInput): string {
  return `/domains/${segment(value.domainId)}/claim/verify`;
}

export function contactSegment(value: Models.ContactSegmentInput): string {
  return `/contacts/${segment(value.contactId)}/segments/${segment(value.segmentId)}`;
}

export function updateContact(value: Models.UpdateContactInput): string {
  return `/contacts/${segment(value.idOrEmail)}`;
}

export function updateDomain(value: Models.UpdateDomainInput): string {
  return `/domains/${segment(value.id)}`;
}

export function updateSegment(value: Models.UpdateSegmentInput): string {
  return `/segments/${segment(value.id)}`;
}

export function updateTopic(value: Models.UpdateTopicInput): string {
  return `/topics/${segment(value.id)}`;
}

export function updateInboxLabel(value: Models.UpdateInboxLabelInput): string {
  return `/inboxes/${segment(value.inboxId)}/labels/${segment(value.labelId)}`;
}

export function updateInbox(value: Models.UpdateInboxInput): string {
  return `/inboxes/${segment(value.id)}`;
}

export function updateInboxThread(value: Models.UpdateInboxThreadInput): string {
  return `/inboxes/${segment(value.inboxId)}/threads/${segment(value.threadId)}`;
}

export function changeInboxThreadLabels(value: Models.ChangeInboxThreadLabelsInput): string {
  return `/inboxes/${segment(value.inboxId)}/threads/${segment(value.threadId)}/labels`;
}

export function removeInboxThreadLabel(value: Models.RemoveInboxThreadLabelInput): string {
  return `/inboxes/${segment(value.inboxId)}/threads/${segment(value.threadId)}/labels/${segment(value.labelId)}`;
}

export function updateInboxAgent(value: Models.UpdateInboxAgentInput): string {
  return `/inboxes/${segment(value.inboxId)}/agent`;
}

export function updateBroadcast(value: Models.UpdateBroadcastInput): string {
  return `/broadcasts/${segment(value.id)}`;
}

export function updateWebhook(value: Models.UpdateWebhookInput): string {
  return `/webhooks/${segment(value.id)}`;
}

export function updateInboxDraft(value: Models.UpdateInboxDraftInput): string {
  return `/inboxes/${segment(value.inboxId)}/drafts/${segment(value.draftId)}`;
}

export function updateEvent(value: Models.UpdateEventInput): string {
  return `/events/${segment(value.identifier)}`;
}

export function updateScheduledEmail(value: Models.UpdateScheduledEmailInput): string {
  return `/emails/${segment(value.id)}`;
}

export function updateContactProperty(value: Models.UpdateContactPropertyInput): string {
  return `/contact-properties/${segment(value.id)}`;
}

export function updateContactTopics(value: Models.UpdateContactTopicsInput): string {
  return `/contacts/${segment(value.contactId)}/topics`;
}

export function updateTemplate(value: Models.UpdateTemplateInput): string {
  return `/templates/${segment(value.id)}`;
}

export function updateAutomation(value: Models.UpdateAutomationInput): string {
  return `/automations/${segment(value.id)}`;
}

export function replyInboxThreadEmail(value: Models.ReplyInboxThreadEmailInput): string {
  return `/inboxes/${segment(value.inboxId)}/threads/${segment(value.threadId)}/emails/${segment(value.emailId)}/reply`;
}

export function forwardInboxThreadEmail(value: Models.ForwardInboxThreadEmailInput): string {
  return `/inboxes/${segment(value.inboxId)}/threads/${segment(value.threadId)}/emails/${segment(value.emailId)}/forward`;
}

export function createInboxDraft(value: Models.CreateInboxDraftInput): string {
  return `/inboxes/${segment(value.inboxId)}/drafts`;
}

export function sendInboxDraft(value: Models.SendInboxDraftInput): string {
  return `/inboxes/${segment(value.inboxId)}/drafts/${segment(value.draftId)}/send`;
}

export function duplicateAutomation(value: Models.DuplicateAutomationInput): string {
  return `/automations/${segment(value.id)}/duplicate`;
}

export function duplicateBroadcast(value: Models.DuplicateBroadcastInput): string {
  return `/broadcasts/${segment(value.id)}/duplicate`;
}

export function duplicateTemplate(value: Models.DuplicateTemplateInput): string {
  return `/templates/${segment(value.id)}/duplicate`;
}

export function replayWebhookEvent(value: Models.ReplayWebhookEventInput): string {
  return `/webhooks/${segment(value.webhookId)}/events/${segment(value.eventId)}/replay`;
}
