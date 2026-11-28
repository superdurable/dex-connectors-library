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
  newListEcommerceOrderProductsStep,
  newListProductsForEcommerceOrderStep,
  type ListProductsForEcommerceOrderInput,
  type ListEcommerceOrderProductsInput,
  newGetEcommerceOrderProductStep,
  type Connection,
  type GetEcommerceOrderProductInput,
  type EcommerceOrderProductsPage,
  type EcommerceOrderProductMetadata,
} from '@superdurable/connector-activecampaign';

interface EcommerceOrderProductPageSelection {
  orderId?: string;
  offset?: number;
  limit?: number;
}

const ConnectionName = 'activecampaign';

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Choose the global catalog or the selected order's line items."
class SelectProductCollection implements Step<EcommerceOrderProductPageSelection> {
  readonly inputCodec = jsonCodec<EcommerceOrderProductPageSelection>();
  getStepType(): string {
    return 'SelectProductCollection';
  }
  execute(_context: Context, selection: EcommerceOrderProductPageSelection): StepDecision {
    if (selection.orderId) return goTo(new StepRef('ListProductsForEcommerceOrder'), selection);
    return goTo(new StepRef('ListEcommerceOrderProducts'), {
      offset: selection.offset,
      limit: selection.limit,
    });
  }
}

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Read the first result when the page contains records."
class SelectEcommerceOrderProduct implements Step<QueryResult<EcommerceOrderProductsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<EcommerceOrderProductsPage>>();
  getStepType(): string {
    return 'SelectEcommerceOrderProduct';
  }
  execute(_context: Context, result: QueryResult<EcommerceOrderProductsPage>): StepDecision {
    const first = result.value.products?.[0];
    if (!first) return gracefulComplete({ record: null });
    return goTo(new StepRef('GetEcommerceOrderProduct'), { productId: first.id });
  }
}

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Complete with the metadata returned by the detail query."
class ReturnEcommerceOrderProduct implements Step<QueryResult<EcommerceOrderProductMetadata>> {
  readonly inputCodec = jsonCodec<QueryResult<EcommerceOrderProductMetadata>>();
  getStepType(): string {
    return 'ReturnEcommerceOrderProduct';
  }
  execute(_context: Context, result: QueryResult<EcommerceOrderProductMetadata>): StepDecision {
    return gracefulComplete({ record: result.value });
  }
}

/** Inspect the first order product on a selected page. */
export class EcommerceOrderProductInspectionFlow implements Flow<EcommerceOrderProductPageSelection> {
  private readonly start = new SelectProductCollection();
  private readonly orderProducts;
  private readonly page;
  private readonly detail;
  private readonly select = new SelectEcommerceOrderProduct();
  private readonly complete = new ReturnEcommerceOrderProduct();

  /** Bind both provider Steps to the same project connection. */
  constructor(connection: Connection) {
    this.page = newListEcommerceOrderProductsStep<ListEcommerceOrderProductsInput>({
      stepType: 'ListEcommerceOrderProducts',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectEcommerceOrderProduct'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Read the selected page of order products.',
      },
    });
    this.orderProducts = newListProductsForEcommerceOrderStep<ListProductsForEcommerceOrderInput>({
      stepType: 'ListProductsForEcommerceOrder',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('SelectEcommerceOrderProduct'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Read line items belonging to the selected order.',
      },
    });
    this.detail = newGetEcommerceOrderProductStep<GetEcommerceOrderProductInput>({
      stepType: 'GetEcommerceOrderProduct',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnEcommerceOrderProduct'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Look up the selected order product by ID.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'ActiveCampaignEcommerceOrderProductInspectionTypeScript';
  }
  /** Register the page read, selection, detail lookup and completion. */
  getSteps(): StepList<EcommerceOrderProductPageSelection> {
    return StepList.startStep(this.start).otherSteps(
      this.page,
      this.orderProducts,
      this.select,
      this.detail,
      this.complete,
    );
  }
  /** This Flow carries its selection in Step inputs. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
