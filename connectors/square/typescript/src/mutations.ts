// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash } from 'node:crypto';
import { newMutationBranch, newMutationRetry, type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition } from '@superdurable/connectors-sdk';
import { decodePaymentResponse, escapePathSegment, isValidPathSegment, withQuery, type Client } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { customer, identified, inventoryCounts, order, refund, typedResource } from './queries.js';

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

interface WriteOptions<Output> {
  payload?: Record<string, unknown>;
  authFailures?: boolean;
  honorServerDelay?: boolean;
  responseErrorsAreProtocol?: boolean;
  confirm?: () => Promise<Output | undefined>;
  readBackRefusal?: () => Promise<ReadBack<Output>>;
  confirmUnmatched?: () => Promise<Output | undefined>;
}

type ReadBack<Output> = { outcome: 'confirmed'; value: Output } | { outcome: 'contradicted' | 'unavailable' };

/** A well-formed success response that describes another write. */
class UnconfirmedWriteResponse extends TypeError {}

abstract class SquareMutation<Input, Output> implements Mutation<Input, Output> {
  constructor(protected readonly client: Client, private readonly contract: MutationDefinition,
    private readonly empty: () => Output) {}

  /** Return the manifest-generated Mutation contract. */
  definition(): MutationDefinition { return this.contract; }

  /** Derive the same provider-compatible key as Go. */
  idempotencyKey(callID: string, input: Input): string {
    void input;
    return 'dex-' + createHash('sha256').update(callID, 'utf8').digest('hex').slice(0, 40);
  }

  abstract invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;

  protected async send(
    call: Call, method: string, path: string, decode: (body: Uint8Array, status: number) => Output,
    options: WriteOptions<Output> = {},
  ): Promise<MutationAttempt<Output>> {
    const { authFailures = false, honorServerDelay = true, responseErrorsAreProtocol = false, confirm, readBackRefusal,
      confirmUnmatched, payload } = options;
    const { status, body, retryAfterMs, error } = await this.client.writeExchange(call, method, path, payload);
    if (error === 'credential') return this.terminal('defect', 'AUTHENTICATION', 'Square credentials are unavailable');
    if (error === 'construction') return this.invalid('Square request could not be encoded');
    if (status === 429) return this.retry('RATE_LIMIT', 'Square rate limited the write', retryAfterMs);
    if (status === 503) return this.retry('AVAILABILITY', 'Square is unavailable', retryAfterMs);
    if (status === 0 || status === 408 || status >= 500)
      return this.unavailable(confirm, honorServerDelay ? retryAfterMs : 0);
    if (status < 200 || status >= 300) {
      if (error || !isDefiniteRefusal(status, body)) return this.retry('AVAILABILITY', 'Square write outcome is unknown');
      if (status === 404 && this.contract.branches.some(branch => branch.id === 'notFound'))
        return this.terminal('notFound', 'NOT_FOUND', 'Square resource was not found');
      if (readBackRefusal && status !== 401 && status !== 403) {
        // Square refuses a repeated transition that an earlier attempt already applied.
        const readBack = await readBackRefusal();
        if (readBack.outcome === 'confirmed') return this.success(readBack.value);
        if (readBack.outcome === 'unavailable')
          return this.retry('AVAILABILITY', 'Square refusal could not be checked against the resource');
      }
      const kind = authFailures && status === 401 ? 'AUTHENTICATION' : authFailures && status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION';
      return this.terminal('providerRejected', kind, 'Square rejected the write');
    }
    if (error && responseErrorsAreProtocol) return this.retry('PROTOCOL', 'Square response could not confirm the write');
    if (error === 'oversize') return this.retry('RESPONSE_TOO_LARGE', 'Square response exceeded its configured limit');
    if (error) return this.unavailable(confirm);
    let value: Output;
    try { value = decode(body, status); }
    catch (decodeError) {
      if (decodeError instanceof UnconfirmedWriteResponse && confirmUnmatched) {
        const confirmed = await confirmUnmatched();
        if (confirmed !== undefined) return this.success(confirmed);
      }
      return this.retry('PROTOCOL', 'Square response could not confirm the write');
    }
    return this.success(value);
  }

