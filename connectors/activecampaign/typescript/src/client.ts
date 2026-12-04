// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Fence, CheckpointError, InsufficientTimeError } from '@superdurable/connectors-sdk/singledispatch';
import { isIP } from 'node:net';
import { newMutationBranch, newMutationUncertain, newMutationRetry, type MutationDefinition, type MutationAttempt, type Mutation, SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ListAccountsDefinition, GetAccountDefinition, ListTagsDefinition, GetTagDefinition, ListListsDefinition, GetListDefinition, ListDealNotesDefinition, GetDealNoteDefinition, ListAccountContactsDefinition, GetAccountContactDefinition, ListContactListMembershipsDefinition, ListContactTagsDefinition, ListConnectionsDefinition, GetConnectionDefinition, ListDealsDefinition, GetDealDefinition, ListEcommerceCustomersDefinition, GetEcommerceCustomerDefinition, ListEcommerceOrdersDefinition, GetEcommerceOrderDefinition, ListEcommerceOrderProductsDefinition, GetEcommerceOrderProductDefinition, ListProductsForEcommerceOrderDefinition, DeleteAccountDefinition, DeleteAccountContactDefinition, DeleteConnectionDefinition, DeleteDealDefinition, DeleteEcommerceCustomerDefinition, DeleteTagDefinition, UpdateAccountDefinition, UpdateAccountContactDefinition, UpdateConnectionDefinition, UpdateContactDefinition, SyncContactDefinition, UpdateDealDefinition, UpdateDealNoteDefinition, UpdateEcommerceCustomerDefinition, UpdateTagDefinition, ApplyTagToContactDefinition, RemoveTagFromContactDefinition, SubscribeContactToListDefinition, UnsubscribeContactFromListDefinition, GetContactDefinition, ListContactsDefinition } from './generated/definitions.js';
import type { AccountMetadata, TagMetadata, ListMetadata, DealNoteMetadata, AccountsPage, TagsPage, ListsPage, DealNotesPage, ListAccountsInput, GetAccountInput, ListTagsInput, GetTagInput, ListListsInput, GetListInput, ListDealNotesInput, GetDealNoteInput, AccountContactAssociation, AccountContactsPage, ConnectionMetadata, ConnectionsPage, ContactListMembership, ContactListMembershipsPage, ContactTagAssociation, ContactTagAssociations, GetAccountContactInput, GetConnectionInput, ListAccountContactsInput, ListConnectionsInput, ListContactListMembershipsInput, ListContactTagsInput, DealMetadata, DealsPage, EcommerceCustomerMetadata, EcommerceCustomersPage, EcommerceOrderMetadata, EcommerceOrderProductMetadata, EcommerceOrderProductsPage, EcommerceOrdersPage, GetDealInput, GetEcommerceCustomerInput, GetEcommerceOrderInput, GetEcommerceOrderProductInput, ListDealsInput, ListEcommerceCustomersInput, ListEcommerceOrderProductsInput, ListEcommerceOrdersInput, ListProductsForEcommerceOrderInput, AccountContactDeletion, AccountDeletion, ConnectionDeletion, DealDeletion, DeleteAccountContactInput, DeleteAccountInput, DeleteConnectionInput, DeleteDealInput, DeleteEcommerceCustomerInput, DeleteTagInput, EcommerceCustomerDeletion, TagDeletion, UpdateAccountInput, UpdateAccountContactInput, UpdateConnectionInput, UpdateContactInput, SyncContactInput, UpdateDealInput, UpdateDealNoteInput, UpdateEcommerceCustomerInput, UpdateTagInput, ApplyTagToContactInput, ContactTagRemoval, RemoveTagFromContactInput, SetContactListMembershipInput, Config, ContactMetadata, ContactsPage, Credentials, GetContactInput, ListContactsInput } from './generated/models.js';

const numericId = /^[0-9]{1,24}$/;
const countString = /^\+?[0-9]+$/;
const emptyContacts = (): ContactsPage => ({ contacts: [], offset: 0, limit: 0, total: 0 });
const emptyContact = (): ContactMetadata => ({ id: '', email: '', firstName: '', lastName: '' });

import {decodeSignedInteger, type SignedInteger} from './generated/models.js';
import {
  CreateAccountDefinition,
  CreateAccountContactDefinition,
  CreateConnectionDefinition,
  CreateDealDefinition,
  CreateDealNoteDefinition,
  CreateEcommerceCustomerDefinition,
  CreateTagDefinition,
} from './generated/definitions.js';
import {
  type CreateAccountInput,
  type CreateAccountContactInput,
  type CreateConnectionInput,
  type CreateDealInput,
  type CreateDealNoteInput,
  type CreateEcommerceCustomerInput,
  type CreateTagInput,
} from './generated/models.js';

import { UpsertEcommerceOrderDefinition } from './generated/definitions.js';
import type { UpsertEcommerceOrderInput, EcommerceOrderUpsertMetadata } from './generated/models.js';

/** Optional transport dependency for provider tests and local Dex examples. */
export interface ActiveCampaignClientOptions {
  /** One bounded provider request sender. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface ProviderOutcome {
  body?: Uint8Array;
  branch?: string;
  failure?: Failure;
  retry?: boolean;
  retryAfterMs?: number;
  interruptedResponse?: ProviderResponse;
}

/** Authenticated ActiveCampaign API client with call-time API Key resolution. */
export class ActiveCampaignClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate account configuration without contacting ActiveCampaign. */
  constructor(
    config: Config,
    private readonly credentials: CredentialProvider<Credentials>,
    options: ActiveCampaignClientOptions = {},
  ) {
    if (!credentials) throw new TypeError('ActiveCampaign credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0)
      throw new TypeError('ActiveCampaign timeout is invalid');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('ActiveCampaign response limit is invalid');
    this.sendRequest = options.send ?? sendProviderRequest;
  }

  /** Bind the contact page Query. */ listContacts(): ListContactsOperation {
    return new ListContactsOperation(this);
  }
  /** Bind the contact metadata Query. */ getContact(): GetContactOperation {
    return new GetContactOperation(this);
  }

  /** Bind the listAccounts Query. */
  listAccounts(): ListAccountsOperation {
    return new ListAccountsOperation(this);
  }

  /** Bind the getAccount Query. */
  getAccount(): GetAccountOperation {
    return new GetAccountOperation(this);
  }

  /** Bind the listTags Query. */
  listTags(): ListTagsOperation {
    return new ListTagsOperation(this);
  }

  /** Bind the getTag Query. */
  getTag(): GetTagOperation {
    return new GetTagOperation(this);
  }

  /** Bind the listLists Query. */
  listLists(): ListListsOperation {
    return new ListListsOperation(this);
  }

  /** Bind the getList Query. */
  getList(): GetListOperation {
    return new GetListOperation(this);
  }

  /** Bind the listDealNotes Query. */
  listDealNotes(): ListDealNotesOperation {
    return new ListDealNotesOperation(this);
  }

  /** Bind the getDealNote Query. */
  getDealNote(): GetDealNoteOperation {
    return new GetDealNoteOperation(this);
  }

  /** Bind the listAccountContacts Query. */
  listAccountContacts(): ListAccountContactsOperation {
    return new ListAccountContactsOperation(this);
  }
  /** Bind the getAccountContact Query. */
  getAccountContact(): GetAccountContactOperation {
    return new GetAccountContactOperation(this);
  }
  /** Bind the listContactListMemberships Query. */
  listContactListMemberships(): ListContactListMembershipsOperation {
    return new ListContactListMembershipsOperation(this);
  }
  /** Bind the listContactTags Query. */
  listContactTags(): ListContactTagsOperation {
    return new ListContactTagsOperation(this);
  }
  /** Bind the listConnections Query. */
  listConnections(): ListConnectionsOperation {
    return new ListConnectionsOperation(this);
  }
  /** Bind the getConnection Query. */
  getConnection(): GetConnectionOperation {
    return new GetConnectionOperation(this);
  }

  /** Bind the listDeals Query. */
  listDeals(): ListDealsOperation {
    return new ListDealsOperation(this);
  }
  /** Bind the getDeal Query. */
  getDeal(): GetDealOperation {
    return new GetDealOperation(this);
  }
  /** Bind the listEcommerceCustomers Query. */
  listEcommerceCustomers(): ListEcommerceCustomersOperation {
    return new ListEcommerceCustomersOperation(this);
  }
  /** Bind the getEcommerceCustomer Query. */
  getEcommerceCustomer(): GetEcommerceCustomerOperation {
    return new GetEcommerceCustomerOperation(this);
  }
  /** Bind the listEcommerceOrders Query. */
  listEcommerceOrders(): ListEcommerceOrdersOperation {
    return new ListEcommerceOrdersOperation(this);
  }
  /** Bind the getEcommerceOrder Query. */
  getEcommerceOrder(): GetEcommerceOrderOperation {
    return new GetEcommerceOrderOperation(this);
  }
  /** Bind the listEcommerceOrderProducts Query. */
  listEcommerceOrderProducts(): ListEcommerceOrderProductsOperation {
    return new ListEcommerceOrderProductsOperation(this);
  }
  /** Bind the getEcommerceOrderProduct Query. */
  getEcommerceOrderProduct(): GetEcommerceOrderProductOperation {
    return new GetEcommerceOrderProductOperation(this);
  }
  /** Bind the listProductsForEcommerceOrder Query. */
  listProductsForEcommerceOrder(): ListProductsForEcommerceOrderOperation {
    return new ListProductsForEcommerceOrderOperation(this);
  }

  /** Bind the deleteAccount Mutation. */
  deleteAccount(): DeleteAccountOperation {
    return new DeleteAccountOperation(this);
  }
  /** Bind the deleteAccountContact Mutation. */
  deleteAccountContact(): DeleteAccountContactOperation {
    return new DeleteAccountContactOperation(this);
  }
  /** Bind the deleteConnection Mutation. */
  deleteConnection(): DeleteConnectionOperation {
    return new DeleteConnectionOperation(this);
  }
  /** Bind the deleteDeal Mutation. */
  deleteDeal(): DeleteDealOperation {
    return new DeleteDealOperation(this);
  }
  /** Bind the deleteEcommerceCustomer Mutation. */
  deleteEcommerceCustomer(): DeleteEcommerceCustomerOperation {
    return new DeleteEcommerceCustomerOperation(this);
  }
  /** Bind the deleteTag Mutation. */
  deleteTag(): DeleteTagOperation {
    return new DeleteTagOperation(this);
  }

  private async request(
    call: Call,
    operation: string,
    path: string,
    method: 'GET' | 'DELETE' | 'PUT' | 'POST',
    payload?: Record<string, unknown>,
    signal = call.context.cancellationSignal,
  ): Promise<ProviderOutcome | { response: ProviderResponse; tooLarge?: boolean }> {
    let apiKey: string;
    try {
      const resolved = await this.credentials.resolve(call, signal);
      apiKey = resolved.apiKey instanceof SecretString ? resolved.apiKey.reveal() : '';
    } catch {
      return {
        branch: 'defect',
        failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid'),
      };
    }
    if (!apiKey || !isHeaderSafeCredential(apiKey))
      return {
        branch: 'defect',
        failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid'),
      };
    const request: ProviderRequest = {
      url: `${this.baseUrl}${path}`,
      method,
      headers: {
        Accept: 'application/json',
        'Api-Token': apiKey,
        ...(payload ? { 'Content-Type': 'application/json' } : {}),
      },
      ...(payload ? { body: Buffer.from(JSON.stringify(payload)) } : {}),
      maxResponseBytes: this.maxResponseBytes,
      timeoutMs: this.timeoutMs,
      addressPolicy: this.baseUrl.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal,
    };
    try {
      return { response: await this.sendRequest(request) };
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        const response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        return { response, tooLarge: true };
      }
      if ((error instanceof ProviderTransportError || error instanceof ProviderStalledError) && error.status !== undefined)
        return {retry:true, failure:failure(operation,'TRANSPORT','ActiveCampaign response was interrupted'),interruptedResponse:{status:error.status,headers:error.headers ?? {},body:new Uint8Array()}};
      return { retry: true, failure: failure(operation, 'TRANSPORT', 'ActiveCampaign request failed') };
    }
  }

  /** Write absolute resource fields and return the provider-confirmed resource and receipt. */
  async writeResource<Output extends { id: string }>(
    call: Call,
    operation: string,
    method: 'PUT' | 'POST',
    path: string,
    field: string,
    replacements: Record<string, unknown>,
    project: (row: Record<string, unknown>) => Output,
    empty: Output,
    expectedId = '',
  ): Promise<MutationAttempt<Output>> {
    const transport = failure(operation, 'TRANSPORT', 'ActiveCampaign request failed');
    const result = await this.request(call, operation, path, method, { [field]: replacements });
    if (!('response' in result)) return newMutationRetry(transport);
    const { status, body, headers } = result.response;
    if (status === 429 || status === 503)
      return newMutationRetry(
        failure(
          operation,
          status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY',
          'ActiveCampaign returned HTTP ' + status,
        ),
        parseRetryAfter(headerValue(headers['retry-after'])),
      );
    const accepted =
      status === 200 || (status === 201 && ['syncContact', 'updateContact', 'updateTag'].includes(operation));
    const tooLarge = result.tooLarge || body.length > this.maxResponseBytes;
    if (!accepted) {
      if (
        (status < 200 || status >= 300) &&
        (tooLarge || call.context.attempt > 1 || !isDefiniteRefusal(status, body))
      )
        return newMutationRetry(transport);
      if (status === 404 && operation !== 'syncContact')
        return newMutationBranch(
          'notFound',
          empty,
          {},
          failure(operation, 'NOT_FOUND', 'ActiveCampaign did not find the resource'),
        );
      return newMutationBranch(
        'providerRejected',
        empty,
        {},
        failure(operation, 'PROVIDER_REJECTION', 'ActiveCampaign rejected HTTP ' + status),
      );
    }
    if (tooLarge)
      return newMutationRetry(
        operation === 'updateAccount'
          ? transport
          : failure(operation, 'RESPONSE_TOO_LARGE', 'ActiveCampaign response exceeded the configured limit'),
      );
    try {
      const document =
        operation === 'updateDeal' ? integerDocument('value', 'status', 'total')(body) : parseJSON(body);
      const value = project(record(record(document)[field.toLowerCase()]));
      if (expectedId && value.id !== expectedId) throw new TypeError('unexpected resource ID');
      return newMutationBranch(operation === 'syncContact' ? 'synced' : 'updated', value, {
        callId: call.id,
        idempotencyKey: call.idempotencyKey,
        provider: 'activecampaign',
        providerObjectId: value.id,
        observedAt: new Date().toISOString(),
      });
    } catch {
      return newMutationRetry(failure(operation, 'PROTOCOL', 'ActiveCampaign returned invalid JSON'));
    }
  }

