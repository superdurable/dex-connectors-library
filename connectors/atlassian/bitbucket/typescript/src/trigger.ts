// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHmac, timingSafeEqual } from 'node:crypto';
import type { IncomingMessage, ServerResponse } from 'node:http';
import {
  mustTriggerBindingDefinition,
  newTrigger,
  type ConnectionRef,
  type ConnectorConfigurationUI,
  type TriggerBindingDefinition,
  type TriggerContext,
  type TriggerDefinition,
  type TriggerEvent,
  type TriggerRunner,
  type TriggerTarget,
} from '@superdurable/connectors-sdk';
import {
  decodeTriggerConfiguration,
  newDurableTriggerTarget,
  type LoadedProject,
  type TriggerInboxKey,
} from '@superdurable/connectors-sdk/projectconfig';
import {
  WebhookEndpoint,
  WebhookEndpointRunner,
  WebhookVerificationUnavailableError,
  type WebhookRequest,
} from '@superdurable/connectors-sdk/webhooktrigger';
import type { Codec } from '@superdurable/dex';
import { z } from 'zod';
import { parseTree, type Node, type ParseError } from 'jsonc-parser';
import { BitbucketClient, type BitbucketClientOptions } from './client.js';
import { ConnectorID } from './generated/definitions.js';
import type { Connection } from './generated/connection.js';
import type { Credentials } from './generated/models.js';
import { newProjectConnection } from './project.js';

/** Bitbucket repository and workspace event keys, in provider order. */
export const RepositoryEventKeys = [
  'repo:push',
  'repo:fork',
  'repo:updated',
  'repo:commit_comment_created',
  'repo:commit_status_created',
  'repo:commit_status_updated',
  'pullrequest:created',
  'pullrequest:push',
  'pullrequest:updated',
  'pullrequest:fulfilled',
  'pullrequest:rejected',
  'pullrequest:changes_request_created',
  'pullrequest:changes_request_removed',
  'pullrequest:approved',
  'pullrequest:unapproved',
  'pullrequest:comment_created',
  'pullrequest:comment_updated',
  'pullrequest:comment_deleted',
  'pullrequest:comment_resolved',
  'pullrequest:comment_reopened',
  'issue:created',
  'issue:updated',
  'issue:comment_created',
  'pipeline:span_created',
  'project:updated',
  'repo:created',
  'repo:deleted',
  'repo:imported',
  'repo:transfer',
] as const;

/** Event filter of one repositoryEventReceived binding; an empty list accepts every supported event. */
export const RepositoryEventReceivedTriggerConfigurationSchema = z
  .strictObject({ eventKeys: z.array(z.string()).nullable().optional() })
  .superRefine((configuration, context) => {
    const events = configuration.eventKeys ?? [];
    if (
      events.some((event) => !RepositoryEventKeys.includes(event as (typeof RepositoryEventKeys)[number])) ||
      new Set(events).size !== events.length
    )
      context.addIssue({
        code: 'custom',
        message: 'Bitbucket webhook events must be distinct supported repository events',
      });
  });
/** One repositoryEventReceived binding's event filter. */
export type RepositoryEventReceivedTriggerConfiguration = z.infer<
  typeof RepositoryEventReceivedTriggerConfigurationSchema
>;

const tokenJSON = JSON as typeof JSON & {
  rawJSON(text: string): Readonly<{ rawJSON: string }>;
  isRawJSON(value: unknown): value is Readonly<{ rawJSON: string }>;
};

const int64Schema = z.union([
  z.number().int().safe(),
  z.custom<Readonly<{ rawJSON: string }>>(
    (value) =>
      tokenJSON.isRawJSON(value) &&
      /^-?[0-9]{1,19}$/.test(value.rawJSON) &&
      BigInt(value.rawJSON) >= -(1n << 63n) &&
      BigInt(value.rawJSON) < 1n << 63n,
  ),
]);

