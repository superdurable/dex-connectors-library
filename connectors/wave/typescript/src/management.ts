// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { newFence } from '@superdurable/connectors-sdk/singledispatch';
import { isValidGraphQLID, type Exchange, type WaveClient } from './client.js';
import * as definitions from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';
import type * as models from './generated/models.js';
import * as graphql from './graphql.js';

type JSONObject = Record<string, unknown>;
type Write = {
  query: string;
  field: string;
  branch: string;
  resource?: string;
  definition?: MutationDefinition;
};
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const emptyCustomer: models.CustomerProfile = { businessId: '', id: '', name: '' };
const emptyProduct: models.ProductProfile = { businessId: '', id: '', name: '', description: '', unitPrice: '', isArchived: false };
const emptyInvoice: models.InvoiceProfile = { businessId: '', id: '', customerId: '', status: '', title: '', invoiceNumber: '' };

abstract class WaveQuery {
  protected abstract readonly contract: QueryDefinition;
  /** Bind the authenticated Wave client. */
  constructor(protected readonly client: WaveClient) {}
  /** Return the generated operation contract. */
  definition(): QueryDefinition { return this.contract; }
}

abstract class WaveMutation {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the authenticated Wave client. */
  constructor(protected readonly client: WaveClient) {}
  /** Return the generated operation contract. */
  definition(): MutationDefinition { return this.contract; }
  /** Return the stable Call ID for one logical write. */
  idempotencyKey(callID: string): string { return callID; }
}

/** List one page of customers for a business. */
export class ListCustomersOperation extends WaveQuery implements Query<models.ListCustomersInput, models.CustomerPage> {
  protected readonly contract = definitions.ListCustomersDefinition;
  /** Run the operation with the generated contract. */
  invoke(call: Call, input: models.ListCustomersInput): Promise<QueryAttempt<models.CustomerPage>> {
    return read(this.client, call, graphql.listCustomersGraphQL, listVariables(input.businessId, input.page, input.pageSize), 'customers', 'listed', { businessId: '', customers: [], currentPage: 0, totalPages: 0, totalCount: 0 }, value => {
      const result = page(input.businessId, value, customer);
      return { businessId: input.businessId, customers: result.nodes, ...result.paging };
    });
  }
}

/** Create a named customer in a business. */
export class CreateCustomerOperation extends WaveMutation implements Mutation<models.CreateCustomerInput, models.CustomerProfile> {
  protected readonly contract = definitions.CreateCustomerDefinition;
  /** Run the operation with the generated contract. */
  invoke(call: Call, input: models.CreateCustomerInput): Promise<MutationAttempt<models.CustomerProfile>> {
    const values = isValidGraphQLID(input.businessId) && validName(input.name) ? { businessId: input.businessId, name: input.name } : undefined;
    const parse = (value: unknown): models.CustomerProfile => {
      const output = customer(input.businessId, value);
      return confirmed(output, output.name === input.name);
    };
    return write(this.client, call, { query: graphql.createCustomerGraphQL, field: 'customerCreate', branch: 'created', resource: 'customer', definition: definitions.CreateCustomerDefinition }, values, emptyCustomer, parse);
  }
}

/** Replace a customer's name by ID. */
export class UpdateCustomerOperation extends WaveMutation implements Mutation<models.UpdateCustomerInput, models.CustomerProfile> {
  protected readonly contract = definitions.UpdateCustomerDefinition;
  /** Run the operation with the generated contract. */
  invoke(call: Call, input: models.UpdateCustomerInput): Promise<MutationAttempt<models.CustomerProfile>> {
    const values = isValidGraphQLID(input.businessId) && isValidGraphQLID(input.customerId) && validName(input.name) ? { id: input.customerId, name: input.name } : undefined;
    const parse = (value: unknown): models.CustomerProfile => {
      const output = customer(input.businessId, value);
      return confirmed(output, output.id === input.customerId && output.name === input.name);
    };
    return write(this.client, call, { query: graphql.updateCustomerGraphQL, field: 'customerPatch', branch: 'updated', resource: 'customer' }, values, emptyCustomer, parse);
  }
}

/** Delete a customer by ID. */
export class DeleteCustomerOperation extends WaveMutation implements Mutation<models.DeleteCustomerInput, models.DeletedCustomer> {
  protected readonly contract = definitions.DeleteCustomerDefinition;
  /** Run the operation with the generated contract. */
  invoke(call: Call, input: models.DeleteCustomerInput): Promise<MutationAttempt<models.DeletedCustomer>> {
    const values = isValidGraphQLID(input.customerId) ? { id: input.customerId } : undefined;
    return write(this.client, call, { query: graphql.deleteCustomerGraphQL, field: 'customerDelete', branch: 'deleted' }, values, { id: '' }, () => ({ id: input.customerId }));
  }
}

