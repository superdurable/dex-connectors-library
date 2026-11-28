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
import type { TriggerBindingDefinition, TriggerEvent } from '@superdurable/connectors-sdk';
import {
  defineCheckoutSessionUpdatedTriggerBinding,
  type CheckoutSessionEvent,
} from '@superdurable/connector-stripe';

export const ConnectionName = 'stripe';
export const CheckoutTriggerBinding = 'checkout-events';

/** Fields the application records for each verified delivery. */
export interface CheckoutRecord {
  eventId: string;
  sessionId: string;
  eventType: string;
  paymentStatus: string;
}

export function acceptCheckoutRecord(event: TriggerEvent<CheckoutSessionEvent>): boolean {
  return Boolean(event.payload.session.id);
}
export function resolveFlowId(event: TriggerEvent<CheckoutSessionEvent>): string {
  return 'stripe-' + event.id;
}
export function mapToFlowInput(event: TriggerEvent<CheckoutSessionEvent>): CheckoutRecord {
  return {
    eventId: event.id,
    sessionId: event.payload.session.id,
    eventType: event.payload.type,
    paymentStatus: event.payload.session.paymentStatus ?? '',
  };
}

// dex:group group-id:checkout group-label:"Stripe Checkout"
// dex:explanation text:"Return the payment status from the verified Checkout Session event."
class RecordCheckout implements Step<CheckoutRecord> {
  getStepType(): string {
    return 'RecordCheckout';
  }
  execute(_context: Context, input: CheckoutRecord): StepDecision {
    return gracefulComplete(input);
  }
}

export class CheckoutRecorderFlow implements Flow<CheckoutRecord> {
  private readonly record = new RecordCheckout();
  getFlowType(): string {
    return 'StripeCheckoutRecorderTypeScript';
  }
  getSteps(): StepList<CheckoutRecord> {
    return StepList.startStep(this.record);
  }
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
  getConnectorTriggerBindings(): TriggerBindingDefinition[] {
    return [
      defineCheckoutSessionUpdatedTriggerBinding({
        connectionName: ConnectionName,
        bindingName: CheckoutTriggerBinding,
      }),
    ];
  }
}
