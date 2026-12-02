// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, type Call, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { encodeQueryValues } from '@superdurable/connectors-sdk/providerhttp';
import { isValidContactID, type KeapClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';

class KeapQuery<Input, Output> implements Query<Input, Output> {
  constructor(private readonly client: KeapClient, private readonly contract: QueryDefinition,
    private readonly empty: () => Output, private readonly path: (input: Input) => string,
    private readonly decode: (raw: unknown, input: Input) => Output,
    private readonly branch: string, private readonly hasNotFound = false) {}

  /** Return the generated Query contract. */
  definition(): QueryDefinition { return this.contract; }

  /** Validate inputs and return the selected Keap fields. */
  async invoke(call: Call, input: Input): Promise<QueryAttempt<Output>> {
    let path: string;
    try { path = this.path(input); }
    catch { return this.terminal('defect', 'VALIDATION', 'Keap query input is invalid'); }
    const response = await this.client.getPath(call, path);
    if (response.error === 'credential') return this.terminal('defect', 'AUTHENTICATION', 'Keap credentials are unavailable');
    if (response.error === 'request') return this.retry('TRANSPORT', 'Keap request failed');
    if (response.status === 408 || response.status === 429 || response.status >= 500)
      return this.retry('AVAILABILITY', 'Keap is temporarily unavailable', response.retryAfterMs);
    if (response.status === 404 && this.hasNotFound)
      return this.terminal('notFound', 'NOT_FOUND', 'Keap did not find the resource');
    if (response.status !== 200)
      return this.terminal('providerRejected', 'PROVIDER_REJECTION', 'Keap rejected the query');
    if (response.error === 'tooLarge')
      return this.terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Keap response exceeded its limit');
    if (response.error) return this.retry('TRANSPORT', 'Keap response was interrupted');
    try { return newQueryBranch(this.branch, this.decode(JSON.parse(Buffer.from(response.body).toString('utf8')), input)); }
    catch { return this.terminal('invalidResponse', 'PROTOCOL', 'Keap returned an invalid query result'); }
  }

  private terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<Output> {
    return newQueryBranch(branch, this.empty(), {}, this.failure(kind, message));
  }

  private retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<Output> {
    return newQueryRetry(this.failure(kind, message), delay);
  }

  private failure(kind: Failure['kind'], message: string): Failure {
    return { provider: 'keap', operation: this.contract.operation.operationId, kind, message };
  }
}

function resourceID(value: unknown): string {
  if (!isValidContactID(value)) throw new TypeError('Keap resource ID is invalid');
  return value;
}

function pagePath(path: string, pageSize = 0, pageToken = '', fields = ''): string {
  if (!Number.isInteger(pageSize) || pageSize < 0 || pageSize > 100 || Buffer.byteLength(pageToken) > 2048)
    throw new TypeError('Keap pagination input is invalid');
  return path + '?' + encodeQueryValues({
    page_size: [String(pageSize || 20)],
    ...(pageToken ? { page_token: [pageToken] } : {}),
    ...(fields ? { fields: [fields] } : {}),
  });
}

export function object(value: unknown): Record<string, unknown> {
  if (value === null || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('Keap response is not an object');
  return value as Record<string, unknown>;
}

function text(row: Record<string, unknown>, key: string): string {
  const value = row[key] ?? '';
  if (typeof value !== 'string') throw new TypeError('Keap text field is invalid');
  return value;
}

function nonnegativeInt(row: Record<string, unknown>, key: string): number {
  const value = row[key] ?? 0;
  if (typeof value !== 'number' || !Number.isSafeInteger(value) || value < 0)
    throw new TypeError('Keap count or amount is invalid');
  return value;
}

function boolean(row: Record<string, unknown>, key: string): boolean {
  const value = row[key] ?? false;
  if (typeof value !== 'boolean') throw new TypeError('Keap boolean field is invalid');
  return value;
}

function page<Item>(raw: unknown, key: string, decode: (value: unknown) => Item) {
  const row = object(raw);
  const values = row[key];
  if (!Array.isArray(values)) throw new TypeError('Keap result list is missing');
  return { items: values.map(value => decode(value)), nextPageToken: text(row, 'next_page_token') };
}

function matchingID(row: Record<string, unknown>, key: string, expected?: string): string {
  const value = resourceID(row[key]);
  if (expected !== undefined && value !== expected) throw new TypeError('Keap returned a different resource');
  return value;
}

export function contact(raw: unknown): models.ContactProfile {
  const row = object(raw);
  return { id: matchingID(row, 'id'), givenName: text(row, 'given_name'), familyName: text(row, 'family_name') };
}

export function company(raw: unknown, companyID?: string): models.CompanyProfile {
  const row = object(raw);
  return { id: matchingID(row, 'id', companyID), name: text(row, 'company_name') };
}

export function note(raw: unknown, contactID?: string, noteID?: string): models.ContactNote {
  const row = object(raw);
  return { id: matchingID(row, 'id', noteID), contactId: matchingID(row, 'contact_id', contactID),
    title: text(row, 'title'), text: text(row, 'text') };
}

function tag(raw: unknown): models.ContactTag {
  const row = object(object(raw).tag);
  return { id: matchingID(row, 'id'), name: text(row, 'name') };
}

export function order(raw: unknown, orderID?: string): models.OrderProfile {
  const row = object(raw);
  return { id: matchingID(row, 'id', orderID), title: text(row, 'title'), status: text(row, 'status') };
}

export function product(raw: unknown, productID?: string): models.ProductProfile {
  const row = object(raw);
  const name = text(row, 'name');
  if (!name.trim() || Buffer.byteLength(name) > 256) throw new TypeError('Keap product name is invalid');
  return { id: matchingID(row, 'id', productID), name, sku: text(row, 'sku'),
    priceMinor: nonnegativeInt(object(row.price), 'amount') };
}

/** Decode a Keap sent-email record. */
export function email(raw: unknown): models.EmailRecord {
  const row = object(raw);
  return { id: matchingID(row, 'id'), subject: text(row, 'subject'),
    contactId: text(row, 'contact_id'), sentToAddress: text(row, 'sent_to_address') };
}

function file(raw: unknown): models.FileMetadata {
  const row = object(raw);
  return { id: matchingID(row, 'id'), fileName: text(row, 'file_name'),
    fileSizeBytes: nonnegativeInt(row, 'file_size'), isPublic: boolean(row, 'is_public') };
}


/** List one bounded page of Keap CRM v2 contacts. */
export class ListContactsOperation extends KeapQuery<models.ListContactsInput, models.ContactsPage> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.ListContactsDefinition, () => ({ contacts: [], nextPageToken: '' }),
      input => pagePath('/rest/v2/contacts', input.pageSize, input.pageToken, 'id,given_name,family_name'),
      (raw) => {
        const result = page(raw, 'contacts', contact);
        return { contacts: result.items, nextPageToken: result.nextPageToken };
      }, 'listed', false);
  }
}


