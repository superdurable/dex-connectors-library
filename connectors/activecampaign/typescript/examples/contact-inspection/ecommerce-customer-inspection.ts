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
  newListEcommerceCustomersStep,
  newGetEcommerceCustomerStep,
  type Connection,
  type GetEcommerceCustomerInput,
  type EcommerceCustomersPage,
  type EcommerceCustomerMetadata,
} from '@superdurable/connector-activecampaign';

interface EcommerceCustomerPageSelection {
  connectionId?: string;
  externalId?: string;
  email?: string;
  offset?: number;
  limit?: number;
}

const ConnectionName = 'activecampaign';

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Read the first result when the page contains records."
class SelectEcommerceCustomer implements Step<QueryResult<EcommerceCustomersPage>> {
  readonly inputCodec = jsonCodec<QueryResult<EcommerceCustomersPage>>();
  getStepType(): string {
    return 'SelectEcommerceCustomer';
  }
  execute(_context: Context, result: QueryResult<EcommerceCustomersPage>): StepDecision {
    const first = result.value.customers?.[0];
    if (!first) return gracefulComplete({ record: null });
    return goTo(new StepRef('GetEcommerceCustomer'), { customerId: first.id });
  }
}

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Complete with the metadata returned by the detail query."
class ReturnEcommerceCustomer implements Step<QueryResult<EcommerceCustomerMetadata>> {
  readonly inputCodec = jsonCodec<QueryResult<EcommerceCustomerMetadata>>();
  getStepType(): string {
    return 'ReturnEcommerceCustomer';
  }
  execute(_context: Context, result: QueryResult<EcommerceCustomerMetadata>): StepDecision {
    return gracefulComplete({ record: result.value });
  }
}

/** Inspect the first commerce customer on a selected page. */
export class EcommerceCustomerInspectionFlow implements Flow<EcommerceCustomerPageSelection> {
  private readonly page;
  private readonly detail;
  private readonly select = new SelectEcommerceCustomer();
  private readonly complete = new ReturnEcommerceCustomer();

  /** Bind both provider Steps to the same project connection. */
  constructor(connection: Connection) {
    this.page = newListEcommerceCustomersStep<EcommerceCustomerPageSelection>({
      stepType: 'ListEcommerceCustomers',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectEcommerceCustomer'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Read the selected page of commerce customers.',
      },
    });
    this.detail = newGetEcommerceCustomerStep<GetEcommerceCustomerInput>({
      stepType: 'GetEcommerceCustomer',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnEcommerceCustomer'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Look up the selected commerce customer by ID.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'ActiveCampaignEcommerceCustomerInspectionTypeScript';
  }
  /** Register the page read, selection, detail lookup and completion. */
  getSteps(): StepList<EcommerceCustomerPageSelection> {
    return StepList.startStep(this.page).otherSteps(this.select, this.detail, this.complete);
  }
  /** This Flow carries its selection in Step inputs. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
