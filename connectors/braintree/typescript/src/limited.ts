// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash, randomBytes } from 'node:crypto';
import { constants } from 'node:fs';
import { open, realpath } from 'node:fs/promises';
import { isAbsolute, join, relative, sep } from 'node:path';
import { definitionMaxSends, newMutationBranch, newMutationUncertain, type Call, type MutationAttempt, type MutationDefinition } from '@superdurable/connectors-sdk';
import { newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { isValidGraphQLID, type BraintreeClient, type Exchange } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { BraintreeMutation, customerProfile, isDefiniteRefusal, isValidCustomerEmail } from './mutations.js';
import { dispute, disputeStatuses, isValidByteLength, isValidOrderID, object, string } from './queries.js';

type Fields = Record<string, unknown>;
interface DisputeRecovery<Output> {
  disputeID: string;
  confirm: (profile: models.DisputeProfile) => Output | undefined;
}

abstract class LimitedMutation<Input, Output> extends BraintreeMutation<Input, Output> {
  constructor(
    client: BraintreeClient, contract: MutationDefinition, query: string, empty: () => Output, success: string,
    private readonly allowsBlindResend = true, hasNotFoundBranch = true,
  ) {
    super(client, contract, query, empty, success, false, hasNotFoundBranch);
  }

  protected async limited(
    call: Call, values: Fields, decode: (payload: unknown) => Output, recovery?: DisputeRecovery<Output>,
    fileInput?: models.CreateDisputeFileEvidenceInput,
  ): Promise<MutationAttempt<Output>> {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
    catch { return this.branch('defect', 'LOCAL_DEFECT', 'Braintree dispatch checkpoint is unavailable'); }
    const decision = await fence.decide();
    if (decision.kind === 'failClosed') return this.retry('TRANSPORT', 'Braintree dispatch checkpoint could not be trusted');
    const prior = decision.priorSendUpperBound ?? 0;
    if (recovery && prior > 0 && decision.marker?.state !== 'canResend') {
      const lookup = await this.client.getDispute().invoke(call, { disputeId: recovery.disputeID });
      if (lookup.kind !== 'branch' || lookup.branch !== 'found' || !disputeStatuses.has(lookup.value.status)) {
        return this.retry('AVAILABILITY', 'Braintree dispute read-back is unavailable');
      }
      const recovered = recovery.confirm(lookup.value);
      if (recovered !== undefined) return newMutationBranch(this.success, recovered);
      if (lookup.value.status !== 'OPEN') return this.uncertain('Braintree dispute changed status after an unknown send');
    }
    if (decision.kind === 'readBackRequired' || (!this.allowsBlindResend && decision.kind !== 'sendAllowed')) {
      return this.uncertain('Braintree write remains unconfirmed');
    }

    const variables = { input: { clientMutationId: call.id, ...values } };
    let file: EvidenceMultipart | undefined;
    if (fileInput) {
      try { file = await evidenceMultipart(this.client.evidenceDirectory, this.query, variables, fileInput); }
      catch {
        return prior ? this.retry('TRANSPORT', 'an earlier possible Braintree write remains unconfirmed')
          : this.invalid('file evidence is unavailable or invalid');
      }
    }
    let response: Exchange;
    try {
      response = await fence.dispatch(signal => file
        ? this.client.postGraphQL(call, file.body, file.contentType, signal)
        : this.client.graphQL(call, this.query, variables, signal));
    } catch {
      return this.retry('AVAILABILITY', 'Braintree dispatch was deferred');
    }
    if (response.status === 429 || response.status === 503 || (prior === 0 && isDefiniteRefusal(response))) {
      try { await fence.recordCanResend(); }
      catch { return this.retry('AVAILABILITY', 'Braintree resend checkpoint is unavailable'); }
    }
    return this.complete(response, prior > 0, decode);
  }

  private uncertain(message: string): MutationAttempt<Output> {
    return newMutationUncertain(this.empty(), this.failure('TRANSPORT', message));
  }
}

/** Create a customer under a durable send cap. */
export class CreateCustomerOperation extends LimitedMutation<models.CreateCustomerInput, models.CustomerProfile> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, definitions.CreateCustomerDefinition,
      'mutation CreateCustomer($input: CreateCustomerInput!) { createCustomer(input: $input) { customer { id firstName lastName email } } }',
      () => ({ id: '', firstName: '', lastName: '', email: '' }), 'created', true, false);
  }

  /** Create one customer from the supplied contact fields. */
  async invoke(call: Call, input: models.CreateCustomerInput): Promise<MutationAttempt<models.CustomerProfile>> {
    const { firstName = '', lastName = '', email = '' } = input;
    if (!isValidOrderID(firstName) || !isValidOrderID(lastName) || !isValidCustomerEmail(email)) return this.invalid('customer contact fields are invalid');
    return this.limited(call, { customer: { firstName, lastName, email } }, customerProfile);
  }
}

