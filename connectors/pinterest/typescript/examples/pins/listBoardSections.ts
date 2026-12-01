// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute,
  StepList,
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
  newListBoardSectionsStep,
  type Connection,
  type ListBoardSectionsInput,
  type BoardSectionsPage,
} from '@superdurable/connector-pinterest';

/** Static Dex Web connection for the Pins example. */
export const ConnectionName = 'pinterest';
const resultAttribute = new Attribute<BoardSectionsPage>(
  'pinterest-typescript-listBoardSections',
  jsonCodec<BoardSectionsPage>(),
);

/** List one page of sections on a board. */
export class ListBoardSectionsFlow implements Flow<ListBoardSectionsInput> {
  private readonly complete = new CompleteListBoardSections();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Pins connection name differs');
    this.read = newListBoardSectionsStep<ListBoardSectionsInput>({
      stepType: 'CallListBoardSections',
      annotations: {
        groupId: 'provider',
        groupLabel: 'Pinterest',
        explanation: 'List one page of sections on a board.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string {
    return 'PinterestListBoardSectionsTypeScript';
  }
  /** Register the provider and completion Steps. */ getSteps(): StepList<ListBoardSectionsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the query result and complete the Flow."
class CompleteListBoardSections implements Step<QueryResult<BoardSectionsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<BoardSectionsPage>>();
  getStepType(): string {
    return 'CompleteListBoardSections';
  }
  execute(context: Context, result: QueryResult<BoardSectionsPage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
