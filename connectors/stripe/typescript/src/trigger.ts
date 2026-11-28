// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHmac, timingSafeEqual } from 'node:crypto';
import type { IncomingMessage, ServerResponse } from 'node:http';
import {
  mustTriggerBindingDefinition,
  newTrigger,
  type ConnectionRef,
  type CredentialProvider,
  type ConnectorConfigurationUI,
  type TriggerBindingDefinition,
  type TriggerContext,
  type TriggerLogger,
  type TriggerDefinition,
  type TriggerEvent,
  type TriggerRunner,
  type TriggerTarget,
} from '@superdurable/connectors-sdk';
import {
  decodeTriggerConfiguration,
  newDurableTriggerTarget,
  parseTriggerPayloadJSON,
  type LoadedProject,
  type TriggerInboxKey,
} from '@superdurable/connectors-sdk/projectconfig';
import {
  WebhookEndpoint,
  WebhookEndpointRunner,
  WebhookVerificationUnavailableError,
  type WebhookRequest,
} from '@superdurable/connectors-sdk/webhooktrigger';
import { z } from 'zod';
import { StripeClient, type StripeClientOptions } from './client.js';
import { ConnectorID } from './generated/definitions.js';
import type { Connection } from './connection.js';
import { CheckoutSessionSchema, type Credentials } from './models.js';
import { decodeCheckoutSession } from './client.js';
import { newProjectConnection } from './connection.js';

const supportedEvents = new Set<string>([
  'checkout.session.completed',
  'checkout.session.async_payment_succeeded',
  'checkout.session.async_payment_failed',
  'checkout.session.expired',
]);

/** Event types accepted by one binding. An empty list accepts every supported Checkout Session event. */
export const CheckoutSessionUpdatedTriggerConfigurationSchema = z
  .strictObject({
    eventTypes: z.array(z.string()).nullable().optional(),
  })
  .superRefine((config, ctx) => {
    const events = config.eventTypes ?? [];
    if (new Set(events).size !== events.length || events.some((type) => !supportedEvents.has(type)))
      ctx.addIssue({
        code: 'custom',
        message: 'Stripe eventTypes must contain unique, supported Checkout Session events',
      });
  });
/** Per-binding Checkout Session event filter. */
export type CheckoutSessionUpdatedTriggerConfiguration = z.infer<
  typeof CheckoutSessionUpdatedTriggerConfigurationSchema
>;

/** Verified event type and the public Checkout Session snapshot. */
export const CheckoutSessionEventSchema = z.object({ type: z.string(), session: CheckoutSessionSchema });
/** Serializable payload delivered to Checkout Session Trigger targets. */
export type CheckoutSessionEvent = z.infer<typeof CheckoutSessionEventSchema>;

/** Manifest identity and purpose of the Checkout Session Trigger. */
export const CheckoutSessionUpdatedTriggerDefinition: TriggerDefinition = {
  trigger: { connectorId: ConnectorID, triggerName: 'checkoutSessionUpdated' },
  description: 'Receive a verified Checkout Session completion, delayed-payment, or expiration event.',
};

/** One static application binding of checkoutSessionUpdated. */
export interface CheckoutSessionUpdatedTriggerBindingConfig {
  /** Static connection name. */ connectionName: string;
  /** Static binding name. */ bindingName: string;
  /** Connector Studio configuration units for the binding. */ configurationUI?: ConnectorConfigurationUI;
}

/** Declare a static checkoutSessionUpdated binding for Flow Definition tooling and Dex Web. */
export function defineCheckoutSessionUpdatedTriggerBinding(
  config: CheckoutSessionUpdatedTriggerBindingConfig,
): TriggerBindingDefinition {
  return mustTriggerBindingDefinition({ definition: CheckoutSessionUpdatedTriggerDefinition, ...config });
}

/** Configuration of one checkoutSessionUpdated Trigger. */
export interface CheckoutSessionUpdatedTriggerConfig {
  /** Stripe connection from newProjectConnection or newConnection with a StripeClient. */ connection: Connection;
  /** Static connection name; must equal the connection's name. */ connectionName: string;
  /** Static binding name. */ bindingName: string;
  /** Event and event type filter. */ configuration: CheckoutSessionUpdatedTriggerConfiguration;
  /** Routes accepted events into the application. */ target: TriggerTarget<CheckoutSessionEvent>;
}

/**
 * Create one checkoutSessionUpdated Trigger fed by the connection's webhook endpoint, which
 * checkoutSessionUpdatedWebhookHandler returns. Every Trigger of one connection shares that endpoint.
 */