/** List one page of products and services for a business. */
export class ListProductsOperation extends WaveQuery implements Query<models.ListProductsInput, models.ProductPage> {
  protected readonly contract = definitions.ListProductsDefinition;
  /** Run the operation with the generated contract. */
  invoke(call: Call, input: models.ListProductsInput): Promise<QueryAttempt<models.ProductPage>> {
    return read(this.client, call, graphql.listProductsGraphQL, listVariables(input.businessId, input.page, input.pageSize), 'products', 'listed', { businessId: '', products: [], currentPage: 0, totalPages: 0, totalCount: 0 }, value => {
      const result = page(input.businessId, value, product);
      return { businessId: input.businessId, products: result.nodes, ...result.paging };
    });
  }
}

/** Read a product by business and product IDs. */
export class GetProductOperation extends WaveQuery implements Query<models.GetProductInput, models.ProductProfile> {
  protected readonly contract = definitions.GetProductDefinition;
  /** Run the operation with the generated contract. */
  invoke(call: Call, input: models.GetProductInput): Promise<QueryAttempt<models.ProductProfile>> {
    return read(this.client, call, graphql.getProductGraphQL, getVariables(input.businessId, 'productId', input.productId), 'product', 'found', emptyProduct, value => lookup(product, input.businessId, input.productId, value));
  }
}

/** Create a priced product in a business. */
export class CreateProductOperation extends WaveMutation implements Mutation<models.CreateProductInput, models.ProductProfile> {
  protected readonly contract = definitions.CreateProductDefinition;
  /** Run the operation with the generated contract. */
  invoke(call: Call, input: models.CreateProductInput): Promise<MutationAttempt<models.ProductProfile>> {
    const values = isValidGraphQLID(input.businessId) && isValidGraphQLID(input.incomeAccountId) && validName(input.name) && validPrice(input.unitPrice) ? { businessId: input.businessId, name: input.name, unitPrice: input.unitPrice, incomeAccountId: input.incomeAccountId, ...(input.description ? { description: input.description } : {}) } : undefined;
    const parse = (value: unknown): models.ProductProfile => {
      const output = product(input.businessId, value);
      return confirmed(output, output.name === input.name);
    };
    return write(this.client, call, { query: graphql.createProductGraphQL, field: 'productCreate', branch: 'created', resource: 'product', definition: definitions.CreateProductDefinition }, values, emptyProduct, parse);
  }
}

/** Replace a product's name and unit price. */
export class UpdateProductOperation extends WaveMutation implements Mutation<models.UpdateProductInput, models.ProductProfile> {
  protected readonly contract = definitions.UpdateProductDefinition;
  /** Run the operation with the generated contract. */
  invoke(call: Call, input: models.UpdateProductInput): Promise<MutationAttempt<models.ProductProfile>> {
    const values = isValidGraphQLID(input.businessId) && isValidGraphQLID(input.productId) && validName(input.name) && validPrice(input.unitPrice) ? { id: input.productId, name: input.name, unitPrice: input.unitPrice } : undefined;
    const parse = (value: unknown): models.ProductProfile => {
      const output = product(input.businessId, value);
      return confirmed(output, output.id === input.productId && output.name === input.name && samePrice(output.unitPrice, input.unitPrice));
    };
    return write(this.client, call, { query: graphql.updateProductGraphQL, field: 'productPatch', branch: 'updated', resource: 'product' }, values, emptyProduct, parse);
  }
}

/** Archive a product by ID. */
export class ArchiveProductOperation extends WaveMutation implements Mutation<models.ArchiveProductInput, models.ProductProfile> {
  protected readonly contract = definitions.ArchiveProductDefinition;
  /** Run the operation with the generated contract. */
  invoke(call: Call, input: models.ArchiveProductInput): Promise<MutationAttempt<models.ProductProfile>> {
    const values = isValidGraphQLID(input.businessId) && isValidGraphQLID(input.productId) ? { id: input.productId } : undefined;
    const parse = (value: unknown): models.ProductProfile => {
      const output = product(input.businessId, value);
      return confirmed(output, output.id === input.productId && output.isArchived);
    };
    return write(this.client, call, { query: graphql.archiveProductGraphQL, field: 'productArchive', branch: 'archived', resource: 'product' }, values, emptyProduct, parse);
  }
}

