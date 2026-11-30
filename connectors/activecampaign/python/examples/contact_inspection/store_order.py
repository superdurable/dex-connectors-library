# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Write the absolute state of one store order and return its provider receipt."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.activecampaign import (
    Connection,
    EcommerceOrderUpsertMetadata,
    UpsertEcommerceOrderInput,
    new_upsert_ecommerce_order_step,
)

CONNECTION_NAME = "activecampaign"


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Return the confirmed store order ID and Dex call identity."
class _ReturnStoreOrderReceipt(dex.Step[MutationResult[EcommerceOrderUpsertMetadata]]):
    def get_step_type(self) -> str:
        return "ReturnStoreOrderReceipt"

    def execute(
        self, context: dex.Context, input: MutationResult[EcommerceOrderUpsertMetadata]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.receipt)


class StoreOrderFlow(dex.Flow[UpsertEcommerceOrderInput]):
    """Upsert a store order under its stable connection and external order ID."""

    def __init__(self, connection: Connection) -> None:
        self.complete = _ReturnStoreOrderReceipt()
        self.upsert = new_upsert_ecommerce_order_step(
            step_type="UpsertEcommerceOrder",
            step_input_type=UpsertEcommerceOrderInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda order: order,
            upserted=self.complete,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Send the keyed order and verify its store ID, connection and email.",
            },
        )

    def get_flow_type(self) -> str:
        return "ActiveCampaignStoreOrderPython"

    def get_steps(self) -> dex.StepList[UpsertEcommerceOrderInput]:
        return dex.StepList.start_step(self.upsert).other_steps(self.complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