/** Old and new branch or tag targets for one change in a Bitbucket push. */
export const RepositoryPushChangeSchema = z.object({
  oldRefType: z.string().optional(),
  oldBranch: z.string().optional(),
  oldTag: z.string().optional(),
  oldTargetHash: z.string().optional(),
  newRefType: z.string().optional(),
  newBranch: z.string().optional(),
  newTag: z.string().optional(),
  newTargetHash: z.string().optional(),
});
/** Ref names and commit hashes projected from one push change. */
export type RepositoryPushChange = z.infer<typeof RepositoryPushChangeSchema>;
/** Identifier-only payload of a verified Bitbucket repository or workspace webhook. */
export const RepositoryEventSchema = z.object({
  eventKey: z.string(),
  repositoryUuid: z.string(),
  repositoryFullName: z.string(),
  workspaceSlug: z.string().optional(),
  projectKey: z.string().optional(),
  issueId: int64Schema.optional(),
  pullRequestId: int64Schema.optional(),
  commentId: int64Schema.optional(),
  pushChanges: z.array(RepositoryPushChangeSchema).optional(),
});
/** Verified repository event carried through a Trigger binding. */
export type RepositoryEvent = z.infer<typeof RepositoryEventSchema>;

/** Preserve signed 64-bit Bitbucket identifiers across Dex Steps, Attributes and Flow outputs. */
export const repositoryEventCodec: Codec<RepositoryEvent> = {
  typeName: 'BitbucketRepositoryEvent',
  wireKind: 'json',
  encode(event) {
    return { kind: 'json', data: JSON.stringify(RepositoryEventSchema.parse(event)) };
  },
  decode(value) {
    if (value.kind !== 'json') throw new TypeError('Bitbucket repository event requires JSON');
    return decodeStoredEvent(value.data);
  },
};

function decodeStoredEvent(text: string): RepositoryEvent {
  return RepositoryEventSchema.parse(
    JSON.parse(text, (name, value: unknown, context?: { source?: string }) =>
      ['issueId', 'pullRequestId', 'commentId'].includes(name) && typeof value === 'number' && context?.source
        ? integer(context.source)
        : value,
    ),
  );
}
/** Manifest definition of repositoryEventReceived. */
export const RepositoryEventReceivedTriggerDefinition: TriggerDefinition = {
  trigger: { connectorId: ConnectorID, triggerName: 'repositoryEventReceived' },
  description: 'Receive HMAC-verified repository or workspace webhooks as identifier-only events.',
};
/** Static repositoryEventReceived binding shown in Dex Web. */
export interface RepositoryEventReceivedTriggerBindingConfig {
  /** Connection name. */ connectionName: string;
  /** Binding name. */ bindingName: string;
  /** Connector Studio units. */ configurationUI?: ConnectorConfigurationUI;
}
/** Declare a static repositoryEventReceived binding. */
export function defineRepositoryEventReceivedTriggerBinding(
  config: RepositoryEventReceivedTriggerBindingConfig,
): TriggerBindingDefinition {
  return mustTriggerBindingDefinition({ definition: RepositoryEventReceivedTriggerDefinition, ...config });
}

/** One repositoryEventReceived binding and its target. */
export interface RepositoryEventReceivedTriggerConfig {
  /** Bitbucket connection. */ connection: Connection;
  /** Static connection name. */ connectionName: string;
  /** Static binding name. */ bindingName: string;
  /** Event filter. */ configuration: RepositoryEventReceivedTriggerConfiguration;
  /** Delivery target. */ target: TriggerTarget<RepositoryEvent>;
}