/** List one page of invoices for a business. */
export class ListInvoicesOperation extends WaveQuery implements Query<models.ListInvoicesInput, models.InvoicePage> {
  protected readonly contract = definitions.ListInvoicesDefinition;
  /** Run the operation with the generated contract. */
  invoke(call: Call, input: models.ListInvoicesInput): Promise<QueryAttempt<models.InvoicePage>> {
    return read(this.client, call, graphql.listInvoicesGraphQL, listVariables(input.businessId, input.page, input.pageSize), 'invoices', 'listed', { businessId: '', invoices: [], currentPage: 0, totalPages: 0, totalCount: 0 }, value => {
      const result = page(input.businessId, value, invoice);
      return { businessId: input.businessId, invoices: result.nodes, ...result.paging };
    });
  }
}

/** Read an invoice by business and invoice IDs. */
export class GetInvoiceOperation extends WaveQuery implements Query<models.GetInvoiceInput, models.InvoiceProfile> {
  protected readonly contract = definitions.GetInvoiceDefinition;
  /** Run the operation with the generated contract. */
  invoke(call: Call, input: models.GetInvoiceInput): Promise<QueryAttempt<models.InvoiceProfile>> {
    return read(this.client, call, graphql.getInvoiceGraphQL, getVariables(input.businessId, 'invoiceId', input.invoiceId), 'invoice', 'found', emptyInvoice, value => lookup(invoice, input.businessId, input.invoiceId, value));
  }
}

/** Create an invoice for one customer and one product. */
export class CreateInvoiceOperation extends WaveMutation implements Mutation<models.CreateInvoiceInput, models.InvoiceProfile> {
  protected readonly contract = definitions.CreateInvoiceDefinition;
  /** Run the operation with the generated contract. */
  invoke(call: Call, input: models.CreateInvoiceInput): Promise<MutationAttempt<models.InvoiceProfile>> {
    const values = isValidGraphQLID(input.businessId) && isValidGraphQLID(input.customerId) && isValidGraphQLID(input.productId) ? { businessId: input.businessId, customerId: input.customerId, items: [{ productId: input.productId }] } : undefined;
    const parse = (value: unknown): models.InvoiceProfile => {
      const output = invoice(input.businessId, value);
      return confirmed(output, output.customerId === input.customerId);
    };
    return write(this.client, call, { query: graphql.createInvoiceGraphQL, field: 'invoiceCreate', branch: 'created', resource: 'invoice', definition: definitions.CreateInvoiceDefinition }, values, emptyInvoice, parse);
  }
}

/** Replace an invoice title by ID. */
export class UpdateInvoiceOperation extends WaveMutation implements Mutation<models.UpdateInvoiceInput, models.InvoiceProfile> {
  protected readonly contract = definitions.UpdateInvoiceDefinition;
  /** Run the operation with the generated contract. */
  invoke(call: Call, input: models.UpdateInvoiceInput): Promise<MutationAttempt<models.InvoiceProfile>> {
    const values = isValidGraphQLID(input.businessId) && isValidGraphQLID(input.invoiceId) && validName(input.title) ? { id: input.invoiceId, title: input.title } : undefined;
    const parse = (value: unknown): models.InvoiceProfile => {
      const output = invoice(input.businessId, value);
      return confirmed(output, output.id === input.invoiceId && output.title === input.title);
    };
    return write(this.client, call, { query: graphql.updateInvoiceGraphQL, field: 'invoicePatch', branch: 'updated', resource: 'invoice' }, values, emptyInvoice, parse);
  }
}

/** Approve an invoice by ID. */
export class ApproveInvoiceOperation extends WaveMutation implements Mutation<models.ApproveInvoiceInput, models.InvoiceProfile> {
  protected readonly contract = definitions.ApproveInvoiceDefinition;
  /** Run the operation with the generated contract. */
  invoke(call: Call, input: models.ApproveInvoiceInput): Promise<MutationAttempt<models.InvoiceProfile>> {
    const values = isValidGraphQLID(input.businessId) && isValidGraphQLID(input.invoiceId) ? { invoiceId: input.invoiceId } : undefined;
    const parse = (value: unknown): models.InvoiceProfile => {
      const output = invoice(input.businessId, value);
      return confirmed(output, output.id === input.invoiceId);
    };
    return write(this.client, call, { query: graphql.approveInvoiceGraphQL, field: 'invoiceApprove', branch: 'approved', resource: 'invoice' }, values, emptyInvoice, parse);
  }
}

