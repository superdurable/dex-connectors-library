// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  goTo,
  gracefulComplete,
  jsonCodec,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListConnectionsStep,
  newGetConnectionStep,
  type Connection,
  type GetConnectionInput,
  type ConnectionsPage,
  type ConnectionMetadata,
} from '@superdurable/connector-activecampaign';

interface CommerceConnectionPageSelection {
  service?: string;
  externalId?: string;
  offset?: number;
  limit?: number;
}

const ConnectionName = 'activecampaign';

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Read the first result when the page contains records."
class SelectCommerceConnection implements Step<QueryResult<ConnectionsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<ConnectionsPage>>();
  getStepType(): string {
    return 'SelectCommerceConnection';
  }
  execute(_context: Context, result: QueryResult<ConnectionsPage>): StepDecision {
    const first = result.value.connections?.[0];
    if (!first) return gracefulComplete({ record: null });
    return goTo(new StepRef('GetConnection'), { connectionId: first.id });
  }
}

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Complete with the metadata returned by the detail query."
class ReturnCommerceConnection implements Step<QueryResult<ConnectionMetadata>> {
  readonly inputCodec = jsonCodec<QueryResult<ConnectionMetadata>>();
  getStepType(): string {
    return 'ReturnCommerceConnection';
  }
  execute(_context: Context, result: QueryResult<ConnectionMetadata>): StepDecision {
    return gracefulComplete({ record: result.value });
  }
}

/** Inspect the first commerce connection on a selected page. */
export class CommerceConnectionInspectionFlow implements Flow<CommerceConnectionPageSelection> {
  private readonly page;
  private readonly detail;
  private readonly select = new SelectCommerceConnection();
  private readonly complete = new ReturnCommerceConnection();

  /** Bind both provider Steps to the same project connection. */
  constructor(connection: Connection) {
    this.page = newListConnectionsStep<CommerceConnectionPageSelection>({
      stepType: 'ListConnections',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectCommerceConnection'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Read the selected page of commerce connections.',
      },
    });
    this.detail = newGetConnectionStep<GetConnectionInput>({
      stepType: 'GetConnection',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnCommerceConnection'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Look up the selected commerce connection by ID.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'ActiveCampaignCommerceConnectionInspectionTypeScript';
  }
  /** Register the page read, selection, detail lookup and completion. */
  getSteps(): StepList<CommerceConnectionPageSelection> {
    return StepList.startStep(this.page).otherSteps(this.select, this.detail, this.complete);
  }
  /** This Flow carries its selection in Step inputs. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
