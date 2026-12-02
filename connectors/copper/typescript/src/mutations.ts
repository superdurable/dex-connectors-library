// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newMutationBranch, newMutationRetry, type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition } from '@superdurable/connectors-sdk';
import type { CopperClient } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { decodeCompany, decodeLead, decodeOpportunity, decodePerson, decodeProject, decodeTask, id, isValidID, object } from './queries.js';

type RawResponse = Awaited<ReturnType<CopperClient['request']>>;
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** Shared Copper mutation identity and write outcomes. */
export abstract class CopperMutation<Input, Output> implements Mutation<Input, Output> {
  constructor(protected readonly client: CopperClient, protected readonly contract: MutationDefinition,
    protected readonly empty: () => Output, protected readonly branch: string) {}

  /** Return the manifest-generated Mutation definition. */
  definition(): MutationDefinition { return this.contract; }

  /** Preserve the logical identity of a Dex write across retries. */
  idempotencyKey(callID: string, input: Input): string {
    void input;
    return callID;
  }

  abstract invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;

  protected async write(call: Call, path: string, decode: (raw: unknown) => Output,
    payload?: Record<string, unknown>): Promise<MutationAttempt<Output>> {
    const response = await this.client.request(call, payload === undefined ? 'DELETE' : 'PUT', path, payload);
    if (response.error === 'credential') return this.terminal('defect', 'AUTHENTICATION', 'Copper credentials are unavailable');
    if (response.error) return this.retry('TRANSPORT', 'Copper request failed', response.retryAfterMs);
    if (response.status === 429) return this.retry('RATE_LIMIT', 'Copper rate limited the write', response.retryAfterMs);
    if (response.status >= 400) {
      if (isDefiniteRefusal(response)) {
        const branch = response.status === 404 ? 'notFound' : 'providerRejected';
        return this.terminal(branch, 'PROVIDER_REJECTION', 'Copper rejected the write');
      }
      return this.retry('AVAILABILITY', 'Copper write outcome is unknown', response.retryAfterMs);
    }
    if (response.status !== 200) return this.retry('PROTOCOL', 'Copper did not confirm the write');
    try { return newMutationBranch(this.branch, decode(JSON.parse(Buffer.from(response.body).toString('utf8')))); }
    catch { return this.retry('PROTOCOL', 'Copper returned an invalid write response'); }
  }

  protected invalid(): MutationAttempt<Output> {
    return this.terminal('defect', 'VALIDATION', 'Copper write input is invalid');
  }

  protected terminal(branch: string, kind: Failure['kind'], message: string): MutationAttempt<Output> {
    return newMutationBranch(branch, this.empty(), {}, this.failure(kind, message));
  }

  protected retry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }

  protected failure(kind: Failure['kind'], message: string): Failure {
    return { provider: 'copper', operation: this.contract.operation.operationId, kind, message };
  }
}

/** Confirm an eligible Copper error without a conflicting resource ID. */
export function isDefiniteRefusal(response: RawResponse): boolean {
  if (response.error || !refusalStatuses.has(response.status)) return false;
  try {
    const answer = object(JSON.parse(Buffer.from(response.body).toString('utf8')));
    const fields = Object.fromEntries(Object.entries(answer).map(([key, value]) => [key.toLowerCase(), value]));
    const error = fields.error;
    return !Object.hasOwn(fields, 'id') && error != null && error !== ''
      && (typeof error !== 'object' || Object.keys(error).length > 0);
  } catch { return false; }
}

function deletedRecord(raw: unknown): { id: number; deleted: boolean } {
  const item = object(raw);
  if (item.is_deleted !== true) throw new TypeError('Copper did not confirm deletion');
  return { id: id(item), deleted: true };
}

