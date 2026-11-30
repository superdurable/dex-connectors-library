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
  newListDomainsStep,
  type Connection,
  type ListDomainsInput,
  type DomainsOutput,
} from '@superdurable/connector-mailgun';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'mailgun';
const resultAttribute = new Attribute<DomainsOutput>(
  'mailgun-domains-page',
  exactIntegerJSONCodec<DomainsOutput>(),
);

/** List account sending domains through the named Mailgun connection. */
export class ListDomainsFlow implements Flow<ListDomainsInput> {
  private readonly complete = new CompleteInspection();
  private readonly read;

  /** Bind one named provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Mailgun connection name differs');
    this.read = newListDomainsStep<ListDomainsInput>({
      stepType: 'CallListDomains',
      inputCodec: exactIntegerJSONCodec<ListDomainsInput>(),
      annotations: {
        groupId: 'provider',
        groupLabel: 'Mailgun domains',
        explanation: 'List Mailgun sending domains and return the account count.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('CompleteMailgun'),
    });
  }

  /** Return the stable Flow identity. */ getFlowType(): string {
    return 'ListDomainsTypeScript';
  }
  /** Register provider and completion Steps. */ getSteps(): StepList<ListDomainsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Persist the selected provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the selected provider result and complete the Flow."
class CompleteInspection implements Step<QueryResult<DomainsOutput>> {
  /** Preserve full-width domain counts on the Step transition. */
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<DomainsOutput>>();
  /** Return the stable Step identity. */ getStepType(): string {
    return 'CompleteMailgun';
  }
  /** Persist the Query result. */
  execute(context: Context, result: QueryResult<DomainsOutput>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
