// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import {
  SecretString,
  type Call,
  type Mutation,
  RetryError,
  runMutation,
} from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import {
  answerRecordedRequest,
  ExchangeRecorder,
  type HeartbeatContext,
  invokeProductionMutation,
  loadScenarios,
  replay,
  scenarioCall,
  type Scenario,
} from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { CloseClient } from '../src/client.js';
import * as models from '../src/generated/models.js';

async function replayRecordWrite<Input, Output>(
  call: Call,
  scenario: Scenario,
  mutation: Mutation<Input, Output>,
  input: Input,
) {
  if (!scenario.idempotencyKey) throw new Error('write scenario requires its production key');
  return invokeProductionMutation(
    mutation,
    scenario.idempotencyKey,
    (recording) => runMutation(recording as Mutation<Input, Output>, call, input),
    (error) => error instanceof RetryError,
  );
}

const operations = {
  listCalls: (client: CloseClient, call: Call, input: unknown) =>
    client.listCalls().invoke(call, models.ListCallsInputSchema.parse(input)),
  getCall: (client: CloseClient, call: Call, input: unknown) =>
    client.getCall().invoke(call, models.GetCallInputSchema.parse(input)),
  logCall: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.logCall(), models.LogCallInputSchema.parse(input)),
  updateCall: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.updateCall(), models.UpdateCallInputSchema.parse(input)),
  listOpportunities: (client: CloseClient, call: Call, input: unknown) =>
    client.listOpportunities().invoke(call, models.ListOpportunitiesInputSchema.parse(input)),
  getOpportunity: (client: CloseClient, call: Call, input: unknown) =>
    client.getOpportunity().invoke(call, models.GetOpportunityInputSchema.parse(input)),
  createOpportunity: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(
      call,
      scenario,
      client.createOpportunity(),
      models.CreateOpportunityInputSchema.parse(input),
    ),
  updateOpportunity: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(
      call,
      scenario,
      client.updateOpportunity(),
      models.UpdateOpportunityInputSchema.parse(input),
    ),

  listLeads: (client: CloseClient, call: Call, input: unknown) =>
    client.listLeads().invoke(call, models.ListLeadsInputSchema.parse(input)),
  getLead: (client: CloseClient, call: Call, input: unknown) =>
    client.getLead().invoke(call, models.GetLeadInputSchema.parse(input)),
  listContacts: (client: CloseClient, call: Call, input: unknown) =>
    client.listContacts().invoke(call, models.ListContactsInputSchema.parse(input)),
  getContact: (client: CloseClient, call: Call, input: unknown) =>
    client.getContact().invoke(call, models.GetContactInputSchema.parse(input)),
  listTasks: (client: CloseClient, call: Call, input: unknown) =>
    client.listTasks().invoke(call, models.ListTasksInputSchema.parse(input)),
  getTask: (client: CloseClient, call: Call, input: unknown) =>
    client.getTask().invoke(call, models.GetTaskInputSchema.parse(input)),
  listNotes: (client: CloseClient, call: Call, input: unknown) =>
    client.listNotes().invoke(call, models.ListNotesInputSchema.parse(input)),
  getNote: (client: CloseClient, call: Call, input: unknown) =>
    client.getNote().invoke(call, models.GetNoteInputSchema.parse(input)),
  listEmails: (client: CloseClient, call: Call, input: unknown) =>
    client.listEmails().invoke(call, models.ListEmailsInputSchema.parse(input)),
  getEmail: (client: CloseClient, call: Call, input: unknown) =>
    client.getEmail().invoke(call, models.GetEmailInputSchema.parse(input)),
  listSMS: (client: CloseClient, call: Call, input: unknown) =>
    client.listSMS().invoke(call, models.ListSMSInputSchema.parse(input)),
  getSMS: (client: CloseClient, call: Call, input: unknown) =>
    client.getSMS().invoke(call, models.GetSMSInputSchema.parse(input)),
  listMeetings: (client: CloseClient, call: Call, input: unknown) =>
    client.listMeetings().invoke(call, models.ListMeetingsInputSchema.parse(input)),
  getMeeting: (client: CloseClient, call: Call, input: unknown) =>
    client.getMeeting().invoke(call, models.GetMeetingInputSchema.parse(input)),
  deleteLead: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.deleteLead(), models.DeleteLeadInputSchema.parse(input)),
  deleteContact: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.deleteContact(), models.DeleteContactInputSchema.parse(input)),
  deleteOpportunity: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(
      call,
      scenario,
      client.deleteOpportunity(),
      models.DeleteOpportunityInputSchema.parse(input),
    ),
  deleteTask: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.deleteTask(), models.DeleteTaskInputSchema.parse(input)),
  deleteNote: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.deleteNote(), models.DeleteNoteInputSchema.parse(input)),
  deleteCall: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.deleteCall(), models.DeleteCallInputSchema.parse(input)),
  deleteEmail: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.deleteEmail(), models.DeleteEmailInputSchema.parse(input)),
  deleteSMS: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.deleteSMS(), models.DeleteSMSInputSchema.parse(input)),
  deleteMeeting: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.deleteMeeting(), models.DeleteMeetingInputSchema.parse(input)),
  updateLead: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.updateLead(), models.UpdateLeadInputSchema.parse(input)),
  updateContact: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.updateContact(), models.UpdateContactInputSchema.parse(input)),
  updateTask: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.updateTask(), models.UpdateTaskInputSchema.parse(input)),
  updateNote: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.updateNote(), models.UpdateNoteInputSchema.parse(input)),
  updateEmailDraft: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(
      call,
      scenario,
      client.updateEmailDraft(),
      models.UpdateEmailDraftInputSchema.parse(input),
    ),
  updateSMSDraft: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.updateSMSDraft(), models.UpdateSMSDraftInputSchema.parse(input)),
  updateMeeting: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.updateMeeting(), models.UpdateMeetingInputSchema.parse(input)),
  createLead: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.createLead(), models.CreateLeadInputSchema.parse(input)),
  createContact: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.createContact(), models.CreateContactInputSchema.parse(input)),
  createTask: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.createTask(), models.CreateTaskInputSchema.parse(input)),
  createNote: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.createNote(), models.CreateNoteInputSchema.parse(input)),
  createEmail: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.createEmail(), models.CreateEmailInputSchema.parse(input)),
  sendEmailDraft: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.sendEmailDraft(), models.SendEmailDraftInputSchema.parse(input)),
  createSMS: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.createSMS(), models.CreateSMSInputSchema.parse(input)),
  sendSMSDraft: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayRecordWrite(call, scenario, client.sendSMSDraft(), models.SendSMSDraftInputSchema.parse(input)),
};

