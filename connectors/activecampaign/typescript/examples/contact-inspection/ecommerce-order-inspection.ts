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
  newListEcommerceOrdersStep,
  newGetEcommerceOrderStep,
  type Connection,
  type GetEcommerceOrderInput,
  type EcommerceOrdersPage,
  type EcommerceOrderMetadata,
} from '@superdurable/connector-activecampaign';

interface EcommerceOrderPageSelection {
  connectionId?: string;
  externalId?: string;
  email?: string;
  offset?: number;
  limit?: number;
}

const ConnectionName = 'activecampaign';

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Read the first result when the page contains records."
class SelectEcommerceOrder implements Step<QueryResult<EcommerceOrdersPage>> {
  readonly inputCodec = jsonCodec<QueryResult<EcommerceOrdersPage>>();
  getStepType(): string {
    return 'SelectEcommerceOrder';
  }
  execute(_context: Context, result: QueryResult<EcommerceOrdersPage>): StepDecision {
    const first = result.value.orders?.[0];
    if (!first) return gracefulComplete({ record: null });
    return goTo(new StepRef('GetEcommerceOrder'), { orderId: first.id });
  }
}

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Complete with the metadata returned by the detail query."
class ReturnEcommerceOrder implements Step<QueryResult<EcommerceOrderMetadata>> {
  readonly inputCodec = jsonCodec<QueryResult<EcommerceOrderMetadata>>();
  getStepType(): string {
    return 'ReturnEcommerceOrder';
  }
  execute(_context: Context, result: QueryResult<EcommerceOrderMetadata>): StepDecision {
    return gracefulComplete({ record: result.value });
  }
}

/** Inspect the first commerce order on a selected page. */
export class EcommerceOrderInspectionFlow implements Flow<EcommerceOrderPageSelection> {
  private readonly page;
  private readonly detail;
  private readonly select = new SelectEcommerceOrder();
  private readonly complete = new ReturnEcommerceOrder();

  /** Bind both provider Steps to the same project connection. */
  constructor(connection: Connection) {
    this.page = newListEcommerceOrdersStep<EcommerceOrderPageSelection>({
      stepType: 'ListEcommerceOrders',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectEcommerceOrder'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Read the selected page of commerce orders.',
      },
    });
    this.detail = newGetEcommerceOrderStep<GetEcommerceOrderInput>({
      stepType: 'GetEcommerceOrder',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnEcommerceOrder'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Look up the selected commerce order by ID.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'ActiveCampaignEcommerceOrderInspectionTypeScript';
  }
  /** Register the page read, selection, detail lookup and completion. */
  getSteps(): StepList<EcommerceOrderPageSelection> {
    return StepList.startStep(this.page).otherSteps(this.select, this.detail, this.complete);
  }
  /** This Flow carries its selection in Step inputs. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
