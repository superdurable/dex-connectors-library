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
  newListAccountsStep,
  newGetAccountStep,
  type Connection,
  type GetAccountInput,
  type AccountsPage,
  type AccountMetadata,
} from '@superdurable/connector-activecampaign';

interface AccountPageSelection {
  offset?: number;
  limit?: number;
}

const ConnectionName = 'activecampaign';

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Read the first result when the page contains records."
class SelectAccount implements Step<QueryResult<AccountsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<AccountsPage>>();
  getStepType(): string {
    return 'SelectAccount';
  }
  execute(_context: Context, result: QueryResult<AccountsPage>): StepDecision {
    const first = result.value.accounts?.[0];
    if (!first) return gracefulComplete({ record: null });
    return goTo(new StepRef('GetAccount'), { accountId: first.id });
  }
}

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Complete with the metadata returned by the detail query."
class ReturnAccount implements Step<QueryResult<AccountMetadata>> {
  readonly inputCodec = jsonCodec<QueryResult<AccountMetadata>>();
  getStepType(): string {
    return 'ReturnAccount';
  }
  execute(_context: Context, result: QueryResult<AccountMetadata>): StepDecision {
    return gracefulComplete({ record: result.value });
  }
}

/** Inspect the first account on a selected page. */
export class AccountInspectionFlow implements Flow<AccountPageSelection> {
  private readonly page;
  private readonly detail;
  private readonly select = new SelectAccount();
  private readonly complete = new ReturnAccount();

  /** Bind both provider Steps to the same project connection. */
  constructor(connection: Connection) {
    this.page = newListAccountsStep<AccountPageSelection>({
      stepType: 'ListAccounts',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectAccount'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Read the selected page of accounts.',
      },
    });
    this.detail = newGetAccountStep<GetAccountInput>({
      stepType: 'GetAccount',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnAccount'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Look up the selected account by ID.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'ActiveCampaignAccountInspectionTypeScript';
  }
  /** Register the page read, selection, detail lookup and completion. */
  getSteps(): StepList<AccountPageSelection> {
    return StepList.startStep(this.page).otherSteps(this.select, this.detail, this.complete);
  }
  /** This Flow carries its selection in Step inputs. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