/** Update a Copper company. */
export class UpdateCompanyOperation extends CopperMutation<models.UpdateCompanyInput, models.CompanyMetadata> {
  /** Bind the Copper provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.UpdateCompanyDefinition, () => ({"id": 0, "name": ""}), 'updated');
  }

  /** Validate the write and send it to Copper. */
  async invoke(call: Call, input: models.UpdateCompanyInput): Promise<MutationAttempt<models.CompanyMetadata>> {
    const identity = input.companyId;
    if (!isValidID(identity) || !input.name.trim()) return this.invalid();
    return this.write(call, `/companies/${identity}`, decodeCompany, {
      name: input.name, details: input.details,
    });
  }
}

/** Delete a Copper company. */
export class DeleteCompanyOperation extends CopperMutation<models.DeleteCompanyInput, models.DeleteCompanyOutput> {
  /** Bind the Copper provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.DeleteCompanyDefinition, () => ({"id": 0, "deleted": false}), 'deleted');
  }

  /** Validate the write and send it to Copper. */
  async invoke(call: Call, input: models.DeleteCompanyInput): Promise<MutationAttempt<models.DeleteCompanyOutput>> {
    const identity = input.companyId;
    if (!isValidID(identity)) return this.invalid();
    return this.write(call, `/companies/${identity}`, deletedRecord);
  }
}

/** Update a Copper person. */
export class UpdatePersonOperation extends CopperMutation<models.UpdatePersonInput, models.PersonMetadata> {
  /** Bind the Copper provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.UpdatePersonDefinition, () => ({"id": 0, "name": ""}), 'updated');
  }

  /** Validate the write and send it to Copper. */
  async invoke(call: Call, input: models.UpdatePersonInput): Promise<MutationAttempt<models.PersonMetadata>> {
    const identity = input.personId;
    if (!isValidID(identity) || !input.name.trim()) return this.invalid();
    return this.write(call, `/people/${identity}`, decodePerson, {
      name: input.name, details: input.details,
    });
  }
}

/** Delete a Copper person. */
export class DeletePersonOperation extends CopperMutation<models.DeletePersonInput, models.DeletePersonOutput> {
  /** Bind the Copper provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.DeletePersonDefinition, () => ({"id": 0, "deleted": false}), 'deleted');
  }

  /** Validate the write and send it to Copper. */
  async invoke(call: Call, input: models.DeletePersonInput): Promise<MutationAttempt<models.DeletePersonOutput>> {
    const identity = input.personId;
    if (!isValidID(identity)) return this.invalid();
    return this.write(call, `/people/${identity}`, deletedRecord);
  }
}

/** Update a Copper task. */
export class UpdateTaskOperation extends CopperMutation<models.UpdateTaskInput, models.TaskMetadata> {
  /** Bind the Copper provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.UpdateTaskDefinition, () => ({"id": 0, "name": "", "status": ""}), 'updated');
  }

  /** Validate the write and send it to Copper. */
  async invoke(call: Call, input: models.UpdateTaskInput): Promise<MutationAttempt<models.TaskMetadata>> {
    const identity = input.taskId;
    if (!isValidID(identity) || !input.name.trim()) return this.invalid();
    return this.write(call, `/tasks/${identity}`, decodeTask, {
      name: input.name, details: input.details,
    });
  }
}

/** Delete a Copper task. */
export class DeleteTaskOperation extends CopperMutation<models.DeleteTaskInput, models.DeleteTaskOutput> {
  /** Bind the Copper provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.DeleteTaskDefinition, () => ({"id": 0, "deleted": false}), 'deleted');
  }

  /** Validate the write and send it to Copper. */
  async invoke(call: Call, input: models.DeleteTaskInput): Promise<MutationAttempt<models.DeleteTaskOutput>> {
    const identity = input.taskId;
    if (!isValidID(identity)) return this.invalid();
    return this.write(call, `/tasks/${identity}`, deletedRecord);
  }
}

