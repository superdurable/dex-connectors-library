# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update one selected resource or upsert a contact by email."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.activecampaign import (
    Connection,
    SyncContactInput,
    UpdateAccountContactInput,
    UpdateAccountInput,
    UpdateConnectionInput,
    UpdateContactInput,
    UpdateDealInput,
    UpdateDealNoteInput,
    UpdateEcommerceCustomerInput,
    UpdateTagInput,
    new_sync_contact_step,
    new_update_account_contact_step,
    new_update_account_step,
    new_update_connection_step,
    new_update_contact_step,
    new_update_deal_note_step,
    new_update_deal_step,
    new_update_ecommerce_customer_step,
    new_update_tag_step,
)

CONNECTION_NAME = "activecampaign"


@dataclass(frozen=True, slots=True)
class UpdateSelection:
    """Select a resource and supply its replacement field, ID, and optional note ID."""

    resource: str
    replacement: str
    resource_id: str = field(default="", metadata={"dex_json_name": "resourceId"})
    note_id: str = field(default="", metadata={"dex_json_name": "noteId"})
    tag_description: str = field(default="", metadata={"dex_json_name": "tagDescription"})


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Choose the operation that owns the selected CRM field."
class _SelectUpdate(dex.Step[UpdateSelection]):
    def get_step_type(self) -> str:
        return "SelectUpdate"

    def execute(self, context: dex.Context, input: UpdateSelection) -> dex.StepDecision:
        if input.resource == "account":
            return dex.go_to(
                dex.StepRef("UpdateAccount"),
                UpdateAccountInput(account_id=input.resource_id, name=input.replacement),
            )
        if input.resource == "accountContact":
            return dex.go_to(
                dex.StepRef("UpdateAccountContact"),
                UpdateAccountContactInput(association_id=input.resource_id, job_title=input.replacement),
            )
        if input.resource == "connection":
            return dex.go_to(
                dex.StepRef("UpdateConnection"),
                UpdateConnectionInput(connection_id=input.resource_id, name=input.replacement),
            )
        if input.resource == "contact":
            return dex.go_to(
                dex.StepRef("UpdateContact"),
                UpdateContactInput(contact_id=input.resource_id, first_name=input.replacement),
            )
        if input.resource == "contactByEmail":
            return dex.go_to(dex.StepRef("SyncContact"), SyncContactInput(email=input.replacement))
        if input.resource == "deal":
            return dex.go_to(
                dex.StepRef("UpdateDeal"), UpdateDealInput(deal_id=input.resource_id, title=input.replacement)
            )
        if input.resource == "dealNote":
            return dex.go_to(
                dex.StepRef("UpdateDealNote"),
                UpdateDealNoteInput(deal_id=input.resource_id, text=input.replacement, note_id=input.note_id),
            )
        if input.resource == "ecommerceCustomer":
            return dex.go_to(
                dex.StepRef("UpdateEcommerceCustomer"),
                UpdateEcommerceCustomerInput(customer_id=input.resource_id, external_id=input.replacement),
            )
        if input.resource == "tag":
            return dex.go_to(
                dex.StepRef("UpdateTag"),
                UpdateTagInput(
                    tag_id=input.resource_id, name=input.replacement, description=input.tag_description
                ),
            )
        raise ValueError("unknown ActiveCampaign resource kind")


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Return the provider-confirmed resource ID and Dex call identity."
class _ReturnUpdateReceipt(dex.Step[MutationResult[dict[str, object]]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateReceipt"

    def execute(self, context: dex.Context, input: MutationResult[dict[str, object]]) -> dex.StepDecision:
        return dex.graceful_complete(input.receipt)


class ResourceUpdateFlow(dex.Flow[UpdateSelection]):
    """Write a selected CRM field and return the confirmed mutation receipt."""

    def __init__(self, connection: Connection) -> None:
        self.start = _SelectUpdate()
        self.complete = _ReturnUpdateReceipt()
        self.update_account = new_update_account_step(
            step_type="UpdateAccount",
            step_input_type=UpdateAccountInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=dex.StepRef("ReturnUpdateReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Replace the name field of the selected account.",
            },
        )
        self.update_account_contact = new_update_account_contact_step(
            step_type="UpdateAccountContact",
            step_input_type=UpdateAccountContactInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=dex.StepRef("ReturnUpdateReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Replace the jobTitle field of the selected accountContact.",
            },
        )
        self.update_connection = new_update_connection_step(
            step_type="UpdateConnection",
            step_input_type=UpdateConnectionInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=dex.StepRef("ReturnUpdateReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Replace the name field of the selected connection.",
            },
        )
        self.update_contact = new_update_contact_step(
            step_type="UpdateContact",
            step_input_type=UpdateContactInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=dex.StepRef("ReturnUpdateReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Replace the firstName field of the selected contact.",
            },
        )
        self.sync_contact = new_sync_contact_step(
            step_type="SyncContact",
            step_input_type=SyncContactInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            synced=dex.StepRef("ReturnUpdateReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Upsert the contact by email.",
            },
        )
        self.update_deal = new_update_deal_step(
            step_type="UpdateDeal",
            step_input_type=UpdateDealInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=dex.StepRef("ReturnUpdateReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Replace the title field of the selected deal.",
            },
        )
        self.update_deal_note = new_update_deal_note_step(
            step_type="UpdateDealNote",
            step_input_type=UpdateDealNoteInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=dex.StepRef("ReturnUpdateReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Replace the text field of the selected dealNote.",
            },
        )
        self.update_ecommerce_customer = new_update_ecommerce_customer_step(
            step_type="UpdateEcommerceCustomer",
            step_input_type=UpdateEcommerceCustomerInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=dex.StepRef("ReturnUpdateReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Replace the externalId field of the selected ecommerceCustomer.",
            },
        )
        self.update_tag = new_update_tag_step(
            step_type="UpdateTag",
            step_input_type=UpdateTagInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=dex.StepRef("ReturnUpdateReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Replace the name field of the selected tag.",
            },
        )

    def get_flow_type(self) -> str:
        return "ActiveCampaignResourceUpdatePython"

    def get_steps(self) -> dex.StepList[UpdateSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.update_account,
            self.update_account_contact,
            self.update_connection,
            self.update_contact,
            self.sync_contact,
            self.update_deal,
            self.update_deal_note,
            self.update_ecommerce_customer,
            self.update_tag,
            self.complete,
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