  protected invalid(message: string): MutationAttempt<Output> {
    return this.terminal('defect', 'VALIDATION', message);
  }

  private async unavailable(confirm?: () => Promise<Output | undefined>, delay = 0): Promise<MutationAttempt<Output>> {
    const value = await confirm?.();
    return value !== undefined ? this.success(value) : this.retry('AVAILABILITY', 'Square write outcome is unavailable', delay);
  }

  private success(value: Output): MutationAttempt<Output> {
    return newMutationBranch(this.contract.branches[0]!.id, value);
  }

  private terminal(branch: string, kind: Failure['kind'], message: string): MutationAttempt<Output> {
    return newMutationBranch(branch, this.empty(), {}, this.failure(kind, message));
  }

  private retry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }

  private failure(kind: Failure['kind'], message: string): Failure {
    return { kind, provider: 'square', operation: this.contract.operation.operationId, message };
  }
}

interface PaymentOptions {
  payload?: Record<string, unknown>;
  paymentId?: string;
  confirmationStatus?: string;
}

abstract class PaymentMutation<Input> extends SquareMutation<Input, models.Payment> {
  protected sendPayment(
    call: Call, method: string, path: string, options: PaymentOptions = {},
  ): Promise<MutationAttempt<models.Payment>> {
    const { paymentId, confirmationStatus, payload } = options;
    const matches = (payment: models.Payment): boolean =>
      (!paymentId || payment.id === paymentId) && (!confirmationStatus || payment.status === confirmationStatus);
    const decode = (body: Uint8Array): models.Payment => {
      const payment = decodePaymentResponse(body);
      if (!matches(payment)) throw new TypeError('Square returned a different payment or payment status');
      return payment;
    };
    const readBack = async (): Promise<ReadBack<models.Payment>> => {
      const outcome = await this.client.getPayment().invoke(call, { paymentId: paymentId! });
      if (outcome.kind !== 'branch' || outcome.branch !== 'found' || outcome.value.id !== paymentId) return { outcome: 'unavailable' };
      return matches(outcome.value) ? { outcome: 'confirmed', value: outcome.value } : { outcome: 'contradicted' };
    };
    const confirm = async (): Promise<models.Payment | undefined> => {
      const result = await readBack();
      return result.outcome === 'confirmed' ? result.value : undefined;
    };
    return this.send(call, method, path, decode, { authFailures: true, honorServerDelay: false,
      ...(payload === undefined ? {} : { payload }), ...(confirmationStatus ? { confirm, readBackRefusal: readBack } : {}) });
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function isDefiniteRefusal(status: number, body: Uint8Array): boolean {
  if (!refusalStatuses.has(status)) return false;
  let envelope: unknown;
  try { envelope = JSON.parse(Buffer.from(body).toString('utf8')); }
  catch { return false; }
  if (!isRecord(envelope) || Object.keys(envelope).length !== 1 || !Array.isArray(envelope.errors)) return false;
  const [first] = envelope.errors as unknown[];
  return isRecord(first) && typeof first.category === 'string' && !!first.category
    && typeof first.code === 'string' && !!first.code && envelope.errors.every((entry: unknown) =>
      entry === null || (isRecord(entry) && ['category', 'code'].every(field => entry[field] == null || typeof entry[field] === 'string')));
}

function positiveMoney(amount: models.Money): boolean {
  return Number.isSafeInteger(amount.amount) && amount.amount > 0 && !!amount.currency;
}

function emptyPayment(): models.Payment {
  return { id: '', status: '', amount_money: { amount: 0, currency: '' } };
}

/** Record a cash or external Square payment. */
export class CreatePaymentOperation extends PaymentMutation<models.CreatePaymentInput> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.CreatePaymentDefinition, emptyPayment); }

  /** Send a cash or external payment with the stable call key. */
  invoke(call: Call, input: models.CreatePaymentInput): Promise<MutationAttempt<models.Payment>> {
    if (!['CASH', 'EXTERNAL'].includes(input.sourceId) || !positiveMoney(input.amountMoney))
      return Promise.resolve(this.invalid('a cash or external source and positive payment amount are required'));
    return this.sendPayment(call, 'POST', '/payments', {
      payload: { source_id: input.sourceId, amount_money: input.amountMoney, idempotency_key: call.idempotencyKey ?? '' },
    });
  }
}

