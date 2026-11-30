# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete one explicitly selected ActiveCampaign resource."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.activecampaign import (
    Connection,
    DeleteAccountContactInput,
    DeleteAccountInput,
    DeleteConnectionInput,
    DeleteDealInput,
    DeleteEcommerceCustomerInput,
    DeleteTagInput,
    new_delete_account_contact_step,
    new_delete_account_step,
    new_delete_connection_step,
    new_delete_deal_step,
    new_delete_ecommerce_customer_step,
    new_delete_tag_step,
)

CONNECTION_NAME = "activecampaign"


@dataclass(frozen=True, slots=True)
class DeletionSelection:
    """Choose a resource kind and the numeric ID to delete from ActiveCampaign."""

    resource: str
    resource_id: str = field(metadata={"dex_json_name": "resourceId"})


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Route the supplied ID to the selected resource's deletion Step."
class _SelectDeletion(dex.Step[DeletionSelection]):
    def get_step_type(self) -> str:
        return "SelectDeletion"

    def execute(self, context: dex.Context, input: DeletionSelection) -> dex.StepDecision:
        if input.resource == "account":
            return dex.go_to(dex.StepRef("DeleteAccount"), DeleteAccountInput(account_id=input.resource_id))
        if input.resource == "accountContact":
            return dex.go_to(
                dex.StepRef("DeleteAccountContact"),
                DeleteAccountContactInput(association_id=input.resource_id),
            )
        if input.resource == "connection":
            return dex.go_to(
                dex.StepRef("DeleteConnection"), DeleteConnectionInput(connection_id=input.resource_id)
            )
        if input.resource == "deal":
            return dex.go_to(dex.StepRef("DeleteDeal"), DeleteDealInput(deal_id=input.resource_id))
        if input.resource == "ecommerceCustomer":
            return dex.go_to(
                dex.StepRef("DeleteEcommerceCustomer"),
                DeleteEcommerceCustomerInput(customer_id=input.resource_id),
            )
        if input.resource == "tag":
            return dex.go_to(dex.StepRef("DeleteTag"), DeleteTagInput(tag_id=input.resource_id))
        raise ValueError("unknown ActiveCampaign resource kind")


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Return the resource ID from the confirmed deletion receipt."
class _ReturnDeletion(dex.Step[MutationResult[dict[str, object]]]):
    def get_step_type(self) -> str:
        return "ReturnDeletion"

    def execute(self, context: dex.Context, input: MutationResult[dict[str, object]]) -> dex.StepDecision:
        return dex.graceful_complete(input.receipt.provider_object_id)


class ResourceDeletionFlow(dex.Flow[DeletionSelection]):
    """Delete exactly one resource using the configured ActiveCampaign connection."""

    def __init__(self, connection: Connection) -> None:
        self.start = _SelectDeletion()
        self.complete = _ReturnDeletion()
        self.delete_account = new_delete_account_step(
            step_type="DeleteAccount",
            step_input_type=DeleteAccountInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            deleted=dex.StepRef("ReturnDeletion"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Delete the selected account by its numeric provider ID.",
            },
        )
        self.delete_account_contact = new_delete_account_contact_step(
            step_type="DeleteAccountContact",
            step_input_type=DeleteAccountContactInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            deleted=dex.StepRef("ReturnDeletion"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Delete the selected link by its numeric provider ID.",
            },
        )
        self.delete_connection = new_delete_connection_step(
            step_type="DeleteConnection",
            step_input_type=DeleteConnectionInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            deleted=dex.StepRef("ReturnDeletion"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Delete the selected connection by its numeric provider ID.",
            },
        )
        self.delete_deal = new_delete_deal_step(
            step_type="DeleteDeal",
            step_input_type=DeleteDealInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            deleted=dex.StepRef("ReturnDeletion"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Delete the selected deal by its numeric provider ID.",
            },
        )
        self.delete_ecommerce_customer = new_delete_ecommerce_customer_step(
            step_type="DeleteEcommerceCustomer",
            step_input_type=DeleteEcommerceCustomerInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            deleted=dex.StepRef("ReturnDeletion"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Delete the selected customer by its numeric provider ID.",
            },
        )
        self.delete_tag = new_delete_tag_step(
            step_type="DeleteTag",
            step_input_type=DeleteTagInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            deleted=dex.StepRef("ReturnDeletion"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Delete the selected tag by its numeric provider ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "ActiveCampaignResourceDeletionPython"

    def get_steps(self) -> dex.StepList[DeletionSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.delete_account,
            self.delete_account_contact,
            self.delete_connection,
            self.delete_deal,
            self.delete_ecommerce_customer,
            self.delete_tag,
            self.complete,
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