/** Delete an invoice by ID. */
export class DeleteInvoiceOperation extends WaveMutation implements Mutation<models.DeleteInvoiceInput, models.DeletedInvoice> {
  protected readonly contract = definitions.DeleteInvoiceDefinition;
  /** Run the operation with the generated contract. */
  invoke(call: Call, input: models.DeleteInvoiceInput): Promise<MutationAttempt<models.DeletedInvoice>> {
    const values = isValidGraphQLID(input.invoiceId) ? { invoiceId: input.invoiceId } : undefined;
    return write(this.client, call, { query: graphql.deleteInvoiceGraphQL, field: 'invoiceDelete', branch: 'deleted' }, values, { id: '' }, () => ({ id: input.invoiceId }));
  }
}

/** Email an approved invoice to a recipient. */
export class SendInvoiceOperation extends WaveMutation implements Mutation<models.SendInvoiceInput, models.SentInvoice> {
  protected readonly contract = definitions.SendInvoiceDefinition;
  /** Run the operation with the generated contract. */
  invoke(call: Call, input: models.SendInvoiceInput): Promise<MutationAttempt<models.SentInvoice>> {
    const values = isValidGraphQLID(input.invoiceId) && validRecipients(input.to) && typeof input.attachPDF === 'boolean' ? { invoiceId: input.invoiceId, to: input.to, attachPDF: input.attachPDF } : undefined;
    return write(this.client, call, { query: graphql.sendInvoiceGraphQL, field: 'invoiceSend', branch: 'sent', definition: definitions.SendInvoiceDefinition }, values, { id: '' }, () => ({ id: input.invoiceId }));
  }
}

function invalid(): TypeError {
  return new TypeError('Wave returned invalid GraphQL data');
}

function object(value: unknown): JSONObject {
  if (typeof value !== 'object' || value === null || Array.isArray(value) ||
      (JSON as typeof JSON & { isRawJSON(value: unknown): boolean }).isRawJSON(value)) throw invalid();
  return value as JSONObject;
}

function optionalObject(value: unknown): JSONObject {
  return value == null ? {} : object(value);
}

function array(value: unknown): unknown[] {
  if (!Array.isArray(value)) throw invalid();
  return value as unknown[];
}

function string(value: unknown, required = false): string {
  if (value == null && !required) return '';
  if (typeof value !== 'string' || (required && !value)) throw invalid();
  return value;
}

function document(body: Uint8Array): JSONObject {
  return object(parseJSONNumberTokens(new TextDecoder('utf-8', { fatal: true }).decode(body)));
}

function data(body: Uint8Array): JSONObject {
  const envelope = document(body);
  if (envelope.errors != null && array(envelope.errors).length) throw invalid();
  return object(envelope.data);
}

function validName(value: unknown): value is string {
  return typeof value === 'string' && value.length > 0 && new TextEncoder().encode(value).length <= 255 && value.trim() === value;
}

function validPrice(value: unknown): value is string {
  return typeof value === 'string' && value.length <= 32 && /^[0-9]+(?:\.[0-9]{1,5})?(?![\s\S])/.test(value);
}

function decimal(value: string): { coefficient: bigint; scale: number } | undefined {
  const match = /^([+-]?)([0-9]+)(?:\.([0-9]*))?(?:[eE]([+-]?[0-9]{1,6}))?$/.exec(value);
  if (!match || match[0] !== value) return undefined;
  const fractional = match[3] ?? '';
  const digits = match[2]! + fractional;
  const significant = digits.replace(/0+$/, '');
  return {
    coefficient: BigInt((match[1] ?? '') + (significant || '0')),
    scale: significant ? fractional.length - Number(match[4] ?? 0) - (digits.length - significant.length) : 0,
  };
}

function samePrice(actual: string, expected: string): boolean {
  const price = decimal(expected)!;
  const rational = /^([+-]?[0-9]+)\/([0-9]+)$/.exec(actual);
  if (rational?.[0] === actual) {
    const numerator = BigInt(rational[1]!);
    const denominator = BigInt(rational[2]!);
    if (denominator === 0n) return false;
    if (price.scale < 0) return numerator === denominator * price.coefficient * 10n ** BigInt(-price.scale);
    return numerator * 10n ** BigInt(price.scale) === denominator * price.coefficient;
  }
  const result = decimal(actual);
  return result !== undefined && result.coefficient === price.coefficient && result.scale === price.scale;
}