/** Replace the amount of an approved Square payment. */
export class UpdatePaymentOperation extends PaymentMutation<models.UpdatePaymentInput> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.UpdatePaymentDefinition, emptyPayment); }

  /** Send an absolute amount replacement with the stable call key. */
  invoke(call: Call, input: models.UpdatePaymentInput): Promise<MutationAttempt<models.Payment>> {
    if (!isValidPathSegment(input.paymentId) || !positiveMoney(input.amountMoney))
      return Promise.resolve(this.invalid('a payment ID and positive payment amount are required'));
    return this.sendPayment(call, 'PUT', `/payments/${escapePathSegment(input.paymentId)}`, {
      payload: { payment: { amount_money: input.amountMoney }, idempotency_key: call.idempotencyKey ?? '' },
      paymentId: input.paymentId,
    });
  }
}

/** Void an approved Square payment. */
export class CancelPaymentOperation extends PaymentMutation<models.CancelPaymentInput> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.CancelPaymentDefinition, emptyPayment); }

  /** Void one payment and confirm a lost response by reading its status. */
  invoke(call: Call, input: models.CancelPaymentInput): Promise<MutationAttempt<models.Payment>> {
    if (!isValidPathSegment(input.paymentId)) return Promise.resolve(this.invalid('a Square payment ID is required'));
    return this.sendPayment(call, 'POST', `/payments/${escapePathSegment(input.paymentId)}/cancel`, {
      paymentId: input.paymentId, confirmationStatus: 'CANCELED',
    });
  }
}

/** Capture an approved Square payment. */
export class CompletePaymentOperation extends PaymentMutation<models.CompletePaymentInput> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.CompletePaymentDefinition, emptyPayment); }

  /** Capture one payment and confirm a lost response by reading its status. */
  invoke(call: Call, input: models.CompletePaymentInput): Promise<MutationAttempt<models.Payment>> {
    if (!isValidPathSegment(input.paymentId)) return Promise.resolve(this.invalid('a Square payment ID is required'));
    return this.sendPayment(call, 'POST', `/payments/${escapePathSegment(input.paymentId)}/complete`, {
      payload: {}, paymentId: input.paymentId, confirmationStatus: 'COMPLETED',
    });
  }
}

/** Refund part or all of a completed Square payment. */
export class RefundPaymentOperation extends SquareMutation<models.RefundPaymentInput, models.Refund> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.RefundPaymentDefinition, () => ({ ...emptyPayment(), payment_id: '' }));
  }

  /** Send a refund with the stable call key. */
  invoke(call: Call, input: models.RefundPaymentInput): Promise<MutationAttempt<models.Refund>> {
    if (!isValidPathSegment(input.paymentId) || !positiveMoney(input.amountMoney))
      return Promise.resolve(this.invalid('a payment ID and positive refund amount are required'));
    return this.send(call, 'POST', '/refunds', body => typedResource(JSON.parse(Buffer.from(body).toString('utf8')), 'refund', refund), {
      payload: { payment_id: input.paymentId, amount_money: input.amountMoney, idempotency_key: call.idempotencyKey ?? '' },
      authFailures: true,
    });
  }
}

const decimalQuantity = /^[0-9]+(?:\.[0-9]+)?$/;
const calendarDate = /^([0-9]{4})-([0-9]{2})-([0-9]{2})$/;
const countTimestamp = /^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))$/;

