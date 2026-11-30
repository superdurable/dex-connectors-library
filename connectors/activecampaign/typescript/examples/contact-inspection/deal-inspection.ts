// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  goTo,
  gracefulComplete,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newListDealsStep,
  newGetDealStep,
  type Connection,
  type GetDealInput,
  type DealsPage,
  type DealMetadata,
} from '@superdurable/connector-activecampaign';

interface DealPageSelection {
  offset?: number;
  limit?: number;
}

const ConnectionName = 'activecampaign';

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Read the first result when the page contains records."
class SelectDeal implements Step<QueryResult<DealsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<DealsPage>>();
  getStepType(): string {
    return 'SelectDeal';
  }
  execute(_context: Context, result: QueryResult<DealsPage>): StepDecision {
    const first = result.value.deals?.[0];
    if (!first) return gracefulComplete({ record: null });
    return goTo(new StepRef('GetDeal'), { dealId: first.id });
  }
}

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Complete with the metadata returned by the detail query."
class ReturnDeal implements Step<QueryResult<DealMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<DealMetadata>>();
  getStepType(): string {
    return 'ReturnDeal';
  }
  execute(_context: Context, result: QueryResult<DealMetadata>): StepDecision {
    return gracefulComplete({ record: result.value });
  }
}

/** Inspect the first deal on a selected page. */
export class DealInspectionFlow implements Flow<DealPageSelection> {
  private readonly page;
  private readonly detail;
  private readonly select = new SelectDeal();
  private readonly complete = new ReturnDeal();

  /** Bind both provider Steps to the same project connection. */
  constructor(connection: Connection) {
    this.page = newListDealsStep<DealPageSelection>({
      stepType: 'ListDeals',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectDeal'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Read the selected page of deals.',
      },
    });
    this.detail = newGetDealStep<GetDealInput>({
      stepType: 'GetDeal',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnDeal'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Look up the selected deal by ID.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'ActiveCampaignDealInspectionTypeScript';
  }
  /** Register the page read, selection, detail lookup and completion. */
  getSteps(): StepList<DealPageSelection> {
    return StepList.startStep(this.page).otherSteps(this.select, this.detail, this.complete);
  }
  /** This Flow carries its selection in Step inputs. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
