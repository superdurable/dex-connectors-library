// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash } from 'node:crypto';
import {
  Attribute,
  StepList,
  gracefulComplete,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { TriggerBindingDefinition, TriggerEvent } from '@superdurable/connectors-sdk';
import {
  defineRepositoryEventReceivedTriggerBinding,
  repositoryEventCodec,
  type RepositoryEvent,
} from '@superdurable/connector-atlassian-bitbucket';

/** Static connection name selected by the Worker and Trigger. */ export const ConnectionName = 'bitbucket';
/** Stable binding name for verified repository events. */ export const BindingName = 'repository-events';
/** Persisted, verified repository event. */ export const repositoryEventReceivedAttribute =
  new Attribute<RepositoryEvent>('bitbucket-repository-event', repositoryEventCodec);

/** Record a verified Bitbucket repository or workspace event. */
export class RepositoryEventFlow implements Flow<RepositoryEvent> {
  private readonly record = new RecordRepositoryEvent();
  /** Stable Flow type. */ getFlowType(): string {
    return 'BitbucketRepositoryEventFlow';
  }
  /** Register the record Step. */ getSteps(): StepList<RepositoryEvent> {
    return StepList.startStep(this.record);
  }
  /** Register the persisted repository event. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [repositoryEventReceivedAttribute] };
  }
  /** Declare the repository webhook binding for Dex Web. */
  getConnectorTriggerBindings(): TriggerBindingDefinition[] {
    return [
      defineRepositoryEventReceivedTriggerBinding({
        connectionName: ConnectionName,
        bindingName: BindingName,
      }),
    ];
  }
}

/** Admit all events selected by the stored binding. */
export function acceptRepositoryEvent(event: TriggerEvent<RepositoryEvent>): boolean {
  return Boolean(event.payload.eventKey);
}
/** Derive a stable Flow ID from the Bitbucket delivery ID. */
export function resolveFlowId(event: TriggerEvent<RepositoryEvent>): string {
  return 'bitbucket-event-' + createHash('sha256').update(event.id).digest('hex');
}
/** Keep the verified event and no credentials in Flow input. */
export function mapToFlowInput(event: TriggerEvent<RepositoryEvent>): RepositoryEvent {
  return event.payload;
}

/** Persist a verified repository event. */
// dex:group group-id:bitbucket-repository group-label:"Bitbucket Repository"
// dex:explanation text:"Persist the verified repository event and complete the Flow."
export class RecordRepositoryEvent implements Step<RepositoryEvent> {
  /** Read full-width Bitbucket identifiers from Dex. */
  readonly inputCodec = repositoryEventCodec;
  /** Stable Step identity. */ getStepType(): string {
    return 'RecordRepositoryEvent';
  }
  /** Store the event and complete. */
  execute(context: Context, event: RepositoryEvent): StepDecision {
    repositoryEventReceivedAttribute.set(context, event);
    return gracefulComplete(event);
  }
}