function isSupported(operation: string): operation is keyof typeof operations {
  return Object.hasOwn(operations, operation);
}

const scenarios = loadScenarios(
  new URL('../../../../conformance/connectors/close/scenarios.json', import.meta.url),
  {
    exactIntegerInputs: (operation) =>
      ['createOpportunity', 'updateOpportunity', 'listOpportunities', 'listCalls'].includes(operation),
  },
);
const connection = { provider: 'close', name: 'close' };

it('replays Go recordings for every published factory', () => {
  const manifest = JSON.parse(readFileSync(new URL('../dex-connector.json', import.meta.url), 'utf8')) as {
    factories: { operationId: string }[];
  };
  expect(new Set(scenarios.map((scenario) => scenario.operation))).toEqual(
    new Set(manifest.factories.map((factory) => factory.operationId)),
  );
});

it.each(scenarios)('matches Go conformance: $name', (scenario) => replay(scenario, invokeClose));

it.each([
  'createLead-rateLimit',
  'sendSMSDraft-serverUnavailable',
  'updateTask-rateLimit',
  'deleteContact-rateLimit',
])('retains the recorded HTTP decision when the body is interrupted in %s', async (name) => {
  const scenario = scenarios.find((item) => item.name === name);
  if (!scenario) throw new Error('missing write scenario');
  await replay(scenario, (item, recorder, context) => invokeClose(item, recorder, context, true));
});

async function invokeClose(
  scenario: Scenario,
  recorder: ExchangeRecorder,
  context: HeartbeatContext,
  interruptBody = false,
) {
  const sender = async (request: ProviderRequest) => {
    const reply = await answerRecordedRequest(
      recorder,
      request,
      (before) => new ProviderTransportError(before),
    );
    if (interruptBody) throw new ProviderTransportError(false, reply.status, reply.headers);
    return reply;
  };
  const client = new CloseClient(
    {
      baseUrl: 'http://127.0.0.1:21201/api/v1',
      maxResponseBytes: scenario.name === 'getLead-oversize' ? 16 : 4194304,
    },
    {
      resolve: async () => ({
        apiKey: new SecretString(scenario.name === 'getLead-missing-key' ? '' : 'test-secret-key'),
      }),
    },
    { send: sender },
  );
  const call = scenarioCall(scenario, connection, 'close', context) as Call;
  if (!isSupported(scenario.operation)) throw new Error(`unknown Close operation ${scenario.operation}`);
  return operations[scenario.operation](client, call, scenario.input, scenario);
}