function isCalendarDate(year: number, month: number, day: number): boolean {
  const date = new Date(0);
  date.setUTCFullYear(year, month - 1, day);
  return date.getUTCFullYear() === year && date.getUTCMonth() === month - 1 && date.getUTCDate() === day;
}

function isValidInvoiceDate(value: string): boolean {
  const parts = calendarDate.exec(value);
  return !!parts && parts[0] === value && isCalendarDate(Number(parts[1]), Number(parts[2]), Number(parts[3]));
}

function isValidCountTimestamp(value: string): boolean {
  const parts = countTimestamp.exec(value);
  return !!parts && parts[0] === value
    && isCalendarDate(Number(parts[1]), Number(parts[2]), Number(parts[3]))
    && Number(parts[4]) <= 23 && Number(parts[5]) <= 59 && Number(parts[6]) <= 59
    && Number(parts[7] ?? 0) <= 24 && Number(parts[8] ?? 0) <= 60;
}

function isValidOrderQuantity(value: string): boolean {
  const quantity = Number(value);
  return decimalQuantity.exec(value)?.[0] === value && quantity > 0 && Number.isFinite(quantity);
}

function isValidInvoiceTarget(id: string, version: number): boolean {
  return isValidPathSegment(id) && Number.isInteger(version) && version >= 0 && version < 2 ** 31;
}

function customerFields(input: models.CreateCustomerInput | models.UpdateCustomerInput): Record<string, string> {
  return {
    ...(input.givenName ? { given_name: input.givenName } : {}),
    ...(input.familyName ? { family_name: input.familyName } : {}),
    ...(input.emailAddress ? { email_address: input.emailAddress } : {}),
  };
}

function readDocument(body: Uint8Array): unknown {
  return JSON.parse(Buffer.from(body).toString('utf8'));
}

function customerDocument(body: Uint8Array): models.Customer {
  return typedResource(readDocument(body), 'customer', customer);
}

function orderDocument(body: Uint8Array): models.Order {
  return typedResource(readDocument(body), 'order', order);
}

function invoiceDocument(body: Uint8Array): models.Invoice {
  return { invoice: identified(readDocument(body), 'invoice') };
}

function catalogDocument(body: Uint8Array): models.CatalogObject {
  return { object: identified(readDocument(body), 'object') };
}

function deletedCatalogObjects(body: Uint8Array): models.DeletedCatalogObjects {
  const document = readDocument(body);
  const ids: unknown = isRecord(document) ? document.deleted_object_ids : undefined;
  if (!Array.isArray(ids) || ids.length === 0 || ids.some(value => value !== null && typeof value !== 'string'))
    throw new TypeError('Square did not return deleted object IDs');
  return { deletedObjectIds: (ids as Array<string | null>).map(value => value ?? '') };
}

function emptyOrder(): models.Order {
  return { id: '', location_id: '', state: '', version: 0 };
}

function emptyInvoice(): models.Invoice {
  return { invoice: {} };
}

function isEmptyObject(value: unknown): boolean {
  return isRecord(value) && Object.keys(value).length === 0;
}

/** Create one customer with a stable provider key. */
export class CreateCustomerOperation extends SquareMutation<models.CreateCustomerInput, models.Customer> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.CreateCustomerDefinition, () => ({ id: '' }));
  }

  /** Create a customer using the supplied profile fields. */
  invoke(call: Call, input: models.CreateCustomerInput): Promise<MutationAttempt<models.Customer>> {
    const fields = customerFields(input);
    if (Object.keys(fields).length === 0) return Promise.resolve(this.invalid('a customer name or email address is required'));
    return this.send(call, 'POST', '/customers', customerDocument, {
      payload: { ...fields, ...(input.referenceId ? { reference_id: input.referenceId } : {}),
        idempotency_key: call.idempotencyKey ?? '' },
    });
  }
}