abstract class PaymentMethodMutation<Input> extends LimitedMutation<Input, models.PaymentMethodProfile> {
  constructor(client: BraintreeClient, contract: MutationDefinition, query: string, success: string) {
    super(client, contract, query, () => ({ id: '', usage: '' }), success);
  }

  protected paymentMethod(call: Call, values: Fields, expectedID = ''): Promise<MutationAttempt<models.PaymentMethodProfile>> {
    return this.limited(call, values, payload => paymentProfile(payload, expectedID));
  }
}

/** Vault one payment method under a durable send cap. */
export class VaultPaymentMethodOperation extends PaymentMethodMutation<models.VaultPaymentMethodInput> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, definitions.VaultPaymentMethodDefinition,
      'mutation VaultPaymentMethod($input: VaultPaymentMethodInput!) { vaultPaymentMethod(input: $input) { paymentMethod { id usage } } }', 'vaulted');
  }

  /** Vault the supplied payment method for an optional customer. */
  async invoke(call: Call, input: models.VaultPaymentMethodInput): Promise<MutationAttempt<models.PaymentMethodProfile>> {
    const { paymentMethodId, customerId = '' } = input;
    if (!isValidGraphQLID(paymentMethodId) || (customerId && !isValidGraphQLID(customerId))) return this.invalid('payment method input is invalid');
    return this.paymentMethod(call, { paymentMethodId, ...(customerId ? { customerId } : {}) });
  }
}

/** Update the cardholder name of a vaulted payment method. */
export class UpdateCreditCardCardholderNameOperation extends PaymentMethodMutation<models.UpdateCreditCardCardholderNameInput> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, definitions.UpdateCreditCardCardholderNameDefinition,
      'mutation UpdateCreditCardCardholderName($input: UpdateCreditCardCardholderNameInput!) { updateCreditCardCardholderName(input: $input) { paymentMethod { id usage } } }', 'updated');
  }

  /** Set the name and confirm the payment method identity. */
  async invoke(call: Call, input: models.UpdateCreditCardCardholderNameInput): Promise<MutationAttempt<models.PaymentMethodProfile>> {
    const { paymentMethodId, cardholderName } = input;
    if (!isValidGraphQLID(paymentMethodId) || !cardholderName || !isValidOrderID(cardholderName)) return this.invalid('payment method input is invalid');
    return this.paymentMethod(call, { paymentMethodId, cardholderName }, paymentMethodId);
  }
}

/** Update expiration metadata for a vaulted payment method. */
export class UpdateCreditCardExpirationDateOperation extends PaymentMethodMutation<models.UpdateCreditCardExpirationDateInput> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, definitions.UpdateCreditCardExpirationDateDefinition,
      'mutation UpdateCreditCardExpirationDate($input: UpdateCreditCardExpirationDateInput!) { updateCreditCardExpirationDate(input: $input) { paymentMethod { id usage } } }', 'updated');
  }

  /** Set the expiration month and year. */
  async invoke(call: Call, input: models.UpdateCreditCardExpirationDateInput): Promise<MutationAttempt<models.PaymentMethodProfile>> {
    const { paymentMethodId, expirationMonth, expirationYear } = input;
    if (!isValidGraphQLID(paymentMethodId) || !/^(?:0[1-9]|1[0-2]|\+[1-9])$/.test(expirationMonth) || !/^[2-9][0-9]{3}$/.test(expirationYear)) {
      return this.invalid('payment method input is invalid');
    }
    return this.paymentMethod(call, { paymentMethodId, expirationMonth, expirationYear }, paymentMethodId);
  }
}

/** Update billing address metadata for a vaulted payment method. */
export class UpdateCreditCardBillingAddressOperation extends PaymentMethodMutation<models.UpdateCreditCardBillingAddressInput> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, definitions.UpdateCreditCardBillingAddressDefinition,
      'mutation UpdateCreditCardBillingAddress($input: UpdateCreditCardBillingAddressInput!) { updateCreditCardBillingAddress(input: $input) { paymentMethod { id usage } } }', 'updated');
  }

  /** Set the billing address fields and confirm the payment method identity. */
  async invoke(call: Call, input: models.UpdateCreditCardBillingAddressInput): Promise<MutationAttempt<models.PaymentMethodProfile>> {
    const { paymentMethodId, addressLine1, city, state, postalCode, countryCode } = input;
    if (!isValidGraphQLID(paymentMethodId) || !isNonblankBounded(addressLine1, 255) || !isNonblankBounded(city, 255) ||
      !isValidByteLength(state, 255) || !isNonblankBounded(postalCode, 9) || !isValidByteLength(countryCode, 2) || Buffer.byteLength(countryCode) !== 2) {
      return this.invalid('payment method input is invalid');
    }
    return this.paymentMethod(call, { paymentMethodId, billingAddress: {
      addressLine1, adminArea2: city, adminArea1: state, postalCode, countryCode,
    } }, paymentMethodId);
  }
}

