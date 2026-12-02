// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newCreateDNSRecordStep,
  type CreateDNSRecordInput,
  type DNSRecord,
  newPurgeEntireCacheStep,
  type PurgeEntireCacheInput,
  type CachePurge,
  newListDNSRecordsStep,
  type ListDNSRecordsInput,
  type DNSRecordsPage,
  newGetDNSRecordStep,
  type GetDNSRecordInput,
  newUpdateDNSRecordStep,
  type UpdateDNSRecordInput,
  newDeleteDNSRecordStep,
  type DeleteDNSRecordInput,
  type DeletedDNSRecord,
} from '@superdurable/connector-cloudflare';

const ConnectionName = 'cloudflare';


/** Create a DNS record in a selected zone. */
export class CreateDNSRecordFlow implements Flow<CreateDNSRecordInput> {
  private readonly completed = new CreateDNSRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CloudflareCreateDNSRecordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateDNSRecordInput> {
    const operation = newCreateDNSRecordStep<CreateDNSRecordInput>({
      stepType: 'CloudflareCreateDNSRecord',
      annotations: { groupId: 'cloudflare', groupLabel: 'Cloudflare',
        explanation: 'Create a DNS record in a selected zone.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:cloudflare group-label:"Cloudflare"
// dex:explanation text:"Return the created result."
class CreateDNSRecordCompleted implements Step<MutationResult<DNSRecord>> {
  readonly inputCodec = jsonCodec<MutationResult<DNSRecord>>();
  getStepType(): string { return 'CloudflareCreateDNSRecordCompleted'; }
  execute(_context: Context, result: MutationResult<DNSRecord>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Purge the entire cache for one explicit zone. */
export class PurgeEntireCacheFlow implements Flow<PurgeEntireCacheInput> {
  private readonly completed = new PurgeEntireCacheCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CloudflarePurgeEntireCacheTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PurgeEntireCacheInput> {
    const operation = newPurgeEntireCacheStep<PurgeEntireCacheInput>({
      stepType: 'CloudflarePurgeEntireCache',
      annotations: { groupId: 'cloudflare', groupLabel: 'Cloudflare',
        explanation: 'Purge the entire cache for one explicit zone.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      purged: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:cloudflare group-label:"Cloudflare"
// dex:explanation text:"Return the purged result."
class PurgeEntireCacheCompleted implements Step<MutationResult<CachePurge>> {
  readonly inputCodec = jsonCodec<MutationResult<CachePurge>>();
  getStepType(): string { return 'CloudflarePurgeEntireCacheCompleted'; }
  execute(_context: Context, result: MutationResult<CachePurge>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a page of DNS records in a selected zone. */
export class ListDNSRecordsFlow implements Flow<ListDNSRecordsInput> {
  private readonly completed = new ListDNSRecordsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CloudflareListDNSRecordsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListDNSRecordsInput> {
    const operation = newListDNSRecordsStep<ListDNSRecordsInput>({
      stepType: 'CloudflareListDNSRecords',
      annotations: { groupId: 'cloudflare', groupLabel: 'Cloudflare',
        explanation: 'Read a page of DNS records in a selected zone.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:cloudflare group-label:"Cloudflare"
// dex:explanation text:"Return the listed result."
class ListDNSRecordsCompleted implements Step<QueryResult<DNSRecordsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<DNSRecordsPage>>();
  getStepType(): string { return 'CloudflareListDNSRecordsCompleted'; }
  execute(_context: Context, result: QueryResult<DNSRecordsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a DNS record by ID. */
export class GetDNSRecordFlow implements Flow<GetDNSRecordInput> {
  private readonly completed = new GetDNSRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CloudflareGetDNSRecordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetDNSRecordInput> {
    const operation = newGetDNSRecordStep<GetDNSRecordInput>({
      stepType: 'CloudflareGetDNSRecord',
      annotations: { groupId: 'cloudflare', groupLabel: 'Cloudflare',
        explanation: 'Read a DNS record by ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:cloudflare group-label:"Cloudflare"
// dex:explanation text:"Return the found result."
class GetDNSRecordCompleted implements Step<QueryResult<DNSRecord>> {
  readonly inputCodec = jsonCodec<QueryResult<DNSRecord>>();
  getStepType(): string { return 'CloudflareGetDNSRecordCompleted'; }
  execute(_context: Context, result: QueryResult<DNSRecord>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a DNS record by ID. */
export class UpdateDNSRecordFlow implements Flow<UpdateDNSRecordInput> {
  private readonly completed = new UpdateDNSRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CloudflareUpdateDNSRecordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateDNSRecordInput> {
    const operation = newUpdateDNSRecordStep<UpdateDNSRecordInput>({
      stepType: 'CloudflareUpdateDNSRecord',
      annotations: { groupId: 'cloudflare', groupLabel: 'Cloudflare',
        explanation: 'Replace a DNS record by ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:cloudflare group-label:"Cloudflare"
// dex:explanation text:"Return the updated result."
class UpdateDNSRecordCompleted implements Step<MutationResult<DNSRecord>> {
  readonly inputCodec = jsonCodec<MutationResult<DNSRecord>>();
  getStepType(): string { return 'CloudflareUpdateDNSRecordCompleted'; }
  execute(_context: Context, result: MutationResult<DNSRecord>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a DNS record by ID. */
export class DeleteDNSRecordFlow implements Flow<DeleteDNSRecordInput> {
  private readonly completed = new DeleteDNSRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'CloudflareDeleteDNSRecordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteDNSRecordInput> {
    const operation = newDeleteDNSRecordStep<DeleteDNSRecordInput>({
      stepType: 'CloudflareDeleteDNSRecord',
      annotations: { groupId: 'cloudflare', groupLabel: 'Cloudflare',
        explanation: 'Delete a DNS record by ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:cloudflare group-label:"Cloudflare"
// dex:explanation text:"Return the deleted result."
class DeleteDNSRecordCompleted implements Step<MutationResult<DeletedDNSRecord>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedDNSRecord>>();
  getStepType(): string { return 'CloudflareDeleteDNSRecordCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedDNSRecord>): StepDecision {
    return gracefulComplete(result.value);
  }
}