export function newCheckoutSessionUpdatedTrigger(config: CheckoutSessionUpdatedTriggerConfig): TriggerRunner {
  if (config.connectionName !== config.connection.reference.name)
    throw new TypeError(
      `stripe connector trigger connectionName "${config.connectionName}" must equal its connection's name "${config.connection.reference.name}"`,
    );
  const client = stripeClientOf(config.connection);
  const configuration = CheckoutSessionUpdatedTriggerConfigurationSchema.parse(config.configuration);
  const source = client
    .checkoutSessionWebhookEndpoint(config.connection.reference)
    .newSource((event) => acceptsEvent(configuration, event));
  const definition = CheckoutSessionUpdatedTriggerDefinition;
  return newTrigger({
    definition,
    binding: {
      connection: config.connection.reference,
      trigger: definition.trigger,
      name: config.bindingName,
    },
    source,
    target: config.target,
    ...(client.triggerLogger && { logger: client.triggerLogger }),
  });
}

/** The webhook endpoint of one connection: a node:http request listener and its running source count. */
export interface CheckoutSessionUpdatedWebhookHandler {
  /** Verify, record, and acknowledge one Stripe delivery. */ serveHTTP(
    request: IncomingMessage,
    response: ServerResponse,
  ): Promise<void>;
  /** How many bindings receive events; while zero every delivery is answered 503. */ runningSourceCount(): number;
}

/**
 * Return the connection's webhook endpoint for an application to mount at the public HTTPS callback URL of
 * its Stripe webhook subscription. Every checkoutSessionUpdated Trigger built from this connection feeds
 * from it, and it answers 503 while none of them runs, so Stripe retries.
 */
export function checkoutSessionUpdatedWebhookHandler(
  connection: Connection,
): CheckoutSessionUpdatedWebhookHandler {
  return stripeClientOf(connection).checkoutSessionWebhookEndpoint(connection.reference);
}

/** One checkoutSessionUpdated binding from the project configuration and its application target. */
export interface ProjectCheckoutSessionUpdatedTriggerRoute {
  /** Configured binding name whose configuration filters the events. */ bindingName: string;
  /** Receives the binding's events through its durable project inbox, such as a newDexFlowTriggerTarget that starts one Flow per event ID. */ target: TriggerTarget<CheckoutSessionEvent>;
}

/**
 * Serves one connection's Stripe webhook endpoint while running its bindings. An application mounts
 * serveHTTP at its subscription's callback URL and runs it for the life of the process.
 */
export class CheckoutSessionUpdatedEndpointRunner {
  readonly #endpointRunner: WebhookEndpointRunner;
  readonly #endpoint: WebhookEndpoint<Credentials, CheckoutSessionEvent>;

  /** @internal Use newProjectCheckoutSessionUpdatedEndpointRunner. */
  constructor(
    endpoint: WebhookEndpoint<Credentials, CheckoutSessionEvent>,
    runners: readonly TriggerRunner[],
  ) {
    this.#endpoint = endpoint;
    this.#endpointRunner = new WebhookEndpointRunner(endpoint, runners);
  }

  /** Verify, record, and acknowledge one Stripe delivery; it answers 503 until run has replayed every binding's pending events and started receiving, so Stripe retries. */
  serveHTTP(request: IncomingMessage, response: ServerResponse): Promise<void> {
    return this.#endpointRunner.serveHTTP(request, response);
  }

  /** Replay each binding's durable inbox and then deliver new events until the context ends or a binding fails; rejects with TriggerDeliveryAbortedError after the context ends. */
  run(context: TriggerContext): Promise<void> {
    return this.#endpointRunner.run(context);
  }

  /** How many bindings receive events; a readiness check can wait until it equals the number of routes. */
  runningSourceCount(): number {
    return this.#endpoint.runningSourceCount();
  }
}

/**
 * Open connectionName and every route's binding from the loaded project and wrap each target in the
 * binding's durable project inbox, so an event is stored before Stripe receives 200. A route whose
 * binding is not configured or is invalid throws.
 */
export function newProjectCheckoutSessionUpdatedEndpointRunner(
  project: LoadedProject,
  connectionName: string,
  routes: readonly ProjectCheckoutSessionUpdatedTriggerRoute[],
  options: StripeClientOptions = {},
): CheckoutSessionUpdatedEndpointRunner {
  if (routes.length === 0) throw new TypeError('Stripe checkoutSessionUpdated routes are required');
  const connection = newProjectConnection(project, connectionName, options);
  const client = stripeClientOf(connection);
  const triggerName = CheckoutSessionUpdatedTriggerDefinition.trigger.triggerName;
  const bindingNames = new Set<string>();
  const runners = routes.map((route) => {
    const bindingName = route.bindingName?.trim() ?? '';
    if (!bindingName || !route.target)
      throw new TypeError('Stripe checkoutSessionUpdated binding name and target are required');
    if (bindingNames.has(bindingName))
      throw new TypeError(`Stripe checkoutSessionUpdated binding name "${bindingName}" is duplicated`);
    bindingNames.add(bindingName);
    const key: TriggerInboxKey = { connectorId: ConnectorID, connectionName, triggerName, bindingName };
    let configuration: CheckoutSessionUpdatedTriggerConfiguration;
    try {
      configuration = decodeTriggerConfiguration(
        project.configuration,
        key,
        CheckoutSessionUpdatedTriggerConfigurationSchema,
      );
    } catch (error) {
      throw new Error(
        `Stripe checkoutSessionUpdated binding "${bindingName}" configuration: ${error instanceof Error ? error.message : String(error)}`,
        { cause: error },
      );
    }
    const target = newDurableTriggerTarget(project.triggerInbox(key), key, route.target, {
      ...(client.triggerLogger && { logger: client.triggerLogger }),
      decodePayload: (_payloadJSON, payloadBytes) =>
        CheckoutSessionEventSchema.parse(parseTriggerPayloadJSON(payloadBytes)),
    });
    return newCheckoutSessionUpdatedTrigger({
      connection,
      connectionName,
      bindingName,
      configuration,
      target,
    });
  });
  return new CheckoutSessionUpdatedEndpointRunner(
    client.checkoutSessionWebhookEndpoint(connection.reference),
    runners,
  );
}

