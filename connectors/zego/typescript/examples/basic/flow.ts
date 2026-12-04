// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, StepRef, gracefulComplete, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { exactIntegerJSONCodec, newGetRoomUserCountStep, type Connection, type GetRoomUserCountInput, type GetRoomUserCountOutput } from '../../src/index.js';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'zego';
const resultAttribute = new Attribute<GetRoomUserCountOutput>('zego-result', exactIntegerJSONCodec<GetRoomUserCountOutput>());

/** Query ZEGO through a typed connector Step. */
export class ZEGOInspectionFlow implements Flow<GetRoomUserCountInput> {
  private readonly complete = new CompleteInspection();
  private readonly read;

  /** Bind one named provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('ZEGO connection name differs');
    this.read = newGetRoomUserCountStep<GetRoomUserCountInput>({
      stepType: 'CallGetRoomUserCount',
      annotations: { groupId: 'provider', groupLabel: 'ZEGO', explanation: 'Read provider data through ZEGO.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: new StepRef('CompleteZEGO'),
    });
  }

  /** Return the stable Flow identity. */ getFlowType(): string { return 'ZEGOInspectionTypeScript'; }
  /** Register provider and completion Steps. */ getSteps(): StepList<GetRoomUserCountInput> { return StepList.startStep(this.read).otherSteps(this.complete); }
  /** Persist the selected provider result. */ getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the selected provider result and complete the Flow."
class CompleteInspection implements Step<QueryResult<GetRoomUserCountOutput>> {
  /** Preserve signed 64-bit counts across the Step transition. */
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<GetRoomUserCountOutput>>();
  /** Return the stable Step identity. */ getStepType(): string { return 'CompleteZEGO'; }
  /** Persist the Query result. */
  execute(context: Context, result: QueryResult<GetRoomUserCountOutput>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