/** Create a repositoryEventReceived Trigger from a connection's shared webhook endpoint. */
export function newRepositoryEventReceivedTrigger(
  config: RepositoryEventReceivedTriggerConfig,
): TriggerRunner {
  if (config.connectionName !== config.connection.reference.name)
    throw new TypeError('Bitbucket repositoryEventReceived connection name does not match its connection');
  const client = bitbucketClientOf(config.connection);
  const configuration = RepositoryEventReceivedTriggerConfigurationSchema.parse(config.configuration);
  const source = webhookEndpoint(client, config.connection.reference).newSource(
    (event) => !configuration.eventKeys?.length || configuration.eventKeys.includes(event.payload.eventKey),
  );
  const definition = RepositoryEventReceivedTriggerDefinition;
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

/** HTTP handler of one Bitbucket connection; it answers 503 while no binding receives events. */
export interface RepositoryEventWebhookHandler {
  /** Verify and acknowledge a delivery. */ serveHTTP(
    request: IncomingMessage,
    response: ServerResponse,
  ): Promise<void>;
  /** Running bindings. */ runningSourceCount(): number;
}
/** Return the endpoint shared by every repositoryEventReceived binding of a connection. */
export function repositoryEventReceivedWebhookHandler(connection: Connection): RepositoryEventWebhookHandler {
  return webhookEndpoint(bitbucketClientOf(connection), connection.reference);
}

/** One stored repositoryEventReceived binding routed through its durable inbox. */
export interface ProjectRepositoryEventReceivedTriggerRoute {
  /** Stored binding name. */ bindingName: string;
  /** Application target. */ target: TriggerTarget<RepositoryEvent>;
}

/** Serve and run a connection's repositoryEventReceived bindings. */
export class RepositoryEventReceivedEndpointRunner {
  readonly #runner: WebhookEndpointRunner;
  /** @internal Construct through newProjectRepositoryEventReceivedEndpointRunner. */
  constructor(
    private readonly endpoint: WebhookEndpoint<Credentials, RepositoryEvent>,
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
export function newProjectRepositoryEventReceivedEndpointRunner(
  project: LoadedProject,
  connectionName: string,
  routes: readonly ProjectRepositoryEventReceivedTriggerRoute[],
  options: BitbucketClientOptions = {},
): RepositoryEventReceivedEndpointRunner {
  if (routes.length === 0) throw new TypeError('Bitbucket repositoryEventReceived routes are required');
  const connection = newProjectConnection(project, connectionName, options);
  const client = bitbucketClientOf(connection);
  const triggerName = RepositoryEventReceivedTriggerDefinition.trigger.triggerName;
  const bindingNames = new Set<string>();
  const runners = routes.map((route) => {
    const bindingName = route.bindingName?.replace(/^\p{White_Space}+|\p{White_Space}+$/gu, '') ?? '';
    if (!bindingName || !route.target)
      throw new TypeError('Bitbucket repositoryEventReceived binding name and target are required');
    if (bindingNames.has(bindingName))
      throw new TypeError(`Bitbucket repositoryEventReceived binding name "${bindingName}" is duplicated`);
    bindingNames.add(bindingName);
    const key: TriggerInboxKey = { connectorId: ConnectorID, connectionName, triggerName, bindingName };
    const configuration = decodeTriggerConfiguration(
      project.configuration,
      key,
      RepositoryEventReceivedTriggerConfigurationSchema,
    );
    const inbox = project.triggerInbox(key);
    const durable = newDurableTriggerTarget(inbox, key, route.target, {
      logger: client.triggerLogger,
      decodePayload: decodeStoredEvent,
    });
    const target: TriggerTarget<RepositoryEvent> = {
      async prepareTrigger(context, event) {
        if (
          ![event.payload.issueId, event.payload.pullRequestId, event.payload.commentId].some((value) =>
            tokenJSON.isRawJSON(value),
          )
        ) {
          await durable.prepareTrigger!(context, event);
          return;
        }
        // The SDK encoder otherwise stores a raw int64 token as an object.
        context.signal.throwIfAborted();
        await inbox.add({
          id: event.id,
          event: Buffer.from(
            JSON.stringify({ eventId: event.id, occurredAt: event.occurredAt, payload: event.payload }),
          ),
        });
      },
      handleTrigger: (context, event) => durable.handleTrigger(context, event),
      replayTriggerDeliveries: (context) => durable.replayTriggerDeliveries!(context),
    };
    return newRepositoryEventReceivedTrigger({
      connection,
      connectionName,
      bindingName,
      configuration,
      target,
    });
  });
  return new RepositoryEventReceivedEndpointRunner(webhookEndpoint(client, connection.reference), runners);
}

const endpoints = new WeakMap<BitbucketClient, Map<string, WebhookEndpoint<Credentials, RepositoryEvent>>>();
function webhookEndpoint(
  client: BitbucketClient,
  connection: ConnectionRef,
): WebhookEndpoint<Credentials, RepositoryEvent> {
  let byConnection = endpoints.get(client);
  if (!byConnection) {
    byConnection = new Map();
    endpoints.set(client, byConnection);
  }
  const key = `${connection.provider}\u0000${connection.name}`;
  let endpoint = byConnection.get(key);
  if (!endpoint) {
    endpoint = new WebhookEndpoint<Credentials, RepositoryEvent>({
      connectorId: ConnectorID,
      triggerName: 'repositoryEventReceived',
      connection,
      credentials: client.credentials,
      maxBodyBytes: client.maxResponseBytes,
      verifyRequest: (request) => verifyRequest(request, client),
      decodeEvent,
      now: client.now,
      logger: client.triggerLogger,
    });
    byConnection.set(key, endpoint);
  }
  return endpoint;
}

function bitbucketClientOf(connection: Connection): BitbucketClient {
  if (!(connection?.operations instanceof BitbucketClient))
    throw new TypeError('Bitbucket Triggers require a BitbucketClient connection');
  return connection.operations;
}

function header(request: WebhookRequest, name: string): string {
  const value = request.headers[name];
  return ((Array.isArray(value) ? value[0] : value) ?? '').replace(
    /^\p{White_Space}+|\p{White_Space}+$/gu,
    '',
  );
}

async function verifyRequest(request: WebhookRequest, client: BitbucketClient): Promise<void> {
  const secret = client.webhookSecret?.reveal();
  if (!secret) throw new WebhookVerificationUnavailableError();
  const match = /^sha256=([a-fA-F0-9]{64})$/.exec(header(request, 'x-hub-signature'));
  if (
    !match ||
    !timingSafeEqual(
      Buffer.from(match[1]!, 'hex'),
      createHmac('sha256', secret).update(request.body).digest(),
    )
  )
    throw new TypeError('Bitbucket webhook signature is invalid');
}

function integer(source: string): number | Readonly<{ rawJSON: string }> {
  if (!/^-?[0-9]{1,19}$/.test(source)) throw new TypeError('Invalid Bitbucket integer');
  const value = BigInt(source);
  if (value < -(1n << 63n) || value >= 1n << 63n) throw new TypeError('Bitbucket ID outside int64');
  return Number.isSafeInteger(Number(value)) ? Number(value) : tokenJSON.rawJSON(value.toString());
}

interface BitbucketRef {
  type?: string;
  name?: string;
  target?: { hash?: string };
}
interface Change {
  old?: BitbucketRef;
  new?: BitbucketRef;
}
interface Message {
  repository?: { uuid?: string; full_name?: string };
  workspace?: { slug?: string };
  project?: { key?: string };
  issue?: { id?: ReturnType<typeof integer> };
  pullrequest?: { id?: ReturnType<typeof integer> };
  comment?: { id?: ReturnType<typeof integer> };
  push?: { changes?: Change[] };
}
interface Fields {
  readonly [name: string]: 'string' | 'int' | Fields | readonly [Fields];
}
const ref: Fields = { type: 'string', name: 'string', target: { hash: 'string' } };
const messageFields: Fields = {
  repository: { uuid: 'string', full_name: 'string' },
  workspace: { slug: 'string' },
  project: { key: 'string' },
  issue: { id: 'int' },
  pullrequest: { id: 'int' },
  comment: { id: 'int' },
  push: { changes: [{ old: ref, new: ref }] },
};

function projectFields(
  node: Node,
  fields: Fields,
  source: string,
  result: Record<string, unknown>,
): Record<string, unknown> {
  if (node.type === 'null') return result;
  if (node.type !== 'object') throw new TypeError('Invalid Bitbucket webhook object');
  for (const property of node.children ?? []) {
    const [keyNode, value] = property.children as [Node, Node];
    const key = (keyNode.value as string).toLowerCase().replace(/ſ/g, 's');
    if (!Object.hasOwn(fields, key)) continue;
    const kind = fields[key]!;
    if (value.type === 'null') {
      if (key === 'old' || key === 'new' || key === 'changes') delete result[key];
    } else if (kind === 'string' && value.type === 'string') result[key] = value.value as string;
    else if (kind === 'int' && value.type === 'number')
      result[key] = integer(source.slice(value.offset, value.offset + value.length));
    else if (Array.isArray(kind) && value.type === 'array')
      result[key] = (value.children ?? []).map((item) => projectFields(item, kind[0], source, {}));
    else if (typeof kind === 'object' && !Array.isArray(kind))
      result[key] = projectFields(
        value,
        kind as Fields,
        source,
        (result[key] as Record<string, unknown>) ?? {},
      );
    else throw new TypeError('Invalid Bitbucket webhook field');
  }
  return result;
}

function pushChange(change: Change): RepositoryPushChange | undefined {
  const output: RepositoryPushChange = {};
  let named = false;
  for (const side of ['old', 'new'] as const) {
    const ref = change[side];
    if (ref?.type) output[`${side}RefType`] = ref.type;
    if (ref?.target?.hash) output[`${side}TargetHash`] = ref.target.hash;
    if (ref?.name && (ref.type === 'branch' || ref.type === 'tag')) {
      output[`${side}${ref.type === 'branch' ? 'Branch' : 'Tag'}`] = ref.name;
      named = true;
    }
  }
  return named ? output : undefined;
}
function positiveId(value: ReturnType<typeof integer> | undefined): ReturnType<typeof integer> {
  if (value === undefined || (typeof value === 'number' ? value <= 0 : value.rawJSON.startsWith('-')))
    throw new TypeError('Missing Bitbucket event ID');
  return value;
}

function decodeEvent(request: WebhookRequest): TriggerEvent<RepositoryEvent> | undefined {
  const eventKey = header(request, 'x-event-key');
  if (!RepositoryEventKeys.includes(eventKey as (typeof RepositoryEventKeys)[number])) return undefined;
  const uuid = header(request, 'x-request-uuid');
  if (Buffer.byteLength(uuid) < 8 || Buffer.byteLength(uuid) > 128 || /[ \t\r\n/]/.test(uuid))
    throw new TypeError('Invalid Bitbucket request UUID');
  const source = Buffer.from(request.body).toString('utf8');
  const errors: ParseError[] = [];
  const root = parseTree(source, errors, { disallowComments: true, allowTrailingComma: false });
  if (errors.length || !root) throw new TypeError('Invalid Bitbucket webhook JSON');
  const msg: Message = projectFields(root, messageFields, source, {});
  const payload: RepositoryEvent = {
    eventKey,
    repositoryUuid: msg.repository?.uuid ?? '',
    repositoryFullName: msg.repository?.full_name ?? '',
  };
  if (eventKey !== 'project:updated' && (!payload.repositoryUuid || !payload.repositoryFullName))
    throw new TypeError('Missing repository identity');
  if (msg.project?.key) payload.projectKey = msg.project.key;
  if (msg.workspace?.slug) payload.workspaceSlug = msg.workspace.slug;
  if (msg.issue?.id) payload.issueId = msg.issue.id;
  if (eventKey === 'repo:push') {
    if (!msg.push?.changes?.length) throw new TypeError('Missing push changes');
    const changes = msg.push.changes
      .map(pushChange)
      .filter((x): x is RepositoryPushChange => x !== undefined);
    if (!changes.length) return undefined;
    payload.pushChanges = changes;
  } else if (eventKey.startsWith('pullrequest:')) {
    payload.pullRequestId = positiveId(msg.pullrequest?.id);
    if (eventKey.startsWith('pullrequest:comment_')) payload.commentId = positiveId(msg.comment?.id);
  }
  return { id: uuid + ':' + eventKey, occurredAt: request.receivedAt, payload };
}
