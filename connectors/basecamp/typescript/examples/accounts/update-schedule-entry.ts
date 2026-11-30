// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  gracefulComplete,
  jsonCodec,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import * as basecamp from '@superdurable/connector-basecamp';

const ConnectionName = 'basecamp';

// dex:group group-id:basecamp group-label:"Basecamp"
// dex:explanation text:"Return the schedule entry confirmed by Basecamp."
class Complete implements Step<MutationResult<basecamp.ScheduleEntry>> {
  readonly inputCodec = jsonCodec<MutationResult<basecamp.ScheduleEntry>>();
  getStepType() {
    return 'ReturnUpdateScheduleEntry';
  }
  execute(_context: Context, input: MutationResult<basecamp.ScheduleEntry>): StepDecision {
    return gracefulComplete(input.value);
  }
}

/** Replace the selected schedule entry with its complete editable state. */
export class UpdateScheduleEntryFlow implements Flow<basecamp.UpdateScheduleEntryInput> {
  constructor(private readonly connection: basecamp.Connection<basecamp.Operations>) {}
  getFlowType() {
    return 'BasecampUpdateScheduleEntryTypeScript';
  }
  getSteps(): StepList<basecamp.UpdateScheduleEntryInput> {
    const complete = new Complete();
    const update = basecamp.newUpdateScheduleEntryStep<basecamp.UpdateScheduleEntryInput>({
      stepType: 'UpdateScheduleEntry',
      inputCodec: jsonCodec<basecamp.UpdateScheduleEntryInput>(),
      annotations: {
        groupId: 'basecamp',
        groupLabel: 'Basecamp',
        explanation: 'Replace the selected schedule entry.',
      },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: complete,
    });
    return StepList.startStep(update).otherSteps(complete);
  }
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
