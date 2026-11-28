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
  newListAccountContactsStep,
  newGetAccountContactStep,
  type Connection,
  type GetAccountContactInput,
  type AccountContactsPage,
  type AccountContactAssociation,
} from '@superdurable/connector-activecampaign';

interface AccountContactPageSelection {
  accountId?: string;
  contactId?: string;
  offset?: number;
  limit?: number;
}

const ConnectionName = 'activecampaign';

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Read the first result when the page contains records."
class SelectAccountContact implements Step<QueryResult<AccountContactsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<AccountContactsPage>>();
  getStepType(): string {
    return 'SelectAccountContact';
  }
  execute(_context: Context, result: QueryResult<AccountContactsPage>): StepDecision {
    const first = result.value.associations?.[0];
    if (!first) return gracefulComplete({ record: null });
    return goTo(new StepRef('GetAccountContact'), { associationId: first.id });
  }
}

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Complete with the metadata returned by the detail query."
class ReturnAccountContact implements Step<QueryResult<AccountContactAssociation>> {
  readonly inputCodec = jsonCodec<QueryResult<AccountContactAssociation>>();
  getStepType(): string {
    return 'ReturnAccountContact';
  }
  execute(_context: Context, result: QueryResult<AccountContactAssociation>): StepDecision {
    return gracefulComplete({ record: result.value });
  }
}

/** Inspect the first account-contact association on a selected page. */
export class AccountContactInspectionFlow implements Flow<AccountContactPageSelection> {
  private readonly page;
  private readonly detail;
  private readonly select = new SelectAccountContact();
  private readonly complete = new ReturnAccountContact();

  /** Bind both provider Steps to the same project connection. */
  constructor(connection: Connection) {
    this.page = newListAccountContactsStep<AccountContactPageSelection>({
      stepType: 'ListAccountContacts',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectAccountContact'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Read the selected page of account-contact associations.',
      },
    });
    this.detail = newGetAccountContactStep<GetAccountContactInput>({
      stepType: 'GetAccountContact',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnAccountContact'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Look up the selected account-contact association by ID.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'ActiveCampaignAccountContactInspectionTypeScript';
  }
  /** Register the page read, selection, detail lookup and completion. */
  getSteps(): StepList<AccountContactPageSelection> {
    return StepList.startStep(this.page).otherSteps(this.select, this.detail, this.complete);
  }
  /** This Flow carries its selection in Step inputs. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