  /** Delete one selected resource and correlate confirmed absence with the Dex Call. */
  async deleteResource<Output>(
    call: Call,
    operation: string,
    collection: string,
    resourceId: string,
    label: string,
    deleted: Output,
    empty: Output,
  ): Promise<MutationAttempt<Output>> {
    if (!isNumericId(resourceId))
      return newMutationBranch(
        'defect',
        empty,
        {},
        failure(operation, 'VALIDATION', label + ' ID must be numeric'),
      );
    const transport = failure(operation, 'TRANSPORT', 'ActiveCampaign request failed');
    const result = await this.request(call, operation, '/' + collection + '/' + resourceId, 'DELETE');
    if (!('response' in result)) return newMutationRetry(transport);
    const { status, body, headers } = result.response;
    if (status === 429 || status === 503) {
      return newMutationRetry(
        failure(
          operation,
          status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY',
          'ActiveCampaign returned HTTP ' + status,
        ),
        parseRetryAfter(headerValue(headers['retry-after'])),
      );
    }
    const tooLarge = result.tooLarge || body.length > this.maxResponseBytes;
    if (status < 200 || status >= 300) {
      if (tooLarge || call.context.attempt > 1 || !isDefiniteRefusal(status, body))
        return newMutationRetry(transport);
    }
    if (status !== 200 && status !== 404 && !(status === 204 && operation !== 'deleteTag')) {
      return newMutationBranch(
        'providerRejected',
        empty,
        {},
        failure(operation, 'PROVIDER_REJECTION', 'ActiveCampaign rejected HTTP ' + status),
      );
    }
    if (tooLarge)
      return newMutationRetry(
        failure(operation, 'RESPONSE_TOO_LARGE', 'ActiveCampaign response exceeded the configured limit'),
      );
    if (status === 200 && (body.length > 0 || operation === 'deleteTag' || operation === 'deleteDeal')) {
      try {
        JSON.parse(new TextDecoder('utf-8', { ignoreBOM: true }).decode(body));
      } catch {
        return newMutationRetry(failure(operation, 'PROTOCOL', 'ActiveCampaign returned invalid JSON'));
      }
    }
    return newMutationBranch('deleted', deleted, {
      callId: call.id,
      idempotencyKey: call.idempotencyKey,
      provider: 'activecampaign',
      providerObjectId: resourceId,
      observedAt: new Date().toISOString(),
    });
  }

  /** Bind the updateAccount Mutation. */
  updateAccount(): UpdateAccountOperation {
    return new UpdateAccountOperation(this);
  }
  /** Bind the updateAccountContact Mutation. */
  updateAccountContact(): UpdateAccountContactOperation {
    return new UpdateAccountContactOperation(this);
  }
  /** Bind the updateConnection Mutation. */
  updateConnection(): UpdateConnectionOperation {
    return new UpdateConnectionOperation(this);
  }
  /** Bind the updateContact Mutation. */
  updateContact(): UpdateContactOperation {
    return new UpdateContactOperation(this);
  }
  /** Bind the syncContact Mutation. */
  syncContact(): SyncContactOperation {
    return new SyncContactOperation(this);
  }
  /** Bind the updateDeal Mutation. */
  updateDeal(): UpdateDealOperation {
    return new UpdateDealOperation(this);
  }
  /** Bind the updateDealNote Mutation. */
  updateDealNote(): UpdateDealNoteOperation {
    return new UpdateDealNoteOperation(this);
  }
  /** Bind the updateEcommerceCustomer Mutation. */
  updateEcommerceCustomer(): UpdateEcommerceCustomerOperation {
    return new UpdateEcommerceCustomerOperation(this);
  }
  /** Bind the updateTag Mutation. */
  updateTag(): UpdateTagOperation {
    return new UpdateTagOperation(this);
  }

  /** Apply an existing tag to a contact. */
  applyTagToContact(): ApplyTagToContactOperation {
    return new ApplyTagToContactOperation(this);
  }
  /** Remove a tag association or confirm its absence. */
  removeTagFromContact(): RemoveTagFromContactOperation {
    return new RemoveTagFromContactOperation(this);
  }
  /** Subscribe a contact after checking its current list membership. */
  subscribeContactToList(): SubscribeContactToListOperation {
    return new SubscribeContactToListOperation(this);
  }
  /** Unsubscribe a contact after checking its current list membership. */
  unsubscribeContactFromList(): UnsubscribeContactFromListOperation {
    return new UnsubscribeContactFromListOperation(this);
  }

  private async contactRequest(
    call: Call,
    operation: string,
    path: string,
    method: 'GET' | 'POST' | 'DELETE',
    payload?: Record<string, unknown>,
    signal = call.context.cancellationSignal,
  ) {
    const result = await this.request(call, operation, path, method, payload, signal);
    if ('response' in result) return { ...result, interrupted: false };
    if (result.interruptedResponse)
      return { response: result.interruptedResponse, interrupted: true, tooLarge: false };
    return result;
  }