function validRecipients(value: unknown): boolean {
  return Array.isArray(value) && value.length > 0 && value.length <= 20 &&
    value.every((address: unknown) => typeof address === 'string' && new TextEncoder().encode(address).length <= 254 &&
      address.includes('@') && !/[\r\n]/.test(address));
}

function customer(businessId: string, value: unknown): models.CustomerProfile {
  const node = object(value);
  string(node.businessId);
  return { businessId, id: string(node.id, true), name: string(node.name, true) };
}

function product(businessId: string, value: unknown): models.ProductProfile {
  const node = object(value);
  string(node.businessId);
  if (node.isArchived != null && typeof node.isArchived !== 'boolean') throw invalid();
  return {
    businessId, id: string(node.id, true), name: string(node.name, true), description: string(node.description),
    unitPrice: string(node.unitPrice, true), isArchived: node.isArchived === true,
  };
}

function invoice(businessId: string, value: unknown): models.InvoiceProfile {
  const node = object(value);
  return {
    businessId, id: string(node.id, true), customerId: string(object(node.customer).id, true),
    status: string(node.status, true), title: string(node.title), invoiceNumber: string(node.invoiceNumber),
  };
}

function confirmed<T>(output: T, matches: boolean): T {
  if (!matches) throw invalid();
  return output;
}

function lookup<T extends { id: string }>(parse: (businessId: string, value: unknown) => T, businessId: string,
  identifier: string, value: unknown): T {
  const output = parse(businessId, value);
  return confirmed(output, output.id === identifier);
}

function page<T>(businessId: string, value: unknown, parse: (businessId: string, value: unknown) => T) {
  const connection = object(value);
  const info = optionalObject(connection.pageInfo);
  return {
    nodes: array(connection.edges).map(edge => parse(businessId, object(edge).node)),
    paging: {
      currentPage: decodeSignedInteger(info.currentPage ?? 0),
      totalPages: decodeSignedInteger(info.totalPages ?? 0),
      totalCount: decodeSignedInteger(info.totalCount ?? 0),
    },
  };
}

function listVariables(businessId: string, page: models.SignedInteger,
  pageSize: models.SignedInteger): JSONObject | undefined {
  if (!isValidGraphQLID(businessId)) return undefined;
  try {
    const index = decodeSignedInteger(page);
    const size = decodeSignedInteger(pageSize);
    if ((typeof index === 'number' ? index < 1 : index.rawJSON.startsWith('-')) ||
        typeof size !== 'number' || size < 1 || size > 100) return undefined;
    return { businessId, page: index, pageSize: size };
  } catch { return undefined; }
}

function getVariables(businessId: string, idField: string, identifier: string): JSONObject | undefined {
  return isValidGraphQLID(businessId) && isValidGraphQLID(identifier) ? { businessId, [idField]: identifier } : undefined;
}

function failure(call: Call, kind: Failure['kind']): Failure {
  const messages: Partial<Record<Failure['kind'], string>> = {
    AUTHENTICATION: 'Wave credentials are invalid',
    AVAILABILITY: 'Wave is temporarily unavailable',
    LOCAL_DEFECT: 'Wave dispatch fence configuration is invalid',
    NOT_FOUND: 'Wave did not expose the requested resource',
    PROTOCOL: 'Wave returned invalid GraphQL data',
    PROVIDER_REJECTION: 'Wave rejected the request',
    RATE_LIMIT: 'Wave rate limited the request',
    RESPONSE_TOO_LARGE: 'Wave response exceeded the configured limit',
    TRANSPORT: 'Wave request could not be confirmed',
    VALIDATION: 'Wave input is invalid',
  };
  return { kind, provider: 'wave', operation: call.operation.operationId, message: messages[kind] ?? 'Wave request failed' };
}