/** Read one Keap company by ID. */
export class GetCompanyOperation extends KeapQuery<models.CompanyIDInput, models.CompanyProfile> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.GetCompanyDefinition, () => ({ id: '', name: '' }),
      input => '/rest/v2/companies/' + resourceID(input.companyId) + '?fields=id%2Ccompany_name',
      (raw, input) => company(raw, input.companyId), 'found', true);
  }
}


/** List one bounded page of Keap companies. */
export class ListCompaniesOperation extends KeapQuery<models.ListCompaniesInput, models.CompaniesPage> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.ListCompaniesDefinition, () => ({ companies: [], nextPageToken: '' }),
      input => pagePath('/rest/v2/companies', input.pageSize, input.pageToken, 'id,company_name'),
      (raw) => {
        const result = page(raw, 'companies', company);
        return { companies: result.items, nextPageToken: result.nextPageToken };
      }, 'listed', false);
  }
}


/** Read one note attached to a Keap contact. */
export class GetContactNoteOperation extends KeapQuery<models.ContactNoteIDInput, models.ContactNote> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.GetContactNoteDefinition, () => ({ id: '', contactId: '', title: '', text: '' }),
      input => '/rest/v2/contacts/' + resourceID(input.contactId) + '/notes/' + resourceID(input.noteId),
      (raw, input) => note(raw, input.contactId, input.noteId), 'found', true);
  }
}


