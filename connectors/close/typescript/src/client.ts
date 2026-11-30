// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  SecretString,
  newMutationBranch,
  newQueryBranch,
  newQueryRetry,
  type Call,
  type CredentialProvider,
  type Failure,
  type Mutation,
  type MutationDefinition,
  type Query,
  type QueryAttempt,
} from '@superdurable/connectors-sdk';
import {
  BodyTooLargeError,
  isHeaderSafeCredential,
  parseRetryAfter,
  sendProviderRequest,
  validateBaseURL,
  type ProviderRequest,
  type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import { GetLeadOperation, ListLeadsOperation } from './operations.js';

import { writeRecord } from './record-write.js';

import * as definitions from './generated/definitions.js';
import type {
  Config,
  CallActivity,
  CallPage,
  CreateOpportunityInput,
  GetCallInput,
  GetOpportunityInput,
  ListCallsInput,
  ListOpportunitiesInput,
  LogCallInput,
  Opportunity,
  OpportunityPage,
  UpdateCallInput,
  UpdateOpportunityInput,
  Contact,
  ContactPage,
  CreateContactInput,
  CreateEmailInput,
  CreateLeadInput,
  CreateNoteInput,
  CreateSMSInput,
  CreateTaskInput,
  Credentials,
  DeleteCallInput,
  DeleteContactInput,
  DeleteEmailInput,
  DeleteLeadInput,
  DeleteMeetingInput,
  DeleteNoteInput,
  DeleteOpportunityInput,
  DeleteSMSInput,
  DeleteTaskInput,
  DeletedCall,
  DeletedContact,
  DeletedEmail,
  DeletedLead,
  DeletedMeeting,
  DeletedNote,
  DeletedOpportunity,
  DeletedSMS,
  DeletedTask,
  EmailActivity,
  EmailPage,
  GetContactInput,
  GetEmailInput,
  GetMeetingInput,
  GetNoteInput,
  GetSMSInput,
  GetTaskInput,
  Lead,
  LeadPage,
  ListContactsInput,
  ListEmailsInput,
  ListMeetingsInput,
  ListNotesInput,
  ListSMSInput,
  ListTasksInput,
  MeetingActivity,
  MeetingPage,
  Note,
  NotePage,
  SMSActivity,
  SMSPage,
  SendEmailDraftInput,
  SendSMSDraftInput,
  Task,
  TaskPage,
  UpdateContactInput,
  UpdateEmailDraftInput,
  UpdateLeadInput,
  UpdateMeetingInput,
  UpdateNoteInput,
  UpdateSMSDraftInput,
  UpdateTaskInput,
} from './generated/models.js';
import {
  decodeCall,
  decodeOpportunity,
  decodeContact,
  decodeEmail,
  decodeMeeting,
  decodeNote,
  decodeSMS,
  decodeTask,
  detailQuery,
  hasRecordID,
  pageQuery,
} from './records.js';
import * as replacements from './replacements.js';
import {
  callTarget,
  opportunityTarget,
  leadTarget,
  contactTarget,
  taskTarget,
  noteTarget,
  emailTarget,
  smsTarget,
  meetingTarget,
  type RecordTarget,
} from './write-targets.js';

import { LimitedRecordWrite } from './limited-write.js';
import * as creations from './creation-fields.js';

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
    return pageQuery(
      this,
      definitions.ListContactsDefinition,
      '/contact/',
      decodeContact,
      (rows, hasMore) => ({
        contacts: rows,
        hasMore,
      }),
    );
  }

  /** Bind the getContact Query. */
  getContact(): Query<GetContactInput, Contact> {
    return detailQuery(
      this,
      definitions.GetContactDefinition,
      '/contact/',
      'cont_',
      (input) => input.contactId,
      'contactId must be a Close contact ID',
      decodeContact,
      () => ({ id: '', name: '', leadId: '' }),
    );
  }

  /** Bind the listCalls Query for the selected Close connection. */
  listCalls(): Query<ListCallsInput, CallPage> {
    return pageQuery(
      this,
      definitions.ListCallsDefinition,
      callTarget.collection,
      decodeCall,
      (calls, hasMore) => ({ calls, hasMore }),
      100,
    );
  }

  /** Bind the getCall Query for the selected Close connection. */
  getCall(): Query<GetCallInput, CallActivity> {
    return detailQuery(
      this,
      definitions.GetCallDefinition,
      callTarget.collection,
      callTarget.prefix,
      (input) => input.callId,
      'callId is invalid',
      decodeCall,
      callTarget.empty,
    );
  }

  /** Bind the logCall Mutation for the selected Close connection. */
  logCall(): Mutation<LogCallInput, CallActivity> {
    return new LimitedRecordWrite<LogCallInput, CallActivity>(
      definitions.LogCallDefinition,
      { ...callTarget, kind: 'create', success: 'logged', encode: creations.logCall },
      this.requestFor.bind(this),
      this.send,
      this.maxResponseBytes,
    );
  }

  /** Bind the updateCall Mutation for the selected Close connection. */
  updateCall(): Mutation<UpdateCallInput, CallActivity> {
    return this.updateOperation(
      definitions.UpdateCallDefinition,
      callTarget,
      (input) => input.callId,
      replacements.call,
    );
  }

  /** Bind the listOpportunities Query for the selected Close connection. */
  listOpportunities(): Query<ListOpportunitiesInput, OpportunityPage> {
    return pageQuery(
      this,
      definitions.ListOpportunitiesDefinition,
      opportunityTarget.collection,
      decodeOpportunity,
      (opportunities, hasMore) => ({ opportunities, hasMore }),
      250,
    );
  }

  /** Bind the getOpportunity Query for the selected Close connection. */
  getOpportunity(): Query<GetOpportunityInput, Opportunity> {
    return detailQuery(
      this,
      definitions.GetOpportunityDefinition,
      opportunityTarget.collection,
      opportunityTarget.prefix,
      (input) => input.opportunityId,
      'opportunityId is invalid',
      decodeOpportunity,
      opportunityTarget.empty,
    );
  }

  /** Bind the createOpportunity Mutation for the selected Close connection. */
  createOpportunity(): Mutation<CreateOpportunityInput, Opportunity> {
    return new LimitedRecordWrite<CreateOpportunityInput, Opportunity>(
      definitions.CreateOpportunityDefinition,
      { ...opportunityTarget, kind: 'create', encode: creations.createOpportunity },
      this.requestFor.bind(this),
      this.send,
      this.maxResponseBytes,
    );
  }

  /** Bind the updateOpportunity Mutation for the selected Close connection. */
  updateOpportunity(): Mutation<UpdateOpportunityInput, Opportunity> {
    return this.updateOperation(
      definitions.UpdateOpportunityDefinition,
      opportunityTarget,
      (input) => input.opportunityId,
      replacements.opportunity,
    );
  }

  /** Bind the listTasks Query. */
  listTasks(): Query<ListTasksInput, TaskPage> {
    return pageQuery(
      this,
      definitions.ListTasksDefinition,
      '/task/',
      decodeTask,
      (rows, hasMore) => ({
        tasks: rows,
        hasMore,
      }),
      1000,
    );
  }

  /** Bind the getTask Query. */
  getTask(): Query<GetTaskInput, Task> {
    return detailQuery(
      this,
      definitions.GetTaskDefinition,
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
    return pageQuery(
      this,
      definitions.ListNotesDefinition,
      '/activity/note/',
      decodeNote,
      (rows, hasMore) => ({
        notes: rows,
        hasMore,
      }),
    );
  }

  /** Bind the getNote Query. */
  getNote(): Query<GetNoteInput, Note> {
    return detailQuery(
      this,
      definitions.GetNoteDefinition,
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
    return pageQuery(
      this,
      definitions.ListEmailsDefinition,
      '/activity/email/',
      decodeEmail,
      (rows, hasMore) => ({
        emails: rows,
        hasMore,
      }),
    );
  }

  /** Bind the getEmail Query. */
  getEmail(): Query<GetEmailInput, EmailActivity> {
    return detailQuery(
      this,
      definitions.GetEmailDefinition,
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
    return pageQuery(this, definitions.ListSMSDefinition, '/activity/sms/', decodeSMS, (rows, hasMore) => ({
      messages: rows,
      hasMore,
    }));
  }

  /** Bind the getSMS Query. */
  getSMS(): Query<GetSMSInput, SMSActivity> {
    return detailQuery(
      this,
      definitions.GetSMSDefinition,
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
    return pageQuery(
      this,
      definitions.ListMeetingsDefinition,
      '/activity/meeting/',
      decodeMeeting,
      (rows, hasMore) => ({
        meetings: rows,
        hasMore,
      }),
    );
  }

  /** Bind the getMeeting Query. */
  getMeeting(): Query<GetMeetingInput, MeetingActivity> {
    return detailQuery(
      this,
      definitions.GetMeetingDefinition,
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
      definitions.DeleteLeadDefinition,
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
      definitions.DeleteContactDefinition,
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
      definitions.DeleteOpportunityDefinition,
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
      definitions.DeleteTaskDefinition,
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
      definitions.DeleteNoteDefinition,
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
      definitions.DeleteCallDefinition,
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
      definitions.DeleteEmailDefinition,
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
      definitions.DeleteSMSDefinition,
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
      definitions.DeleteMeetingDefinition,
      '/activity/meeting/',
      'acti_',
      (input) => input.meetingId,
      (id) => ({ meetingId: id }),
      'meetingId is invalid',
    );
  }

  /** Replace the supplied fields of one Close lead. */
  updateLead(): Mutation<UpdateLeadInput, Lead> {
    return this.updateOperation(
      definitions.UpdateLeadDefinition,
      leadTarget,
      (input) => input.leadId,
      replacements.lead,
    );
  }

  /** Replace the supplied fields of one Close contact. */
  updateContact(): Mutation<UpdateContactInput, Contact> {
    return this.updateOperation(
      definitions.UpdateContactDefinition,
      contactTarget,
      (input) => input.contactId,
      replacements.contact,
    );
  }

  /** Replace the supplied fields of one Close task. */
  updateTask(): Mutation<UpdateTaskInput, Task> {
    return this.updateOperation(
      definitions.UpdateTaskDefinition,
      taskTarget,
      (input) => input.taskId,
      replacements.task,
    );
  }

  /** Replace the supplied fields of one Close note. */
  updateNote(): Mutation<UpdateNoteInput, Note> {
    return this.updateOperation(
      definitions.UpdateNoteDefinition,
      noteTarget,
      (input) => input.noteId,
      replacements.note,
    );
  }

  /** Replace the supplied fields of one Close email draft. */
  updateEmailDraft(): Mutation<UpdateEmailDraftInput, EmailActivity> {
    return this.updateOperation(
      definitions.UpdateEmailDraftDefinition,
      emailTarget,
      (input) => input.emailId,
      replacements.emailDraft,
    );
  }

  /** Replace the supplied fields of one Close sms draft. */
  updateSMSDraft(): Mutation<UpdateSMSDraftInput, SMSActivity> {
    return this.updateOperation(
      definitions.UpdateSMSDraftDefinition,
      smsTarget,
      (input) => input.smsId,
      replacements.smsDraft,
    );
  }

  /** Replace the supplied fields of one Close meeting. */
  updateMeeting(): Mutation<UpdateMeetingInput, MeetingActivity> {
    return this.updateOperation(
      definitions.UpdateMeetingDefinition,
      meetingTarget,
      (input) => input.meetingId,
      replacements.meeting,
    );
  }

  /** Create a Close lead with bounded retries. */
  createLead(): Mutation<CreateLeadInput, Lead> {
    return new LimitedRecordWrite<CreateLeadInput, Lead>(
      definitions.CreateLeadDefinition,
      { ...leadTarget, kind: 'create', encode: creations.createLead },
      this.requestFor.bind(this),
      this.send,
      this.maxResponseBytes,
    );
  }

  /** Create a Close contact with bounded retries. */
  createContact(): Mutation<CreateContactInput, Contact> {
    return new LimitedRecordWrite<CreateContactInput, Contact>(
      definitions.CreateContactDefinition,
      { ...contactTarget, kind: 'create', encode: creations.createContact },
      this.requestFor.bind(this),
      this.send,
      this.maxResponseBytes,
    );
  }

  /** Create a Close task with bounded retries. */
  createTask(): Mutation<CreateTaskInput, Task> {
    return new LimitedRecordWrite<CreateTaskInput, Task>(
      definitions.CreateTaskDefinition,
      { ...taskTarget, kind: 'create', encode: creations.createTask },
      this.requestFor.bind(this),
      this.send,
      this.maxResponseBytes,
    );
  }

  /** Create a Close note with bounded retries. */
  createNote(): Mutation<CreateNoteInput, Note> {
    return new LimitedRecordWrite<CreateNoteInput, Note>(
      definitions.CreateNoteDefinition,
      { ...noteTarget, kind: 'create', encode: creations.createNote },
      this.requestFor.bind(this),
      this.send,
      this.maxResponseBytes,
    );
  }

  /** Create a Close email with bounded retries. */
  createEmail(): Mutation<CreateEmailInput, EmailActivity> {
    return new LimitedRecordWrite<CreateEmailInput, EmailActivity>(
      definitions.CreateEmailDefinition,
      { ...emailTarget, kind: 'create', encode: creations.createEmail },
      this.requestFor.bind(this),
      this.send,
      this.maxResponseBytes,
    );
  }

  /** Submit an existing email draft, checking its status before a resend. */
  sendEmailDraft(): Mutation<SendEmailDraftInput, EmailActivity> {
    return new LimitedRecordWrite<SendEmailDraftInput, EmailActivity>(
      definitions.SendEmailDraftDefinition,
      {
        ...emailTarget,
        kind: 'sendDraft',
        identify: (input) => input.emailId,
        sent: (value) => value.status === 'outbox' || value.status === 'sent',
      },
      this.requestFor.bind(this),
      this.send,
      this.maxResponseBytes,
    );
  }

  /** Create a Close SMS with bounded retries. */
  createSMS(): Mutation<CreateSMSInput, SMSActivity> {
    return new LimitedRecordWrite<CreateSMSInput, SMSActivity>(
      definitions.CreateSMSDefinition,
      { ...smsTarget, kind: 'create', encode: creations.createSMS },
      this.requestFor.bind(this),
      this.send,
      this.maxResponseBytes,
    );
  }

  /** Submit an existing SMS draft, checking its status before a resend. */
  sendSMSDraft(): Mutation<SendSMSDraftInput, SMSActivity> {
    return new LimitedRecordWrite<SendSMSDraftInput, SMSActivity>(
      definitions.SendSMSDraftDefinition,
      {
        ...smsTarget,
        kind: 'sendDraft',
        identify: (input) => input.smsId,
        sent: (value) => value.status === 'outbox' || value.status === 'sent',
      },
      this.requestFor.bind(this),
      this.send,
      this.maxResponseBytes,
    );
  }

  private updateOperation<Input, Output>(
    definition: MutationDefinition,
    target: RecordTarget<Output>,
    identify: (input: Input) => string,
    encode: (input: Input) => Uint8Array,
  ): Mutation<Input, Output> {
    const operation = definition.operation.operationId;
    return {
      definition: () => definition,
      idempotencyKey: (callId) => callId,
      invoke: async (call, input) => {
        let id: string;
        let body: Uint8Array;
        try {
          id = identify(input);
          if (!hasRecordID(id, target.prefix)) throw new TypeError('invalid resource ID');
          body = encode(input);
        } catch {
          return newMutationBranch(
            'defect',
            target.empty(),
            {},
            {
              kind: 'VALIDATION',
              provider: 'close',
              operation,
              message: 'A valid resource ID and replacement fields are required',
            },
          );
        }
        return writeRecord(
          call,
          operation,
          () => this.requestFor(call, 'PUT', target.collection + id + '/', body),
          this.send,
          this.maxResponseBytes,
          { updated: target.decode },
          target.empty(),
        );
      },
    };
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
        return writeRecord(
          call,
          operation,
          () => this.requestFor(call, 'DELETE', collection + id + '/'),
          this.send,
          this.maxResponseBytes,
          { deleted: result(id) },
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

  private async requestFor(
    call: Call,
    method: string,
    path: string,
    body?: Uint8Array,
  ): Promise<ProviderRequest> {
    const resolved = await this.credentials.resolve(call, call.context.cancellationSignal);
    if (!(resolved.apiKey instanceof SecretString)) throw new TypeError('Close API key is invalid');
    const apiKey = resolved.apiKey.reveal();
    if (!apiKey || !isHeaderSafeCredential(apiKey)) throw new TypeError('Close API key is invalid');
    return {
      url: this.baseURL + path,
      method,
      headers: {
        ...(body === undefined ? {} : { 'Content-Type': 'application/json' }),
        Accept: 'application/json',
        Authorization: `Basic ${Buffer.from(`${apiKey}:`).toString('base64')}`,
      },
      ...(body === undefined ? {} : { body }),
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
