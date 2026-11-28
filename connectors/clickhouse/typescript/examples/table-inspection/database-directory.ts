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
  newListDatabasesStep,
  type Operations,
  type Connection,
  type DatabasesPage,
  type ListDatabasesInput,
} from '@superdurable/connector-clickhouse';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'clickhouse';
const metadataAttribute = new Attribute<DatabasesPage>(
  'clickhouse-list_databases',
  jsonCodec<DatabasesPage>(),
);

/** Read database names through a typed ClickHouse Query. */
export class DatabaseDirectoryFlow implements Flow<ListDatabasesInput> {
  private readonly complete = new CompleteDatabaseDirectory();
  private readonly read;

  /** Bind the static provider connection. */
  constructor(connection: Connection<Pick<Operations, 'listDatabases'>>) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('ClickHouse connection name differs');
    this.read = newListDatabasesStep<ListDatabasesInput>({
      stepType: 'CallListDatabases',
      annotations: {
        groupId: 'provider',
        groupLabel: 'ClickHouse',
        explanation: 'Read database names from ClickHouse.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('CompleteListDatabases'),
    });
  }

  /** Return the stable example Flow identity. */ getFlowType(): string {
    return 'ClickHouseDatabaseDirectoryTypeScript';
  }
  /** Register the provider and completion Steps. */
  getSteps(): StepList<ListDatabasesInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Persist the database names result. */
  getPersistenceSchema(): PersistenceSchema {
    return { attributes: [metadataAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the database names and complete the Flow."
class CompleteDatabaseDirectory implements Step<QueryResult<DatabasesPage>> {
  /** Return the stable Step identity. */ getStepType(): string {
    return 'CompleteListDatabases';
  }
  /** Persist and return the database names. */
  execute(context: Context, result: QueryResult<DatabasesPage>): StepDecision {
    metadataAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