/** Replace selected customer profile fields by ID. */
export class UpdateCustomerOperation extends SquareMutation<models.UpdateCustomerInput, models.Customer> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.UpdateCustomerDefinition, () => ({ id: '' }));
  }

  /** Send nonblank replacement fields. */
  invoke(call: Call, input: models.UpdateCustomerInput): Promise<MutationAttempt<models.Customer>> {
    const fields = customerFields(input);
    if (!isValidPathSegment(input.customerId) || Object.keys(fields).length === 0)
      return Promise.resolve(this.invalid('a customer ID and a replacement field are required'));
    return this.send(call, 'PUT', `/customers/${escapePathSegment(input.customerId)}`, customerDocument, { payload: fields });
  }
}

/** Delete one customer by ID. */
export class DeleteCustomerOperation extends SquareMutation<models.DeleteCustomerInput, models.DeletedCustomer> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.DeleteCustomerDefinition, () => ({ customerId: '' }));
  }

  /** Delete one customer and require an empty acknowledgement. */
  invoke(call: Call, input: models.DeleteCustomerInput): Promise<MutationAttempt<models.DeletedCustomer>> {
    if (!isValidPathSegment(input.customerId)) return Promise.resolve(this.invalid('a customer ID is required'));
    return this.send(call, 'DELETE', `/customers/${escapePathSegment(input.customerId)}`, (body, status) => {
      if (status === 204) {
        if (body.length !== 0) throw new TypeError('Square did not confirm customer deletion');
      } else {
        const document = readDocument(body);
        if (document !== null && !isEmptyObject(document)) throw new TypeError('Square did not confirm customer deletion');
      }
      return { customerId: input.customerId };
    }, { responseErrorsAreProtocol: true });
  }
}

/** Create an order with one custom-priced line item. */
export class CreateOrderOperation extends SquareMutation<models.CreateOrderInput, models.Order> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.CreateOrderDefinition, emptyOrder);
  }

  /** Create an order using a location and a positive decimal quantity. */
  invoke(call: Call, input: models.CreateOrderInput): Promise<MutationAttempt<models.Order>> {
    const money = input.basePriceMoney;
    if (!isValidPathSegment(input.locationId) || !input.lineItemName || !isValidOrderQuantity(input.quantity)
      || !Number.isSafeInteger(money.amount) || money.amount < 0 || !money.currency)
      return Promise.resolve(this.invalid('a location, item, positive decimal quantity, and price are required'));
    return this.send(call, 'POST', '/orders', orderDocument, { payload: {
      order: { location_id: input.locationId,
        line_items: [{ name: input.lineItemName, quantity: input.quantity, base_price_money: money }],
        ...(input.referenceId ? { reference_id: input.referenceId } : {}) },
      idempotency_key: call.idempotencyKey ?? '',
    } });
  }
}

/** Replace an open order's external reference at its current version. */
export class UpdateOrderOperation extends SquareMutation<models.UpdateOrderInput, models.Order> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.UpdateOrderDefinition, emptyOrder);
  }

  /** Confirm that the provider returned the requested order and reference. */
  invoke(call: Call, input: models.UpdateOrderInput): Promise<MutationAttempt<models.Order>> {
    if (!isValidPathSegment(input.orderId) || !Number.isSafeInteger(input.version) || input.version <= 0 || !input.referenceId)
      return Promise.resolve(this.invalid('an order ID, positive version, and reference are required'));
    const payload = { order: { version: input.version, reference_id: input.referenceId }, idempotency_key: call.idempotencyKey ?? '' };
    const confirms = (candidate: models.Order): boolean =>
      candidate.id === input.orderId && candidate.reference_id === input.referenceId;
    // Square replays a reused idempotency key's stored response, so read the order instead.
    const confirmUnmatched = async (): Promise<models.Order | undefined> => {
      const outcome = await this.client.getOrder().invoke(call, { orderId: input.orderId });
      return outcome.kind === 'branch' && outcome.branch === 'found' && confirms(outcome.value) ? outcome.value : undefined;
    };
    return this.send(call, 'PUT', `/orders/${escapePathSegment(input.orderId)}`, body => {
      const confirmed = orderDocument(body);
      if (!confirms(confirmed)) throw new UnconfirmedWriteResponse('Square did not confirm the requested order reference');
      return confirmed;
    }, { payload, confirmUnmatched });
  }
}

