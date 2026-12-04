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
import type { TriggerBindingDefinition, TriggerEvent } from '@superdurable/connectors-sdk';
import {
  defineNotificationReceivedTriggerBinding,
  type SNSNotification,
} from '@superdurable/connector-amazon-sns';

/** Static connection name selected by the Worker and Trigger. */ export const ConnectionName = 'amazon-sns';
/** Stable binding name for verified notifications. */ export const BindingName = 'sns-notification';
/** Persisted, verified notification. */ export const notificationReceivedAttribute =
  new Attribute<SNSNotification>('sns-notification', jsonCodec<SNSNotification>());

/** Record a verified SNS notification. */
export class SNSNotificationFlow implements Flow<SNSNotification> {
  private readonly record = new RecordSNSNotification();
  /** Stable Flow type. */ getFlowType(): string {
    return 'AmazonSNSNotificationIntakeTypeScript';
  }
  /** Register the record Step. */ getSteps(): StepList<SNSNotification> {
    return StepList.startStep(this.record);
  }
  /** Register the persisted notification. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [notificationReceivedAttribute] };
  }
  /** Declare the regional topic binding for Dex Web. */
  getConnectorTriggerBindings(): TriggerBindingDefinition[] {
    return [
      defineNotificationReceivedTriggerBinding({
        connectionName: ConnectionName,
        bindingName: BindingName,
        configurationUI: {
          units: [
            {
              id: 'notificationTopic',
              unitId: 'topicARNInput',
              label: 'Notification topic',
              description:
                'Open https://console.aws.amazon.com/sns > Topics in the connection Region. Select the topic and copy its non-secret ARN, such as arn:aws:sns:us-east-1:123456789012:example-topic. Blank cannot save the binding.',
              required: true,
              bindings: [{ port: 'topicARN', jsonPointer: '/topicARN' }],
            },
          ],
        },
      }),
    ];
  }
}

/** Admit all events selected by the stored binding. */
export function acceptSNSNotification(event: TriggerEvent<SNSNotification>): boolean {
  return Boolean(event.payload.messageID);
}
/** Derive a stable Flow ID from the SNS delivery ID. */
export function resolveFlowId(event: TriggerEvent<SNSNotification>): string {
  return 'sns-notification-' + event.id;
}
/** Keep the verified event and no credentials in Flow input. */
export function mapToFlowInput(event: TriggerEvent<SNSNotification>): SNSNotification {
  return event.payload;
}

/** Persist a verified notification. */
// dex:group group-id:notification group-label:"Notification"
// dex:explanation text:"Persist the verified notification and complete the Flow."
export class RecordSNSNotification implements Step<SNSNotification> {
  /** Stable Step identity. */ getStepType(): string {
    return 'RecordSNSNotification';
  }
  /** Store the event and complete. */
  execute(context: Context, event: SNSNotification): StepDecision {
    notificationReceivedAttribute.set(context, event);
    return gracefulComplete(event);
  }
}
