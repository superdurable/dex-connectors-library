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
// dex:explanation text:"Return the result confirmed by Basecamp."
class Complete implements Step<MutationResult<basecamp.ScheduleEntry>> {
  readonly inputCodec = jsonCodec<MutationResult<basecamp.ScheduleEntry>>();
  getStepType() {
    return 'ReturnCreateScheduleEntry';
  }
  execute(_context: Context, input: MutationResult<basecamp.ScheduleEntry>): StepDecision {
    return gracefulComplete(input.value);
  }
}

/** Create a schedule entry within the configured send cap. */
export class CreateScheduleEntryFlow implements Flow<basecamp.CreateScheduleEntryInput> {
  constructor(private readonly connection: basecamp.Connection<basecamp.Operations>) {}
  getFlowType() {
    return 'BasecampCreateScheduleEntryTypeScript';
  }
  getSteps(): StepList<basecamp.CreateScheduleEntryInput> {
    const complete = new Complete();
    const operation = basecamp.newCreateScheduleEntryStep<basecamp.CreateScheduleEntryInput>({
      stepType: 'CreateScheduleEntry',
      inputCodec: jsonCodec<basecamp.CreateScheduleEntryInput>(),
      annotations: {
        groupId: 'basecamp',
        groupLabel: 'Basecamp',
        explanation: 'Create a schedule entry in the selected account.',
      },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: complete,
    });
    return StepList.startStep(operation).otherSteps(complete);
  }
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
