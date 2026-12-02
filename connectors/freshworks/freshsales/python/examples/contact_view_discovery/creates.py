# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Freshsales metadata Flows."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.freshworks_freshsales import (
    AppointmentMetadata,
    Connection,
    ContactMetadata,
    CreateAccountInput,
    CreateAppointmentInput,
    CreateContactInput,
    CreateDealInput,
    CreateNoteInput,
    CreateSalesActivityInput,
    CRMRecordMetadata,
    NoteMetadata,
    SalesActivityMetadata,
    new_create_account_step,
    new_create_appointment_step,
    new_create_contact_step,
    new_create_deal_step,
    new_create_note_step,
    new_create_sales_activity_step,
)

CONNECTION_NAME = "freshsales"


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _CreateContactCompleted(dex.Step[MutationResult[ContactMetadata]]):
    def get_step_type(self) -> str:
        return "FreshsalesCreateContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateContactFlow(dex.Flow[CreateContactInput]):
    """Create a contact with bounded duplicate sends."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateContactCompleted()
        self._operation = new_create_contact_step(
            step_type="FreshsalesCreateContact",
            step_input_type=CreateContactInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Create a contact with bounded duplicate sends.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesCreateContactPython"

    def get_steps(self) -> dex.StepList[CreateContactInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _CreateAccountCompleted(dex.Step[MutationResult[CRMRecordMetadata]]):
    def get_step_type(self) -> str:
        return "FreshsalesCreateAccountCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CRMRecordMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateAccountFlow(dex.Flow[CreateAccountInput]):
    """Create a sales account with bounded duplicate sends."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateAccountCompleted()
        self._operation = new_create_account_step(
            step_type="FreshsalesCreateAccount",
            step_input_type=CreateAccountInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Create a sales account with bounded duplicate sends.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesCreateAccountPython"

    def get_steps(self) -> dex.StepList[CreateAccountInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _CreateDealCompleted(dex.Step[MutationResult[CRMRecordMetadata]]):
    def get_step_type(self) -> str:
        return "FreshsalesCreateDealCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CRMRecordMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateDealFlow(dex.Flow[CreateDealInput]):
    """Create a deal with amount and sales account, with bounded duplicate sends."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateDealCompleted()
        self._operation = new_create_deal_step(
            step_type="FreshsalesCreateDeal",
            step_input_type=CreateDealInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Create a deal with amount and sales account, with bounded duplicate sends.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesCreateDealPython"

    def get_steps(self) -> dex.StepList[CreateDealInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _CreateNoteCompleted(dex.Step[MutationResult[NoteMetadata]]):
    def get_step_type(self) -> str:
        return "FreshsalesCreateNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[NoteMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateNoteFlow(dex.Flow[CreateNoteInput]):
    """Create a note on a contact, sales account, or deal with bounded duplicate sends."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateNoteCompleted()
        self._operation = new_create_note_step(
            step_type="FreshsalesCreateNote",
            step_input_type=CreateNoteInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Attach a note to a contact, sales account, or deal.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesCreateNotePython"

    def get_steps(self) -> dex.StepList[CreateNoteInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _CreateAppointmentCompleted(dex.Step[MutationResult[AppointmentMetadata]]):
    def get_step_type(self) -> str:
        return "FreshsalesCreateAppointmentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AppointmentMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateAppointmentFlow(dex.Flow[CreateAppointmentInput]):
    """Create an appointment with bounded duplicate sends."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateAppointmentCompleted()
        self._operation = new_create_appointment_step(
            step_type="FreshsalesCreateAppointment",
            step_input_type=CreateAppointmentInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Create an appointment with bounded duplicate sends.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesCreateAppointmentPython"

    def get_steps(self) -> dex.StepList[CreateAppointmentInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _CreateSalesActivityCompleted(dex.Step[MutationResult[SalesActivityMetadata]]):
    def get_step_type(self) -> str:
        return "FreshsalesCreateSalesActivityCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SalesActivityMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateSalesActivityFlow(dex.Flow[CreateSalesActivityInput]):
    """Create a sales activity with bounded duplicate sends."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateSalesActivityCompleted()
        self._operation = new_create_sales_activity_step(
            step_type="FreshsalesCreateSalesActivity",
            step_input_type=CreateSalesActivityInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Create a sales activity with bounded duplicate sends.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesCreateSalesActivityPython"

    def get_steps(self) -> dex.StepList[CreateSalesActivityInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
