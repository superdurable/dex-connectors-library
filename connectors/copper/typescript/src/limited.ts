// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { definitionMaxSends, newMutationBranch, newMutationUncertain, type Call, type MutationAttempt } from '@superdurable/connectors-sdk';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import type { CopperClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { CopperMutation, isDefiniteRefusal } from './mutations.js';
import { decodeCompany, decodeLead, decodeOpportunity, decodePerson, decodeProject, decodeTask, isValidDomain, isValidEmail, object, text } from './queries.js';

type RawResponse = Awaited<ReturnType<CopperClient['request']>>;
interface Recovery<Output> {
  payload: Record<string, unknown>;
  matches: (raw: unknown, value: Output) => boolean | undefined;
}

abstract class LimitedMutation<Input, Output extends { id: number }> extends CopperMutation<Input, Output> {
  protected async create(
    call: Call, path: string, payload: Record<string, unknown>, decode: (raw: unknown) => Output,
    recovery?: Recovery<Output>, requireCheckpoint = true,
  ): Promise<MutationAttempt<Output>> {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
    catch { return this.terminal('defect', 'LOCAL_DEFECT', 'Copper dispatch fence is unavailable'); }
    const decision = await fence.decide();
    if (decision.kind === 'failClosed') return this.retry('AVAILABILITY', 'Copper dispatch checkpoint is unreadable');
    const prior = decision.priorSendUpperBound ?? 0;
    const providerID = decision.marker?.providerId ?? '';
    if (recovery && (prior > 0 || decision.kind !== 'sendAllowed')) {
      const result = await this.readSearch(call, path, providerID, decode, recovery);
      if (result) return result;
    }
    if (decision.kind !== 'sendAllowed' && !recovery && providerID) return this.readByID(call, path, providerID, decode);
    if (decision.kind === 'readBackRequired') return this.uncertain();
    let response: RawResponse;
    try { response = await fence.dispatch(signal => this.client.request(call, 'POST', path, payload, signal)); }
    catch (error) {
      if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError)
        return this.retry('AVAILABILITY', 'Copper dispatch did not start');
      return this.retry('TRANSPORT', 'Copper creation outcome is unknown');
    }
    if (response.status === 429 || response.status === 503) {
      try { await fence.recordCanResend(); }
      catch { return this.retry('AVAILABILITY', 'Copper retry checkpoint is unavailable'); }
      return this.retry(response.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Copper did not create the record', response.retryAfterMs);
    }
    if (response.error || response.status >= 500) return this.retry('TRANSPORT', 'Copper creation outcome is unknown');
    if (response.status >= 400) {
      if (prior > 0 || !isDefiniteRefusal(response)) {
        if (prior + 1 >= maxSends) return this.uncertain();
        return this.retry('AVAILABILITY', 'Copper creation outcome is unknown');
      }
      try { await fence.recordCanResend(); }
      catch { return this.retry('AVAILABILITY', 'Copper refusal checkpoint is unavailable'); }
      return this.terminal('providerRejected', 'PROVIDER_REJECTION', 'Copper rejected creation');
    }
    let value: Output;
    try {
      if (response.status !== 200) throw new TypeError('Copper did not confirm creation');
      value = decode(JSON.parse(Buffer.from(response.body).toString('utf8')));
    } catch { return this.retry('PROTOCOL', 'Copper creation response is invalid'); }
    try { await fence.recordProviderId(String(value.id)); }
    catch {
      if (requireCheckpoint) return this.retry('AVAILABILITY', 'Copper provider ID checkpoint is unavailable');
    }
    return newMutationBranch(this.branch, value);
  }

  private async readSearch(
    call: Call, path: string, providerID: string, decode: (raw: unknown) => Output, recovery: Recovery<Output>,
  ): Promise<MutationAttempt<Output> | undefined> {
    const response = await this.client.request(call, 'POST', `${path}/search`, recovery.payload);
    if (readBackUnavailable(response)) return this.retry('AVAILABILITY', 'Copper read-back is unavailable');
    if (response.status !== 200) return undefined;
    try {
      const records: unknown = JSON.parse(Buffer.from(response.body).toString('utf8'));
      if (records === null && path === '/people') return undefined;
      if (!Array.isArray(records)) throw new TypeError('Copper returned invalid search results');
      for (const record of records) {
        const value = decode(record);
        const match = recovery.matches(record, value);
        if (match === undefined) return undefined;
        if (match) return String(value.id) === providerID ? newMutationBranch(this.branch, value) : undefined;
      }
    } catch { return this.retry('AVAILABILITY', 'Copper read-back is unavailable'); }
    return undefined;
  }

  private async readByID(call: Call, path: string, providerID: string,
    decode: (raw: unknown) => Output): Promise<MutationAttempt<Output>> {
    const response = await this.client.request(call, 'GET', `${path}/${encodeURIComponent(providerID)}`, undefined, undefined, true);
    if (readBackUnavailable(response)) return this.retry('AVAILABILITY', 'Copper read-back is unavailable', response.retryAfterMs);
    if (response.status === 200) {
      try {
        const value = decode(JSON.parse(Buffer.from(response.body).toString('utf8')));
        if (String(value.id) === providerID) return newMutationBranch(this.branch, value);
      } catch { /* An invalid lookup cannot confirm the saved ID. */ }
    }
    return this.uncertain();
  }

