// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { EventbriteClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/eventbrite/scenarios.json', import.meta.url),
  { exactIntegerInputs: true });
const connection = { provider: 'eventbrite', name: 'eventbrite' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeEventbrite, '/v3'));

async function invokeEventbrite(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
    const client = new EventbriteClient({ baseUrl: 'http://127.0.0.1:12345/v3' }, new StaticCredentialProvider([[connection, { privateToken: new SecretString('test-token') }]]), {
      send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
    });
    const call = scenarioCall(scenario, connection, 'eventbrite', context) as Call;
    if (scenario.operation === 'listOrganizations') return client.listOrganizations().invoke(call, models.ListOrganizationsInputSchema.parse(scenario.input));
    if (scenario.operation === 'listEvents') return client.listEvents().invoke(call, models.ListEventsInputSchema.parse(scenario.input));
    if (scenario.operation === 'getAttendee') return client.getAttendee().invoke(call, models.GetAttendeeInputSchema.parse(scenario.input));
    if (scenario.operation === 'getEvent') return client.getEvent().invoke(call, models.GetEventInputSchema.parse(scenario.input));
    if (scenario.operation === 'publishEvent') return productionMutation(client.publishEvent(), call, models.PublishEventInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    if (scenario.operation === 'createEvent') return productionMutation(client.createEvent(), call, models.CreateEventInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    if (scenario.operation === 'copyEvent') return productionMutation(client.copyEvent(), call, models.CopyEventInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    if (scenario.operation === 'updateEvent') return productionMutation(client.updateEvent(), call, models.UpdateEventInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    if (scenario.operation === 'unpublishEvent') return productionMutation(client.unpublishEvent(), call, models.UnpublishEventInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    if (scenario.operation === 'cancelEvent') return productionMutation(client.cancelEvent(), call, models.CancelEventInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    if (scenario.operation === 'deleteEvent') return productionMutation(client.deleteEvent(), call, models.DeleteEventInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    if (scenario.operation === 'listAttendeesByEvent') return client.listAttendeesByEvent().invoke(call, models.ListAttendeesByEventInputSchema.parse(scenario.input));
    if (scenario.operation === 'listAttendeesByOrganization') return client.listAttendeesByOrganization().invoke(call, models.ListAttendeesByOrganizationInputSchema.parse(scenario.input));
    if (scenario.operation === 'getOrder') return client.getOrder().invoke(call, models.GetOrderInputSchema.parse(scenario.input));
    if (scenario.operation === 'listOrdersByEvent') return client.listOrdersByEvent().invoke(call, models.ListOrdersByEventInputSchema.parse(scenario.input));
    if (scenario.operation === 'listOrdersByOrganization') return client.listOrdersByOrganization().invoke(call, models.ListOrdersByOrganizationInputSchema.parse(scenario.input));
    if (scenario.operation === 'getTicketClass') return client.getTicketClass().invoke(call, models.GetTicketClassInputSchema.parse(scenario.input));
    if (scenario.operation === 'listTicketClasses') return client.listTicketClasses().invoke(call, models.ListTicketClassesInputSchema.parse(scenario.input));
    if (scenario.operation === 'updateTicketClass') return productionMutation(client.updateTicketClass(), call, models.UpdateTicketClassInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    if (scenario.operation === 'createTicketClass') return productionMutation(client.createTicketClass(), call, models.CreateTicketClassInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    throw new Error(`unknown Eventbrite operation ${scenario.operation}`);
}

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}