  /** Write an order under its store key and verify the provider confirmation. */
  async writeStoreOrder(
    call: Call,
    input: UpsertEcommerceOrderInput,
  ): Promise<MutationAttempt<EcommerceOrderUpsertMetadata>> {
    const operation = 'upsertEcommerceOrder';
    const reason = (kind: Failure['kind']) =>
      failure(operation, kind, 'ActiveCampaign order upsert failed');
    const empty = { connectionId: '', storeOrderId: '', email: '' };
    const query = orderUpsertQuery(input);
    if (query === undefined) return newMutationBranch('defect', empty, {}, reason('VALIDATION'));
    const result = await this.contactRequest(call, operation, '/ecom/graphql', 'POST', { query });
    if (!('response' in result)) return newMutationRetry(reason('TRANSPORT'));
    const { status, headers, body } = result.response;
    if (status === 429 || status === 503)
      return newMutationRetry(
        reason(status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY'),
        parseRetryAfter(headerValue(headers['retry-after'])),
      );
    const incomplete = result.tooLarge || result.interrupted || body.length > this.maxResponseBytes;
    if (
      (status < 200 || status >= 300) &&
      (incomplete || call.context.attempt > 1 || !isDefiniteRefusal(status, body))
    )
      return newMutationRetry(reason('TRANSPORT'));
    if (status !== 200)
      return newMutationBranch('providerRejected', empty, {}, reason('PROVIDER_REJECTION'));
    if (incomplete) return newMutationRetry(reason('TRANSPORT'));
    try {
      const document = record(
        JSON.parse(
          Buffer.from(body).toString('utf8'),
          (key, value: unknown, context?: { source?: string }) =>
            key.toLowerCase() === 'connectionid' && typeof value === 'number' ? context?.source : value,
        ),
      );
      if (document.errors != null && (!Array.isArray(document.errors) || document.errors.length))
        throw new TypeError('GraphQL errors');
      const order = record(record(document.data).upsertorder);
      if (
        order.connectionid !== String(Number(input.connectionId)) ||
        order.connectionid !== input.connectionId ||
        order.storeorderid !== input.storeOrderId ||
        order.email !== input.email
      )
        throw new TypeError('order confirmation does not match');
      return newMutationBranch(
        'upserted',
        { connectionId: input.connectionId, storeOrderId: input.storeOrderId, email: input.email },
        membershipReceipt(call, input.storeOrderId),
      );
    } catch {
      return newMutationRetry(reason('PROTOCOL'));
    }
  }

  /** Write a tag relationship and validate the provider confirmation. */
  async changeTag<O>(
    call: Call,
    operation: string,
    input: ApplyTagToContactInput | RemoveTagFromContactInput,
    empty: O,
    method: 'POST' | 'DELETE',
    accepted: readonly number[],
    project: (body: Uint8Array, status: number) => [O, string],
    branch: string,
  ): Promise<MutationAttempt<O>> {
    if (!isNumericId(input.contactId) || !isNumericId(input.tagId))
      return newMutationBranch(
        'defect',
        empty,
        {},
        failure(operation, 'VALIDATION', 'contact or tag ID must be numeric'),
      );
    const path = '/contacts/' + input.contactId + '/tags';
    const result =
      method === 'POST'
        ? await this.contactRequest(call, operation, path, method, {
            tagIds: [input.tagId],
            createMissing: false,
          })
        : await this.contactRequest(call, operation, path + '/' + input.tagId, method);
    if (!('response' in result))
      return newMutationRetry(failure(operation, 'TRANSPORT', 'ActiveCampaign request failed'));
    const { status, headers, body } = result.response;
    if (
      (status < 200 || status >= 300) &&
      status !== 429 &&
      status !== 503 &&
      (result.interrupted ||
        result.tooLarge ||
        body.length > this.maxResponseBytes ||
        call.context.attempt > 1 ||
        !isDefiniteRefusal(status, body))
    )
      return newMutationRetry(failure(operation, 'TRANSPORT', 'ActiveCampaign request outcome is unknown'));
    if (status === 429 || status === 408 || status >= 500)
      return newMutationRetry(
        failure(
          operation,
          status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY',
          'ActiveCampaign is temporarily unavailable',
        ),
        parseRetryAfter(headerValue(headers['retry-after'])),
      );
    if (!accepted.includes(status))
      return status === 404
        ? newMutationBranch('notFound', empty, {}, failure(operation, 'NOT_FOUND', 'contact was not found'))
        : newMutationBranch(
            'providerRejected',
            empty,
            {},
            failure(operation, 'PROVIDER_REJECTION', 'ActiveCampaign rejected HTTP ' + status),
          );
    if (result.interrupted)
      return newMutationRetry(failure(operation, 'TRANSPORT', 'ActiveCampaign response was interrupted'));
    if (result.tooLarge || body.length > this.maxResponseBytes)
      return newMutationRetry(
        failure(operation, 'RESPONSE_TOO_LARGE', 'ActiveCampaign response exceeded the configured limit'),
      );
    try {
      const [value, identifier] = project(body, status);
      return newMutationBranch(branch, value, membershipReceipt(call, identifier));
    } catch {
      return newMutationRetry(
        failure(operation, 'PROTOCOL', 'ActiveCampaign returned an invalid tag confirmation'),
      );
    }
  }

  /** Create a record with the operation's bounded-send policy and provider-ID read-back. */
  async createResource<O extends { id: string }>(
    call: Call,
    definition: MutationDefinition,
    spec: CreateRequest<O>,
  ): Promise<MutationAttempt<O>> {
    const operation = definition.operation.operationId,
      isTag = operation === 'createTag';
    const { empty, field, path } = spec;
    const reason = (kind: Failure['kind']) =>
      failure(operation, kind, 'ActiveCampaign create could not be confirmed');
    if (!spec.valid) return newMutationBranch('defect', empty, {}, reason('VALIDATION'));
    const cap = call.maxSendsOverride ?? definition.maxSends ?? 3;
    let fence: Fence;
    try {
      fence = new Fence(call, definition.stepDefaults.executeMethodTimeoutMs ?? 0, { maxSends: cap });
    } catch {
      return newMutationBranch('defect', empty, {}, reason('LOCAL_DEFECT'));
    }
    try {
      if (call.context.hasLastHeartbeatValue()) {
        const checkpoint = call.context.getLastHeartbeatValue();
        if (checkpoint === null || typeof checkpoint !== 'object' || Array.isArray(checkpoint))
          return newMutationRetry(reason('AVAILABILITY'));
      }
    } catch {
      return newMutationRetry(reason('AVAILABILITY'));
    }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return newMutationRetry(reason('AVAILABILITY'));
    const prior = decision.priorSendUpperBound ?? 0,
      identifier = decision.marker?.providerId ?? '';
    const decode = (body: Uint8Array) =>
      spec.project(
        record(
          record(operation === 'createDeal' ? parseDeals(body) : parseJSON(body))[field.toLowerCase()],
        ),
      );
    const uncertain = () => newMutationUncertain(empty, reason('TRANSPORT'), membershipReceipt(call, ''));
    if (identifier) {
      const read = await this.contactRequest(
        call,
        operation,
        (spec.readPath ?? path) + '/' + identifier,
        'GET',
      );
      const complete =
        'response' in read &&
        !read.interrupted &&
        !read.tooLarge &&
        read.response.body.length <= this.maxResponseBytes;
      if (complete && read.response.status === 200) {
        try {
          const value = decode(read.response.body);
          if (spec.matches(value) && (!isTag || value.id === identifier))
            return newMutationBranch('created', value, membershipReceipt(call, value.id));
        } catch {
          /* The returned record does not confirm the earlier creation. */
        }
      }
      if (isTag) {
        if (decision.kind !== 'readBackRequired') return newMutationRetry(reason('AVAILABILITY'));
      } else if (!complete || read.response.status === 429 || read.response.status >= 500)
        return newMutationRetry(reason('AVAILABILITY'));
      else if (read.response.status !== 404) return uncertain();
    }
    if (decision.kind === 'readBackRequired') return uncertain();
    let result;
    try {
      result = await fence.dispatch((signal) =>
        this.contactRequest(call, operation, path, 'POST', { [field]: spec.fields }, signal),
      );
    } catch (error) {
      if (error instanceof CheckpointError || error instanceof InsufficientTimeError)
        return newMutationRetry(reason('AVAILABILITY'));
      return prior + 1 >= cap ? uncertain() : newMutationRetry(reason('TRANSPORT'));
    }
    const response = 'response' in result ? result.response : undefined;
    const status = response?.status ?? 0,
      credentialLost = 'failure' in result && result.failure?.kind === 'AUTHENTICATION';
    const incomplete =
      'response' in result &&
      (result.tooLarge || result.interrupted || result.response.body.length > this.maxResponseBytes);
    if (
      status === 429 ||
      status === 503 ||
      (!prior && !identifier && credentialLost) ||
      (!prior && response && !incomplete && isDefiniteRefusal(status, response.body))
    ) {
      try {
        await fence.recordCanResend();
      } catch {
        return newMutationRetry(reason('AVAILABILITY'));
      }
      if (credentialLost) return newMutationBranch('defect', empty, {}, reason('AUTHENTICATION'));
      if (status === 429 || status === 503)
        return newMutationRetry(
          reason(isTag || status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY'),
          parseRetryAfter(headerValue(response?.headers['retry-after'])),
        );
      return newMutationBranch('providerRejected', empty, {}, reason('PROVIDER_REJECTION'));
    }
    let kind: Failure['kind'] = 'TRANSPORT';
    if (credentialLost) kind = 'AUTHENTICATION';
    else if (!isTag && (status === 408 || status >= 500)) kind = 'AVAILABILITY';
    else if (response && (status === 200 || status === 201)) {
      if (incomplete) kind = isTag ? 'PROTOCOL' : 'TRANSPORT';
      else {
        try {
          const value = decode(response.body);
          const confirmed = spec.confirms ? spec.confirms(value) : spec.matches(value);
          if (!confirmed || (isTag && prior && status === 200))
            throw new TypeError('confirmation does not match');
          try {
            await fence.recordProviderId(value.id);
          } catch {
            if (isTag) return newMutationRetry(reason('AVAILABILITY'));
          }
          return newMutationBranch('created', value, membershipReceipt(call, value.id));
        } catch {
          kind = 'PROTOCOL';
        }
      }
    }
    return prior + 1 >= cap
      ? newMutationUncertain(empty, reason(kind), membershipReceipt(call, credentialLost ? identifier : ''))
      : newMutationRetry(reason(kind));
  }

  /** Read the membership and bound possible writes using the Dex dispatch fence. */
  async changeMembership(
    call: Call,
    definition: MutationDefinition,
    input: SetContactListMembershipInput,
    branch: string,
    target: number,
  ): Promise<MutationAttempt<ContactListMembership>> {
    const operation = definition.operation.operationId;
    const empty = { id: '', contactId: '', listId: '', status: 0 };
    const reason = (kind: Failure['kind']) =>
      failure(operation, kind, 'ActiveCampaign membership change could not be confirmed');
    if (!isNumericId(input.contactId) || !isNumericId(input.listId))
      return newMutationBranch('defect', empty, {}, reason('VALIDATION'));
    let fence: Fence;
    const cap = call.maxSendsOverride ?? definition.maxSends ?? 3;
    try {
      fence = new Fence(call, definition.stepDefaults.executeMethodTimeoutMs ?? 0, { maxSends: cap });
    } catch {
      return newMutationBranch('defect', empty, {}, reason('LOCAL_DEFECT'));
    }
    try {
      if (call.context.hasLastHeartbeatValue()) {
        const checkpoint = call.context.getLastHeartbeatValue();
        if (checkpoint === null || typeof checkpoint !== 'object' || Array.isArray(checkpoint))
          return newMutationRetry(reason('AVAILABILITY'));
      }
    } catch {
      return newMutationRetry(reason('AVAILABILITY'));
    }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return newMutationRetry(reason('AVAILABILITY'));
    const prior = decision.priorSendUpperBound ?? 0;
    if (!prior) {
      const read = await this.contactRequest(
        call,
        operation,
        '/contactLists?contact=' + input.contactId + '&limit=100&offset=0',
        'GET',
      );
      if (!('response' in read))
        return read.retry
          ? newMutationRetry(reason('TRANSPORT'))
          : newMutationBranch('defect', empty, {}, reason('AUTHENTICATION'));
      const { status, body, headers } = read.response;
      if (status === 408 || status === 429 || status >= 500)
        return newMutationRetry(
          reason(status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY'),
          parseRetryAfter(headerValue(headers['retry-after'])),
        );
      if (status !== 200)
        return newMutationBranch('providerRejected', empty, {}, reason('PROVIDER_REJECTION'));
      if (read.interrupted || read.tooLarge || body.length > this.maxResponseBytes)
        return newMutationRetry(reason('PROTOCOL'));
      let matches: ContactListMembership[];
      try {
        const envelope = record(parseMemberships(body));
        const rows = envelope.contactlists;
        if (!Array.isArray(rows) || count(text(record(envelope.meta), 'total')) > rows.length)
          throw new Error('incomplete membership page');
        matches = rows
          .map((row) => contactMembership(record(row), input.contactId))
          .filter((row) => row.listId === input.listId);
        if (matches.length > 1) throw new Error('duplicate list membership');
      } catch {
        return newMutationRetry(reason('PROTOCOL'));
      }
      if (matches[0]?.status === target)
        return newMutationBranch(branch, matches[0], membershipReceipt(call, matches[0].id));
      if (!matches.length && target === 2)
        return newMutationBranch(
          branch,
          { id: '', contactId: input.contactId, listId: input.listId, status: target },
          membershipReceipt(call, ''),
        );
    }
    if (decision.kind === 'readBackRequired')
      return newMutationUncertain(empty, reason('TRANSPORT'), membershipReceipt(call, ''));
    const payload = { contactList: { contact: input.contactId, list: input.listId, status: target } };
    let result;
    try {
      result = await fence.dispatch((signal) =>
        this.contactRequest(call, operation, '/contactLists', 'POST', payload, signal),
      );
    } catch (error) {
      if (error instanceof CheckpointError || error instanceof InsufficientTimeError)
        return newMutationRetry(reason('AVAILABILITY'));
      return prior + 1 >= cap
        ? newMutationUncertain(empty, reason('TRANSPORT'), membershipReceipt(call, ''))
        : newMutationRetry(reason('TRANSPORT'));
    }
    const response = 'response' in result ? result.response : undefined;
    const status = response?.status ?? 0;
    const tooLarge =
      response &&
      (('tooLarge' in result && result.tooLarge) || response.body.length > this.maxResponseBytes);
    const interrupted = 'interrupted' in result && result.interrupted;
    const credentialLost = 'failure' in result && result.failure?.kind === 'AUTHENTICATION';
    if (
      status === 429 ||
      status === 503 ||
      (!prior && credentialLost) ||
      (!prior && response && !tooLarge && !interrupted && isDefiniteRefusal(status, response.body))
    ) {
      try {
        await fence.recordCanResend();
      } catch {
        return newMutationRetry(reason('AVAILABILITY'));
      }
      if (credentialLost) return newMutationBranch('defect', empty, {}, reason('AUTHENTICATION'));
      if (status === 429 || status === 503)
        return newMutationRetry(
          reason(status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY'),
          parseRetryAfter(headerValue(response?.headers['retry-after'])),
        );
      return newMutationBranch('providerRejected', empty, {}, reason('PROVIDER_REJECTION'));
    }
    let unknown: Failure['kind'];
    if (!response) unknown = credentialLost ? 'AUTHENTICATION' : 'TRANSPORT';
    else if (status === 200 || status === 201) {
      try {
        if (tooLarge || interrupted) throw new Error('response incomplete');
        const value = contactMembership(
          record(record(parseMemberships(response.body)).contactlist),
          input.contactId,
        );
        if (value.listId !== input.listId || value.status !== target)
          throw new Error('membership does not match request');
        try {
          await fence.recordProviderId(value.id);
        } catch {
          /* Provider confirmation already identifies this membership. */
        }
        return newMutationBranch(branch, value, membershipReceipt(call, value.id));
      } catch {
        unknown = 'PROTOCOL';
      }
    } else unknown = 'AVAILABILITY';
    const identifier = credentialLost ? (decision.marker?.providerId ?? '') : '';
    return prior + 1 >= cap
      ? newMutationUncertain(empty, reason(unknown), membershipReceipt(call, identifier))
      : newMutationRetry(reason(unknown));
  }

  /** Bind the createAccount mutation. */
  createAccount(): CreateAccountOperation {
    return new CreateAccountOperation(this);
  }
  /** Bind the createAccountContact mutation. */
  createAccountContact(): CreateAccountContactOperation {
    return new CreateAccountContactOperation(this);
  }
  /** Bind the createConnection mutation. */
  createConnection(): CreateConnectionOperation {
    return new CreateConnectionOperation(this);
  }
  /** Bind the createDeal mutation. */
  createDeal(): CreateDealOperation {
    return new CreateDealOperation(this);
  }
  /** Bind the createDealNote mutation. */
  createDealNote(): CreateDealNoteOperation {
    return new CreateDealNoteOperation(this);
  }
  /** Bind the createEcommerceCustomer mutation. */
  createEcommerceCustomer(): CreateEcommerceCustomerOperation {
    return new CreateEcommerceCustomerOperation(this);
  }
  /** Bind the createTag mutation. */
  createTag(): CreateTagOperation {
    return new CreateTagOperation(this);
  }

  /** Bind the keyed store order upsert. */
  upsertEcommerceOrder(): UpsertEcommerceOrderOperation {
    return new UpsertEcommerceOrderOperation(this);
  }
  /** Send one read and classify transport, HTTP, and response-size outcomes. */
  async exchange(
    call: Call,
    operation: string,
    path: string,
    hasNotFound: boolean,
  ): Promise<ProviderOutcome> {
    const result = await this.request(call, operation, path, 'GET');
    if (!('response' in result)) return result;
    const { response, tooLarge } = result;
    const status = response.status;
    const retryAfter = headerValue(response.headers['retry-after']);
    if (status === 429)
      return {
        retry: true,
        retryAfterMs: parseRetryAfter(retryAfter),
        failure: failure(operation, 'RATE_LIMIT', 'ActiveCampaign rate limited the request'),
      };
    if (status === 408 || status >= 500)
      return {
        retry: true,
        retryAfterMs: parseRetryAfter(retryAfter),
        failure: failure(operation, 'AVAILABILITY', 'ActiveCampaign is temporarily unavailable'),
      };
    if (status === 404 && hasNotFound)
      return {
        branch: 'notFound',
        failure: failure(operation, 'NOT_FOUND', 'ActiveCampaign did not find the resource'),
      };
    if (status !== 200)
      return {
        branch: 'providerRejected',
        failure: failure(operation, 'PROVIDER_REJECTION', `ActiveCampaign rejected HTTP ${status}`),
      };
    if (tooLarge || response.body.length > this.maxResponseBytes)
      return {
        branch: 'invalidResponse',
        failure: failure(
          operation,
          'RESPONSE_TOO_LARGE',
          'ActiveCampaign response exceeded the configured limit',
        ),
      };
    return { body: response.body };
  }
}

/** List one offset-based page of contacts accessible to the API user. */
export class ListContactsOperation implements Query<ListContactsInput, ContactsPage> {
  /** Bind the provider client. */ constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated operation definition. */ definition(): QueryDefinition { return ListContactsDefinition; }
  /** Validate pagination and read contact metadata. */
  async invoke(call: Call, input: ListContactsInput): Promise<QueryAttempt<ContactsPage>> {
    const offset = input.offset ?? 0;
    const limit = input.limit === undefined || input.limit === 0 ? 20 : input.limit;
    if (!isNonnegativeInteger(offset) || !isPositiveInteger(limit) || limit > 100) return terminal('listContacts', 'defect', 'VALIDATION', 'offset or limit is invalid', emptyContacts());
    const result = await this.client.exchange(call, 'listContacts', `/contacts?limit=${limit}&offset=${offset}`, false);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyContacts(), {}, result.failure);
    const document = parseJSON(result.body!);
    if (!isObject(document) || !Array.isArray(document.contacts) || !isObject(document.meta) || typeof document.meta.total !== 'string' || !countString.test(document.meta.total)) return invalid('listContacts', emptyContacts());
    const total = Number(document.meta.total);
    if (!Number.isSafeInteger(total) || total < 0) return invalid('listContacts', emptyContacts());
    const contacts: ContactMetadata[] = [];
    for (const item of document.contacts) {
      if (!isContact(item)) return invalid('listContacts', emptyContacts());
      contacts.push(contactMetadata(item));
    }
    return newQueryBranch('listed', { contacts, offset, limit, total });
  }
}

/** Read one contact without embedded relationship records. */
export class GetContactOperation implements Query<GetContactInput, ContactMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated operation definition. */ definition(): QueryDefinition { return GetContactDefinition; }
  /** Validate the contact ID and read its metadata. */
  async invoke(call: Call, input: GetContactInput): Promise<QueryAttempt<ContactMetadata>> {
    if (!isNumericId(input.contactId)) return terminal('getContact', 'defect', 'VALIDATION', 'contact ID must be numeric', emptyContact());
    const result = await this.client.exchange(call, 'getContact', `/contacts/${input.contactId}`, true);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyContact(), {}, result.failure);
    const document = parseJSON(result.body!);
    if (!isObject(document) || !isContact(document.contact)) return invalid('getContact', emptyContact());
    return newQueryBranch('found', contactMetadata(document.contact));
  }
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider: 'activecampaign', operation, kind, message }; }
function terminal<Output>(operation: string, branch: string, kind: Failure['kind'], message: string, empty: Output): QueryAttempt<Output> { return newQueryBranch(branch, empty, {}, failure(operation, kind, message)); }
function invalid<Output>(operation: string, empty: Output): QueryAttempt<Output> { return terminal(operation, 'invalidResponse', 'PROTOCOL', 'ActiveCampaign returned invalid JSON', empty); }
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function isNumericId(value: unknown): value is string { return typeof value === 'string' && numericId.test(value); }
function isPositiveInteger(value: unknown): value is number { return typeof value === 'number' && Number.isSafeInteger(value) && value > 0; }
function isNonnegativeInteger(value: unknown): value is number { return typeof value === 'number' && Number.isSafeInteger(value) && value >= 0; }
function isContact(value: unknown): value is Record<string, string> { return isObject(value) && isNumericId(value.id) && ['email', 'firstName', 'lastName'].every(field => value[field] === undefined || typeof value[field] === 'string'); }
function contactMetadata(value: Record<string, string>): ContactMetadata { return { id: value.id ?? '', email: value.email ?? '', firstName: value.firstName ?? '', lastName: value.lastName ?? '' }; }
function parseJSON(body: Uint8Array): unknown { try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; } }
function headerValue(value: string | string[] | undefined): string { return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }

function record(value: unknown): Record<string, unknown> {
  if (!isObject(value)) throw new TypeError('expected a provider object');
  return Object.fromEntries(Object.entries(value).map(([key, item]) => [key.toLowerCase(), item]));
}

function text(value: Record<string, unknown>, key: string): string {
  const field = value[key.toLowerCase()] ?? '';
  if (typeof field !== 'string') throw new TypeError('expected a provider string');
  return field;
}

function required(value: Record<string, unknown>, key: string): string {
  const field = text(value, key);
  if (!field) throw new TypeError('missing metadata field');
  return field;
}

function identifier(value: Record<string, unknown>, key = 'id'): string {
  const field = text(value, key);
  if (!isNumericId(field)) throw new TypeError('invalid metadata ID');
  return field;
}

function count(value: string): number {
  if (!/^[+-]?[0-9]+$/.test(value)) throw new TypeError('invalid count');
  const parsed = Number(value);
  if (!isNonnegativeInteger(parsed)) throw new TypeError('count out of range');
  return parsed || 0;
}

function account(value: Record<string, unknown>): AccountMetadata {
  return { id: identifier(value), name: required(value, 'name'), accountUrl: text(value, 'accountUrl') };
}

function tag(value: Record<string, unknown>): TagMetadata {
  const tagType = text(value, 'tagType');
  if (tagType !== 'contact') throw new TypeError('expected a contact tag');
  return {
    id: identifier(value),
    name: required(value, 'tag'),
    description: text(value, 'description'),
    tagType,
  };
}

function mailingList(value: Record<string, unknown>, includeCounts: boolean): ListMetadata {
  const active = text(value, 'active_subscribers');
  const nonDeleted = text(value, 'non_deleted_subscribers');
  return {
    id: identifier(value),
    name: required(value, 'name'),
    activeSubscribers: includeCounts ? count(active || '0') : 0,
    nonDeletedSubscribers: includeCounts ? count(nonDeleted || '0') : 0,
  };
}

function dealNote(value: Record<string, unknown>, owner?: string): DealNoteMetadata {
  const dealId = identifier(value, 'relid');
  if (text(value, 'reltype') !== 'Deal' || (owner !== undefined && owner !== dealId))
    throw new TypeError('note belongs to a different resource');
  return { id: identifier(value), dealId, text: required(value, 'note') };
}

async function getMetadata<Output>(
  client: ActiveCampaignClient,
  call: Call,
  operation: string,
  collection: string,
  id: string,
  field: string,
  project: (row: Record<string, unknown>) => Output,
  empty: Output,
  decode: (body: Uint8Array) => unknown = parseJSON,
): Promise<QueryAttempt<Output>> {
  if (!isNumericId(id)) return terminal(operation, 'defect', 'VALIDATION', 'invalid resource ID', empty);
  const reply = await client.exchange(call, operation, `/${collection}/${id}`, true);
  if (reply.retry) return newQueryRetry(reply.failure!, reply.retryAfterMs);
  if (reply.failure) return newQueryBranch(reply.branch!, empty, {}, reply.failure);
  try {
    return newQueryBranch('found', project(record(record(decode(reply.body!))[field.toLowerCase()])));
  } catch {
    return invalid(operation, empty);
  }
}

async function listMetadata<Item, Page>(
  client: ActiveCampaignClient,
  call: Call,
  operation: string,
  collection: string,
  input: { offset?: number; limit?: number },
  project: (row: Record<string, unknown>) => Item,
  page: (items: Item[], offset: number, limit: number, total: number) => Page,
  options: {
    filters?: Record<string, string>;
    providerPagination?: boolean;
    orderId?: string;
    pageTotal?: (envelope: Record<string, unknown>, size: number) => number;
    emptyPage?: Page;
    decode?: (body: Uint8Array) => unknown;
  } = {},
): Promise<QueryAttempt<Page>> {
  const offset = input.offset ?? 0;
  const limit = input.limit === undefined || input.limit === 0 ? 20 : input.limit;
  const empty = options.emptyPage ?? page([], 0, 0, 0);
  if (!isNonnegativeInteger(offset) || !isPositiveInteger(limit) || limit > 100)
    return terminal(operation, 'defect', 'VALIDATION', 'invalid page selection', empty);
  const parameters = new URLSearchParams(options.filters);
  if (!options.providerPagination || input.limit) parameters.set('limit', String(limit));
  if (!options.providerPagination || offset) parameters.set('offset', String(offset));
  parameters.sort();
  const query = parameters.toString().replace(/\*/g, '%2A').replace(/%7E/g, '~');
  const resource =
    options.orderId === undefined ? '/' + collection : `/ecomOrders/${options.orderId}/orderProducts`;
  const reply = await client.exchange(
    call,
    operation,
    resource + (query ? '?' + query : ''),
    options.orderId !== undefined,
  );
  if (reply.retry) return newQueryRetry(reply.failure!, reply.retryAfterMs);
  if (reply.failure) return newQueryBranch(reply.branch!, empty, {}, reply.failure);
  try {
    const envelope = record((options.decode ?? parseJSON)(reply.body!));
    const rows = envelope[collection.toLowerCase()];
    if (!Array.isArray(rows)) return invalid(operation, empty);
    return newQueryBranch(
      'listed',
      page(
        rows.map((row) => project(record(row))),
        offset,
        limit,
        options.pageTotal
          ? options.pageTotal(envelope, rows.length)
          : count(text(record(envelope.meta), 'total')),
      ),
    );
  } catch {
    return invalid(operation, empty);
  }
}

/** Read one page of accounts through the ActiveCampaign API. */
export class ListAccountsOperation implements Query<ListAccountsInput, AccountsPage> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest contract for listAccounts. */
  definition(): QueryDefinition {
    return ListAccountsDefinition;
  }
  /** Validate the selection and return public metadata or a classified failure. */
  async invoke(call: Call, input: ListAccountsInput): Promise<QueryAttempt<AccountsPage>> {
    return listMetadata(
      this.client,
      call,
      'listAccounts',
      'accounts',
      input,
      account,
      (accounts, offset, limit, total) => ({ accounts, offset, limit, total }),
    );
  }
}

/** Read one account through the ActiveCampaign API. */
export class GetAccountOperation implements Query<GetAccountInput, AccountMetadata> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest contract for getAccount. */
  definition(): QueryDefinition {
    return GetAccountDefinition;
  }
  /** Validate the selection and return public metadata or a classified failure. */
  async invoke(call: Call, input: GetAccountInput): Promise<QueryAttempt<AccountMetadata>> {
    return getMetadata(this.client, call, 'getAccount', 'accounts', input.accountId, 'account', account, {
      id: '',
      name: '',
      accountUrl: '',
    });
  }
}

/** Read one page of tags through the ActiveCampaign API. */
export class ListTagsOperation implements Query<ListTagsInput, TagsPage> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest contract for listTags. */
  definition(): QueryDefinition {
    return ListTagsDefinition;
  }
  /** Validate the selection and return public metadata or a classified failure. */
  async invoke(call: Call, input: ListTagsInput): Promise<QueryAttempt<TagsPage>> {
    return listMetadata(this.client, call, 'listTags', 'tags', input, tag, (tags, offset, limit, total) => ({
      tags,
      offset,
      limit,
      total,
    }));
  }
}

/** Read one tag through the ActiveCampaign API. */
export class GetTagOperation implements Query<GetTagInput, TagMetadata> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest contract for getTag. */
  definition(): QueryDefinition {
    return GetTagDefinition;
  }
  /** Validate the selection and return public metadata or a classified failure. */
  async invoke(call: Call, input: GetTagInput): Promise<QueryAttempt<TagMetadata>> {
    return getMetadata(this.client, call, 'getTag', 'tags', input.tagId, 'tag', tag, {
      id: '',
      name: '',
      description: '',
      tagType: '',
    });
  }
}

/** Read one page of lists through the ActiveCampaign API. */
export class ListListsOperation implements Query<ListListsInput, ListsPage> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest contract for listLists. */
  definition(): QueryDefinition {
    return ListListsDefinition;
  }
  /** Validate the selection and return public metadata or a classified failure. */
  async invoke(call: Call, input: ListListsInput): Promise<QueryAttempt<ListsPage>> {
    return listMetadata(
      this.client,
      call,
      'listLists',
      'lists',
      input,
      (row) => mailingList(row, true),
      (lists, offset, limit, total) => ({ lists, offset, limit, total }),
    );
  }
}

/** Read one list through the ActiveCampaign API. */
export class GetListOperation implements Query<GetListInput, ListMetadata> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest contract for getList. */
  definition(): QueryDefinition {
    return GetListDefinition;
  }
  /** Validate the selection and return public metadata or a classified failure. */
  async invoke(call: Call, input: GetListInput): Promise<QueryAttempt<ListMetadata>> {
    return getMetadata(
      this.client,
      call,
      'getList',
      'lists',
      input.listId,
      'list',
      (row) => mailingList(row, false),
      { id: '', name: '', activeSubscribers: 0, nonDeletedSubscribers: 0 },
    );
  }
}

/** Read one page of notes through the ActiveCampaign API. */
export class ListDealNotesOperation implements Query<ListDealNotesInput, DealNotesPage> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest contract for listDealNotes. */
  definition(): QueryDefinition {
    return ListDealNotesDefinition;
  }
  /** Validate the selection and return public metadata or a classified failure. */
  async invoke(call: Call, input: ListDealNotesInput): Promise<QueryAttempt<DealNotesPage>> {
    if (!isNumericId(input.dealId))
      return terminal('listDealNotes', 'defect', 'VALIDATION', 'invalid deal ID', {
        notes: [],
        offset: 0,
        limit: 0,
        total: 0,
      });
    return listMetadata(
      this.client,
      call,
      'listDealNotes',
      'notes',
      input,
      (row) => dealNote(row, input.dealId),
      (notes, offset, limit, total) => ({ notes, offset, limit, total }),
      { filters: { 'filters[relid]': input.dealId, 'filters[reltype]': 'Deal' } },
    );
  }
}

/** Read one note through the ActiveCampaign API. */
export class GetDealNoteOperation implements Query<GetDealNoteInput, DealNoteMetadata> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest contract for getDealNote. */
  definition(): QueryDefinition {
    return GetDealNoteDefinition;
  }
  /** Validate the selection and return public metadata or a classified failure. */
  async invoke(call: Call, input: GetDealNoteInput): Promise<QueryAttempt<DealNoteMetadata>> {
    return getMetadata(this.client, call, 'getDealNote', 'notes', input.noteId, 'note', dealNote, {
      id: '',
      dealId: '',
      text: '',
    });
  }
}

function accountContact(row: Record<string, unknown>): AccountContactAssociation {
  return {
    id: identifier(row),
    accountId: identifier(row, 'account'),
    contactId: identifier(row, 'contact'),
    jobTitle: text(row, 'jobTitle'),
  };
}

function commerceConnection(row: Record<string, unknown>): ConnectionMetadata {
  return {
    id: identifier(row),
    service: required(row, 'service'),
    externalId: required(row, 'externalid'),
    name: required(row, 'name'),
    listId: text(row, 'listId'),
  };
}

function validConnectionFilter(value: string): boolean {
  return typeof value === 'string' && Buffer.byteLength(value, 'utf8') <= 250 && !/[\r\n]/.test(value);
}

const parseMemberships = integerDocument('status');

function contactMembership(row: Record<string, unknown>, owner: string): ContactListMembership {
  const status = typeof row.status === 'string' ? count(row.status) : row.status;
  if (!isNonnegativeInteger(status) || status > 3 || identifier(row, 'contact') !== owner)
    throw new TypeError('invalid contact membership');
  return { id: identifier(row), contactId: owner, listId: identifier(row, 'list'), status };
}