/** Replace a Square ITEM while keeping the supplied fields and variations. */
export class UpsertCatalogObjectOperation extends SquareMutation<models.UpsertCatalogObjectInput, models.CatalogObject> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.UpsertCatalogObjectDefinition, () => ({ object: {} }));
  }

  /** Send the complete provider object with a stable write key. */
  invoke(call: Call, input: models.UpsertCatalogObjectInput): Promise<MutationAttempt<models.CatalogObject>> {
    const item = input.object;
    if (!isRecord(item) || item.type !== 'ITEM' || typeof item.id !== 'string' || !item.id
      || !isRecord(item.item_data) || item.item_data.name == null)
      return Promise.resolve(this.invalid('a complete Square ITEM object is required'));
    return this.send(call, 'POST', '/catalog/object', catalogDocument, {
      payload: { object: item, idempotency_key: call.idempotencyKey ?? '' },
    });
  }
}

/** Delete an object and return IDs of the deleted objects and their dependents. */
export class DeleteCatalogObjectOperation extends SquareMutation<models.DeleteCatalogObjectInput, models.DeletedCatalogObjects> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.DeleteCatalogObjectDefinition, () => ({ deletedObjectIds: [] }));
  }

  /** Delete the selected catalog object. */
  invoke(call: Call, input: models.DeleteCatalogObjectInput): Promise<MutationAttempt<models.DeletedCatalogObjects>> {
    if (!isValidPathSegment(input.objectId)) return Promise.resolve(this.invalid('a catalog object ID is required'));
    return this.send(call, 'DELETE', `/catalog/object/${escapePathSegment(input.objectId)}`, deletedCatalogObjects);
  }
}

/** Create a draft invoice for the balance of a Square order. */
export class CreateInvoiceOperation extends SquareMutation<models.CreateInvoiceInput, models.Invoice> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.CreateInvoiceDefinition, emptyInvoice);
  }

  /** Create an email-delivered balance invoice for the supplied customer. */
  invoke(call: Call, input: models.CreateInvoiceInput): Promise<MutationAttempt<models.Invoice>> {
    if (![input.orderId, input.locationId, input.customerId].every(isValidPathSegment) || !isValidInvoiceDate(input.dueDate))
      return Promise.resolve(this.invalid('valid IDs and a calendar due date in YYYY-MM-DD format are required'));
    const invoice = { order_id: input.orderId, location_id: input.locationId,
      primary_recipient: { customer_id: input.customerId },
      payment_requests: [{ request_type: 'BALANCE', due_date: input.dueDate }],
      delivery_method: 'EMAIL', accepted_payment_methods: { card: true } };
    return this.send(call, 'POST', '/invoices', invoiceDocument, {
      payload: { invoice, idempotency_key: call.idempotencyKey ?? '' },
    });
  }
}

/** Replace an invoice description at the supplied version. */
export class UpdateInvoiceOperation extends SquareMutation<models.UpdateInvoiceInput, models.Invoice> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.UpdateInvoiceDefinition, emptyInvoice);
  }

  /** Send the replacement description, including a blank value. */
  invoke(call: Call, input: models.UpdateInvoiceInput): Promise<MutationAttempt<models.Invoice>> {
    if (!isValidInvoiceTarget(input.invoiceId, input.version))
      return Promise.resolve(this.invalid('an invoice ID and nonnegative version are required'));
    return this.send(call, 'PUT', `/invoices/${escapePathSegment(input.invoiceId)}`, invoiceDocument, {
      payload: { invoice: { description: input.description, version: input.version }, idempotency_key: call.idempotencyKey ?? '' },
    });
  }
}

