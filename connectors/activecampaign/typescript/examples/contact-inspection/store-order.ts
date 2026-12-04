// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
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
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  newUpsertEcommerceOrderStep,
  type Connection,
  type EcommerceOrderUpsertMetadata,
  type UpsertEcommerceOrderInput,
} from '@superdurable/connector-activecampaign';

const ConnectionName = 'activecampaign';

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Return the confirmed store order ID and Dex call identity."
class ReturnStoreOrderReceipt implements Step<MutationResult<EcommerceOrderUpsertMetadata>> {
  readonly inputCodec = jsonCodec<MutationResult<EcommerceOrderUpsertMetadata>>();
  getStepType(): string {
    return 'ReturnStoreOrderReceipt';
  }
  execute(_context: Context, input: MutationResult<EcommerceOrderUpsertMetadata>): StepDecision {
    return gracefulComplete(input.receipt);
  }
}

/** Upsert a store order under its stable connection and external order ID. */
export class StoreOrderFlow implements Flow<UpsertEcommerceOrderInput> {
  private readonly complete = new ReturnStoreOrderReceipt();
  private readonly upsert;
  /** Bind the keyed upsert to the named ActiveCampaign connection. */
  constructor(connection: Connection) {
    this.upsert = newUpsertEcommerceOrderStep<UpsertEcommerceOrderInput>({
      stepType: 'UpsertEcommerceOrder',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (order) => order,
      upserted: new StepRef('ReturnStoreOrderReceipt'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Send the keyed order and verify its store ID, connection and email.',
      },
    });
  }
  /** Return the stable Flow identity. */
  getFlowType(): string {
    return 'ActiveCampaignStoreOrderTypeScript';
  }
  /** Start with the keyed upsert and finish with the receipt. */
  getSteps(): StepList<UpsertEcommerceOrderInput> {
    return StepList.startStep(this.upsert).otherSteps(this.complete);
  }
  /** The order travels as the typed Step input. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
