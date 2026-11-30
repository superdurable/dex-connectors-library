// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type {
  CallActivity,
  Opportunity,
  Lead,
  Contact,
  Task,
  Note,
  EmailActivity,
  SMSActivity,
  MeetingActivity,
} from './generated/models.js';
import { parseJSONNumberTokens } from './generated/models.js';
import { decodeLead } from './operations.js';
import {
  decodeCall,
  decodeOpportunity,
  decodeContact,
  decodeTask,
  decodeNote,
  decodeEmail,
  decodeSMS,
  decodeMeeting,
} from './records.js';

/** Close collection, ID prefix and typed result shared by writes to the same resource. */
export interface RecordTarget<Output> {
  collection: string;
  prefix: string;
  decode: (body: Uint8Array) => Output;
  empty: () => Output;
}

function jsonRecord<Output>(project: (value: unknown) => Output): (body: Uint8Array) => Output {
  return (body) => project(parseJSONNumberTokens(Buffer.from(body).toString('utf8')));
}

export const leadTarget: RecordTarget<Lead> = {
  collection: '/lead/',
  prefix: 'lead_',
  decode: decodeLead,
  empty: () => ({ id: '', name: '' }),
};

export const contactTarget: RecordTarget<Contact> = {
  collection: '/contact/',
  prefix: 'cont_',
  decode: jsonRecord(decodeContact),
  empty: () => ({ id: '', leadId: '', name: '' }),
};

export const taskTarget: RecordTarget<Task> = {
  collection: '/task/',
  prefix: 'task_',
  decode: jsonRecord(decodeTask),
  empty: () => ({ id: '', leadId: '', text: '', isComplete: false }),
};

export const noteTarget: RecordTarget<Note> = {
  collection: '/activity/note/',
  prefix: 'acti_',
  decode: jsonRecord(decodeNote),
  empty: () => ({ id: '', leadId: '', note: '', title: '', pinned: false }),
};

export const emailTarget: RecordTarget<EmailActivity> = {
  collection: '/activity/email/',
  prefix: 'acti_',
  decode: jsonRecord(decodeEmail),
  empty: () => ({ id: '', leadId: '', subject: '', bodyText: '', status: '', sender: '', to: [] }),
};

export const smsTarget: RecordTarget<SMSActivity> = {
  collection: '/activity/sms/',
  prefix: 'acti_',
  decode: jsonRecord(decodeSMS),
  empty: () => ({ id: '', leadId: '', text: '', status: '', localPhone: '', remotePhone: '' }),
};

export const meetingTarget: RecordTarget<MeetingActivity> = {
  collection: '/activity/meeting/',
  prefix: 'acti_',
  decode: jsonRecord(decodeMeeting),
  empty: () => ({ id: '', leadId: '', title: '', status: '', startsAt: '', endsAt: '', userNoteHTML: '' }),
};

export const callTarget: RecordTarget<CallActivity> = {
  collection: '/activity/call/',
  prefix: 'acti_',
  decode: jsonRecord(decodeCall),
  empty: () => ({ id: '', leadId: '', direction: '', status: '', durationSeconds: null, note: '' }),
};
export const opportunityTarget: RecordTarget<Opportunity> = {
  collection: '/opportunity/',
  prefix: 'oppo_',
  decode: jsonRecord(decodeOpportunity),
  empty: () => ({ id: '', leadId: '', statusId: '', valueCents: null }),
};