abstract class DisputeStatus extends LimitedMutation<models.GetDisputeInput, models.DisputeProfile> {
  constructor(client: BraintreeClient, contract: MutationDefinition, query: string, success: string, private readonly desiredStatus: string) {
    super(client, contract, query, () => ({ id: '', status: '' }), success, false);
  }

  /** Apply the requested status and recover a previously confirmed result. */
  async invoke(call: Call, input: models.GetDisputeInput): Promise<MutationAttempt<models.DisputeProfile>> {
    const { disputeId } = input;
    if (!isValidGraphQLID(disputeId)) return this.invalid('disputeId is invalid');
    return this.limited(call, { disputeId }, payload => {
      const profile = dispute(object(object(payload).dispute));
      if (profile.id !== disputeId || profile.status !== this.desiredStatus) throw new TypeError('Braintree dispute identity or status differs');
      return profile;
    }, { disputeID: disputeId, confirm: profile => profile.status === this.desiredStatus ? profile : undefined });
  }
}

/** Accept an open dispute. */
export class AcceptDisputeOperation extends DisputeStatus {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, definitions.AcceptDisputeDefinition,
      'mutation AcceptDispute($input: AcceptDisputeInput!) { acceptDispute(input: $input) { dispute { id status replyByDate } } }', 'accepted', 'ACCEPTED');
  }
}

/** Submit a dispute and its evidence. */
export class FinalizeDisputeOperation extends DisputeStatus {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, definitions.FinalizeDisputeDefinition,
      'mutation FinalizeDispute($input: FinalizeDisputeInput!) { finalizeDispute(input: $input) { dispute { id status replyByDate } } }', 'finalized', 'DISPUTED');
  }
}

/** Attach a categorized text statement to an open dispute. */
export class CreateDisputeTextEvidenceOperation extends LimitedMutation<models.CreateDisputeTextEvidenceInput, models.DisputeTextEvidenceProfile> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, definitions.CreateDisputeTextEvidenceDefinition,
      'mutation CreateDisputeTextEvidence($input: CreateDisputeTextEvidenceInput!) { createDisputeTextEvidence(input: $input) { evidence { id category content } } }',
      () => ({ id: '' }), 'created', false);
  }

  /** Attach the statement or confirm a matching statement from an earlier call. */
  async invoke(call: Call, input: models.CreateDisputeTextEvidenceInput): Promise<MutationAttempt<models.DisputeTextEvidenceProfile>> {
    const { disputeId, category, content } = input;
    if (!isValidGraphQLID(disputeId) || !isValidCategory(category) || !isNonblankBounded(content, 4000)) return this.invalid('dispute text evidence input is invalid');
    return this.limited(call, { disputeId, category, content }, payload => {
      const item = evidence(payload, category);
      if (item.content !== content) throw new TypeError('Braintree text evidence differs');
      return item;
    }, { disputeID: disputeId, confirm: profile =>
      profile.evidence?.find(item => isValidGraphQLID(item.id) && item.category === category && item.content === content) });
  }
}

/** Upload an immutable evidence file from the configured worker directory. */
export class CreateDisputeFileEvidenceOperation extends LimitedMutation<models.CreateDisputeFileEvidenceInput, models.DisputeEvidenceProfile> {
  /** Bind the provider client. */
  constructor(client: BraintreeClient) {
    super(client, definitions.CreateDisputeFileEvidenceDefinition,
      'mutation CreateDisputeFileEvidence($input: CreateDisputeFileEvidenceInput!) { createDisputeFileEvidence(input: $input) { dispute { id } evidence { id category } } }',
      () => ({ id: '' }), 'created', false);
  }