/** @internal Construct the endpoint owned by a StripeClient for this connection. */
export function createCheckoutSessionEndpoint(
  reference: ConnectionRef,
  credentials: CredentialProvider<Credentials>,
  maxBodyBytes: number,
  toleranceMs: number,
  now: () => Date,
  logger?: TriggerLogger,
): WebhookEndpoint<Credentials, CheckoutSessionEvent> {
  return new WebhookEndpoint({
    ...(logger && { logger }),
    connectorId: ConnectorID,
    triggerName: CheckoutSessionUpdatedTriggerDefinition.trigger.triggerName,
    connection: reference,
    credentials,
    maxBodyBytes,
    now,
    verifyRequest: async (request, account) => {
      const secret = account.webhookSecret?.reveal();
      if (!secret) throw new WebhookVerificationUnavailableError();
      const header = request.headers['stripe-signature'];
      verifyStripeWebhookSignature(
        request.body,
        (Array.isArray(header) ? header[0] : header) ?? '',
        secret,
        request.receivedAt,
        toleranceMs,
      );
    },
    decodeEvent: decodeCheckoutSessionRequest,
  });
}

function stripeClientOf(connection: Connection): StripeClient {
  if (!(connection?.operations instanceof StripeClient))
    throw new TypeError(
      'Stripe Triggers require a connection from newProjectConnection or newConnection with a StripeClient',
    );
  return connection.operations;
}

function acceptsEvent(
  configuration: CheckoutSessionUpdatedTriggerConfiguration,
  event: TriggerEvent<CheckoutSessionEvent>,
): boolean {
  return !configuration.eventTypes?.length || configuration.eventTypes.includes(event.payload.type);
}

function verifyStripeWebhookSignature(
  body: Uint8Array,
  header: string,
  signingKey: string,
  now: Date,
  toleranceMs: number,
): void {
  const invalid = () => new Error('Stripe-Signature is missing, malformed, stale, or does not match');
  let timestampText = '';
  const signatures: Buffer[] = [];
  for (const component of header.split(',')) {
    const trimmed = component.trim();
    const separator = trimmed.indexOf('=');
    if (separator < 0) continue;
    const key = trimmed.slice(0, separator),
      value = trimmed.slice(separator + 1);
    if (key === 't') {
      if (!/^[+-]?[0-9]+$/.test(value) || BigInt(value) < -(1n << 63n) || BigInt(value) >= 1n << 63n)
        throw invalid();
      timestampText = value;
    } else if (key === 'v1' && /^[0-9a-fA-F]{64}$/.test(value)) signatures.push(Buffer.from(value, 'hex'));
  }
  const timestamp = /^[+-]?\d+$/.test(timestampText) ? Number(timestampText) : Number.NaN;
  if (!Number.isSafeInteger(timestamp) || timestamp === 0 || signatures.length === 0) throw invalid();
  const ageMs = now.getTime() - timestamp * 1000;
  if (ageMs > toleranceMs || ageMs < -toleranceMs) throw invalid();
  const expected = createHmac('sha256', signingKey).update(`${timestamp}.`).update(body).digest();
  if (!signatures.some((signature) => timingSafeEqual(signature, expected))) throw invalid();
}

function decodeCheckoutSessionRequest(
  request: WebhookRequest,
): TriggerEvent<CheckoutSessionEvent> | undefined {
  const envelope = z
    .object({
      id: z.string().min(1),
      object: z.literal('event'),
      type: z.string().min(1),
      created: z.number().int().positive(),
      data: z.record(z.string(), z.unknown()).nullish(),
    })
    .parse(JSON.parse(new TextDecoder().decode(request.body)));
  if (!supportedEvents.has(envelope.type)) return undefined;
  const data = z.object({ object: z.record(z.string(), z.unknown()) }).parse(envelope.data);
  const occurredAt = new Date(envelope.created * 1000);
  if (!Number.isFinite(occurredAt.getTime())) throw new TypeError('Invalid Stripe event timestamp');
  return {
    id: envelope.id,
    occurredAt,
    payload: {
      type: envelope.type,
      session: decodeCheckoutSession(new TextEncoder().encode(JSON.stringify(data.object))),
    },
  };
}
