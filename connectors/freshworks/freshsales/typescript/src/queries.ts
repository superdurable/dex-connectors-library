// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, type Call, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { invalid, isObject, isPositiveSafeInteger, isValidDecimalID, parseJSON, terminal, type FreshsalesClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';

class FreshsalesQuery<Input, Output> implements Query<Input, Output> {
  constructor(
    private readonly client: FreshsalesClient,
    private readonly contract: QueryDefinition,
    private readonly empty: () => Output,
    private readonly path: (input: Input) => string | undefined,
    private readonly decode: (raw: unknown, input: Input) => Output,
    private readonly branch = 'listed',
    private readonly hasNotFound = false,
  ) {}

  /** Return the generated Query contract. */
  definition(): QueryDefinition { return this.contract; }

  /** Validate the input, read from Freshsales, and decode public metadata. */
  async invoke(call: Call, input: Input): Promise<QueryAttempt<Output>> {
    const operation = this.contract.operation.operationId;
    const path = this.path(input);
    if (path === undefined) return terminal(operation, 'defect', 'VALIDATION', 'Freshsales ID, page, or filter is invalid', this.empty());
    const result = await this.client.exchange(call, operation, path, this.hasNotFound);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, this.empty(), {}, result.failure);
    try { return newQueryBranch(this.branch, this.decode(parseJSON(result.body!), input)); }
    catch { return invalid(operation, this.empty()); }
  }
}

function recordPath(path: string, recordID: string): string | undefined {
  return isValidDecimalID(recordID) ? path + '/' + recordID : undefined;
}

function pagePath(path: string, page = 0, separator = '?'): string | undefined {
  return Number.isInteger(page) && page >= 0 && page <= 10_000 ? path + separator + 'page=' + (page || 1) : undefined;
}

function viewPath(path: string, viewID: string, page?: number): string | undefined {
  return isValidDecimalID(viewID) ? pagePath(path + '/view/' + viewID, page) : undefined;
}

function appointmentPath(input: models.ListAppointmentsInput): string | undefined {
  if (input.filter !== 'open' && input.filter !== 'complete') return undefined;
  return pagePath('/appointments?filter=' + input.filter, input.page, '&');
}

export function object(value: unknown): Record<string, unknown> {
  if (!isObject(value)) throw new TypeError('Freshsales response object missing');
  return value;
}

export function positiveID(record: Record<string, unknown>): number {
  if (!isPositiveSafeInteger(record.id)) throw new TypeError('Freshsales record ID is invalid');
  return record.id;
}

export function wireText(record: Record<string, unknown>, field: string, required = false): string {
  const value = record[field];
  if (value == null && !required) return '';
  if (typeof value !== 'string' || (required && value === '')) throw new TypeError('Freshsales record text is invalid');
  return value;
}

function records<RecordType>(document: Record<string, unknown>, envelope: string, decode: (raw: unknown) => RecordType): RecordType[] {
  const items = document[envelope];
  if (!Array.isArray(items)) throw new TypeError('Freshsales record list missing');
  return items.map(decode);
}

function total(document: Record<string, unknown>, required = false): number {
  if (required && !Object.hasOwn(document, 'meta')) throw new TypeError('Freshsales page metadata missing');
  const count = document.meta == null ? 0 : object(document.meta).total ?? 0;
  if (typeof count !== 'number' || !Number.isSafeInteger(count) || count < 0) throw new TypeError('Freshsales page total is invalid');
  return count;
}

export function crmRecord(raw: unknown): models.CRMRecordMetadata {
  const record = object(raw);
  return { id: positiveID(record), name: wireText(record, 'name', true) };
}

function crmPage(raw: unknown, envelope: string, page = 0): models.CRMRecordsPage {
  const document = object(raw);
  return { records: records(document, envelope, crmRecord), page: page || 1, total: total(document, true) };
}

export function contactRecord(raw: unknown): models.ContactMetadata {
  const record = object(raw);
  return { id: positiveID(record), firstName: wireText(record, 'first_name'), lastName: wireText(record, 'last_name'), emailAddress: wireText(record, 'email') };
}

function contactPage(raw: unknown, page = 0): models.ContactsPage {
  const document = object(raw);
  return { contacts: records(document, 'contacts', contactRecord), page: page || 1, total: total(document) };
}

export function appointment(raw: unknown): models.AppointmentMetadata {
  const record = object(raw);
  return { id: positiveID(record), title: wireText(record, 'title', true), fromDate: wireText(record, 'from_date'), endDate: wireText(record, 'end_date') };
}

function appointmentPage(raw: unknown): models.AppointmentPage {
  const document = object(raw);
  return { appointments: records(document, 'appointments', appointment), total: total(document) };
}

export function salesActivity(raw: unknown): models.SalesActivityMetadata {
  const record = object(raw);
  return { id: positiveID(record), title: wireText(record, 'title', true), startDate: wireText(record, 'start_date'), endDate: wireText(record, 'end_date') };
}