/** Publish a draft invoice at the supplied version. */
export class PublishInvoiceOperation extends SquareMutation<models.PublishInvoiceInput, models.Invoice> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.PublishInvoiceDefinition, emptyInvoice);
  }

  /** Publish with the stable provider key. */
  invoke(call: Call, input: models.PublishInvoiceInput): Promise<MutationAttempt<models.Invoice>> {
    if (!isValidInvoiceTarget(input.invoiceId, input.version))
      return Promise.resolve(this.invalid('an invoice ID and nonnegative version are required'));
    return this.send(call, 'POST', `/invoices/${escapePathSegment(input.invoiceId)}/publish`, invoiceDocument, {
      payload: { version: input.version, idempotency_key: call.idempotencyKey ?? '' },
    });
  }
}

/** Cancel a published invoice at the supplied version. */
export class CancelInvoiceOperation extends SquareMutation<models.CancelInvoiceInput, models.Invoice> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.CancelInvoiceDefinition, emptyInvoice);
  }

  /** Cancel the selected version of the invoice. */
  invoke(call: Call, input: models.CancelInvoiceInput): Promise<MutationAttempt<models.Invoice>> {
    if (!isValidInvoiceTarget(input.invoiceId, input.version))
      return Promise.resolve(this.invalid('an invoice ID and nonnegative version are required'));
    return this.send(call, 'POST', `/invoices/${escapePathSegment(input.invoiceId)}/cancel`, invoiceDocument, {
      payload: { version: input.version },
    });
  }
}

/** Delete a draft invoice at the supplied version. */
export class DeleteInvoiceOperation extends SquareMutation<models.DeleteInvoiceInput, models.DeletedInvoice> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.DeleteInvoiceDefinition, () => ({ invoiceId: '' }));
  }

  /** Delete the selected version and require an empty JSON object. */
  invoke(call: Call, input: models.DeleteInvoiceInput): Promise<MutationAttempt<models.DeletedInvoice>> {
    if (!isValidInvoiceTarget(input.invoiceId, input.version))
      return Promise.resolve(this.invalid('an invoice ID and nonnegative version are required'));
    const path = withQuery(`/invoices/${escapePathSegment(input.invoiceId)}`, { version: String(input.version) });
    return this.send(call, 'DELETE', path, body => {
      if (!isEmptyObject(readDocument(body))) throw new TypeError('Square did not confirm invoice deletion');
      return { invoiceId: input.invoiceId };
    });
  }
}

/** Reconcile one physical inventory count at a fixed observation time. */
export class SetInventoryPhysicalCountOperation extends SquareMutation<models.SetInventoryPhysicalCountInput, models.InventoryCounts> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, definitions.SetInventoryPhysicalCountDefinition, () => ({ counts: [], cursor: '' }));
  }

  /** Use the unmodified Dex call ID as the Square inventory idempotency key. */
  idempotencyKey(callID: string, input: models.SetInventoryPhysicalCountInput): string {
    void input;
    return callID;
  }

  /** Reconcile a count without changing the observation time on retry. */
  invoke(call: Call, input: models.SetInventoryPhysicalCountInput): Promise<MutationAttempt<models.InventoryCounts>> {
    if (!isValidPathSegment(input.catalogObjectId) || !isValidPathSegment(input.locationId)
      || decimalQuantity.exec(input.quantity)?.[0] !== input.quantity || !isValidCountTimestamp(input.occurredAt))
      return Promise.resolve(this.invalid('valid IDs, a nonnegative decimal quantity, and RFC3339 time are required'));
    const count = { catalog_object_id: input.catalogObjectId, location_id: input.locationId,
      state: 'IN_STOCK', quantity: input.quantity, occurred_at: input.occurredAt };
    return this.send(call, 'POST', '/inventory/changes/batch-create', body => {
      const counts = inventoryCounts(readDocument(body));
      if (!counts.counts?.length) throw new TypeError('Square did not return reconciled inventory counts');
      return counts;
    }, {
      payload: { idempotency_key: call.idempotencyKey ?? '', changes: [{ type: 'PHYSICAL_COUNT', physical_count: count }] },
    });
  }
}