/** List one page of notes attached to a Keap contact. */
export class ListContactNotesOperation extends KeapQuery<models.ListContactNotesInput, models.ContactNotesPage> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.ListContactNotesDefinition, () => ({ notes: [], nextPageToken: '' }),
      input => pagePath('/rest/v2/contacts/' + resourceID(input.contactId) + '/notes', input.pageSize, input.pageToken),
      (raw, input) => {
        const result = page(raw, 'notes', item => note(item, input.contactId));
        return { notes: result.items, nextPageToken: result.nextPageToken };
      }, 'listed', true);
  }
}


/** List one page of tags applied to a Keap contact. */
export class ListContactTagsOperation extends KeapQuery<models.ListContactTagsInput, models.ContactTagsPage> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.ListContactTagsDefinition, () => ({ tags: [], nextPageToken: '' }),
      input => pagePath('/rest/v2/contacts/' + resourceID(input.contactId) + '/tags', input.pageSize, input.pageToken),
      (raw) => {
        const result = page(raw, 'tags', tag);
        return { tags: result.items, nextPageToken: result.nextPageToken };
      }, 'listed', true);
  }
}


/** Read one Keap order by ID. */
export class GetOrderOperation extends KeapQuery<models.OrderIDInput, models.OrderProfile> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.GetOrderDefinition, () => ({ id: '', title: '', status: '' }),
      input => '/rest/v2/orders/' + resourceID(input.orderId),
      (raw, input) => order(raw, input.orderId), 'found', true);
  }
}


/** List one bounded page of Keap orders. */
export class ListOrdersOperation extends KeapQuery<models.ListOrdersInput, models.OrdersPage> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.ListOrdersDefinition, () => ({ orders: [], nextPageToken: '' }),
      input => pagePath('/rest/v2/orders', input.pageSize, input.pageToken),
      (raw) => {
        const result = page(raw, 'orders', order);
        return { orders: result.items, nextPageToken: result.nextPageToken };
      }, 'listed', false);
  }
}


/** Read one Keap product by ID. */
export class GetProductOperation extends KeapQuery<models.ProductIDInput, models.ProductProfile> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.GetProductDefinition, () => ({ id: '', name: '', sku: '', priceMinor: 0 }),
      input => '/rest/v2/products/' + resourceID(input.productId),
      (raw, input) => product(raw, input.productId), 'found', true);
  }
}


/** List one bounded page of Keap products. */
export class ListProductsOperation extends KeapQuery<models.ListProductsInput, models.ProductsPage> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.ListProductsDefinition, () => ({ products: [], nextPageToken: '' }),
      input => pagePath('/rest/v2/products', input.pageSize, input.pageToken),
      (raw) => {
        const result = page(raw, 'products', product);
        return { products: result.items, nextPageToken: result.nextPageToken };
      }, 'listed', false);
  }
}


/** List one bounded page of Keap sent-email records. */
export class ListEmailsOperation extends KeapQuery<models.ListEmailsInput, models.EmailsPage> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.ListEmailsDefinition, () => ({ emails: [], nextPageToken: '' }),
      input => pagePath('/rest/v2/emails', input.pageSize, input.pageToken),
      (raw) => {
        const result = page(raw, 'emails', email);
        return { emails: result.items, nextPageToken: result.nextPageToken };
      }, 'listed', false);
  }
}


/** List one bounded page of Keap file metadata. */
export class ListFilesOperation extends KeapQuery<models.ListFilesInput, models.FilesPage> {
  /** Bind the provider client. */
  constructor(client: KeapClient) {
    super(client, definitions.ListFilesDefinition, () => ({ files: [], nextPageToken: '' }),
      input => pagePath('/rest/v2/files', input.pageSize, input.pageToken),
      (raw) => {
        const result = page(raw, 'files', file);
        return { files: result.items, nextPageToken: result.nextPageToken };
      }, 'listed', false);
  }
}