function salesActivityPage(raw: unknown): models.SalesActivityPage {
  const document = object(raw);
  return { activities: records(document, 'sales_activities', salesActivity), total: total(document) };
}


/** List one page of contacts from an accessible view. */
export class ListContactsOperation extends FreshsalesQuery<models.ListContactsInput, models.ContactsPage> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) {
    super(client, definitions.ListContactsDefinition, () => ({ contacts: [], page: 0, total: 0 }),
      input => viewPath('/contacts', input.viewId, input.page),
      (raw, input) => contactPage(raw, input.page),
      'listed', true,
    );
  }
}


/** List available sales account views. */
export class ListAccountViewsOperation extends FreshsalesQuery<models.ListAccountViewsInput, models.CRMViews> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) {
    super(client, definitions.ListAccountViewsDefinition, () => ({ views: [] }),
      () => '/sales_accounts/filters',
      raw => ({ views: records(object(raw), 'filters', crmRecord) }),
      'listed', false,
    );
  }
}


/** Read one sales account identity and name. */
export class GetAccountOperation extends FreshsalesQuery<models.GetAccountInput, models.CRMRecordMetadata> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) {
    super(client, definitions.GetAccountDefinition, () => ({ id: 0, name: '' }),
      input => recordPath('/sales_accounts', input.accountId),
      raw => crmRecord(object(raw).sales_account),
      'found', true,
    );
  }
}


/** List one page of sales accounts from a view. */
export class ListAccountsOperation extends FreshsalesQuery<models.ListAccountsInput, models.CRMRecordsPage> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) {
    super(client, definitions.ListAccountsDefinition, () => ({ records: [], page: 0, total: 0 }),
      input => viewPath('/sales_accounts', input.viewId, input.page),
      (raw, input) => crmPage(raw, 'sales_accounts', input.page),
      'listed', true,
    );
  }
}


/** List available deal views. */
export class ListDealViewsOperation extends FreshsalesQuery<models.ListDealViewsInput, models.CRMViews> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) {
    super(client, definitions.ListDealViewsDefinition, () => ({ views: [] }),
      () => '/deals/filters',
      raw => ({ views: records(object(raw), 'filters', crmRecord) }),
      'listed', false,
    );
  }
}


/** Read one deal identity and name. */
export class GetDealOperation extends FreshsalesQuery<models.GetDealInput, models.CRMRecordMetadata> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) {
    super(client, definitions.GetDealDefinition, () => ({ id: 0, name: '' }),
      input => recordPath('/deals', input.dealId),
      raw => crmRecord(object(raw).deal),
      'found', true,
    );
  }
}


/** List one page of deals from a view. */
export class ListDealsOperation extends FreshsalesQuery<models.ListDealsInput, models.CRMRecordsPage> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) {
    super(client, definitions.ListDealsDefinition, () => ({ records: [], page: 0, total: 0 }),
      input => viewPath('/deals', input.viewId, input.page),
      (raw, input) => crmPage(raw, 'deals', input.page),
      'listed', true,
    );
  }
}


/** Read one appointment by ID. */
export class GetAppointmentOperation extends FreshsalesQuery<models.GetAppointmentInput, models.AppointmentMetadata> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) {
    super(client, definitions.GetAppointmentDefinition, () => ({ id: 0, title: '', fromDate: '', endDate: '' }),
      input => recordPath('/appointments', input.appointmentId),
      raw => appointment(object(raw).appointment),
      'found', true,
    );
  }
}


/** List appointments with the required provider filter. */
export class ListAppointmentsOperation extends FreshsalesQuery<models.ListAppointmentsInput, models.AppointmentPage> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) {
    super(client, definitions.ListAppointmentsDefinition, () => ({ appointments: [], total: 0 }),
      appointmentPath,
      appointmentPage,
      'listed', false,
    );
  }
}


/** Read one sales activity by ID. */
export class GetSalesActivityOperation extends FreshsalesQuery<models.GetSalesActivityInput, models.SalesActivityMetadata> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) {
    super(client, definitions.GetSalesActivityDefinition, () => ({ id: 0, title: '', startDate: '', endDate: '' }),
      input => recordPath('/sales_activities', input.salesActivityId),
      raw => salesActivity(object(raw).sales_activity),
      'found', true,
    );
  }
}


/** List one page of sales activities. */
export class ListSalesActivitiesOperation extends FreshsalesQuery<models.ListSalesActivitiesInput, models.SalesActivityPage> {
  /** Bind the provider client. */
  constructor(client: FreshsalesClient) {
    super(client, definitions.ListSalesActivitiesDefinition, () => ({ activities: [], total: 0 }),
      input => pagePath('/sales_activities', input.page),
      salesActivityPage,
      'listed', false,
    );
  }
}
