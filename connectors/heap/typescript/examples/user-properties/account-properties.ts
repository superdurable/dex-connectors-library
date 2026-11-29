// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  gracefulComplete,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  newSetAccountPropertiesStep,
  type Connection,
  type SetAccountPropertiesInput,
  type AccountPropertiesResult,
} from '@superdurable/connector-heap';

const ConnectionName = 'heap';

/** Set absolute properties for one Heap account. */
export class AccountPropertiesFlow implements Flow<SetAccountPropertiesInput> {
  private readonly operation;
  private readonly complete = new CompleteAccountProperties();

  /** Bind the mutation to the static Heap connection. */
  constructor(connection: Connection) {
    this.operation = newSetAccountPropertiesStep<SetAccountPropertiesInput>({
      stepType: 'SetAccountPropertiesInHeap',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      annotations: {
        groupId: 'heap',
        groupLabel: 'Heap',
        explanation: 'Set absolute properties for one Heap account.',
      },
      accepted: new StepRef('CompleteHeapAccountPropertiesTypeScript'),
    });
  }

  /** Return the registered Flow identity. */
  getFlowType(): string {
    return 'HeapAccountPropertiesTypeScript';
  }
  /** Register the mutation and completion Step. */
  getSteps(): StepList<SetAccountPropertiesInput> {
    return StepList.startStep(this.operation).otherSteps(this.complete);
  }
  /** The caller receives the result at completion. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}

// dex:group group-id:heap group-label:"Heap"
// dex:explanation text:"Return Heap's acceptance result to the caller."
class CompleteAccountProperties implements Step<MutationResult<AccountPropertiesResult>> {
  getStepType(): string {
    return 'CompleteHeapAccountPropertiesTypeScript';
  }
  execute(_context: Context, result: MutationResult<AccountPropertiesResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}
