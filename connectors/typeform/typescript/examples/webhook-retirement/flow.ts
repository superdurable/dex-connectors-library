// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  gracefulComplete,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetWebhookStep,
  newDeleteWebhookStep,
  newListWebhooksStep,
  type Connection,
  type DeletedWebhook,
  type GetWebhookInput,
  type Webhook,
  type WebhookList,
} from '@superdurable/connector-typeform';

/** Static Typeform connection configured for this example. */
export const ConnectionName = 'typeform-forms';

/** Remove the explicitly selected form webhook. */
export class RetireWebhookFlow implements Flow<GetWebhookInput> {
  /** Bind the selected connection. */
  constructor(private readonly connection: Connection) {}
  /** Stable Flow identity. */
  getFlowType(): string {
    return 'TypeformRetireWebhookTypeScript';
  }
  /** Register the read, delete, list and completion Steps. */
  getSteps(): StepList<GetWebhookInput> {
    const complete = new RemainingWebhookTags();
    const list = newListWebhooksStep<MutationResult<DeletedWebhook>>({
      stepType: 'ListRemainingWebhooks',
      connection: this.connection,
      connectionName: ConnectionName,
      annotations: {
        groupId: 'webhooks',
        groupLabel: 'Webhook management',
        explanation: 'List registrations on the same form after deletion.',
      },
      mapToOperationInput: (result) => ({ formId: result.value.formId }),
      listed: complete,
    });
    const remove = newDeleteWebhookStep<QueryResult<Webhook>>({
      stepType: 'DeleteSelectedWebhook',
      connection: this.connection,
      connectionName: ConnectionName,
      annotations: {
        groupId: 'webhooks',
        groupLabel: 'Webhook management',
        explanation: 'Delete the selected registration by its form and tag.',
      },
      mapToOperationInput: (result) => ({ formId: result.value.formId, tag: result.value.tag }),
      deleted: list,
    });
    const read = newGetWebhookStep<GetWebhookInput>({
      stepType: 'GetSelectedWebhook',
      connection: this.connection,
      connectionName: ConnectionName,
      annotations: {
        groupId: 'webhooks',
        groupLabel: 'Webhook management',
        explanation: 'Read the named webhook from Typeform.',
      },
      mapToOperationInput: (value) => value,
      found: remove,
    });
    return StepList.startStep(read).otherSteps(remove, list, complete);
  }
  /** Declare the Flow persistence schema. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}

// dex:group group-id:webhooks group-label:"Webhook management"
// dex:explanation text:"Return the remaining webhook tags after deletion."
class RemainingWebhookTags implements Step<QueryResult<WebhookList>> {
  getStepType(): string {
    return 'RemainingWebhookTags';
  }
  execute(_context: Context, result: QueryResult<WebhookList>): StepDecision {
    return gracefulComplete((result.value.webhooks ?? []).map((hook) => hook.tag));
  }
}
