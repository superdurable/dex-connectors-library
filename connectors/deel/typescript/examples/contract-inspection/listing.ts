// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, StepRef, gracefulComplete, type Context, type Flow, type Step } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListContractsStep, type Connection, type ContractPage, type ListContractsInput,
} from '@superdurable/connector-deel';

/** Return one page of Deel contract summaries and its continuation cursor. */
export class ContractListingFlow implements Flow<ListContractsInput> {
  private readonly complete = new ReturnContractPage();
  private readonly list;

  /** Bind the contract listing Step to the project's Deel connection. */
  constructor(connection: Connection) {
    this.list = newListContractsStep<ListContractsInput>({
      stepType: 'ListContracts',
      annotations: { groupId: 'contracts', groupLabel: 'Contracts', explanation: 'List one page of visible contract summaries.' },
      connection, connectionName: 'deel',
      mapToOperationInput: input => input,
      listed: new StepRef('ReturnContractPage'),
    });
  }

  getFlowType() { return 'DeelContractListingTypeScript'; }
  getSteps() { return StepList.startStep(this.list).otherSteps(this.complete); }
  getPersistenceSchema() { return {}; }
}

// dex:group group-id:contracts group-label:"Contracts"
// dex:explanation text:"Return the contract summaries and continuation cursor."
class ReturnContractPage implements Step<QueryResult<ContractPage>> {
  getStepType() { return 'ReturnContractPage'; }
  execute(_context: Context, result: QueryResult<ContractPage>) { return gracefulComplete(result.value); }
}
