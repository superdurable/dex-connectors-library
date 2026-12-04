// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  forceFail,
  goTo,
  gracefulComplete,
  type Context,
  type Flow,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import * as close from '@superdurable/connector-close';

/** Select the Close operation and supply its typed input. */
export type SalesActivityRequest =
  | { operation: 'listCalls'; input: close.ListCallsInput }
  | { operation: 'getCall'; input: close.GetCallInput }
  | { operation: 'logCall'; input: close.LogCallInput }
  | { operation: 'updateCall'; input: close.UpdateCallInput }
  | { operation: 'listOpportunities'; input: close.ListOpportunitiesInput }
  | { operation: 'getOpportunity'; input: close.GetOpportunityInput }
  | { operation: 'createOpportunity'; input: close.CreateOpportunityInput }
  | { operation: 'updateOpportunity'; input: close.UpdateOpportunityInput };

const ConnectionName = 'close';

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Select the requested call or opportunity operation."
class SelectSalesActivity implements Step<SalesActivityRequest> {
  readonly inputCodec = close.exactIntegerJSONCodec<SalesActivityRequest>();
  getStepType(): string {
    return 'SelectSalesActivity';
  }
  execute(_context: Context, request: SalesActivityRequest): StepDecision {
    switch (request.operation) {
      case 'listCalls':
        return goTo(new StepRef('ListCalls'), request.input);
      case 'getCall':
        return goTo(new StepRef('GetCall'), request.input);
      case 'logCall':
        return goTo(new StepRef('LogCall'), request.input);
      case 'updateCall':
        return goTo(new StepRef('UpdateCall'), request.input);
      case 'listOpportunities':
        return goTo(new StepRef('ListOpportunities'), request.input);
      case 'getOpportunity':
        return goTo(new StepRef('GetOpportunity'), request.input);
      case 'createOpportunity':
        return goTo(new StepRef('CreateOpportunity'), request.input);
      case 'updateOpportunity':
        return goTo(new StepRef('UpdateOpportunity'), request.input);
      default:
        return forceFail('Unknown Close sales activity operation');
    }
  }
}

type SalesRecord = close.CallActivity | close.Opportunity | close.CallPage | close.OpportunityPage;
type SalesResult = QueryResult<SalesRecord> | MutationResult<SalesRecord>;

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Return the provider record or page with its exact numeric fields."
class ReturnSalesActivity implements Step<SalesResult> {
  readonly inputCodec = close.exactIntegerJSONCodec<SalesResult>();
  getStepType(): string {
    return 'ReturnSalesActivity';
  }
  execute(_context: Context, result: SalesResult): StepDecision {
    return gracefulComplete(result.value);
  }
}

/** Run one call or opportunity operation on the saved Close connection. */
export class SalesActivityFlow implements Flow<SalesActivityRequest> {
  constructor(private readonly connection: close.Connection<close.Operations>) {}
  getFlowType(): string {
    return 'CloseSalesActivityTypeScript';
  }
  getSteps(): StepList<SalesActivityRequest> {
    const connection = this.connection;
    const complete = new StepRef('ReturnSalesActivity');
    return StepList.startStep(new SelectSalesActivity()).otherSteps(
      close.newListCallsStep<close.ListCallsInput>({
        stepType: 'ListCalls',
        inputCodec: close.exactIntegerJSONCodec<close.ListCallsInput>(),
        annotations: {
          groupId: 'close',
          groupLabel: 'Close',
          explanation: 'List calls for the selected lead.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        listed: complete,
      }),
      close.newGetCallStep<close.GetCallInput>({
        stepType: 'GetCall',
        inputCodec: close.exactIntegerJSONCodec<close.GetCallInput>(),
        annotations: { groupId: 'close', groupLabel: 'Close', explanation: 'Read the selected call.' },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        found: complete,
      }),
      close.newLogCallStep<close.LogCallInput>({
        stepType: 'LogCall',
        inputCodec: close.exactIntegerJSONCodec<close.LogCallInput>(),
        annotations: {
          groupId: 'close',
          groupLabel: 'Close',
          explanation: 'Log an external call for the lead.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        logged: complete,
      }),
      close.newUpdateCallStep<close.UpdateCallInput>({
        stepType: 'UpdateCall',
        inputCodec: close.exactIntegerJSONCodec<close.UpdateCallInput>(),
        annotations: { groupId: 'close', groupLabel: 'Close', explanation: 'Replace selected call fields.' },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        updated: complete,
      }),
      close.newListOpportunitiesStep<close.ListOpportunitiesInput>({
        stepType: 'ListOpportunities',
        inputCodec: close.exactIntegerJSONCodec<close.ListOpportunitiesInput>(),
        annotations: {
          groupId: 'close',
          groupLabel: 'Close',
          explanation: 'List opportunities for the selected lead.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        listed: complete,
      }),
      close.newGetOpportunityStep<close.GetOpportunityInput>({
        stepType: 'GetOpportunity',
        inputCodec: close.exactIntegerJSONCodec<close.GetOpportunityInput>(),
        annotations: { groupId: 'close', groupLabel: 'Close', explanation: 'Read the selected opportunity.' },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        found: complete,
      }),
      close.newCreateOpportunityStep<close.CreateOpportunityInput>({
        stepType: 'CreateOpportunity',
        inputCodec: close.exactIntegerJSONCodec<close.CreateOpportunityInput>(),
        annotations: {
          groupId: 'close',
          groupLabel: 'Close',
          explanation: 'Create an opportunity for the lead.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        created: complete,
      }),
      close.newUpdateOpportunityStep<close.UpdateOpportunityInput>({
        stepType: 'UpdateOpportunity',
        inputCodec: close.exactIntegerJSONCodec<close.UpdateOpportunityInput>(),
        annotations: {
          groupId: 'close',
          groupLabel: 'Close',
          explanation: 'Replace selected opportunity fields.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        updated: complete,
      }),
      new ReturnSalesActivity(),
    );
  }
  getPersistenceSchema() {
    return {};
  }
}