/** Update a Copper project. */
export class UpdateProjectOperation extends CopperMutation<models.UpdateProjectInput, models.ProjectMetadata> {
  /** Bind the Copper provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.UpdateProjectDefinition, () => ({"id": 0, "name": "", "status": ""}), 'updated');
  }

  /** Validate the write and send it to Copper. */
  async invoke(call: Call, input: models.UpdateProjectInput): Promise<MutationAttempt<models.ProjectMetadata>> {
    const identity = input.projectId;
    if (!isValidID(identity) || !input.name.trim()) return this.invalid();
    return this.write(call, `/projects/${identity}`, decodeProject, {
      name: input.name, details: input.details,
    });
  }
}

/** Delete a Copper project. */
export class DeleteProjectOperation extends CopperMutation<models.DeleteProjectInput, models.DeleteProjectOutput> {
  /** Bind the Copper provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.DeleteProjectDefinition, () => ({"id": 0, "deleted": false}), 'deleted');
  }

  /** Validate the write and send it to Copper. */
  async invoke(call: Call, input: models.DeleteProjectInput): Promise<MutationAttempt<models.DeleteProjectOutput>> {
    const identity = input.projectId;
    if (!isValidID(identity)) return this.invalid();
    return this.write(call, `/projects/${identity}`, deletedRecord);
  }
}

/** Update a Copper opportunity. */
export class UpdateOpportunityOperation extends CopperMutation<models.UpdateOpportunityInput, models.OpportunityMetadata> {
  /** Bind the Copper provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.UpdateOpportunityDefinition, () => ({"id": 0, "name": "", "status": ""}), 'updated');
  }

  /** Validate the write and send it to Copper. */
  async invoke(call: Call, input: models.UpdateOpportunityInput): Promise<MutationAttempt<models.OpportunityMetadata>> {
    const identity = input.opportunityId;
    if (!isValidID(identity) || !input.name.trim()) return this.invalid();
    return this.write(call, `/opportunities/${identity}`, decodeOpportunity, {
      name: input.name, details: input.details,
    });
  }
}

/** Delete a Copper opportunity. */
export class DeleteOpportunityOperation extends CopperMutation<models.DeleteOpportunityInput, models.DeleteOpportunityOutput> {
  /** Bind the Copper provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.DeleteOpportunityDefinition, () => ({"id": 0, "deleted": false}), 'deleted');
  }

  /** Validate the write and send it to Copper. */
  async invoke(call: Call, input: models.DeleteOpportunityInput): Promise<MutationAttempt<models.DeleteOpportunityOutput>> {
    const identity = input.opportunityId;
    if (!isValidID(identity)) return this.invalid();
    return this.write(call, `/opportunities/${identity}`, deletedRecord);
  }
}

/** Update a Copper lead. */
export class UpdateLeadOperation extends CopperMutation<models.UpdateLeadInput, models.LeadMetadata> {
  /** Bind the Copper provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.UpdateLeadDefinition, () => ({"id": 0, "name": "", "status": "", "companyName": ""}), 'updated');
  }

  /** Validate the write and send it to Copper. */
  async invoke(call: Call, input: models.UpdateLeadInput): Promise<MutationAttempt<models.LeadMetadata>> {
    const identity = input.leadId;
    if (!isValidID(identity) || !input.name.trim()) return this.invalid();
    return this.write(call, `/leads/${identity}`, decodeLead, {
      name: input.name, details: input.details,
    });
  }
}

/** Delete a Copper lead. */
export class DeleteLeadOperation extends CopperMutation<models.DeleteLeadInput, models.DeleteLeadOutput> {
  /** Bind the Copper provider client. */
  constructor(client: CopperClient) {
    super(client, definitions.DeleteLeadDefinition, () => ({"id": 0, "deleted": false}), 'deleted');
  }

  /** Validate the write and send it to Copper. */
  async invoke(call: Call, input: models.DeleteLeadInput): Promise<MutationAttempt<models.DeleteLeadOutput>> {
    const identity = input.leadId;
    if (!isValidID(identity)) return this.invalid();
    return this.write(call, `/leads/${identity}`, deletedRecord);
  }
}
