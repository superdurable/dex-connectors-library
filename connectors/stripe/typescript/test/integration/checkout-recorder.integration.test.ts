// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import type { Client } from '@superdurable/dex';
import { TriggerDeliveryAbortedError } from '@superdurable/connectors-sdk';
import type { LoadedProject } from '@superdurable/connectors-sdk/projectconfig';
import { expect, it } from 'vitest';
import { runCheckoutRecorder } from '../../examples/checkout-recorder/app.js';
import {
  ConnectionName,
  CheckoutTriggerBinding,
  CheckoutRecorderFlow,
  type CheckoutRecord,
} from '../../examples/checkout-recorder/flow/workflow.js';
import {
  checkoutWebhookBody,
  deliverWebhook,
  newTestProject,
  newRecordingLogger,
} from '../checkout_trigger_support.js';

const dexAddress = () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  return address;
};
const inboxKey = {
  connectorId: 'stripe',
  connectionName: ConnectionName,
  triggerName: 'checkoutSessionUpdated',
  bindingName: CheckoutTriggerBinding,
};

function startRecorder(project: LoadedProject, serverAddress: string) {
  const stop = new AbortController();
  const logger = newRecordingLogger();
  let resolveListening!: (url: string) => void;
  let resolveReady!: (ready: { client: Client; flow: CheckoutRecorderFlow }) => void;
  const listening = new Promise<string>((resolve) => {
    resolveListening = resolve;
  });
  const ready = new Promise<{ client: Client; flow: CheckoutRecorderFlow }>((resolve) => {
    resolveReady = resolve;
  });
  const running = runCheckoutRecorder(
    project,
    {
      serverAddress,
      webhookHost: '127.0.0.1',
      webhookPort: 0,
      logger,
      onListening: resolveListening,
      onReady: resolveReady,
    },
    stop.signal,
  );
  return { stop, logger, listening, ready, running };
}

/** Wait until /readyz reports that the binding receives deliveries. */
async function waitUntilReceiving(webhookURL: string): Promise<string> {
  const readiness = webhookURL.replace(/\/webhooks\/stripe$/, '/readyz');
  await expect.poll(async () => (await fetch(readiness)).status, { timeout: 30_000 }).toBe(200);
  return webhookURL;
}

async function waitForFlowToExist(client: Client, flowId: string): Promise<void> {
  const deadline = Date.now() + 30_000;
  for (;;) {
    try {
      await client.describeFlow(flowId);
      return;
    } catch (error) {
      if (Date.now() > deadline) throw error;
    }
    await new Promise((resolve) => setTimeout(resolve, 100));
  }
}

it('records signed checkout events, deduplicates retries and filters by event type', async () => {
  const id = 'evt_' + randomUUID();
  const { project } = await newTestProject(ConnectionName, [
    { bindingName: CheckoutTriggerBinding, configuration: { eventTypes: ['checkout.session.completed'] } },
  ]);
  const recorder = startRecorder(project, dexAddress());
  try {
    const url = await waitUntilReceiving(await recorder.listening);
    const { client } = await recorder.ready;
    const body = checkoutWebhookBody(id);
    expect((await deliverWebhook(url, body, 'incorrect-secret')).status).toBe(400);
    expect((await deliverWebhook(url, body)).status).toBe(200);
    const flowId = 'stripe-' + id;
    await waitForFlowToExist(client, flowId);
    const result = await client.waitForFlow(flowId, 30_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<CheckoutRecord>()).toEqual({
      eventId: id,
      sessionId: 'cs_fixture',
      paymentStatus: 'paid',
      eventType: 'checkout.session.completed',
    });
    const first = (await client.describeFlow(flowId)).runId;
    expect((await deliverWebhook(url, body)).status).toBe(200);
    await expect
      .poll(
        () =>
          recorder.logger.records.filter(
            (r) => r.message === 'trigger event delivered' && r.attributes.duplicate === true,
          ).length,
        { timeout: 30_000 },
      )
      .toBe(1);
    expect(
      (await deliverWebhook(url, checkoutWebhookBody(id + '-skipped', 'checkout.session.expired'))).status,
    ).toBe(200);
    const last = id + '-last';
    expect((await deliverWebhook(url, checkoutWebhookBody(last))).status).toBe(200);
    await waitForFlowToExist(client, 'stripe-' + last);
    expect((await client.describeFlow(flowId)).runId).toBe(first);
    await expect(client.describeFlow(flowId + '-skipped')).rejects.toThrow();
  } finally {
    recorder.stop.abort();
    await recorder.running;
  }
}, 120_000);

it('replays an acknowledged Checkout Session event after restarting the receiver', async () => {
  const bindings = [{ bindingName: CheckoutTriggerBinding, configuration: {} }];
  const firstProject = await newTestProject(ConnectionName, bindings);
  const id = 'evt_replay_' + randomUUID();
  const unavailable = startRecorder(firstProject.project, '127.0.0.1:1');
  try {
    const url = await waitUntilReceiving(await unavailable.listening);
    expect((await deliverWebhook(url, checkoutWebhookBody(id))).status).toBe(200);
    await expect
      .poll(async () => (await firstProject.project.triggerInbox(inboxKey).pending()).length, {
        timeout: 20_000,
      })
      .toBe(1);
  } finally {
    unavailable.stop.abort();
    await unavailable.running.catch((error) => {
      if (!(error instanceof TriggerDeliveryAbortedError)) throw error;
    });
  }
  const restarted = await newTestProject(ConnectionName, bindings, firstProject.objects);
  const recorder = startRecorder(restarted.project, dexAddress());
  try {
    const { client } = await recorder.ready;
    await waitForFlowToExist(client, 'stripe-' + id);
    const result = await client.waitForFlow('stripe-' + id, 30_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<CheckoutRecord>().eventId).toBe(id);
    await expect
      .poll(async () => (await restarted.project.triggerInbox(inboxKey).pending()).length, {
        timeout: 20_000,
      })
      .toBe(0);
  } finally {
    recorder.stop.abort();
    await recorder.running;
  }
}, 120_000);