  private uncertain(): MutationAttempt<Output> {
    return newMutationUncertain(this.empty(), this.failure('TRANSPORT', 'Copper creation outcome is unknown'));
  }
}

function readBackUnavailable(response: RawResponse): boolean {
  return Boolean(response.error) || response.status === 429 || response.status >= 500;
}

function leadEmail(value: unknown): string {
  const raw = object(value).email;
  return raw == null ? '' : text(object(raw), 'email');
}

/** Create a Copper company. */
export class CreateCompanyOperation extends LimitedMutation<models.CreateCompanyInput, models.CompanyMetadata> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.CreateCompanyDefinition, () => ({"id": 0, "name": ""}), 'created');
  }

  /** Validate input and dispatch a bounded create. */
  async invoke(call: Call, input: models.CreateCompanyInput): Promise<MutationAttempt<models.CompanyMetadata>> {
    if (!input.name.trim() || Buffer.byteLength(input.name) > 255 || !isValidDomain(input.emailDomain)) return this.invalid();
    return this.create(call, '/companies', { name: input.name, email_domain: input.emailDomain }, decodeCompany, { payload: { email_domains: input.emailDomain },
      matches: (_, value) => {
        if (value.emailDomain?.toLowerCase() !== input.emailDomain.toLowerCase()) return false;
        return value.name === input.name ? true : undefined;
      } });
  }
}

/** Create a Copper person. */
export class CreatePersonOperation extends LimitedMutation<models.CreatePersonInput, models.PersonMetadata> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.CreatePersonDefinition, () => ({"id": 0, "name": ""}), 'created');
  }

  /** Validate input and dispatch a bounded create. */
  async invoke(call: Call, input: models.CreatePersonInput): Promise<MutationAttempt<models.PersonMetadata>> {
    if (!input.name.trim() || !input.email.includes("@") || /[\r\n]/.test(input.email)) return this.invalid();
    return this.create(call, '/people', { name: input.name, emails: [{ email: input.email, category: "work" }] }, decodePerson, { payload: { email: input.email },
      matches: (_, value) => value.email?.toLowerCase() === input.email.toLowerCase() && value.name === input.name }, false);
  }
}

/** Create a Copper task. */
export class CreateTaskOperation extends LimitedMutation<models.CreateTaskInput, models.TaskMetadata> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.CreateTaskDefinition, () => ({"id": 0, "name": "", "status": ""}), 'created');
  }

  /** Validate input and dispatch a bounded create. */
  async invoke(call: Call, input: models.CreateTaskInput): Promise<MutationAttempt<models.TaskMetadata>> {
    if (!input.name.trim() || Buffer.byteLength(input.name) > 255) return this.invalid();
    return this.create(call, '/tasks', { name: input.name }, decodeTask);
  }
}

/** Create a Copper project. */
export class CreateProjectOperation extends LimitedMutation<models.CreateProjectInput, models.ProjectMetadata> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.CreateProjectDefinition, () => ({"id": 0, "name": "", "status": ""}), 'created');
  }

  /** Validate input and dispatch a bounded create. */
  async invoke(call: Call, input: models.CreateProjectInput): Promise<MutationAttempt<models.ProjectMetadata>> {
    if (!input.name.trim() || Buffer.byteLength(input.name) > 255) return this.invalid();
    return this.create(call, '/projects', { name: input.name }, decodeProject, { payload: { name: input.name },
      matches: (_, value) => value.name === input.name });
  }
}

/** Create a Copper opportunity. */
export class CreateOpportunityOperation extends LimitedMutation<models.CreateOpportunityInput, models.OpportunityMetadata> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.CreateOpportunityDefinition, () => ({"id": 0, "name": "", "status": ""}), 'created');
  }

  /** Validate input and dispatch a bounded create. */
  async invoke(call: Call, input: models.CreateOpportunityInput): Promise<MutationAttempt<models.OpportunityMetadata>> {
    if (!input.name.trim() || Buffer.byteLength(input.name) > 255) return this.invalid();
    return this.create(call, '/opportunities', { name: input.name }, decodeOpportunity, { payload: { name: input.name },
      matches: (_, value) => value.name === input.name });
  }
}

/** Create a Copper lead. */
export class CreateLeadOperation extends LimitedMutation<models.CreateLeadInput, models.LeadMetadata> {
  /** Bind the provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.CreateLeadDefinition, () => ({"id": 0, "name": "", "status": "", "companyName": ""}), 'created');
  }

  /** Validate input and dispatch a bounded create. */
  async invoke(call: Call, input: models.CreateLeadInput): Promise<MutationAttempt<models.LeadMetadata>> {
    if (!input.name.trim() || Buffer.byteLength(input.name) > 255 || !isValidEmail(input.email)) return this.invalid();
    return this.create(call, '/leads', { name: input.name, email: { email: input.email, category: "work" } }, decodeLead, { payload: { emails: input.email },
      matches: (raw, value) => leadEmail(raw).toLowerCase() === input.email.toLowerCase() && value.name === input.name });
  }
}