function contactTag(row: Record<string, unknown>, owner: string): ContactTagAssociation {
  if (identifier(row, 'contact') !== owner) throw new TypeError('tag belongs to a different contact');
  return { associationId: identifier(row), contactId: owner, tagId: identifier(row, 'tag') };
}

/** Run the listAccountContacts Query through the bound ActiveCampaign client. */
export class ListAccountContactsOperation implements Query<ListAccountContactsInput, AccountContactsPage> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition {
    return ListAccountContactsDefinition;
  }
  /** Validate the selection and return public metadata or a classified provider outcome. */
  async invoke(call: Call, input: ListAccountContactsInput): Promise<QueryAttempt<AccountContactsPage>> {
    const empty = { associations: [], offset: 0, limit: 0, total: 0 };
    const filters: Record<string, string> = {};
    for (const [key, value] of [
      ['filters[account]', input.accountId],
      ['filters[contact]', input.contactId],
    ] as const) {
      if (value !== undefined && value !== '') {
        if (!isNumericId(value))
          return terminal(
            'listAccountContacts',
            'defect',
            'VALIDATION',
            'invalid account or contact ID',
            empty,
          );
        filters[key] = value;
      }
    }
    return listMetadata(
      this.client,
      call,
      'listAccountContacts',
      'accountContacts',
      input,
      accountContact,
      (associations, offset, limit, total) => ({ associations, offset, limit, total }),
      { filters },
    );
  }
}

/** Run the getAccountContact Query through the bound ActiveCampaign client. */
export class GetAccountContactOperation implements Query<GetAccountContactInput, AccountContactAssociation> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition {
    return GetAccountContactDefinition;
  }
  /** Validate the selection and return public metadata or a classified provider outcome. */
  async invoke(call: Call, input: GetAccountContactInput): Promise<QueryAttempt<AccountContactAssociation>> {
    return getMetadata(
      this.client,
      call,
      'getAccountContact',
      'accountContacts',
      input.associationId,
      'accountContact',
      accountContact,
      { id: '', accountId: '', contactId: '', jobTitle: '' },
    );
  }
}

/** Run the listContactListMemberships Query through the bound ActiveCampaign client. */
export class ListContactListMembershipsOperation implements Query<
  ListContactListMembershipsInput,
  ContactListMembershipsPage
> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition {
    return ListContactListMembershipsDefinition;
  }
  /** Validate the selection and return public metadata or a classified provider outcome. */
  async invoke(
    call: Call,
    input: ListContactListMembershipsInput,
  ): Promise<QueryAttempt<ContactListMembershipsPage>> {
    const emptyPage = { memberships: [], contactId: '', offset: 0, limit: 0, total: 0 };
    if (!isNumericId(input.contactId))
      return terminal('listContactListMemberships', 'defect', 'VALIDATION', 'invalid contact ID', emptyPage);
    return listMetadata(
      this.client,
      call,
      'listContactListMemberships',
      'contactLists',
      input,
      (row) => contactMembership(row, input.contactId),
      (memberships, offset, limit, total) => ({
        memberships,
        contactId: input.contactId,
        offset,
        limit,
        total,
      }),
      { filters: { contact: input.contactId }, emptyPage, decode: parseMemberships },
    );
  }
}

/** Run the listContactTags Query through the bound ActiveCampaign client. */
export class ListContactTagsOperation implements Query<ListContactTagsInput, ContactTagAssociations> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition {
    return ListContactTagsDefinition;
  }
  /** Validate the selection and return public metadata or a classified provider outcome. */
  async invoke(call: Call, input: ListContactTagsInput): Promise<QueryAttempt<ContactTagAssociations>> {
    const empty = { contactId: '', tags: [] };
    if (!isNumericId(input.contactId))
      return terminal('listContactTags', 'defect', 'VALIDATION', 'invalid contact ID', empty);
    const reply = await this.client.exchange(
      call,
      'listContactTags',
      `/contacts/${input.contactId}/contactTags`,
      true,
    );
    if (reply.retry) return newQueryRetry(reply.failure!, reply.retryAfterMs);
    if (reply.failure) return newQueryBranch(reply.branch!, empty, {}, reply.failure);
    try {
      const entries = record(parseJSON(reply.body!)).contacttags;
      if (!Array.isArray(entries)) return invalid('listContactTags', empty);
      return newQueryBranch('listed', {
        contactId: input.contactId,
        tags: entries.map((row) => contactTag(record(row), input.contactId)),
      });
    } catch {
      return invalid('listContactTags', empty);
    }
  }
}

/** Run the listConnections Query through the bound ActiveCampaign client. */
export class ListConnectionsOperation implements Query<ListConnectionsInput, ConnectionsPage> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition {
    return ListConnectionsDefinition;
  }
  /** Validate the selection and return public metadata or a classified provider outcome. */
  async invoke(call: Call, input: ListConnectionsInput): Promise<QueryAttempt<ConnectionsPage>> {
    const service = input.service ?? '',
      externalId = input.externalId ?? '';
    if (!validConnectionFilter(service) || !validConnectionFilter(externalId))
      return terminal('listConnections', 'defect', 'VALIDATION', 'invalid service or external ID', {
        connections: [],
        total: 0,
      });
    const filters: Record<string, string> = {};
    if (service) filters['filters[service]'] = service;
    if (externalId) filters['filters[externalid]'] = externalId;
    return listMetadata(
      this.client,
      call,
      'listConnections',
      'connections',
      input,
      commerceConnection,
      (connections, _offset, _limit, total) => ({ connections, total }),
      { filters, providerPagination: true },
    );
  }
}

/** Run the getConnection Query through the bound ActiveCampaign client. */
export class GetConnectionOperation implements Query<GetConnectionInput, ConnectionMetadata> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition {
    return GetConnectionDefinition;
  }
  /** Validate the selection and return public metadata or a classified provider outcome. */
  async invoke(call: Call, input: GetConnectionInput): Promise<QueryAttempt<ConnectionMetadata>> {
    return getMetadata(
      this.client,
      call,
      'getConnection',
      'connections',
      input.connectionId,
      'connection',
      commerceConnection,
      { id: '', service: '', externalId: '', name: '', listId: '' },
    );
  }
}

function integerDocument(...rawFields: string[]): (body: Uint8Array) => unknown {
  const fields = new Set(rawFields);
  return (body) =>
    JSON.parse(
      Buffer.from(body).toString('utf8'),
      (key: string, value: unknown, context?: { source?: string }) => {
        if (!fields.has(key.toLowerCase())) return value;
        // The provider's Go contract parses these integers directly from their JSON tokens.
        if (typeof value === 'number') {
          if (!/^-?[0-9]+$/.test(context?.source ?? '')) return NaN;
          if (key.toLowerCase() === 'value' && !Number.isSafeInteger(value)) return context!.source;
        }
        if (typeof value === 'string' && context?.source?.includes('\\')) return NaN;
        return value;
      },
    ) as unknown;
}

const parseDeals = integerDocument('value', 'status', 'total');
const parseOrders = integerDocument('totalprice', 'state');
const parseProducts = integerDocument('price', 'quantity');

function providerInteger(
  value: unknown,
  minimum = Number.MIN_SAFE_INTEGER,
  maximum = Number.MAX_SAFE_INTEGER,
): number {
  const number = typeof value === 'string' && /^[+-]?[0-9]+$/.test(value) ? Number(value) : value;
  if (typeof number !== 'number' || !Number.isSafeInteger(number) || number < minimum || number > maximum)
    throw new TypeError('invalid provider integer');
  return number || 0;
}

function dealTotal(envelope: Record<string, unknown>): number {
  return providerInteger(record(envelope.meta).total, 0);
}

function productTotal(envelope: Record<string, unknown>, size: number): number {
  return envelope.meta == null ? size : count(text(record(envelope.meta), 'total'));
}

function dealAmount(value: unknown): SignedInteger {
  if (typeof value === 'string') {
    if (!/^[+-]?[0-9]+$/.test(value)) throw new TypeError('invalid deal amount');
    const integer = BigInt(value);
    if (integer < -(1n << 63n) || integer >= 1n << 63n) throw new RangeError('deal amount exceeds int64');
    const raw = JSON as typeof JSON & { rawJSON(text: string): { rawJSON: string } };
    return decodeSignedInteger(raw.rawJSON(integer.toString()));
  }
  return decodeSignedInteger(value);
}

function nonnegativeDealAmount(value: unknown): boolean {
  try {
    const exact = decodeSignedInteger(value);
    return typeof exact === 'number' ? exact >= 0 : !exact.rawJSON.startsWith('-');
  } catch {
    return false;
  }
}

function deal(row: Record<string, unknown>): DealMetadata {
  return {
    id: identifier(row),
    title: required(row, 'title'),
    contactId: text(row, 'contact'),
    stageId: text(row, 'stage'),
    currency: text(row, 'currency').toUpperCase(),
    valueMinor: dealAmount(row.value === undefined ? 0 : row.value),
    status: providerInteger(row.status === undefined ? 0 : row.status, 0, 2),
  };
}

const mailboxSpecials = new Set('()<>[]:;@\\,"');

function emailAtom(part: string): boolean {
  if (!part || part.startsWith('.') || part.endsWith('.') || part.includes('..')) return false;
  return [...part].every(
    (ch) => ch.charCodeAt(0) >= 33 && ch.charCodeAt(0) !== 127 && !mailboxSpecials.has(ch),
  );
}

function validCustomerEmail(email: string): boolean {
  if (typeof email !== 'string' || email.trim() !== email) return false;
  const parts = email.split('@');
  if (parts.length !== 2 || !emailAtom(parts[0]!)) return false;
  const domain = parts[1]!;
  if (domain.startsWith('[') && domain.endsWith(']')) {
    const literal = domain.slice(1, -1);
    return !literal.includes('%') && isIP(literal) !== 0;
  }
  return emailAtom(domain);
}

function customerEmail(row: Record<string, unknown>): string {
  const email = text(row, 'email');
  if (!validCustomerEmail(email)) throw new TypeError('invalid buyer email');
  return email;
}

function commerceFilters(input: {
  connectionId?: string;
  externalId?: string;
  email?: string;
}): Record<string, string> | undefined {
  const { connectionId = '', externalId = '', email = '' } = input;
  if (
    (connectionId && !isNumericId(connectionId)) ||
    !validConnectionFilter(externalId) ||
    (email && !validCustomerEmail(email))
  )
    return undefined;
  const filters: Record<string, string> = {};
  if (connectionId) filters['filters[connectionid]'] = connectionId;
  if (externalId) filters['filters[externalid]'] = externalId;
  if (email) filters['filters[email]'] = email;
  return filters;
}

function customer(row: Record<string, unknown>): EcommerceCustomerMetadata {
  return {
    id: identifier(row),
    connectionId: identifier(row, 'connectionid'),
    externalId: required(row, 'externalid'),
    email: customerEmail(row),
  };
}

function ecommerceOrder(row: Record<string, unknown>): EcommerceOrderMetadata {
  const currency = text(row, 'currency');
  if (Buffer.byteLength(currency, 'utf8') !== 3) throw new TypeError('invalid currency');
  return {
    id: identifier(row),
    connectionId: identifier(row, 'connectionid'),
    externalId: required(row, 'externalid'),
    customerId: identifier(row, 'customerid'),
    email: customerEmail(row),
    currency,
    totalMinor: providerInteger(row.totalprice),
    state: providerInteger(row.state, 0, 9),
  };
}

function orderProduct(row: Record<string, unknown>): EcommerceOrderProductMetadata {
  return {
    id: identifier(row),
    orderId: identifier(row, 'orderid'),
    externalId: required(row, 'externalid'),
    name: required(row, 'name'),
    priceMinor: providerInteger(row.price),
    quantity: providerInteger(row.quantity, 0),
  };
}

/** Read listDeals metadata through the bound ActiveCampaign connection. */
export class ListDealsOperation implements Query<ListDealsInput, DealsPage> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition {
    return ListDealsDefinition;
  }
  /** Validate the selection and project the provider response. */
  async invoke(call: Call, input: ListDealsInput): Promise<QueryAttempt<DealsPage>> {
    return listMetadata(
      this.client,
      call,
      'listDeals',
      'deals',
      input,
      deal,
      (deals, offset, limit, total) => ({ deals, offset, limit, total }),
      { decode: parseDeals, pageTotal: dealTotal },
    );
  }
}

/** Read getDeal metadata through the bound ActiveCampaign connection. */
export class GetDealOperation implements Query<GetDealInput, DealMetadata> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition {
    return GetDealDefinition;
  }
  /** Validate the selection and project the provider response. */
  async invoke(call: Call, input: GetDealInput): Promise<QueryAttempt<DealMetadata>> {
    return getMetadata(
      this.client,
      call,
      'getDeal',
      'deals',
      input.dealId,
      'deal',
      deal,
      { id: '', title: '', contactId: '', stageId: '', currency: '', valueMinor: 0, status: 0 },
      parseDeals,
    );
  }
}

/** Read listEcommerceCustomers metadata through the bound ActiveCampaign connection. */
export class ListEcommerceCustomersOperation implements Query<
  ListEcommerceCustomersInput,
  EcommerceCustomersPage
> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition {
    return ListEcommerceCustomersDefinition;
  }
  /** Validate the selection and project the provider response. */
  async invoke(
    call: Call,
    input: ListEcommerceCustomersInput,
  ): Promise<QueryAttempt<EcommerceCustomersPage>> {
    const filters = commerceFilters(input);
    if (!filters)
      return terminal(
        'listEcommerceCustomers',
        'defect',
        'VALIDATION',
        'invalid connection, external ID or buyer email',
        { customers: [], total: 0 },
      );
    return listMetadata(
      this.client,
      call,
      'listEcommerceCustomers',
      'ecomCustomers',
      input,
      customer,
      (customers, _offset, _limit, total) => ({ customers, total }),
      { filters, providerPagination: true },
    );
  }
}

/** Read getEcommerceCustomer metadata through the bound ActiveCampaign connection. */
export class GetEcommerceCustomerOperation implements Query<
  GetEcommerceCustomerInput,
  EcommerceCustomerMetadata
> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition {
    return GetEcommerceCustomerDefinition;
  }
  /** Validate the selection and project the provider response. */
  async invoke(
    call: Call,
    input: GetEcommerceCustomerInput,
  ): Promise<QueryAttempt<EcommerceCustomerMetadata>> {
    return getMetadata(
      this.client,
      call,
      'getEcommerceCustomer',
      'ecomCustomers',
      input.customerId,
      'ecomCustomer',
      customer,
      { id: '', connectionId: '', externalId: '', email: '' },
    );
  }
}

/** Read listEcommerceOrders metadata through the bound ActiveCampaign connection. */
export class ListEcommerceOrdersOperation implements Query<ListEcommerceOrdersInput, EcommerceOrdersPage> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition {
    return ListEcommerceOrdersDefinition;
  }
  /** Validate the selection and project the provider response. */
  async invoke(call: Call, input: ListEcommerceOrdersInput): Promise<QueryAttempt<EcommerceOrdersPage>> {
    const filters = commerceFilters(input);
    if (!filters)
      return terminal(
        'listEcommerceOrders',
        'defect',
        'VALIDATION',
        'invalid connection, external ID or buyer email',
        { orders: [], total: 0 },
      );
    return listMetadata(
      this.client,
      call,
      'listEcommerceOrders',
      'ecomOrders',
      input,
      ecommerceOrder,
      (orders, _offset, _limit, total) => ({ orders, total }),
      { filters, providerPagination: true, decode: parseOrders },
    );
  }
}

/** Read getEcommerceOrder metadata through the bound ActiveCampaign connection. */
export class GetEcommerceOrderOperation implements Query<GetEcommerceOrderInput, EcommerceOrderMetadata> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition {
    return GetEcommerceOrderDefinition;
  }
  /** Validate the selection and project the provider response. */
  async invoke(call: Call, input: GetEcommerceOrderInput): Promise<QueryAttempt<EcommerceOrderMetadata>> {
    return getMetadata(
      this.client,
      call,
      'getEcommerceOrder',
      'ecomOrders',
      input.orderId,
      'ecomOrder',
      ecommerceOrder,
      {
        id: '',
        connectionId: '',
        externalId: '',
        customerId: '',
        email: '',
        currency: '',
        totalMinor: 0,
        state: 0,
      },
      parseOrders,
    );
  }
}

/** Read listEcommerceOrderProducts metadata through the bound ActiveCampaign connection. */
export class ListEcommerceOrderProductsOperation implements Query<
  ListEcommerceOrderProductsInput,
  EcommerceOrderProductsPage
> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition {
    return ListEcommerceOrderProductsDefinition;
  }
  /** Validate the selection and project the provider response. */
  async invoke(
    call: Call,
    input: ListEcommerceOrderProductsInput,
  ): Promise<QueryAttempt<EcommerceOrderProductsPage>> {
    return listMetadata(
      this.client,
      call,
      'listEcommerceOrderProducts',
      'ecomOrderProducts',
      input,
      orderProduct,
      (products, _offset, _limit, total) => ({ products, total }),
      { providerPagination: true, decode: parseProducts, pageTotal: productTotal },
    );
  }
}

/** Read getEcommerceOrderProduct metadata through the bound ActiveCampaign connection. */
export class GetEcommerceOrderProductOperation implements Query<
  GetEcommerceOrderProductInput,
  EcommerceOrderProductMetadata
> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition {
    return GetEcommerceOrderProductDefinition;
  }
  /** Validate the selection and project the provider response. */
  async invoke(
    call: Call,
    input: GetEcommerceOrderProductInput,
  ): Promise<QueryAttempt<EcommerceOrderProductMetadata>> {
    return getMetadata(
      this.client,
      call,
      'getEcommerceOrderProduct',
      'ecomOrderProducts',
      input.productId,
      'ecomOrderProduct',
      orderProduct,
      { id: '', orderId: '', externalId: '', name: '', priceMinor: 0, quantity: 0 },
      parseProducts,
    );
  }
}

/** Read listProductsForEcommerceOrder metadata through the bound ActiveCampaign connection. */
export class ListProductsForEcommerceOrderOperation implements Query<
  ListProductsForEcommerceOrderInput,
  EcommerceOrderProductsPage
> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition {
    return ListProductsForEcommerceOrderDefinition;
  }
  /** Validate the selection and project the provider response. */
  async invoke(
    call: Call,
    input: ListProductsForEcommerceOrderInput,
  ): Promise<QueryAttempt<EcommerceOrderProductsPage>> {
    if (!isNumericId(input.orderId))
      return terminal('listProductsForEcommerceOrder', 'defect', 'VALIDATION', 'invalid order ID', {
        products: [],
        total: 0,
      });
    return listMetadata(
      this.client,
      call,
      'listProductsForEcommerceOrder',
      'ecomOrderProducts',
      input,
      orderProduct,
      (products, _offset, _limit, total) => ({ products, total }),
      { providerPagination: true, decode: parseProducts, pageTotal: productTotal, orderId: input.orderId },
    );
  }
}

function isDefiniteRefusal(status: number, body: Uint8Array): boolean {
  if (![400, 401, 403, 404, 411, 413, 414, 415, 422].includes(status)) return false;
  try {
    const document = JSON.parse(new TextDecoder('utf-8', { ignoreBOM: true }).decode(body));
    return (
      Array.isArray(document?.errors) &&
      document.errors.length > 0 &&
      ![
        'account',
        'accountContact',
        'connection',
        'contact',
        'deal',
        'ecomCustomer',
        'note',
        'contactList',
        'tag',
      ].some((key) => Object.hasOwn(document, key))
    );
  } catch {
    return false;
  }
}

/** Delete one account by numeric provider ID. */
export class DeleteAccountOperation implements Mutation<DeleteAccountInput, AccountDeletion> {
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated deleteAccount contract. */
  definition(): MutationDefinition {
    return DeleteAccountDefinition;
  }
  /** Use the stable Dex Call ID to correlate deletion attempts. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Delete the selected account or confirm its absence. */
  invoke(call: Call, input: DeleteAccountInput): Promise<MutationAttempt<AccountDeletion>> {
    return this.client.deleteResource(
      call,
      'deleteAccount',
      'accounts',
      input.accountId,
      'account',
      { accountId: input.accountId, deleted: true },
      { accountId: '', deleted: false },
    );
  }
}

/** Delete one link by numeric provider ID. */
export class DeleteAccountContactOperation implements Mutation<
  DeleteAccountContactInput,
  AccountContactDeletion
> {
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated deleteAccountContact contract. */
  definition(): MutationDefinition {
    return DeleteAccountContactDefinition;
  }
  /** Use the stable Dex Call ID to correlate deletion attempts. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Delete the selected link or confirm its absence. */
  invoke(call: Call, input: DeleteAccountContactInput): Promise<MutationAttempt<AccountContactDeletion>> {
    return this.client.deleteResource(
      call,
      'deleteAccountContact',
      'accountContacts',
      input.associationId,
      'link',
      { associationId: input.associationId, deleted: true },
      { associationId: '', deleted: false },
    );
  }
}

/** Delete one connection by numeric provider ID. */
export class DeleteConnectionOperation implements Mutation<DeleteConnectionInput, ConnectionDeletion> {
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated deleteConnection contract. */
  definition(): MutationDefinition {
    return DeleteConnectionDefinition;
  }
  /** Use the stable Dex Call ID to correlate deletion attempts. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Delete the selected connection or confirm its absence. */
  invoke(call: Call, input: DeleteConnectionInput): Promise<MutationAttempt<ConnectionDeletion>> {
    return this.client.deleteResource(
      call,
      'deleteConnection',
      'connections',
      input.connectionId,
      'connection',
      { connectionId: input.connectionId, deleted: true },
      { connectionId: '', deleted: false },
    );
  }
}

/** Delete one deal by numeric provider ID. */
export class DeleteDealOperation implements Mutation<DeleteDealInput, DealDeletion> {
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated deleteDeal contract. */
  definition(): MutationDefinition {
    return DeleteDealDefinition;
  }
  /** Use the stable Dex Call ID to correlate deletion attempts. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Delete the selected deal or confirm its absence. */
  invoke(call: Call, input: DeleteDealInput): Promise<MutationAttempt<DealDeletion>> {
    return this.client.deleteResource(
      call,
      'deleteDeal',
      'deals',
      input.dealId,
      'deal',
      { dealId: input.dealId, deleted: true },
      { dealId: '', deleted: false },
    );
  }
}

/** Delete one customer by numeric provider ID. */
export class DeleteEcommerceCustomerOperation implements Mutation<
  DeleteEcommerceCustomerInput,
  EcommerceCustomerDeletion
> {
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated deleteEcommerceCustomer contract. */
  definition(): MutationDefinition {
    return DeleteEcommerceCustomerDefinition;
  }
  /** Use the stable Dex Call ID to correlate deletion attempts. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Delete the selected customer or confirm its absence. */
  invoke(
    call: Call,
    input: DeleteEcommerceCustomerInput,
  ): Promise<MutationAttempt<EcommerceCustomerDeletion>> {
    return this.client.deleteResource(
      call,
      'deleteEcommerceCustomer',
      'ecomCustomers',
      input.customerId,
      'customer',
      { customerId: input.customerId, deleted: true },
      { customerId: '', deleted: false },
    );
  }
}

/** Delete one tag by numeric provider ID. */
export class DeleteTagOperation implements Mutation<DeleteTagInput, TagDeletion> {
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated deleteTag contract. */
  definition(): MutationDefinition {
    return DeleteTagDefinition;
  }
  /** Use the stable Dex Call ID to correlate deletion attempts. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Delete the selected tag or confirm its absence. */
  invoke(call: Call, input: DeleteTagInput): Promise<MutationAttempt<TagDeletion>> {
    return this.client.deleteResource(
      call,
      'deleteTag',
      'tags',
      input.tagId,
      'tag',
      { tagId: input.tagId, deleted: true },
      { tagId: '', deleted: false },
    );
  }
}

function writeContact(row: Record<string, unknown>): ContactMetadata {
  return {
    id: identifier(row),
    email: text(row, 'email'),
    firstName: text(row, 'firstName'),
    lastName: text(row, 'lastName'),
  };
}

