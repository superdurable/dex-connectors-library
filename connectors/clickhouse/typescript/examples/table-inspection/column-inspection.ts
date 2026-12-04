// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute,
  StepList,
  StepRef,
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
  newListColumnsStep,
  type Operations,
  type Connection,
  type ColumnsPage,
  type ListColumnsInput,
} from '@superdurable/connector-clickhouse';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'clickhouse';
const metadataAttribute = new Attribute<ColumnsPage>('clickhouse-list_columns', jsonCodec<ColumnsPage>());

/** Read column names and types through a typed ClickHouse Query. */
export class ColumnInspectionFlow implements Flow<ListColumnsInput> {
  private readonly complete = new CompleteColumnInspection();
  private readonly read;

  /** Bind the static provider connection. */
  constructor(connection: Connection<Pick<Operations, 'listColumns'>>) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('ClickHouse connection name differs');
    this.read = newListColumnsStep<ListColumnsInput>({
      stepType: 'CallListColumns',
      annotations: {
        groupId: 'provider',
        groupLabel: 'ClickHouse',
        explanation: 'Read column names and types from ClickHouse.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('CompleteListColumns'),
    });
  }

  /** Return the stable example Flow identity. */ getFlowType(): string {
    return 'ClickHouseColumnInspectionTypeScript';
  }
  /** Register the provider and completion Steps. */
  getSteps(): StepList<ListColumnsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Persist the column names and types result. */
  getPersistenceSchema(): PersistenceSchema {
    return { attributes: [metadataAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the column names and types and complete the Flow."
class CompleteColumnInspection implements Step<QueryResult<ColumnsPage>> {
  /** Return the stable Step identity. */ getStepType(): string {
    return 'CompleteListColumns';
  }
  /** Persist and return the column names and types. */
  execute(context: Context, result: QueryResult<ColumnsPage>): StepDecision {
    metadataAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
