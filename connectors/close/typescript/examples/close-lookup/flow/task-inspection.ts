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
  newListTasksStep,
  newGetTaskStep,
  type Connection,
  type Operations,
  type GetTaskInput,
  type TaskPage,
  type Task,
} from '@superdurable/connector-close';

interface TaskPageSelection {
  leadId: string;
  skip?: number;
  limit?: number;
}

const ConnectionName = 'close';

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read the first result when the page contains records."
class SelectTask implements Step<QueryResult<TaskPage>> {
  readonly inputCodec = jsonCodec<QueryResult<TaskPage>>();
  getStepType(): string {
    return 'SelectTask';
  }
  execute(_context: Context, result: QueryResult<TaskPage>): StepDecision {
    const first = result.value.tasks?.[0];
    if (!first) return gracefulComplete({ record: null });
    return goTo(new StepRef('GetTask'), { taskId: first.id });
  }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete with the metadata returned by the detail query."
class ReturnTask implements Step<QueryResult<Task>> {
  readonly inputCodec = jsonCodec<QueryResult<Task>>();
  getStepType(): string {
    return 'ReturnTask';
  }
  execute(_context: Context, result: QueryResult<Task>): StepDecision {
    return gracefulComplete({ record: result.value });
  }
}

/** Inspect the first task on a selected page. */
export class TaskInspectionFlow implements Flow<TaskPageSelection> {
  private readonly page;
  private readonly detail;
  private readonly select = new SelectTask();
  private readonly complete = new ReturnTask();

  /** Bind both provider Steps to the same project connection. */
  constructor(connection: Connection<Pick<Operations, 'listTasks' | 'getTask'>>) {
    this.page = newListTasksStep<TaskPageSelection>({
      stepType: 'ListTasks',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectTask'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Read the selected page of tasks.',
      },
    });
    this.detail = newGetTaskStep<GetTaskInput>({
      stepType: 'GetTask',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnTask'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Look up the selected task by ID.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'CloseTaskInspectionTypeScript';
  }
  /** Register the page read, selection, detail lookup and completion. */
  getSteps(): StepList<TaskPageSelection> {
    return StepList.startStep(this.page).otherSteps(this.select, this.detail, this.complete);
  }
  /** This Flow carries its selection in Step inputs. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
