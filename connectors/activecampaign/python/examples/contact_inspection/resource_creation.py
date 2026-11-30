# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create one selected CRM record."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.activecampaign import (
    Connection,
    CreateAccountContactInput,
    CreateAccountInput,
    CreateConnectionInput,
    CreateDealInput,
    CreateDealNoteInput,
    CreateEcommerceCustomerInput,
    CreateTagInput,
    new_create_account_contact_step,
    new_create_account_step,
    new_create_connection_step,
    new_create_deal_note_step,
    new_create_deal_step,
    new_create_ecommerce_customer_step,
    new_create_tag_step,
)

CONNECTION_NAME = "activecampaign"


@dataclass(frozen=True, slots=True)
class CreationRequest:
    """Supply exactly one creation input."""

    create_account: CreateAccountInput | None = field(
        default=None, metadata={"dex_json_name": "createAccount"}
    )
    create_account_contact: CreateAccountContactInput | None = field(
        default=None, metadata={"dex_json_name": "createAccountContact"}
    )
    create_connection: CreateConnectionInput | None = field(
        default=None, metadata={"dex_json_name": "createConnection"}
    )
    create_deal: CreateDealInput | None = field(default=None, metadata={"dex_json_name": "createDeal"})
    create_deal_note: CreateDealNoteInput | None = field(
        default=None, metadata={"dex_json_name": "createDealNote"}
    )
    create_ecommerce_customer: CreateEcommerceCustomerInput | None = field(
        default=None, metadata={"dex_json_name": "createEcommerceCustomer"}
    )
    create_tag: CreateTagInput | None = field(default=None, metadata={"dex_json_name": "createTag"})


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Select the creation Step from the populated request field."
class _SelectCreation(dex.Step[CreationRequest]):
    def get_step_type(self) -> str:
        return "SelectCreation"

    def execute(self, context: dex.Context, input: CreationRequest) -> dex.StepDecision:
        if (
            sum(
                value is not None
                for value in (
                    input.create_account,
                    input.create_account_contact,
                    input.create_connection,
                    input.create_deal,
                    input.create_deal_note,
                    input.create_ecommerce_customer,
                    input.create_tag,
                )
            )
            != 1
        ):
            raise ValueError("supply exactly one creation input")
        if input.create_account is not None:
            return dex.go_to(dex.StepRef("CreateAccount"), input.create_account)
        if input.create_account_contact is not None:
            return dex.go_to(dex.StepRef("CreateAccountContact"), input.create_account_contact)
        if input.create_connection is not None:
            return dex.go_to(dex.StepRef("CreateConnection"), input.create_connection)
        if input.create_deal is not None:
            return dex.go_to(dex.StepRef("CreateDeal"), input.create_deal)
        if input.create_deal_note is not None:
            return dex.go_to(dex.StepRef("CreateDealNote"), input.create_deal_note)
        if input.create_ecommerce_customer is not None:
            return dex.go_to(dex.StepRef("CreateEcommerceCustomer"), input.create_ecommerce_customer)
        if input.create_tag is not None:
            return dex.go_to(dex.StepRef("CreateTag"), input.create_tag)
        raise ValueError("missing creation input")


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Return the provider-confirmed resource ID and Dex call identity."
class _ReturnCreationReceipt(dex.Step[MutationResult[dict[str, object]]]):
    def get_step_type(self) -> str:
        return "ReturnCreationReceipt"

    def execute(self, context: dex.Context, input: MutationResult[dict[str, object]]) -> dex.StepDecision:
        return dex.graceful_complete(input.receipt)


class ResourceCreationFlow(dex.Flow[CreationRequest]):
    """Create a CRM record and return its provider receipt."""

    def __init__(self, connection: Connection) -> None:
        self.start = _SelectCreation()
        self.complete = _ReturnCreationReceipt()
        self.create_account = new_create_account_step(
            step_type="CreateAccount",
            step_input_type=CreateAccountInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=dex.StepRef("ReturnCreationReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Create a named CRM account.",
            },
        )
        self.create_account_contact = new_create_account_contact_step(
            step_type="CreateAccountContact",
            step_input_type=CreateAccountContactInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=dex.StepRef("ReturnCreationReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Associate a contact with an account.",
            },
        )
        self.create_connection = new_create_connection_step(
            step_type="CreateConnection",
            step_input_type=CreateConnectionInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=dex.StepRef("ReturnCreationReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Create an ecommerce store connection.",
            },
        )
        self.create_deal = new_create_deal_step(
            step_type="CreateDeal",
            step_input_type=CreateDealInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=dex.StepRef("ReturnCreationReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Create a deal in the selected pipeline stage.",
            },
        )
        self.create_deal_note = new_create_deal_note_step(
            step_type="CreateDealNote",
            step_input_type=CreateDealNoteInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=dex.StepRef("ReturnCreationReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Attach a note to the selected deal.",
            },
        )
        self.create_ecommerce_customer = new_create_ecommerce_customer_step(
            step_type="CreateEcommerceCustomer",
            step_input_type=CreateEcommerceCustomerInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=dex.StepRef("ReturnCreationReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Create a customer for an ecommerce connection.",
            },
        )
        self.create_tag = new_create_tag_step(
            step_type="CreateTag",
            step_input_type=CreateTagInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=dex.StepRef("ReturnCreationReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Create a contact tag.",
            },
        )

    def get_flow_type(self) -> str:
        return "ActiveCampaignResourceCreationPython"

    def get_steps(self) -> dex.StepList[CreationRequest]:
        return dex.StepList.start_step(self.start).other_steps(
            self.create_account,
            self.create_account_contact,
            self.create_connection,
            self.create_deal,
            self.create_deal_note,
            self.create_ecommerce_customer,
            self.create_tag,
            self.complete,
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
