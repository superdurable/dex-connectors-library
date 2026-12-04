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
  newTrackEventStep,
  type Connection,
  type TrackEventInput,
  type EventTracked,
} from '@superdurable/connector-heap';

const ConnectionName = 'heap';

/** Record one server-side event for a Heap user. */
export class EventFlow implements Flow<TrackEventInput> {
  private readonly operation;
  private readonly complete = new CompleteEvent();

  /** Bind the mutation to the static Heap connection. */
  constructor(connection: Connection) {
    this.operation = newTrackEventStep<TrackEventInput>({
      stepType: 'TrackEventInHeap',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      annotations: {
        groupId: 'heap',
        groupLabel: 'Heap',
        explanation: 'Record one server-side event for a Heap user.',
      },
      tracked: new StepRef('CompleteHeapEventTypeScript'),
    });
  }

  /** Return the registered Flow identity. */
  getFlowType(): string {
    return 'HeapEventTypeScript';
  }
  /** Register the mutation and completion Step. */
  getSteps(): StepList<TrackEventInput> {
    return StepList.startStep(this.operation).otherSteps(this.complete);
  }
  /** The caller receives the result at completion. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}

// dex:group group-id:heap group-label:"Heap"
// dex:explanation text:"Return Heap's acceptance result to the caller."
class CompleteEvent implements Step<MutationResult<EventTracked>> {
  getStepType(): string {
    return 'CompleteHeapEventTypeScript';
  }
  execute(_context: Context, result: MutationResult<EventTracked>): StepDecision {
    return gracefulComplete(result.value);
  }
}
