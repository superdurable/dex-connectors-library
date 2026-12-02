// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, type Call, type Failure, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { classifyGraphQLErrors, isObject, isValidGraphQLID, type BraintreeClient } from './client.js';

type Fields = Record<string, unknown>;
interface QuerySpec<Input, Output> {
  definition: QueryDefinition;
  query: string;
  empty: () => Output;
  success: 'found' | 'searched';
  invalid: string;
  variables: (input: Input) => Fields | undefined;
  decode: (data: Fields, variables: Fields) => Output | null;
}

class GraphQLQuery<Input, Output> {
  constructor(private readonly client: BraintreeClient, private readonly spec: QuerySpec<Input, Output>) {}

  /** Return the manifest-generated query contract. */
  definition(): QueryDefinition { return this.spec.definition; }

  /** Validate input, execute once, and classify the provider response. */
  async invoke(call: Call, input: Input): Promise<QueryAttempt<Output>> {
    const { definition, query, empty, success, invalid, decode } = this.spec;
    const failure = (kind: Failure['kind'], message: string): Failure =>
      ({ provider: 'braintree', operation: definition.operation.operationId, kind, message });
    const branch = (name: string, kind: Failure['kind'], message: string): QueryAttempt<Output> =>
      newQueryBranch(name, empty(), {}, failure(kind, message));
    const retry = (kind: Failure['kind'], message: string, delay = 0): QueryAttempt<Output> =>
      newQueryRetry(failure(kind, message), delay);
    const variables = this.spec.variables(input);
    if (!variables) return branch('defect', 'VALIDATION', invalid);
    const response = await this.client.graphQL(call, query, variables);
    if (response.error === 'credential') return branch('defect', 'AUTHENTICATION', 'Braintree credentials are unavailable');
    if (response.error === 'request' || (response.error === 'interrupted' && success === 'searched')) {
      return retry('TRANSPORT', 'Braintree request failed');
    }
    if (response.status === 429) return retry('RATE_LIMIT', 'Braintree rate limited the request', response.retryAfterMs);
    if (response.status === 408 || response.status >= 500) return retry('AVAILABILITY', 'Braintree is temporarily unavailable', response.retryAfterMs);
    if (response.status !== 200) return branch('providerRejected', 'PROVIDER_REJECTION', `Braintree rejected HTTP ${response.status}`);
    if (response.error === 'tooLarge') return branch('invalidResponse', 'RESPONSE_TOO_LARGE', 'Braintree response exceeded the configured limit');
    if (response.error) return retry('TRANSPORT', 'Braintree response was interrupted');
    try {
      const document = object(JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(response.body)) as unknown);
      if (document.data != null) object(document.data);
      const errors = arrayOrEmpty(document.errors);
      if (errors.length) {
        switch (classifyGraphQLErrors(errors)) {
          case 'graphQLNotFound': return branch('notFound', 'NOT_FOUND', 'Braintree did not expose the resource');
          case 'rateLimited': return retry('RATE_LIMIT', 'Braintree reported a resource limit', response.retryAfterMs);
          case 'unavailable': return retry('AVAILABILITY', 'Braintree reported a temporary failure', response.retryAfterMs);
          case 'rejected': return branch('providerRejected', 'PROVIDER_REJECTION', 'Braintree rejected the GraphQL query');
        }
      }
      const output = decode(object(document.data), variables);
      if (output === null) return branch('notFound', 'NOT_FOUND', 'Braintree did not expose the resource');
      return newQueryBranch(success, output);
    } catch {
      return branch('invalidResponse', 'PROTOCOL', 'Braintree returned invalid GraphQL JSON');
    }
  }
}

interface NodeSpec<Input, Output> extends Omit<QuerySpec<Input, Output>, 'success' | 'variables' | 'decode'> {
  typename: string;
  id: (input: Input) => string;
  profile: (node: Fields) => Output;
}

