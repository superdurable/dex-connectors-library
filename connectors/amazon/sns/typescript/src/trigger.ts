// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { IncomingMessage, ServerResponse } from 'node:http';
import {
  mustTriggerBindingDefinition,
  newTrigger,
  type ConnectionRef,
  type TriggerSource,
  type ConnectorConfigurationUI,
  type TriggerBindingDefinition,
  type TriggerContext,
  type TriggerDefinition,
  type TriggerRunner,
  type TriggerTarget,
} from '@superdurable/connectors-sdk';
import {
  decodeTriggerConfiguration,
  newDurableTriggerTarget,
  type LoadedProject,
  type TriggerInboxKey,
} from '@superdurable/connectors-sdk/projectconfig';
import { WebhookEndpoint, WebhookEndpointRunner } from '@superdurable/connectors-sdk/webhooktrigger';
import { z } from 'zod';
import { NotificationVerifier, decodeNotification, topicARNPattern } from './notification-signature.js';
import { AmazonSNSClient, type AmazonSNSClientOptions } from './client.js';
import { ConnectorID } from './generated/definitions.js';
import type { Connection } from './generated/connection.js';
import type { Credentials } from './generated/models.js';
import { newProjectConnection } from './project.js';

/** Required regional topic for a notificationReceived binding. */
export const NotificationReceivedTriggerConfigurationSchema = z.strictObject({
  topicARN: z.string().regex(topicARNPattern),
});
/** Topic ARN configured for one binding. */
export type NotificationReceivedTriggerConfiguration = z.infer<
  typeof NotificationReceivedTriggerConfigurationSchema
>;
/** Identifier, content and nanosecond-precision UTC publication time of a verified message. */
export const SNSNotificationSchema = z.object({
  messageID: z.string(),
  topicARN: z.string(),
  message: z.string(),
  subject: z.string().optional(),
  publishedAt: z.string(),
});
/** Verified notification projected from the SNS envelope. */
export type SNSNotification = z.infer<typeof SNSNotificationSchema>;
/** Manifest definition of notificationReceived. */
export const NotificationReceivedTriggerDefinition: TriggerDefinition = {
  trigger: { connectorId: ConnectorID, triggerName: 'notificationReceived' },
  description:
    'Receive RSA signature-verified SNS notifications for one topic over HTTPS and deliver each provider message ID at least once.',
};
/** Static notificationReceived binding shown in Dex Web. */
export interface NotificationReceivedTriggerBindingConfig {
  /** Connection name. */ connectionName: string;
  /** Binding name. */ bindingName: string;
  /** Connector Studio units. */ configurationUI?: ConnectorConfigurationUI;
}
/** Declare a static notificationReceived binding. */
export function defineNotificationReceivedTriggerBinding(
  config: NotificationReceivedTriggerBindingConfig,
): TriggerBindingDefinition {
  return mustTriggerBindingDefinition({ definition: NotificationReceivedTriggerDefinition, ...config });
}

/** One notificationReceived binding and its target. */
export interface NotificationReceivedTriggerConfig {
  /** SNS connection. */ connection: Connection;
  /** Static connection name. */ connectionName: string;
  /** Static binding name. */ bindingName: string;
  /** Event filter. */ configuration: NotificationReceivedTriggerConfiguration;
  /** Delivery target. */ target: TriggerTarget<SNSNotification>;
}

/** Create a notificationReceived Trigger from a connection's shared webhook endpoint. */
export function newNotificationReceivedTrigger(config: NotificationReceivedTriggerConfig): TriggerRunner {
  if (config.connectionName !== config.connection.reference.name)
    throw new TypeError('SNS notificationReceived connection name does not match its connection');
  const client = snsClientOf(config.connection);
  const configuration = NotificationReceivedTriggerConfigurationSchema.parse(config.configuration);
  const topic = configuration.topicARN;
  if (topic.split(':')[3] !== client.region)
    throw new TypeError('SNS topic must match the connection Region');
  const state = endpointState(client, config.connection.reference);
  const subscription = state.endpoint.newSource((event) => event.payload.topicARN === topic);
  const source: TriggerSource<SNSNotification> = {
    async run(context, target) {
      state.topics.set(topic, (state.topics.get(topic) ?? 0) + 1);
      try {
        await subscription.run(context, target);
      } finally {
        const remaining = state.topics.get(topic)! - 1;
        if (remaining) state.topics.set(topic, remaining);
        else state.topics.delete(topic);
      }
    },
  };
  const definition = NotificationReceivedTriggerDefinition;
  return newTrigger({
    definition,
    binding: {
      connection: config.connection.reference,
      trigger: definition.trigger,
      name: config.bindingName,
    },
    source,
    target: config.target,
    logger: client.triggerLogger,
  });
}

