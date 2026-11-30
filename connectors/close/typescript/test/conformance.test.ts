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

async function replayDeletion<Input, Output>(
  call: Call,
  scenario: Scenario,
  mutation: Mutation<Input, Output>,
  input: Input,
) {
  if (!scenario.idempotencyKey) throw new Error('deletion scenario requires its production key');
  return invokeProductionMutation(
    mutation,
    scenario.idempotencyKey,
    (recording) => runMutation(recording as Mutation<Input, Output>, call, input),
    (error) => error instanceof RetryError,
  );
}

const operations = {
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
    replayDeletion(call, scenario, client.deleteLead(), models.DeleteLeadInputSchema.parse(input)),
  deleteContact: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayDeletion(call, scenario, client.deleteContact(), models.DeleteContactInputSchema.parse(input)),
  deleteOpportunity: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayDeletion(
      call,
      scenario,
      client.deleteOpportunity(),
      models.DeleteOpportunityInputSchema.parse(input),
    ),
  deleteTask: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayDeletion(call, scenario, client.deleteTask(), models.DeleteTaskInputSchema.parse(input)),
  deleteNote: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayDeletion(call, scenario, client.deleteNote(), models.DeleteNoteInputSchema.parse(input)),
  deleteCall: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayDeletion(call, scenario, client.deleteCall(), models.DeleteCallInputSchema.parse(input)),
  deleteEmail: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayDeletion(call, scenario, client.deleteEmail(), models.DeleteEmailInputSchema.parse(input)),
  deleteSMS: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayDeletion(call, scenario, client.deleteSMS(), models.DeleteSMSInputSchema.parse(input)),
  deleteMeeting: (client: CloseClient, call: Call, input: unknown, scenario: Scenario) =>
    replayDeletion(call, scenario, client.deleteMeeting(), models.DeleteMeetingInputSchema.parse(input)),
};

function isSupported(operation: string): operation is keyof typeof operations {
  return Object.hasOwn(operations, operation);
}

const scenarios = loadScenarios(
  new URL('../../../../conformance/connectors/close/scenarios.json', import.meta.url),
).filter((scenario) => isSupported(scenario.operation));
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

async function invokeClose(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) =>
    answerRecordedRequest(recorder, request, (before) => new ProviderTransportError(before));
  const client = new CloseClient(
    { baseUrl: 'http://127.0.0.1:21201/api/v1' },
    {
      resolve: async () => ({ apiKey: new SecretString('test-secret-key') }),
    },
    { send: sender },
  );
  const call = scenarioCall(scenario, connection, 'close', context) as Call;
  if (!isSupported(scenario.operation)) throw new Error(`unknown Close operation ${scenario.operation}`);
  return operations[scenario.operation](client, call, scenario.input, scenario);
}
