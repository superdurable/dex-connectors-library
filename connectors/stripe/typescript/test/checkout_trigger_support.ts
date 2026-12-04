// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHmac } from 'node:crypto';
import type { TriggerLogAttributes, TriggerLogLevel, TriggerLogger } from '@superdurable/connectors-sdk';
import {
  ConnectionStore,
  CredentialMaterial,
  InMemoryObjectStore,
  LoadedProject,
} from '@superdurable/connectors-sdk/projectconfig';

/** A webhook signing key that must never appear in a response, record, or event. */
export const sentinelSigningKey = 'SENTINEL-SIGNING-KEY';
/** Sign as Stripe documents: hex HMAC-SHA256 of "<t>.<body>" in "t=<t>,v1=<hex>". */
export function stripeSignature(signingKey: string, signedAt: Date, body: string): string {
  const timestamp = String(Math.floor(signedAt.getTime() / 1000));
  return `t=${timestamp},v1=${createHmac('sha256', signingKey).update(`${timestamp}.${body}`).digest('hex')}`;
}

export function checkoutWebhookBody(id: string, type = 'checkout.session.completed'): string {
  return JSON.stringify({
    object: 'event',
    id,
    type,
    created: Math.floor(Date.now() / 1000),
    data: {
      object: {
        object: 'checkout.session',
        id: 'cs_fixture',
        payment_status: 'paid',
        customer_details: { email: 'discarded@example.invalid' },
      },
    },
  });
}

/** POST body signed with signingKey at signedAt, or unsigned for a blank key; returns the status and response text. */
export async function deliverWebhook(
  url: string,
  body: string,
  signingKey = sentinelSigningKey,
  signedAt = new Date(),
  header?: string,
): Promise<{ status: number; text: string }> {
  const signature = header ?? (signingKey ? stripeSignature(signingKey, signedAt, body) : undefined);
  const response = await fetch(url, {
    method: 'POST',
    body,
    headers: { 'Content-Type': 'application/json', ...(signature ? { 'Stripe-Signature': signature } : {}) },
  });
  return { status: response.status, text: await response.text() };
}

/** A loaded project with one Stripe webhook connection and the given Trigger bindings, kept in memory; pass restartedObjects to reopen it. */
export async function newTestProject(
  connectionName: string,
  triggerBindings: Array<{ bindingName: string; configuration: Record<string, unknown> }>,
  restartedObjects?: InMemoryObjectStore,
  signingKey = sentinelSigningKey,
): Promise<{ project: LoadedProject; objects: InMemoryObjectStore }> {
  const scope = { projectId: 'stripe-trigger-tests', kind: 'live' } as const;
  const objects = restartedObjects ?? new InMemoryObjectStore();
  // A restarted process reopens the project storage the first one wrote.
  if (!restartedObjects)
    await new ConnectionStore(objects, scope).replaceCredential(
      { connectorId: 'stripe', connectionName },
      0,
      new CredentialMaterial(
        { auth_method: 'api-key-with-webhook', secret_key: 'stand-in-token', webhook_secret: signingKey },
        undefined,
        'api-key-with-webhook',
      ),
    );
  const project = new LoadedProject(
    {
      schemaVersion: 'connectors.dex.dev/project-configuration/v1alpha2',
      scope,
      revision: 1,
      operationConfigurations: [],
      connections: [
        {
          connectorId: 'stripe',
          connectionName,
          modulePath: 'stripe',
          provider: 'stripe',
          configuration: {},
        },
      ],
      triggerBindings: triggerBindings.map((binding) => ({
        connectorId: 'stripe',
        connectionName,
        triggerName: 'checkoutSessionUpdated',
        ...binding,
      })),
    },
    undefined,
    objects,
    undefined,
    undefined,
  );
  return { project, objects };
}

/** A Trigger logger that keeps every record for assertions. */
export function newRecordingLogger(): TriggerLogger & {
  records: Array<{ level: TriggerLogLevel; message: string; attributes: TriggerLogAttributes }>;
} {
  const records: Array<{ level: TriggerLogLevel; message: string; attributes: TriggerLogAttributes }> = [];
  return {
    records,
    isEnabled: () => true,
    log: (level, message, attributes) => {
      records.push({ level, message, attributes });
    },
  };
}