/** HTTP handler of one SNS connection; it answers 503 while no binding receives events. */
export interface NotificationWebhookHandler {
  /** Verify and acknowledge a delivery. */ serveHTTP(
    request: IncomingMessage,
    response: ServerResponse,
  ): Promise<void>;
  /** Running bindings. */ runningSourceCount(): number;
}
/** Return the endpoint shared by every notificationReceived binding of a connection. */
export function notificationReceivedWebhookHandler(connection: Connection): NotificationWebhookHandler {
  return endpointState(snsClientOf(connection), connection.reference).endpoint;
}

/** One stored notificationReceived binding routed through its durable inbox. */
export interface ProjectNotificationReceivedTriggerRoute {
  /** Stored binding name. */ bindingName: string;
  /** Application target. */ target: TriggerTarget<SNSNotification>;
}

/** Serve and run a connection's notificationReceived bindings. */
export class NotificationReceivedEndpointRunner {
  readonly #runner: WebhookEndpointRunner;
  /** @internal Construct through newProjectNotificationReceivedEndpointRunner. */
  constructor(
    private readonly endpoint: WebhookEndpoint<Credentials, SNSNotification>,
    runners: readonly TriggerRunner[],
  ) {
    this.#runner = new WebhookEndpointRunner(endpoint, runners);
  }
  /** Verify, record, and acknowledge one delivery, or answer 503 until pending events have replayed. */
  serveHTTP(request: IncomingMessage, response: ServerResponse): Promise<void> {
    return this.#runner.serveHTTP(request, response);
  }
  /** Replay durable inboxes, then deliver new events until stopped. */
  run(context: TriggerContext): Promise<void> {
    return this.#runner.run(context);
  }
  /** Number of bindings ready to receive. */
  runningSourceCount(): number {
    return this.endpoint.runningSourceCount();
  }
}

/** Load stored bindings and wrap every target in a durable project inbox before webhook acknowledgement. */
export function newProjectNotificationReceivedEndpointRunner(
  project: LoadedProject,
  connectionName: string,
  routes: readonly ProjectNotificationReceivedTriggerRoute[],
  options: AmazonSNSClientOptions = {},
): NotificationReceivedEndpointRunner {
  if (routes.length === 0) throw new TypeError('SNS notificationReceived routes are required');
  const connection = newProjectConnection(project, connectionName, options);
  const client = snsClientOf(connection);
  const triggerName = NotificationReceivedTriggerDefinition.trigger.triggerName;
  const bindingNames = new Set<string>();
  const runners = routes.map((route) => {
    const bindingName = route.bindingName?.replace(/^\p{White_Space}+|\p{White_Space}+$/gu, '') ?? '';
    if (!bindingName || !route.target)
      throw new TypeError('SNS notificationReceived binding name and target are required');
    if (bindingNames.has(bindingName))
      throw new TypeError(`SNS notificationReceived binding name "${bindingName}" is duplicated`);
    bindingNames.add(bindingName);
    const key: TriggerInboxKey = { connectorId: ConnectorID, connectionName, triggerName, bindingName };
    const configuration = decodeTriggerConfiguration(
      project.configuration,
      key,
      NotificationReceivedTriggerConfigurationSchema,
    );
    const target = newDurableTriggerTarget(project.triggerInbox(key), key, route.target, {
      logger: client.triggerLogger,
      decodePayload: (text) => SNSNotificationSchema.parse(JSON.parse(text)),
    });
    return newNotificationReceivedTrigger({
      connection,
      connectionName,
      bindingName,
      configuration,
      target,
    });
  });
  return new NotificationReceivedEndpointRunner(
    endpointState(client, connection.reference).endpoint,
    runners,
  );
}

interface EndpointState {
  topics: Map<string, number>;
  endpoint: WebhookEndpoint<Credentials, SNSNotification>;
}
const endpoints = new WeakMap<AmazonSNSClient, Map<string, EndpointState>>();
function endpointState(client: AmazonSNSClient, connection: ConnectionRef): EndpointState {
  let named = endpoints.get(client);
  if (!named) {
    named = new Map();
    endpoints.set(client, named);
  }
  const existing = named.get(connection.name);
  if (existing) return existing;
  const topics = new Map<string, number>();
  const verifier = new NotificationVerifier(client, topics);
  const endpoint = new WebhookEndpoint<Credentials, SNSNotification>({
    connectorId: ConnectorID,
    triggerName: 'notificationReceived',
    connection,
    credentials: client.credentials,
    maxBodyBytes: 1 << 20,
    now: client.now,
    logger: client.triggerLogger,
    verifyRequest: (request, _credentials, signal) => verifier.verify(request, signal),
    decodeEvent: decodeNotification,
  });
  const state = { topics, endpoint };
  named.set(connection.name, state);
  return state;
}
function snsClientOf(connection: Connection): AmazonSNSClient {
  if (!(connection?.operations instanceof AmazonSNSClient))
    throw new TypeError('SNS Trigger needs an SNS client connection');
  return connection.operations;
}