function validAccountUrl(value: string): boolean {
  if (!value) return true;
  if (
    [...value].some((ch) => ch.charCodeAt(0) < 32 || ch.charCodeAt(0) === 127) ||
    /%(?![0-9a-fA-F]{2})/u.test(value)
  )
    return false;
  const parts = /^https:\/\/([^/?#]+)(?:\/[^?#]*)?(?:\?)?(?:#)?$/iu.exec(value);
  return !!parts && !/[ @<>^|\\{}]/u.test(parts[1]!) && /^(?:\[[^\]]+\]|[^:]+)(?::[0-9]*)?$/u.test(parts[1]!);
}

function validUpdateLabel(value: string): boolean {
  return /\P{White_Space}/u.test(value) && Buffer.byteLength(value) <= 250 && !/[\r\n]/u.test(value);
}

/** Replace selected account fields by provider ID. */
export class UpdateAccountOperation implements Mutation<UpdateAccountInput, AccountMetadata> {
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated updateAccount contract. */
  definition(): MutationDefinition {
    return UpdateAccountDefinition;
  }
  /** Use the stable Dex Call ID across attempts. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Apply the supplied fields and return the confirmed account. */
  async invoke(call: Call, input: UpdateAccountInput): Promise<MutationAttempt<AccountMetadata>> {
    const empty: AccountMetadata = { id: '', name: '', accountUrl: '' };
    if (
      !isNumericId(input.accountId) ||
      (input.name === undefined && input.accountUrl === undefined) ||
      (input.name !== undefined && !validUpdateLabel(input.name)) ||
      (input.accountUrl !== undefined && !validAccountUrl(input.accountUrl))
    )
      return newMutationBranch(
        'defect',
        empty,
        {},
        failure('updateAccount', 'VALIDATION', 'invalid account replacement fields'),
      );
    return this.client.writeResource(
      call,
      'updateAccount',
      'PUT',
      '/accounts/' + input.accountId,
      'account',
      { name: input.name, accountUrl: input.accountUrl },
      account,
      empty,
      input.accountId,
    );
  }
}

/** Replace selected accountContact fields by provider ID. */
export class UpdateAccountContactOperation implements Mutation<
  UpdateAccountContactInput,
  AccountContactAssociation
> {
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated updateAccountContact contract. */
  definition(): MutationDefinition {
    return UpdateAccountContactDefinition;
  }
  /** Use the stable Dex Call ID across attempts. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Apply the supplied fields and return the confirmed accountContact. */
  async invoke(
    call: Call,
    input: UpdateAccountContactInput,
  ): Promise<MutationAttempt<AccountContactAssociation>> {
    const empty: AccountContactAssociation = { id: '', accountId: '', contactId: '', jobTitle: '' };
    if (
      !isNumericId(input.associationId) ||
      (input.accountId === undefined && input.jobTitle === undefined) ||
      (input.accountId !== undefined && !isNumericId(input.accountId)) ||
      (input.jobTitle !== undefined &&
        !(Buffer.byteLength(input.jobTitle) <= 250 && !/[\r\n]/u.test(input.jobTitle)))
    )
      return newMutationBranch(
        'defect',
        empty,
        {},
        failure('updateAccountContact', 'VALIDATION', 'invalid accountContact replacement fields'),
      );
    return this.client.writeResource(
      call,
      'updateAccountContact',
      'PUT',
      '/accountContacts/' + input.associationId,
      'accountContact',
      { account: input.accountId, jobTitle: input.jobTitle },
      accountContact,
      empty,
      input.associationId,
    );
  }
}

/** Replace selected connection fields by provider ID. */
export class UpdateConnectionOperation implements Mutation<UpdateConnectionInput, ConnectionMetadata> {
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated updateConnection contract. */
  definition(): MutationDefinition {
    return UpdateConnectionDefinition;
  }
  /** Use the stable Dex Call ID across attempts. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Apply the supplied fields and return the confirmed connection. */
  async invoke(call: Call, input: UpdateConnectionInput): Promise<MutationAttempt<ConnectionMetadata>> {
    const empty: ConnectionMetadata = { id: '', service: '', externalId: '', name: '', listId: '' };
    if (
      !isNumericId(input.connectionId) ||
      (input.service === undefined &&
        input.externalId === undefined &&
        input.name === undefined &&
        input.listId === undefined) ||
      (input.service !== undefined && !validUpdateLabel(input.service)) ||
      (input.externalId !== undefined && !validUpdateLabel(input.externalId)) ||
      (input.name !== undefined && !validUpdateLabel(input.name)) ||
      (input.listId !== undefined && !isNumericId(input.listId))
    )
      return newMutationBranch(
        'defect',
        empty,
        {},
        failure('updateConnection', 'VALIDATION', 'invalid connection replacement fields'),
      );
    return this.client.writeResource(
      call,
      'updateConnection',
      'PUT',
      '/connections/' + input.connectionId,
      'connection',
      { service: input.service, externalid: input.externalId, name: input.name, listId: input.listId },
      commerceConnection,
      empty,
      input.connectionId,
    );
  }
}

/** Replace selected contact fields by provider ID. */
export class UpdateContactOperation implements Mutation<UpdateContactInput, ContactMetadata> {
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated updateContact contract. */
  definition(): MutationDefinition {
    return UpdateContactDefinition;
  }
  /** Use the stable Dex Call ID across attempts. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Apply the supplied fields and return the confirmed contact. */
  async invoke(call: Call, input: UpdateContactInput): Promise<MutationAttempt<ContactMetadata>> {
    const empty: ContactMetadata = { id: '', email: '', firstName: '', lastName: '' };
    if (
      !isNumericId(input.contactId) ||
      (input.email === undefined && input.firstName === undefined && input.lastName === undefined) ||
      (input.email !== undefined && !validCustomerEmail(input.email))
    )
      return newMutationBranch(
        'defect',
        empty,
        {},
        failure('updateContact', 'VALIDATION', 'invalid contact replacement fields'),
      );
    return this.client.writeResource(
      call,
      'updateContact',
      'PUT',
      '/contacts/' + input.contactId,
      'contact',
      { email: input.email, firstName: input.firstName, lastName: input.lastName },
      writeContact,
      empty,
    );
  }
}

/** Upsert a contact by email. */
export class SyncContactOperation implements Mutation<SyncContactInput, ContactMetadata> {
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated syncContact contract. */
  definition(): MutationDefinition {
    return SyncContactDefinition;
  }
  /** Use the stable Dex Call ID across attempts. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Apply the supplied fields and return the confirmed contact. */
  async invoke(call: Call, input: SyncContactInput): Promise<MutationAttempt<ContactMetadata>> {
    const empty: ContactMetadata = { id: '', email: '', firstName: '', lastName: '' };
    if (!validCustomerEmail(input.email))
      return newMutationBranch(
        'defect',
        empty,
        {},
        failure('syncContact', 'VALIDATION', 'invalid contact replacement fields'),
      );
    return this.client.writeResource(
      call,
      'syncContact',
      'POST',
      '/contact/sync',
      'contact',
      { email: input.email, firstName: input.firstName, lastName: input.lastName },
      writeContact,
      empty,
    );
  }
}

/** Replace selected deal fields by provider ID. */
export class UpdateDealOperation implements Mutation<UpdateDealInput, DealMetadata> {
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated updateDeal contract. */
  definition(): MutationDefinition {
    return UpdateDealDefinition;
  }
  /** Use the stable Dex Call ID across attempts. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Apply the supplied fields and return the confirmed deal. */
  async invoke(call: Call, input: UpdateDealInput): Promise<MutationAttempt<DealMetadata>> {
    const empty: DealMetadata = {
      id: '',
      title: '',
      contactId: '',
      stageId: '',
      valueMinor: 0,
      currency: '',
      status: 0,
    };
    if (
      !isNumericId(input.dealId) ||
      (input.title === undefined &&
        input.stageId === undefined &&
        input.valueMinor === undefined &&
        input.currency === undefined &&
        input.status === undefined) ||
      (input.title !== undefined && !(input.title.trim() && Buffer.byteLength(input.title) <= 250)) ||
      (input.stageId !== undefined && !isNumericId(input.stageId)) ||
      (input.valueMinor !== undefined && !nonnegativeDealAmount(input.valueMinor)) ||
      (input.currency !== undefined &&
        !(/^[A-Z]{3}$/u.test(input.currency) && input.currency.length === 3)) ||
      (input.status !== undefined && !(isNonnegativeInteger(input.status) && input.status <= 2))
    )
      return newMutationBranch(
        'defect',
        empty,
        {},
        failure('updateDeal', 'VALIDATION', 'invalid deal replacement fields'),
      );
    return this.client.writeResource(
      call,
      'updateDeal',
      'PUT',
      '/deals/' + input.dealId,
      'deal',
      {
        title: input.title,
        stage: input.stageId,
        value: input.valueMinor,
        currency: input.currency?.toLowerCase(),
        status: input.status,
      },
      deal,
      empty,
    );
  }
}

/** Replace selected note fields by provider ID. */
export class UpdateDealNoteOperation implements Mutation<UpdateDealNoteInput, DealNoteMetadata> {
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated updateDealNote contract. */
  definition(): MutationDefinition {
    return UpdateDealNoteDefinition;
  }
  /** Use the stable Dex Call ID across attempts. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Apply the supplied fields and return the confirmed note. */
  async invoke(call: Call, input: UpdateDealNoteInput): Promise<MutationAttempt<DealNoteMetadata>> {
    const empty: DealNoteMetadata = { id: '', dealId: '', text: '' };
    if (
      !isNumericId(input.dealId) ||
      !isNumericId(input.noteId) ||
      !(input.text.trim() && Buffer.byteLength(input.text) <= 100000)
    )
      return newMutationBranch(
        'defect',
        empty,
        {},
        failure('updateDealNote', 'VALIDATION', 'invalid note replacement fields'),
      );
    return this.client.writeResource(
      call,
      'updateDealNote',
      'PUT',
      '/deals/' + input.dealId + '/notes/' + input.noteId,
      'note',
      { note: input.text },
      (row) => dealNote(row, input.dealId),
      empty,
    );
  }
}

/** Replace selected ecomCustomer fields by provider ID. */
export class UpdateEcommerceCustomerOperation implements Mutation<
  UpdateEcommerceCustomerInput,
  EcommerceCustomerMetadata
> {
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated updateEcommerceCustomer contract. */
  definition(): MutationDefinition {
    return UpdateEcommerceCustomerDefinition;
  }
  /** Use the stable Dex Call ID across attempts. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Apply the supplied fields and return the confirmed ecomCustomer. */
  async invoke(
    call: Call,
    input: UpdateEcommerceCustomerInput,
  ): Promise<MutationAttempt<EcommerceCustomerMetadata>> {
    const empty: EcommerceCustomerMetadata = { id: '', connectionId: '', externalId: '', email: '' };
    if (
      !isNumericId(input.customerId) ||
      (input.externalId === undefined && input.email === undefined) ||
      (input.externalId !== undefined && !validUpdateLabel(input.externalId)) ||
      (input.email !== undefined && !validCustomerEmail(input.email))
    )
      return newMutationBranch(
        'defect',
        empty,
        {},
        failure('updateEcommerceCustomer', 'VALIDATION', 'invalid ecomCustomer replacement fields'),
      );
    return this.client.writeResource(
      call,
      'updateEcommerceCustomer',
      'PUT',
      '/ecomCustomers/' + input.customerId,
      'ecomCustomer',
      { externalid: input.externalId, email: input.email },
      customer,
      empty,
      input.customerId,
    );
  }
}

/** Replace selected tag fields by provider ID. */
export class UpdateTagOperation implements Mutation<UpdateTagInput, TagMetadata> {
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated updateTag contract. */
  definition(): MutationDefinition {
    return UpdateTagDefinition;
  }
  /** Use the stable Dex Call ID across attempts. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Apply the supplied fields and return the confirmed tag. */
  async invoke(call: Call, input: UpdateTagInput): Promise<MutationAttempt<TagMetadata>> {
    const empty: TagMetadata = { id: '', name: '', description: '', tagType: '' };
    if (
      !isNumericId(input.tagId) ||
      !(input.name.length > 0 && input.name.length <= 250 && !/[,\r\n<>\ufffd\ud800-\udfff]/.test(input.name))
    )
      return newMutationBranch(
        'defect',
        empty,
        {},
        failure('updateTag', 'VALIDATION', 'invalid tag replacement fields'),
      );
    return this.client.writeResource(
      call,
      'updateTag',
      'PUT',
      '/tags/' + input.tagId,
      'tag',
      { tag: input.name, description: input.description, tagType: 'contact' },
      tag,
      empty,
    );
  }
}

function membershipReceipt(call: Call, identifier: string) {
  return {
    callId: call.id,
    idempotencyKey: call.idempotencyKey,
    provider: 'activecampaign',
    providerObjectId: identifier,
    observedAt: new Date().toISOString(),
  };
}

/** Apply an existing tag to a contact. */
export class ApplyTagToContactOperation implements Mutation<ApplyTagToContactInput, ContactTagAssociation> {
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated applyTagToContact contract. */
  definition(): MutationDefinition {
    return ApplyTagToContactDefinition;
  }
  /** Correlate attempts using the Dex Call ID. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Apply an existing tag to a contact. */
  async invoke(call: Call, input: ApplyTagToContactInput): Promise<MutationAttempt<ContactTagAssociation>> {
    return this.client.changeTag(
      call,
      'applyTagToContact',
      input,
      { associationId: '', contactId: '', tagId: '' },
      'POST',
      [201],
      (body) => {
        const rows = record(parseJSON(body)).contacttags;
        if (!Array.isArray(rows) || rows.length !== 1) throw new Error('expected one tag');
        const value = contactTag(record(rows[0]), input.contactId);
        if (value.tagId !== input.tagId) throw new Error('unexpected tag');
        return [value, value.associationId];
      },
      'applied',
    );
  }
}

/** Remove a tag association or confirm its absence. */
export class RemoveTagFromContactOperation
  implements Mutation<RemoveTagFromContactInput, ContactTagRemoval>
{
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated removeTagFromContact contract. */
  definition(): MutationDefinition {
    return RemoveTagFromContactDefinition;
  }
  /** Correlate attempts using the Dex Call ID. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Remove a tag association or confirm its absence. */
  async invoke(call: Call, input: RemoveTagFromContactInput): Promise<MutationAttempt<ContactTagRemoval>> {
    return this.client.changeTag<ContactTagRemoval>(
      call,
      'removeTagFromContact',
      input,
      { contactId: '', tagId: '', removed: false },
      'DELETE',
      [200, 204, 404],
      (body, status) => {
        if (status === 200 && body.length)
          JSON.parse(new TextDecoder('utf-8', { ignoreBOM: true }).decode(body));
        return [
          { contactId: input.contactId, tagId: input.tagId, removed: true },
          input.contactId + ':' + input.tagId,
        ];
      },
      'removed',
    );
  }
}

/** Subscribe a contact after checking its current list membership. */
export class SubscribeContactToListOperation
  implements Mutation<SetContactListMembershipInput, ContactListMembership>
{
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated subscribeContactToList contract. */
  definition(): MutationDefinition {
    return SubscribeContactToListDefinition;
  }
  /** Correlate attempts using the Dex Call ID. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Subscribe a contact after checking its current list membership. */
  async invoke(
    call: Call,
    input: SetContactListMembershipInput,
  ): Promise<MutationAttempt<ContactListMembership>> {
    return this.client.changeMembership(call, this.definition(), input, 'subscribed', 1);
  }
}

/** Unsubscribe a contact after checking its current list membership. */
export class UnsubscribeContactFromListOperation
  implements Mutation<SetContactListMembershipInput, ContactListMembership>
{
  /** Bind the authenticated provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated unsubscribeContactFromList contract. */
  definition(): MutationDefinition {
    return UnsubscribeContactFromListDefinition;
  }
  /** Correlate attempts using the Dex Call ID. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Unsubscribe a contact after checking its current list membership. */
  async invoke(
    call: Call,
    input: SetContactListMembershipInput,
  ): Promise<MutationAttempt<ContactListMembership>> {
    return this.client.changeMembership(call, this.definition(), input, 'unsubscribed', 2);
  }
}

interface CreateRequest<O> {
  valid: boolean;
  field: string;
  path: string;
  readPath?: string;
  fields: Record<string, unknown>;
  empty: O;
  project: (row: Record<string, unknown>) => O;
  matches: (value: O) => boolean;
  confirms?: (value: O) => boolean;
}

/** Create a provider record with a bounded number of possible sends. */
export class CreateAccountOperation implements Mutation<CreateAccountInput, AccountMetadata> {
  /** Bind the account-scoped provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated create contract. */
  definition(): MutationDefinition {
    return CreateAccountDefinition;
  }
  /** Correlate possible sends locally with the stable Dex Call ID. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Dispatch the creation or recover the previously observed provider record. */
  async invoke(call: Call, input: CreateAccountInput): Promise<MutationAttempt<AccountMetadata>> {
    return this.client.createResource<AccountMetadata>(call, this.definition(), {
      valid: validUpdateLabel(input.name) && validAccountUrl(input.accountUrl ?? ''),
      path: '/accounts',
      field: 'account',
      fields: { name: input.name, accountUrl: input.accountUrl ?? '' },
      empty: { id: '', name: '', accountUrl: '' },
      project: account,
      matches: (v) => v.name === input.name && v.accountUrl === (input.accountUrl ?? ''),
    });
  }
}

/** Create a provider record with a bounded number of possible sends. */
export class CreateAccountContactOperation
  implements Mutation<CreateAccountContactInput, AccountContactAssociation>
{
  /** Bind the account-scoped provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated create contract. */
  definition(): MutationDefinition {
    return CreateAccountContactDefinition;
  }
  /** Correlate possible sends locally with the stable Dex Call ID. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Dispatch the creation or recover the previously observed provider record. */
  async invoke(
    call: Call,
    input: CreateAccountContactInput,
  ): Promise<MutationAttempt<AccountContactAssociation>> {
    return this.client.createResource<AccountContactAssociation>(call, this.definition(), {
      valid:
        isNumericId(input.accountId) &&
        isNumericId(input.contactId) &&
        Buffer.byteLength(input.jobTitle ?? '') <= 250 &&
        !/[\r\n]/.test(input.jobTitle ?? ''),
      path: '/accountContacts',
      field: 'accountContact',
      fields: { account: input.accountId, contact: input.contactId, jobTitle: input.jobTitle ?? '' },
      empty: { id: '', accountId: '', contactId: '', jobTitle: '' },
      project: accountContact,
      matches: (v) =>
        v.accountId === input.accountId &&
        v.contactId === input.contactId &&
        v.jobTitle === (input.jobTitle ?? ''),
    });
  }
}

/** Create a provider record with a bounded number of possible sends. */
export class CreateConnectionOperation implements Mutation<CreateConnectionInput, ConnectionMetadata> {
  /** Bind the account-scoped provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated create contract. */
  definition(): MutationDefinition {
    return CreateConnectionDefinition;
  }
  /** Correlate possible sends locally with the stable Dex Call ID. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Dispatch the creation or recover the previously observed provider record. */
  async invoke(call: Call, input: CreateConnectionInput): Promise<MutationAttempt<ConnectionMetadata>> {
    return this.client.createResource<ConnectionMetadata>(call, this.definition(), {
      valid:
        validUpdateLabel(input.service) &&
        validUpdateLabel(input.externalId) &&
        validUpdateLabel(input.name) &&
        (!input.listId || isNumericId(input.listId)),
      path: '/connections',
      field: 'connection',
      fields: {
        service: input.service,
        externalid: input.externalId,
        name: input.name,
        ...(input.listId && { listId: input.listId }),
      },
      empty: { id: '', service: '', externalId: '', name: '', listId: '' },
      project: commerceConnection,
      matches: (v) =>
        v.service === input.service &&
        v.externalId === input.externalId &&
        v.name === input.name &&
        (!input.listId || v.listId === input.listId),
    });
  }
}

/** Create a provider record with a bounded number of possible sends. */
export class CreateDealOperation implements Mutation<CreateDealInput, DealMetadata> {
  /** Bind the account-scoped provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated create contract. */
  definition(): MutationDefinition {
    return CreateDealDefinition;
  }
  /** Correlate possible sends locally with the stable Dex Call ID. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Dispatch the creation or recover the previously observed provider record. */
  async invoke(call: Call, input: CreateDealInput): Promise<MutationAttempt<DealMetadata>> {
    return this.client.createResource<DealMetadata>(call, this.definition(), {
      valid:
        !!input.title.trim() &&
        Buffer.byteLength(input.title) <= 250 &&
        [input.contactId, input.pipelineId, input.stageId].every(isNumericId) &&
        nonnegativeDealAmount(input.valueMinor) &&
        /^[A-Z]{3}$/.test(input.currency) &&
        input.currency.length === 3,
      path: '/deals',
      field: 'deal',
      fields: {
        title: input.title,
        contact: input.contactId,
        group: input.pipelineId,
        stage: input.stageId,
        value: input.valueMinor,
        currency: input.currency.toLowerCase(),
        status: 0,
      },
      empty: { id: '', title: '', contactId: '', stageId: '', valueMinor: 0, currency: '', status: 0 },
      project: deal,
      matches: (v) =>
        v.title === input.title &&
        v.contactId === input.contactId &&
        v.stageId === input.stageId &&
        JSON.stringify(v.valueMinor) === JSON.stringify(input.valueMinor) &&
        v.currency.toLowerCase() === input.currency.toLowerCase() &&
        v.status === 0,
      confirms: () => true,
    });
  }
}

/** Create a provider record with a bounded number of possible sends. */
export class CreateDealNoteOperation implements Mutation<CreateDealNoteInput, DealNoteMetadata> {
  /** Bind the account-scoped provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated create contract. */
  definition(): MutationDefinition {
    return CreateDealNoteDefinition;
  }
  /** Correlate possible sends locally with the stable Dex Call ID. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Dispatch the creation or recover the previously observed provider record. */
  async invoke(call: Call, input: CreateDealNoteInput): Promise<MutationAttempt<DealNoteMetadata>> {
    return this.client.createResource<DealNoteMetadata>(call, this.definition(), {
      valid: isNumericId(input.dealId) && !!input.text.trim() && Buffer.byteLength(input.text) <= 100000,
      path: `/deals/${input.dealId}/notes`,
      field: 'note',
      fields: { note: input.text },
      empty: { id: '', dealId: '', text: '' },
      project: dealNote,
      matches: (v) => v.dealId === input.dealId && v.text === input.text,
      readPath: '/notes',
      confirms: (v) => v.dealId === input.dealId,
    });
  }
}

/** Create a provider record with a bounded number of possible sends. */
export class CreateEcommerceCustomerOperation
  implements Mutation<CreateEcommerceCustomerInput, EcommerceCustomerMetadata>
{
  /** Bind the account-scoped provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated create contract. */
  definition(): MutationDefinition {
    return CreateEcommerceCustomerDefinition;
  }
  /** Correlate possible sends locally with the stable Dex Call ID. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Dispatch the creation or recover the previously observed provider record. */
  async invoke(
    call: Call,
    input: CreateEcommerceCustomerInput,
  ): Promise<MutationAttempt<EcommerceCustomerMetadata>> {
    return this.client.createResource<EcommerceCustomerMetadata>(call, this.definition(), {
      valid:
        isNumericId(input.connectionId) &&
        validUpdateLabel(input.externalId) &&
        validCustomerEmail(input.email),
      path: '/ecomCustomers',
      field: 'ecomCustomer',
      fields: { connectionid: input.connectionId, externalid: input.externalId, email: input.email },
      empty: { id: '', connectionId: '', externalId: '', email: '' },
      project: customer,
      matches: (v) =>
        v.connectionId === input.connectionId &&
        v.externalId === input.externalId &&
        v.email === input.email,
    });
  }
}

/** Create a provider record with a bounded number of possible sends. */
export class CreateTagOperation implements Mutation<CreateTagInput, TagMetadata> {
  /** Bind the account-scoped provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated create contract. */
  definition(): MutationDefinition {
    return CreateTagDefinition;
  }
  /** Correlate possible sends locally with the stable Dex Call ID. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Dispatch the creation or recover the previously observed provider record. */
  async invoke(call: Call, input: CreateTagInput): Promise<MutationAttempt<TagMetadata>> {
    return this.client.createResource<TagMetadata>(call, this.definition(), {
      valid:
        input.name.length > 0 &&
        [...input.name].length <= 250 &&
        !/[,\r\n<>\ufffd\ud800-\udfff]/.test(input.name),
      path: '/tags',
      field: 'tag',
      fields: { tag: input.name, tagType: 'contact', description: input.description ?? '' },
      empty: { id: '', name: '', description: '', tagType: '' },
      project: tag,
      matches: (v) => v.name === input.name && v.description === (input.description ?? ''),
      confirms: () => true,
    });
  }
}

/** Create or replace the absolute state of a store order through GraphQL. */
export class UpsertEcommerceOrderOperation
  implements Mutation<UpsertEcommerceOrderInput, EcommerceOrderUpsertMetadata>
{
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated keyed order upsert contract. */
  definition(): MutationDefinition {
    return UpsertEcommerceOrderDefinition;
  }
  /** Correlate attempts while the connection and store order ID identify the provider record. */
  idempotencyKey(callId: string): string {
    return callId;
  }
  /** Write the order and verify its connection, store order ID and email in the confirmation. */
  invoke(
    call: Call,
    input: UpsertEcommerceOrderInput,
  ): Promise<MutationAttempt<EcommerceOrderUpsertMetadata>> {
    return this.client.writeStoreOrder(call, input);
  }
}

const orderAmount = /^(?:0|[1-9][0-9]{0,10})(?:\.[0-9]{1,4})?$/;
const orderStatuses = new Set([
  'PENDING',
  'COMPLETED',
  'ABANDONED',
  'RECOVERED',
  'WAITING',
  'CANCELLED',
  'REFUNDED',
  'FAILED',
  'RETURNED',
  'PENDING_PAYMENT',
]);

function validOrderTimestamp(value: string): boolean {
  const match =
    /^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))$/.exec(
      value,
    );
  if (!match) return false;
  const year = Number(match[1] ?? 0);
  const month = Number(match[2] ?? 0);
  const day = Number(match[3] ?? 0);
  const hour = Number(match[4] ?? 0);
  const minute = Number(match[5] ?? 0);
  const second = Number(match[6] ?? 0);
  const zoneHour = Number(match[7] ?? 0);
  const zoneMinute = Number(match[8] ?? 0);
  if (
    year < 2000 ||
    month < 1 ||
    month > 12 ||
    day < 1 ||
    day > new Date(Date.UTC(year, month, 0)).getUTCDate()
  )
    return false;
  return hour < 24 && minute < 60 && second < 60 && (!match[7] || (zoneHour <= 24 && zoneMinute <= 60));
}