async function read<T>(client: WaveClient, call: Call, query: string, variables: JSONObject | undefined,
  field: string, branch: string, empty: T, parse: (value: unknown) => T): Promise<QueryAttempt<T>> {
  const terminal = (name: string, kind: Failure['kind']) => newQueryBranch(name, empty, {}, failure(call, kind));
  if (variables === undefined) return terminal('defect', 'VALIDATION');
  const result = await client.request(call, query, variables);
  if (result.error === 'request' || result.status === 408 || result.status >= 500)
    return newQueryRetry(failure(call, 'AVAILABILITY'), result.retryAfterMs);
  if (result.status === 429) return newQueryRetry(failure(call, 'RATE_LIMIT'), result.retryAfterMs);
  if (result.error === 'interrupted') return newQueryRetry(failure(call, 'TRANSPORT'), 0);
  if (result.error === 'credential') return terminal('defect', 'AUTHENTICATION');
  if (result.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION');
  if (result.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE');
  try {
    const business = data(result.body).business;
    if (business == null) return terminal('notFound', 'NOT_FOUND');
    const record = object(business);
    if (field === 'customers') string(record.id);
    const value = record[field];
    if (value == null && branch === 'found') return terminal('notFound', 'NOT_FOUND');
    return newQueryBranch(branch, parse(value));
  } catch { return terminal('invalidResponse', 'PROTOCOL'); }
}

function hasHTTPRefusal(result: Exchange, isLimited: boolean): boolean {
  if (result.error || !refusalStatuses.has(result.status)) return false;
  try {
    const envelope = document(result.body);
    if (envelope.data != null || envelope.errors == null) return false;
    const errors = array(envelope.errors);
    if (isLimited) return errors.length > 0;
    return errors.map(error => string(optionalObject(optionalObject(error).extensions).code)).some(Boolean);
  } catch { return false; }
}

function mutationPayload(result: Exchange, spec: Write): { succeeded: boolean; value: unknown } {
  const payload = object(data(result.body)[spec.field]);
  const succeeded = payload.didSucceed;
  const codes = payload.inputErrors == null ? [] : array(payload.inputErrors).map(error =>
    string(optionalObject(error).code).trim());
  const value = spec.resource ? payload[spec.resource] : undefined;
  if (typeof succeeded !== 'boolean' || (!succeeded && (!codes.some(Boolean) || value != null))) throw invalid();
  return { succeeded, value };
}

async function write<T>(client: WaveClient, call: Call, spec: Write, values: JSONObject | undefined,
  empty: T, parse: (value: unknown) => T): Promise<MutationAttempt<T>> {
  const terminal = (branch: string, kind: Failure['kind']) => newMutationBranch(branch, empty, {}, failure(call, kind));
  const retry = (kind: Failure['kind'], delay = 0) => newMutationRetry<T>(failure(call, kind), delay);
  if (values === undefined) return terminal('defect', 'VALIDATION');
  const variables = { input: values };
  let fence: ReturnType<typeof newFence> | undefined;
  let priorSends = 0;
  let result: Exchange;
  if (!spec.definition) {
    result = await client.request(call, spec.query, variables);
  } else {
    try {
      fence = newFence(call, spec.definition.stepDefaults.executeMethodTimeoutMs!, { maxSends: definitionMaxSends(spec.definition) });
    } catch { return terminal('defect', 'LOCAL_DEFECT'); }
    const decision = await fence.decide();
    if (decision.kind === 'failClosed') return retry('AVAILABILITY');
    if (decision.kind === 'readBackRequired') return newMutationUncertain(empty, failure(call, 'TRANSPORT'));
    priorSends = decision.priorSendUpperBound ?? 0;
    try { result = await fence.dispatch(signal => client.request(call, spec.query, variables, signal)); }
    catch { return retry('AVAILABILITY'); }
  }
  try {
    if (result.error === 'credential') {
      if (!fence) return terminal('defect', 'AUTHENTICATION');
      if (priorSends === 0) await fence.recordNotSent();
      return retry('AUTHENTICATION');
    }
    if (result.status === 429 || (fence && result.status === 503)) {
      if (fence) await fence.recordCanResend();
      return retry('RATE_LIMIT', result.retryAfterMs);
    }
    if (result.status === 0 || result.status === 408 || result.status >= 500 || (fence && result.error))
      return retry('AVAILABILITY');
    if (result.status !== 200) {
      if (priorSends || !hasHTTPRefusal(result, fence !== undefined)) return retry('AVAILABILITY');
    } else {
      if (result.error === 'interrupted') return retry('TRANSPORT');
      if (result.error === 'tooLarge') return retry('RESPONSE_TOO_LARGE');
      try {
        const payload = mutationPayload(result, spec);
        if (payload.succeeded) return newMutationBranch(spec.branch, parse(payload.value));
      } catch { return retry('PROTOCOL'); }
      if (priorSends) return retry('AVAILABILITY');
    }
    if (fence) await fence.recordCanResend();
    return terminal('providerRejected', 'PROVIDER_REJECTION');
  } catch { return retry('AVAILABILITY'); }
}
