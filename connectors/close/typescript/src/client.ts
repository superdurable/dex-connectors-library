// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  SecretString,
  type Call,
  type CredentialProvider,
  type Failure,
  type Query,
  type QueryAttempt,
  type Mutation,
  type MutationDefinition,
} from '@superdurable/connectors-sdk';
import { newQueryBranch, newQueryRetry } from '@superdurable/connectors-sdk';
import {
  BodyTooLargeError,
  isHeaderSafeCredential,
  parseRetryAfter,
  sendProviderRequest,
  validateBaseURL,
  type ProviderRequest,
  type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import type { Config, Credentials, Lead, LeadPage } from './generated/models.js';
import { GetLeadOperation, ListLeadsOperation } from './operations.js';

import {
  ListContactsDefinition,
  GetContactDefinition,
  ListTasksDefinition,
  GetTaskDefinition,
  ListNotesDefinition,
  GetNoteDefinition,
  ListEmailsDefinition,
  GetEmailDefinition,
  ListSMSDefinition,
  GetSMSDefinition,
  ListMeetingsDefinition,
  GetMeetingDefinition,
} from './generated/definitions.js';
import type {
  ListContactsInput,
  ContactPage,
  GetContactInput,
  Contact,
  ListTasksInput,
  TaskPage,
  GetTaskInput,
  Task,
  ListNotesInput,
  NotePage,
  GetNoteInput,
  Note,
  ListEmailsInput,
  EmailPage,
  GetEmailInput,
  EmailActivity,
  ListSMSInput,
  SMSPage,
  GetSMSInput,
  SMSActivity,
  ListMeetingsInput,
  MeetingPage,
  GetMeetingInput,
  MeetingActivity,
} from './generated/models.js';
import {
  pageQuery,
  detailQuery,
  decodeContact,
  decodeTask,
  decodeNote,
  decodeEmail,
  decodeSMS,
  decodeMeeting,
} from './records.js';

import {
  DeleteLeadDefinition,
  DeleteContactDefinition,
  DeleteOpportunityDefinition,
  DeleteTaskDefinition,
  DeleteNoteDefinition,
  DeleteCallDefinition,
  DeleteEmailDefinition,
  DeleteSMSDefinition,
  DeleteMeetingDefinition,
} from './generated/definitions.js';
import type {
  DeleteLeadInput,
  DeletedLead,
  DeleteContactInput,
  DeletedContact,
  DeleteOpportunityInput,
  DeletedOpportunity,
  DeleteTaskInput,
  DeletedTask,
  DeleteNoteInput,
  DeletedNote,
  DeleteCallInput,
  DeletedCall,
  DeleteEmailInput,
  DeletedEmail,
  DeleteSMSInput,
  DeletedSMS,
  DeleteMeetingInput,
  DeletedMeeting,
} from './generated/models.js';
import { deleteRecord } from './deletion.js';
import { hasRecordID } from './records.js';
import { newMutationBranch } from '@superdurable/connectors-sdk';

const defaultBaseURL = 'https://api.close.com/api/v1';
const defaultTimeoutMs = 30_000;
const defaultMaxResponseBytes = 4_194_304;

/** HTTP sender used by Close requests, injectable for provider tests. */
export type CloseRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;

/** Optional transport dependency for deterministic tests. */
export interface CloseClientOptions {
  /** Sender; omitted uses the SDK's bounded, pinned DNS transport. */
  send?: CloseRequestSender;
}

/** Immutable Close settings and per-call credential resolution. */
export class CloseClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: CloseRequestSender;

  /** Validate configuration without contacting Close. */
  constructor(
    config: Config,
    private readonly credentials: CredentialProvider<Credentials>,
    options: CloseClientOptions = {},
  ) {
    if (!credentials) throw new TypeError('Close credential source is required');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL);
    this.timeoutMs = config.timeoutMs || defaultTimeoutMs;
    this.maxResponseBytes = config.maxResponseBytes || defaultMaxResponseBytes;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0)
      throw new TypeError('Close timeout must be positive');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Close maxResponseBytes must be positive');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the listLeads Query. */ listLeads(): ListLeadsOperation {
    return new ListLeadsOperation(this);
  }
  /** Bind the getLead Query. */ getLead(): GetLeadOperation {
    return new GetLeadOperation(this);
  }

  /** Bind the listContacts Query. */
  listContacts(): Query<ListContactsInput, ContactPage> {
    return pageQuery(this, ListContactsDefinition, '/contact/', decodeContact, (rows, hasMore) => ({
      contacts: rows,
      hasMore,
    }));
  }

  /** Bind the getContact Query. */
  getContact(): Query<GetContactInput, Contact> {
    return detailQuery(
      this,
      GetContactDefinition,
      '/contact/',
      'cont_',
      (input) => input.contactId,
      'contactId must be a Close contact ID',
      decodeContact,
      () => ({ id: '', name: '', leadId: '' }),
    );
  }

  /** Bind the listTasks Query. */
  listTasks(): Query<ListTasksInput, TaskPage> {
    return pageQuery(this, ListTasksDefinition, '/task/', decodeTask, (rows, hasMore) => ({
      tasks: rows,
      hasMore,
    }));
  }

  /** Bind the getTask Query. */
  getTask(): Query<GetTaskInput, Task> {
    return detailQuery(
      this,
      GetTaskDefinition,
      '/task/',
      'task_',
      (input) => input.taskId,
      'taskId is invalid',
      decodeTask,
      () => ({ id: '', leadId: '', text: '', isComplete: false }),
    );
  }

  /** Bind the listNotes Query. */
  listNotes(): Query<ListNotesInput, NotePage> {
    return pageQuery(this, ListNotesDefinition, '/activity/note/', decodeNote, (rows, hasMore) => ({
      notes: rows,
      hasMore,
    }));
  }

  /** Bind the getNote Query. */
  getNote(): Query<GetNoteInput, Note> {
    return detailQuery(
      this,
      GetNoteDefinition,
      '/activity/note/',
      'acti_',
      (input) => input.noteId,
      'noteId is invalid',
      decodeNote,
      () => ({ id: '', leadId: '', note: '', title: '', pinned: false }),
    );
  }

  /** Bind the listEmails Query. */
  listEmails(): Query<ListEmailsInput, EmailPage> {
    return pageQuery(this, ListEmailsDefinition, '/activity/email/', decodeEmail, (rows, hasMore) => ({
      emails: rows,
      hasMore,
    }));
  }

  /** Bind the getEmail Query. */
  getEmail(): Query<GetEmailInput, EmailActivity> {
    return detailQuery(
      this,
      GetEmailDefinition,
      '/activity/email/',
      'acti_',
      (input) => input.emailId,
      'emailId is invalid',
      decodeEmail,
      () => ({ id: '', leadId: '', status: '', subject: '', bodyText: '', sender: '', to: [] }),
    );
  }

  /** Bind the listSMS Query. */
  listSMS(): Query<ListSMSInput, SMSPage> {
    return pageQuery(this, ListSMSDefinition, '/activity/sms/', decodeSMS, (rows, hasMore) => ({
      messages: rows,
      hasMore,
    }));
  }

  /** Bind the getSMS Query. */
  getSMS(): Query<GetSMSInput, SMSActivity> {
    return detailQuery(
      this,
      GetSMSDefinition,
      '/activity/sms/',
      'acti_',
      (input) => input.smsId,
      'smsId is invalid',
      decodeSMS,
      () => ({ id: '', leadId: '', status: '', text: '', localPhone: '', remotePhone: '' }),
    );
  }

  /** Bind the listMeetings Query. */
  listMeetings(): Query<ListMeetingsInput, MeetingPage> {
    return pageQuery(this, ListMeetingsDefinition, '/activity/meeting/', decodeMeeting, (rows, hasMore) => ({
      meetings: rows,
      hasMore,
    }));
  }

  /** Bind the getMeeting Query. */
  getMeeting(): Query<GetMeetingInput, MeetingActivity> {
    return detailQuery(
      this,
      GetMeetingDefinition,
      '/activity/meeting/',
      'acti_',
      (input) => input.meetingId,
      'meetingId is invalid',
      decodeMeeting,
      () => ({ id: '', leadId: '', title: '', status: '', startsAt: '', endsAt: '', userNoteHTML: '' }),
    );
  }

  /** Bind deletion of a Close lead by ID. */
  deleteLead(): Mutation<DeleteLeadInput, DeletedLead> {
    return this.deleteOperation(
      DeleteLeadDefinition,
      '/lead/',
      'lead_',
      (input) => input.leadId,
      (id) => ({ leadId: id }),
      'leadId must be a Close lead ID',
    );
  }

  /** Bind deletion of a Close contact by ID. */
  deleteContact(): Mutation<DeleteContactInput, DeletedContact> {
    return this.deleteOperation(
      DeleteContactDefinition,
      '/contact/',
      'cont_',
      (input) => input.contactId,
      (id) => ({ contactId: id }),
      'contactId must be a Close contact ID',
    );
  }

  /** Bind deletion of a Close opportunity by ID. */
  deleteOpportunity(): Mutation<DeleteOpportunityInput, DeletedOpportunity> {
    return this.deleteOperation(
      DeleteOpportunityDefinition,
      '/opportunity/',
      'oppo_',
      (input) => input.opportunityId,
      (id) => ({ opportunityId: id }),
      'opportunityId is invalid',
    );
  }

  /** Bind deletion of a Close task by ID. */
  deleteTask(): Mutation<DeleteTaskInput, DeletedTask> {
    return this.deleteOperation(
      DeleteTaskDefinition,
      '/task/',
      'task_',
      (input) => input.taskId,
      (id) => ({ taskId: id }),
      'taskId is invalid',
    );
  }

  /** Bind deletion of a Close note by ID. */
  deleteNote(): Mutation<DeleteNoteInput, DeletedNote> {
    return this.deleteOperation(
      DeleteNoteDefinition,
      '/activity/note/',
      'acti_',
      (input) => input.noteId,
      (id) => ({ noteId: id }),
      'noteId is invalid',
    );
  }

  /** Bind deletion of a Close call by ID. */
  deleteCall(): Mutation<DeleteCallInput, DeletedCall> {
    return this.deleteOperation(
      DeleteCallDefinition,
      '/activity/call/',
      'acti_',
      (input) => input.callId,
      (id) => ({ callId: id }),
      'callId is invalid',
    );
  }

  /** Bind deletion of a Close email by ID. */
  deleteEmail(): Mutation<DeleteEmailInput, DeletedEmail> {
    return this.deleteOperation(
      DeleteEmailDefinition,
      '/activity/email/',
      'acti_',
      (input) => input.emailId,
      (id) => ({ emailId: id }),
      'emailId is invalid',
    );
  }

  /** Bind deletion of a Close sms by ID. */
  deleteSMS(): Mutation<DeleteSMSInput, DeletedSMS> {
    return this.deleteOperation(
      DeleteSMSDefinition,
      '/activity/sms/',
      'acti_',
      (input) => input.smsId,
      (id) => ({ smsId: id }),
      'smsId is invalid',
    );
  }

  /** Bind deletion of a Close meeting by ID. */
  deleteMeeting(): Mutation<DeleteMeetingInput, DeletedMeeting> {
    return this.deleteOperation(
      DeleteMeetingDefinition,
      '/activity/meeting/',
      'acti_',
      (input) => input.meetingId,
      (id) => ({ meetingId: id }),
      'meetingId is invalid',
    );
  }

  private deleteOperation<Input, Output>(
    definition: MutationDefinition,
    collection: string,
    prefix: string,
    identify: (input: Input) => string,
    result: (id: string) => Output,
    invalidID: string,
  ): Mutation<Input, Output> {
    const operation = definition.operation.operationId;
    return {
      definition: () => definition,
      idempotencyKey: (callId) => callId,
      invoke: async (call, input) => {
        const id = identify(input);
        if (!hasRecordID(id, prefix))
          return newMutationBranch(
            'defect',
            result(''),
            {},
            {
              kind: 'VALIDATION',
              provider: 'close',
              operation,
              message: invalidID,
            },
          );
        return deleteRecord(
          call,
          operation,
          () => this.requestFor(call, 'DELETE', collection + id + '/'),
          this.send,
          this.maxResponseBytes,
          result(id),
          result(''),
        );
      },
    };
  }

  /** Send one read and classify its provider outcome. */
  async get<Output>(
    call: Call,
    operation: string,
    path: string,
    successBranch: string,
    notFoundBranch: string,
    decode: (body: Uint8Array) => Output,
    zero: Output,
  ): Promise<QueryAttempt<Output>> {
    let request: ProviderRequest;
    try {
      request = await this.requestFor(call, 'GET', path);
    } catch {
      return this.failed(
        operation,
        'defect',
        'AUTHENTICATION',
        'connection credentials are unavailable',
        zero,
      );
    }
    let response: ProviderResponse;
    try {
      response = await this.send(request);
    } catch (error) {
      if (error instanceof BodyTooLargeError) {
        if (error.status !== undefined && error.status !== 200)
          return this.classify(operation, error.status, error.headers?.['retry-after'], notFoundBranch, zero);
        return this.failed(
          operation,
          'invalidResponse',
          'RESPONSE_TOO_LARGE',
          'provider response exceeded configured limit',
          zero,
        );
      }
      return this.retry(operation, 'AVAILABILITY', 'provider request failed');
    }
    if (response.status !== 200)
      return this.classify(operation, response.status, response.headers['retry-after'], notFoundBranch, zero);
    if (response.body.length > this.maxResponseBytes)
      return this.failed(
        operation,
        'invalidResponse',
        'RESPONSE_TOO_LARGE',
        'provider response exceeded configured limit',
        zero,
      );
    try {
      return newQueryBranch(successBranch, decode(response.body), {});
    } catch {
      return this.failed(operation, 'invalidResponse', 'PROTOCOL', 'provider returned unusable JSON', zero);
    }
  }

  private async requestFor(call: Call, method: string, path: string): Promise<ProviderRequest> {
    const resolved = await this.credentials.resolve(call, call.context.cancellationSignal);
    if (!(resolved.apiKey instanceof SecretString)) throw new TypeError('Close API key is invalid');
    const apiKey = resolved.apiKey.reveal();
    if (!apiKey || !isHeaderSafeCredential(apiKey)) throw new TypeError('Close API key is invalid');
    return {
      url: this.baseURL + path,
      method,
      headers: {
        Accept: 'application/json',
        Authorization: `Basic ${Buffer.from(`${apiKey}:`).toString('base64')}`,
      },
      maxResponseBytes: Math.max(this.maxResponseBytes, 65_536),
      timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL === defaultBaseURL ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
  }

  private classify<Output>(
    operation: string,
    status: number,
    header: string | string[] | undefined,
    notFoundBranch: string,
    zero: Output,
  ): QueryAttempt<Output> {
    const retryAfterMs = parseRetryAfter(Array.isArray(header) ? (header[0] ?? '') : (header ?? ''));
    if (status === 429) return this.retry(operation, 'RATE_LIMIT', 'provider rate limit', retryAfterMs);
    if (status === 408 || status === 409 || status >= 500)
      return this.retry(operation, 'AVAILABILITY', 'provider temporarily unavailable', retryAfterMs);
    if (status === 404 && notFoundBranch !== 'providerRejected')
      return this.failed(operation, notFoundBranch, 'NOT_FOUND', 'provider resource was not found', zero);
    if (status === 401)
      return this.failed(
        operation,
        'providerRejected',
        'AUTHENTICATION',
        'provider rejected the API key',
        zero,
      );
    if (status === 403)
      return this.failed(operation, 'providerRejected', 'AUTHORIZATION', 'provider denied the request', zero);
    return this.failed(
      operation,
      'providerRejected',
      'PROVIDER_REJECTION',
      `provider rejected HTTP ${status}`,
      zero,
    );
  }

  private failed<Output>(
    operation: string,
    branch: string,
    kind: Failure['kind'],
    message: string,
    zero: Output,
  ): QueryAttempt<Output> {
    return newQueryBranch(branch, zero, {}, { kind, provider: 'close', operation, message });
  }

  private retry<Output>(
    operation: string,
    kind: Failure['kind'],
    message: string,
    after = 0,
  ): QueryAttempt<Output> {
    return newQueryRetry({ kind, provider: 'close', operation, message }, after);
  }
}

/** Empty result used for failed list branches. */
export const emptyLeadPage: LeadPage = { leads: [], hasMore: false };
/** Empty result used for failed get branches. */
export const emptyLead: Lead = { id: '', name: '' };