  /** Verify the file and submit one multipart upload under the dispatch fence. */
  async invoke(call: Call, input: models.CreateDisputeFileEvidenceInput): Promise<MutationAttempt<models.DisputeEvidenceProfile>> {
    const { disputeId, category, fileName, expectedSha256 } = input;
    if (!isValidGraphQLID(disputeId) || !isValidCategory(category) || !/^[A-Za-z0-9._-]{1,255}$/.test(fileName) ||
      fileName === '.' || fileName === '..' || !/^[0-9a-f]{64}$/.test(expectedSha256)) {
      return this.invalid('dispute file evidence input is invalid');
    }
    return this.limited(call, { disputeId, category }, payload => {
      if (string(object(object(payload).dispute).id) !== disputeId) throw new TypeError('Braintree evidence dispute identity differs');
      return evidence(payload, category);
    }, undefined, input);
  }
}

function paymentProfile(payload: unknown, expectedID: string): models.PaymentMethodProfile {
  const value = object(object(payload).paymentMethod);
  const id = string(value.id), usage = string(value.usage);
  if (!isValidGraphQLID(id) || usage !== 'MULTI_USE' || (expectedID && expectedID !== id)) throw new TypeError('Braintree payment method identity or usage differs');
  return { id, usage };
}

function evidence(payload: unknown, category: string): models.DisputeEvidenceProfile {
  const value = object(object(payload).evidence);
  const id = string(value.id), content = string(value.content);
  if (!isValidGraphQLID(id) || string(value.category) !== category) throw new TypeError('Braintree evidence identity or category differs');
  return { id, category, ...(content ? { content } : {}) };
}

function isValidCategory(value: string): boolean { return /^[A-Z_]{1,64}$/.test(value); }
function isNonblankBounded(value: string, maximum: number): boolean {
  return isValidByteLength(value, maximum) && /[^\p{White_Space}]/u.test(value);
}

interface EvidenceMultipart { body: Buffer; contentType: string }
const maximumEvidenceBytes = 4 * 1024 * 1024;
const signatures = [
  { prefix: Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]), mediaType: 'image/png' },
  { prefix: Buffer.from([0xff, 0xd8, 0xff]), mediaType: 'image/jpeg' },
  { prefix: Buffer.from('%PDF-'), mediaType: 'application/pdf' },
];

async function evidenceMultipart(
  directory: string, query: string, variables: Fields, input: models.CreateDisputeFileEvidenceInput,
): Promise<EvidenceMultipart> {
  if (!directory) throw new TypeError('evidence upload is disabled');
  const root = await realpath(directory);
  const path = await realpath(join(root, input.fileName));
  const relativePath = relative(root, path);
  if (isAbsolute(relativePath) || relativePath === '..' || relativePath.startsWith(`..${sep}`)) {
    throw new TypeError('evidence file is outside the configured directory');
  }
  const file = await open(path, constants.O_RDONLY | (constants.O_NOFOLLOW ?? 0) | (constants.O_NONBLOCK ?? 0));
  let content: Buffer;
  try {
    const info = await file.stat();
    if (!info.isFile() || info.size <= 0 || info.size > maximumEvidenceBytes) throw new TypeError('invalid evidence file size or type');
    const bytes = Buffer.allocUnsafe(maximumEvidenceBytes + 1);
    let position = 0;
    while (position < bytes.length) {
      const { bytesRead } = await file.read(bytes, position, bytes.length - position, position);
      if (bytesRead === 0) break;
      position += bytesRead;
    }
    content = bytes.subarray(0, position);
  } finally { await file.close(); }
  if (!content.length || content.length > maximumEvidenceBytes || createHash('sha256').update(content).digest('hex') !== input.expectedSha256) {
    throw new TypeError('evidence digest or size differs');
  }
  const signature = signatures.find(({ prefix }) => content.subarray(0, prefix.length).equals(prefix));
  if (!signature) throw new TypeError('unsupported evidence file format');
  const boundary = randomBytes(30).toString('hex');
  const inputFields = variables.input as Record<string, unknown>;
  const orderedInput = Object.fromEntries(Object.keys(inputFields).sort().map(key => [key, inputFields[key]]));
  const operations = JSON.stringify({ query, variables: { file: null, input: orderedInput } });
  return {
    contentType: `multipart/form-data; boundary=${boundary}`,
    body: Buffer.concat([
      Buffer.from(`--${boundary}\r\nContent-Disposition: form-data; name="operations"\r\nContent-Type: application/json\r\n\r\n${operations}\r\n`),
      Buffer.from(`--${boundary}\r\nContent-Disposition: form-data; name="map"\r\n\r\n{"file_to_upload":"variables.file"}\r\n`),
      Buffer.from(`--${boundary}\r\nContent-Disposition: form-data; name="file_to_upload"; filename="${input.fileName}"\r\nContent-Type: ${signature.mediaType}\r\n\r\n`),
      content, Buffer.from(`\r\n--${boundary}--\r\n`),
    ]),
  };
}