class NodeQuery<Input, Output> extends GraphQLQuery<Input, Output> {
  constructor(client: BraintreeClient, spec: NodeSpec<Input, Output>) {
    super(client, {
      ...spec, success: 'found',
      variables: input => {
        const id = spec.id(input);
        return isValidGraphQLID(id) ? { id } : undefined;
      },
      decode: (data, variables) => {
        if (data.node === null) return null;
        const node = object(data.node);
        const typename = string(node.__typename), id = string(node.id);
        if (!typename) throw new TypeError('missing GraphQL type');
        if (typename !== spec.typename) return null;
        if (id !== variables.id) throw new TypeError('wrong node identity');
        return spec.profile(node);
      },
    });
  }
}

/** Read one dispute and its evidence metadata. */
export class GetDisputeOperation extends NodeQuery<models.GetDisputeInput, models.DisputeProfile> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, {
      definition: definitions.GetDisputeDefinition, typename: 'Dispute', invalid: 'disputeId is invalid',
      query: 'query GetDispute($id: ID!) { node(id: $id) { __typename ... on Dispute { id status replyByDate evidence { id category ... on DisputeTextEvidence { content } } } } }',
      empty: () => ({ id: '', status: '' }),
      id: input => input.disputeId, profile: dispute,
    });
  }
}

/** Read one customer's contact identity. */
export class GetCustomerOperation extends NodeQuery<models.GetCustomerInput, models.CustomerProfile> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, {
      definition: definitions.GetCustomerDefinition, typename: 'Customer', invalid: 'customerId is invalid',
      query: 'query GetCustomer($id: ID!) { node(id: $id) { __typename ... on Customer { id firstName lastName email } } }',
      empty: () => ({ id: '', firstName: '', lastName: '', email: '' }),
      id: input => input.customerId,
      profile: node => ({ id: string(node.id), firstName: string(node.firstName), lastName: string(node.lastName), email: string(node.email) }),
    });
  }
}

/** Read one payment method's ID and usage. */
export class GetPaymentMethodOperation extends NodeQuery<models.GetPaymentMethodInput, models.PaymentMethodProfile> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, {
      definition: definitions.GetPaymentMethodDefinition, typename: 'PaymentMethod', invalid: 'paymentMethodId is invalid',
      query: 'query GetPaymentMethod($id: ID!) { node(id: $id) { __typename ... on PaymentMethod { id usage } } }',
      empty: () => ({ id: '', usage: '' }), id: input => input.paymentMethodId,
      profile: node => ({ id: string(node.id), usage: string(node.usage) }),
    });
  }
}

/** Read one refund's ID and provider status. */
export class GetRefundOperation extends NodeQuery<models.GetRefundInput, models.RefundProfile> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, {
      definition: definitions.GetRefundDefinition, typename: 'Refund', invalid: 'refundId is invalid',
      query: 'query GetRefund($id: ID!) { node(id: $id) { __typename ... on Refund { id status } } }',
      empty: () => ({ id: '', status: '' }), id: input => input.refundId,
      profile: node => ({ id: string(node.id), status: string(node.status) }),
    });
  }
}

/** Search disputes by exact GraphQL ID or status. */
export class SearchDisputesOperation extends GraphQLQuery<models.SearchDisputesInput, models.DisputesPage> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, {
      definition: definitions.SearchDisputesDefinition, success: 'searched', invalid: 'dispute search input is invalid',
      query: 'query SearchDisputes($input: DisputeSearchInput!, $first: Int!, $after: String) { disputes(input: $input, first: $first, after: $after) { edges { node { id status replyByDate } } pageInfo { hasNextPage endCursor } } }',
      empty: () => ({ disputes: [], hasNextPage: false }),
      variables: ({ disputeId = '', status = '', first = 0, after = '' }) => {
        if ((!disputeId && !status) || (disputeId && !isValidGraphQLID(disputeId)) || (status && !disputeStatuses.has(status))) return undefined;
        return searchVariables({ id: disputeId, status }, first, after);
      },
      decode: data => {
        const { nodes, page } = searchPage(data, 'disputes');
        const disputes = nodes.map(dispute);
        if (disputes.some(entry => !isValidGraphQLID(entry.id) || !disputeStatuses.has(entry.status))) throw new TypeError('invalid dispute result');
        return { disputes, ...page };
      },
    });
  }
}

