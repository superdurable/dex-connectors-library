# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Keap Flows with bounded sends."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.keap import (
    CompanyNameInput,
    CompanyProfile,
    Connection,
    ContactNote,
    CreateContactNoteInput,
    CreateEmailRecordInput,
    CreateOrderInput,
    CreateProductInput,
    EmailRecord,
    EmailSendReceipt,
    OrderProfile,
    ProductProfile,
    SendEmailInput,
    new_create_company_step,
    new_create_contact_note_step,
    new_create_email_record_step,
    new_create_order_step,
    new_create_product_step,
    new_send_email_step,
)

CONNECTION_NAME = "keap"


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _CreateCompanyCompleted(dex.Step[MutationResult[CompanyProfile]]):
    def get_step_type(self) -> str:
        return "KeapCreateCompanyCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CompanyProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCompanyFlow(dex.Flow[CompanyNameInput]):
    """Create a Keap company with a bounded resend budget."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCompanyCompleted()
        self._operation = new_create_company_step(
            step_type="KeapCreateCompany",
            step_input_type=CompanyNameInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Create a Keap company with a bounded resend budget.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapCreateCompanyPython"

    def get_steps(self) -> dex.StepList[CompanyNameInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _CreateContactNoteCompleted(dex.Step[MutationResult[ContactNote]]):
    def get_step_type(self) -> str:
        return "KeapCreateContactNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactNote]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateContactNoteFlow(dex.Flow[CreateContactNoteInput]):
    """Add a note to a Keap contact with bounded sends."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateContactNoteCompleted()
        self._operation = new_create_contact_note_step(
            step_type="KeapCreateContactNote",
            step_input_type=CreateContactNoteInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Add a note to a Keap contact with bounded sends.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapCreateContactNotePython"

    def get_steps(self) -> dex.StepList[CreateContactNoteInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _CreateOrderCompleted(dex.Step[MutationResult[OrderProfile]]):
    def get_step_type(self) -> str:
        return "KeapCreateOrderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[OrderProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateOrderFlow(dex.Flow[CreateOrderInput]):
    """Create an order with one product and bounded sends."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateOrderCompleted()
        self._operation = new_create_order_step(
            step_type="KeapCreateOrder",
            step_input_type=CreateOrderInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Create an order with one product and bounded sends.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapCreateOrderPython"

    def get_steps(self) -> dex.StepList[CreateOrderInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _CreateProductCompleted(dex.Step[MutationResult[ProductProfile]]):
    def get_step_type(self) -> str:
        return "KeapCreateProductCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ProductProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateProductFlow(dex.Flow[CreateProductInput]):
    """Create a Keap product with bounded sends."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateProductCompleted()
        self._operation = new_create_product_step(
            step_type="KeapCreateProduct",
            step_input_type=CreateProductInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Create a Keap product with bounded sends.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapCreateProductPython"

    def get_steps(self) -> dex.StepList[CreateProductInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _CreateEmailRecordCompleted(dex.Step[MutationResult[EmailRecord]]):
    def get_step_type(self) -> str:
        return "KeapCreateEmailRecordCompleted"

    def execute(self, context: dex.Context, input: MutationResult[EmailRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateEmailRecordFlow(dex.Flow[CreateEmailRecordInput]):
    """Record an email that was already sent outside Keap."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateEmailRecordCompleted()
        self._operation = new_create_email_record_step(
            step_type="KeapCreateEmailRecord",
            step_input_type=CreateEmailRecordInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Record an email that was already sent outside Keap.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapCreateEmailRecordPython"

    def get_steps(self) -> dex.StepList[CreateEmailRecordInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _SendEmailCompleted(dex.Step[MutationResult[EmailSendReceipt]]):
    def get_step_type(self) -> str:
        return "KeapSendEmailCompleted"

    def execute(self, context: dex.Context, input: MutationResult[EmailSendReceipt]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendEmailFlow(dex.Flow[SendEmailInput]):
    """Send one email to one Keap contact with bounded sends."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendEmailCompleted()
        self._operation = new_send_email_step(
            step_type="KeapSendEmail",
            step_input_type=SendEmailInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Send one email to one Keap contact with bounded sends.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapSendEmailPython"

    def get_steps(self) -> dex.StepList[SendEmailInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
