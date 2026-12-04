// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute,
  StepList,
  StepRef,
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
  newQueryShopStep,
  type Connection,
  type QueryShopInput,
  type ShopResult,
} from '@superdurable/connector-easyapi';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'easyapi';
const resultAttribute = new Attribute<ShopResult>('easyapi-result', exactIntegerJSONCodec<ShopResult>());

/** Query Easyapi through a typed connector Step. */
export class EasyapiInspectionFlow implements Flow<QueryShopInput> {
  private readonly complete = new CompleteInspection();
  private readonly read;

  /** Bind one named provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Easyapi connection name differs');
    this.read = newQueryShopStep<QueryShopInput>({
      stepType: 'CallQueryShop',
      annotations: {
        groupId: 'provider',
        groupLabel: 'EasyAPI',
        explanation: 'Read provider data through Easyapi.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('CompleteEasyapi'),
    });
  }

  /** Return the stable Flow identity. */ getFlowType(): string {
    return 'EasyapiInspectionTypeScript';
  }
  /** Register provider and completion Steps. */ getSteps(): StepList<QueryShopInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Persist the selected provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the selected provider result and complete the Flow."
class CompleteInspection implements Step<QueryResult<ShopResult>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ShopResult>>();
  /** Return the stable Step identity. */ getStepType(): string {
    return 'CompleteEasyapi';
  }
  /** Persist the Query result. */
  execute(context: Context, result: QueryResult<ShopResult>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