function orderGraphQLString(value: string): string {
  return JSON.stringify(value).replace(
    /[<>&\u2028\u2029]/gu,
    (char) => '\\u' + char.charCodeAt(0).toString(16).padStart(4, '0'),
  );
}

function orderUpsertQuery(input: UpsertEcommerceOrderInput): string | undefined {
  const connectionId = Number(input.connectionId);
  if (
    !isNumericId(input.connectionId) ||
    connectionId < 1 ||
    connectionId > 2147483647 ||
    !validUpdateLabel(input.storeOrderId) ||
    !validUpdateLabel(input.storeCustomerId) ||
    !validCustomerEmail(input.email) ||
    !validOrderTimestamp(input.createdAt) ||
    !/^[A-Z]{3}$/.test(input.currency) ||
    !orderAmount.test(input.finalAmount) ||
    !['REAL_TIME', 'HISTORICAL'].includes(input.creationSource) ||
    !orderStatuses.has(input.status)
  )
    return undefined;
  let lineFields = '';
  if (input.lineItems != null) {
    if (input.lineItems.length > 100) return undefined;
    const seen = new Set<string>();
    const lines: string[] = [];
    for (const item of input.lineItems) {
      if (
        ![item.storeLineItemId, item.productStorePrimaryId, item.name].every(validUpdateLabel) ||
        !Number.isInteger(item.quantity) ||
        item.quantity < 1 ||
        item.quantity > 100000 ||
        !orderAmount.test(item.priceAmount) ||
        seen.has(item.storeLineItemId)
      )
        return undefined;
      seen.add(item.storeLineItemId);
      const fields = [
        `legacyConnectionId: ${connectionId}`,
        `storeLineItemId: ${orderGraphQLString(item.storeLineItemId)}`,
        `productStorePrimaryId: ${orderGraphQLString(item.productStorePrimaryId)}`,
        `name: ${orderGraphQLString(item.name)}`,
        `quantity: ${item.quantity}`,
        `priceAmount: ${item.priceAmount}`,
      ];
      lines.push(`{ ${fields.join(', ')} }`);
    }
    lineFields = ', lineItems: [' + lines.join(', ') + ']';
  }
  const fields = [
    `legacyConnectionId: ${connectionId}`,
    `storeOrderId: ${orderGraphQLString(input.storeOrderId)}`,
    `storeCustomerId: ${orderGraphQLString(input.storeCustomerId)}`,
    `email: ${orderGraphQLString(input.email)}`,
    `storeCreatedDate: ${orderGraphQLString(input.createdAt)}`,
    `currency: ${orderGraphQLString(input.currency)}`,
    `finalAmount: ${input.finalAmount}`,
    `creationSource: ${input.creationSource}`,
    `normalizedStatus: ${input.status}`,
  ];
  return `mutation { upsertOrder(order: { ${fields.join(', ')}${lineFields} }) { connectionId storeOrderId email } }`;
}
