// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { once } from 'node:events';
import { readFileSync } from 'node:fs';
import { createServer } from 'node:http';
import {
  SecretString,
  TriggerDeliveryAbortedError,
  newTriggerContext,
  type TriggerEvent,
} from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import {
  CheckoutSessionUpdatedTriggerConfigurationSchema,
  checkoutSessionUpdatedWebhookHandler,
  newCheckoutSessionUpdatedTrigger,
  newConnection,
  StripeClient,
  type CheckoutSessionEvent,
} from '../src/index.js';
import { deliverWebhook } from './checkout_trigger_support.js';

interface CheckoutWebhookCase {
  name: string;
  body: string;
  header: string;
  status: number;
  maxBodyBytes?: number;
  noSecret?: boolean;
  eventTypes?: string[];
  payload?: CheckoutSessionEvent;
  unfilteredPayload?: CheckoutSessionEvent;
}
const scenarios: CheckoutWebhookCase[] = JSON.parse(
  readFileSync(
    new URL('../../../../conformance/connectors/stripe/checkout_webhooks.json', import.meta.url),
    'utf8',
  ),
);
const now = new Date(1700000000000);
it.each(scenarios)('serves Go webhook scenario $name', async (scenario) => {
  const client = new StripeClient(
    { webhookMaxBodyBytes: scenario.maxBodyBytes ?? 1_048_576 },
    {
      resolve: async () => ({
        authMethodId: 'api-key-with-webhook',
        secretKey: new SecretString('inert'),
        ...(!scenario.noSecret && { webhookSecret: new SecretString('checkout-test-only') }),
      }),
    },
    { now: () => now },
  );
  const connection = newConnection(client, { provider: 'stripe', name: 'payments' });
  const endpoint = checkoutSessionUpdatedWebhookHandler(connection);
  const received: TriggerEvent<CheckoutSessionEvent>[] = [];
  const runner = newCheckoutSessionUpdatedTrigger({
    connection,
    connectionName: 'payments',
    bindingName: 'checkout',
    configuration: { eventTypes: scenario.eventTypes ?? [] },
    target: {
      handleTrigger: async (_context, event) => {
        received.push(event);
      },
    },
  });
  const controller = new AbortController();
  const unfiltered: TriggerEvent<CheckoutSessionEvent>[] = [];
  const allEvents = newCheckoutSessionUpdatedTrigger({
    connection,
    connectionName: 'payments',
    bindingName: 'all-events',
    configuration: {},
    target: {
      handleTrigger: async (_context, event) => {
        unfiltered.push(event);
      },
    },
  });
  const running = [runner, allEvents].map((source) => source.run(newTriggerContext(controller.signal)));
  const server = createServer((request, response) => {
    void endpoint.serveHTTP(request, response);
  });
  try {
    server.listen(0, '127.0.0.1');
    await once(server, 'listening');
    const address = server.address();
    if (!address || typeof address === 'string') throw new Error('No listening port');
    await expect.poll(() => endpoint.runningSourceCount()).toBe(2);
    const response = await deliverWebhook(
      'http://127.0.0.1:' + address.port + '/webhooks/stripe',
      scenario.body,
      '',
      now,
      scenario.header,
    );
    expect(response.status).toBe(scenario.status);
    if (scenario.payload) {
      await expect.poll(() => received.length).toBe(1);
      expect(received[0]).toEqual({ id: 'evt_fixture', occurredAt: now, payload: scenario.payload });
    } else expect(received).toEqual([]);
    const allEventsPayload = scenario.unfilteredPayload ?? scenario.payload;
    if (allEventsPayload) {
      await expect.poll(() => unfiltered.length).toBe(1);
      expect(unfiltered[0]?.payload).toEqual(allEventsPayload);
    } else expect(unfiltered).toEqual([]);
  } finally {
    controller.abort();
    await Promise.all(
      running.map((task) => expect(task).rejects.toBeInstanceOf(TriggerDeliveryAbortedError)),
    );
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
});

it('rejects unknown and duplicate Checkout Session event types', () => {
  for (const eventTypes of [
    ['charge.succeeded'],
    ['checkout.session.completed', 'checkout.session.completed'],
  ]) {
    expect(CheckoutSessionUpdatedTriggerConfigurationSchema.safeParse({ eventTypes }).success).toBe(false);
  }
});