/** Search transactions by exact transaction ID or order ID. */
export class SearchTransactionsOperation extends GraphQLQuery<models.SearchTransactionsInput, models.TransactionsPage> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, {
      definition: definitions.SearchTransactionsDefinition, success: 'searched', invalid: 'transaction search input is invalid',
      query: 'query SearchTransactions($input: TransactionSearchInput!, $first: Int!, $after: String) { transactions(input: $input, first: $first, after: $after) { edges { node { id status } } pageInfo { hasNextPage endCursor } } }',
      empty: () => ({ transactions: [], hasNextPage: false }),
      variables: ({ transactionId = '', orderId = '', first = 0, after = '' }) => {
        if ((!transactionId && !orderId) || (transactionId && !isValidGraphQLID(transactionId)) || !isValidOrderID(orderId)) return undefined;
        return searchVariables({ id: transactionId, orderId }, first, after);
      },
      decode: data => {
        const { nodes, page } = searchPage(data, 'transactions');
        const transactions = nodes.map(entry => ({ id: string(entry.id), status: string(entry.status) }));
        if (transactions.some(entry => !isValidGraphQLID(entry.id) || !entry.status)) throw new TypeError('invalid transaction result');
        return { transactions, ...page };
      },
    });
  }
}

/** Known Braintree dispute statuses. @internal */
export const disputeStatuses = new Set(['ACCEPTED', 'AUTO_ACCEPTED', 'DISPUTED', 'EXPIRED', 'LOST', 'OPEN', 'UNDER_REVIEW', 'WON']);
/** Project a Braintree dispute and its evidence. @internal */
export function dispute(node: Fields): models.DisputeProfile {
  const evidence = arrayOrEmpty(node.evidence).map(value => {
    const entry = value === null ? {} : object(value);
    const id = string(entry.id), category = string(entry.category), content = string(entry.content);
    return { id, ...(category ? { category } : {}), ...(content ? { content } : {}) };
  });
  const replyByDate = string(node.replyByDate);
  return { id: string(node.id), status: string(node.status), ...(replyByDate ? { replyByDate } : {}), ...(evidence.length ? { evidence } : {}) };
}

function searchVariables(filters: Record<string, string>, first: number, after: string): Fields | undefined {
  if (!Number.isInteger(first) || first < 0 || first > 100 || !isValidByteLength(after, 500)) return undefined;
  const input = Object.fromEntries(Object.entries(filters).filter(([, value]) => value).map(([key, value]) => [key, { is: value }]));
  return { input, first: first || 50, ...(after ? { after } : {}) };
}

function searchPage(data: Fields, key: string) {
  const collection = object(data[key]);
  const pageInfo = object(collection.pageInfo);
  const hasNextPage = pageInfo.hasNextPage ?? false;
  const endCursor = string(pageInfo.endCursor);
  if (typeof hasNextPage !== 'boolean' || (hasNextPage && !endCursor)) throw new TypeError('invalid GraphQL pagination');
  const nodes = arrayOrEmpty(collection.edges).map(edge => object(object(edge).node));
  return { nodes, page: { hasNextPage, ...(endCursor ? { endCursor } : {}) } };
}

/** Shared Braintree GraphQL field handling. @internal */
export function object(value: unknown): Fields {
  if (!isObject(value)) throw new TypeError('expected a GraphQL object');
  return value;
}

/** Shared Braintree GraphQL field handling. @internal */
export function string(value: unknown): string {
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('expected a GraphQL string');
  return value;
}

/** Shared Braintree GraphQL field handling. @internal */
export function arrayOrEmpty(value: unknown): unknown[] {
  if (value == null) return [];
  if (!Array.isArray(value)) throw new TypeError('expected a GraphQL list');
  return value;
}

/** Shared Braintree GraphQL field handling. @internal */
export function isValidByteLength(value: unknown, maximum: number): value is string {
  return typeof value === 'string' && !/\p{Cs}/u.test(value) && Buffer.byteLength(value) <= maximum;
}

/** Shared Braintree GraphQL field handling. @internal */
export function isValidOrderID(value: string): boolean {
  return isValidByteLength(value, 255) && !/^\p{White_Space}|\p{White_Space}$|[\r\n]/u.test(value);
}
