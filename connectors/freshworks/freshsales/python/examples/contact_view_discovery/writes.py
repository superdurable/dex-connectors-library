# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Freshsales metadata Flows."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.freshworks_freshsales import (
    AppointmentMetadata,
    Connection,
    ContactMetadata,
    CRMRecordMetadata,
    DeleteAccountInput,
    DeleteAppointmentInput,
    DeleteContactInput,
    DeletedContact,
    DeletedCRMRecord,
    DeleteDealInput,
    DeleteNoteInput,
    DeleteSalesActivityInput,
    NoteMetadata,
    SalesActivityMetadata,
    UpdateAccountInput,
    UpdateAppointmentInput,
    UpdateContactInput,
    UpdateDealInput,
    UpdateNoteInput,
    UpdateSalesActivityInput,
    new_delete_account_step,
    new_delete_appointment_step,
    new_delete_contact_step,
    new_delete_deal_step,
    new_delete_note_step,
    new_delete_sales_activity_step,
    new_update_account_step,
    new_update_appointment_step,
    new_update_contact_step,
    new_update_deal_step,
    new_update_note_step,
    new_update_sales_activity_step,
)

CONNECTION_NAME = "freshsales"


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _UpdateContactCompleted(dex.Step[MutationResult[ContactMetadata]]):
    def get_step_type(self) -> str:
        return "FreshsalesUpdateContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateContactFlow(dex.Flow[UpdateContactInput]):
    """Replace one contact's first and last names."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateContactCompleted()
        self._operation = new_update_contact_step(
            step_type="FreshsalesUpdateContact",
            step_input_type=UpdateContactInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Replace one contact's first and last names.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesUpdateContactPython"

    def get_steps(self) -> dex.StepList[UpdateContactInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _DeleteContactCompleted(dex.Step[MutationResult[DeletedContact]]):
    def get_step_type(self) -> str:
        return "FreshsalesDeleteContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedContact]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteContactFlow(dex.Flow[DeleteContactInput]):
    """Delete a contact by ID; a missing contact is already deleted."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteContactCompleted()
        self._operation = new_delete_contact_step(
            step_type="FreshsalesDeleteContact",
            step_input_type=DeleteContactInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Delete a contact by ID; a missing contact is already deleted.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesDeleteContactPython"

    def get_steps(self) -> dex.StepList[DeleteContactInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _UpdateAccountCompleted(dex.Step[MutationResult[CRMRecordMetadata]]):
    def get_step_type(self) -> str:
        return "FreshsalesUpdateAccountCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CRMRecordMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateAccountFlow(dex.Flow[UpdateAccountInput]):
    """Replace one sales account name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateAccountCompleted()
        self._operation = new_update_account_step(
            step_type="FreshsalesUpdateAccount",
            step_input_type=UpdateAccountInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Replace one sales account name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesUpdateAccountPython"

    def get_steps(self) -> dex.StepList[UpdateAccountInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _DeleteAccountCompleted(dex.Step[MutationResult[DeletedCRMRecord]]):
    def get_step_type(self) -> str:
        return "FreshsalesDeleteAccountCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedCRMRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteAccountFlow(dex.Flow[DeleteAccountInput]):
    """Delete one sales account without deleting associated contacts or deals."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteAccountCompleted()
        self._operation = new_delete_account_step(
            step_type="FreshsalesDeleteAccount",
            step_input_type=DeleteAccountInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Delete one sales account without deleting associated contacts or deals.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesDeleteAccountPython"

    def get_steps(self) -> dex.StepList[DeleteAccountInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _UpdateDealCompleted(dex.Step[MutationResult[CRMRecordMetadata]]):
    def get_step_type(self) -> str:
        return "FreshsalesUpdateDealCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CRMRecordMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateDealFlow(dex.Flow[UpdateDealInput]):
    """Replace one deal name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateDealCompleted()
        self._operation = new_update_deal_step(
            step_type="FreshsalesUpdateDeal",
            step_input_type=UpdateDealInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Replace one deal name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesUpdateDealPython"

    def get_steps(self) -> dex.StepList[UpdateDealInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _DeleteDealCompleted(dex.Step[MutationResult[DeletedCRMRecord]]):
    def get_step_type(self) -> str:
        return "FreshsalesDeleteDealCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedCRMRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteDealFlow(dex.Flow[DeleteDealInput]):
    """Delete one deal by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteDealCompleted()
        self._operation = new_delete_deal_step(
            step_type="FreshsalesDeleteDeal",
            step_input_type=DeleteDealInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Delete one deal by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesDeleteDealPython"

    def get_steps(self) -> dex.StepList[DeleteDealInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _UpdateNoteCompleted(dex.Step[MutationResult[NoteMetadata]]):
    def get_step_type(self) -> str:
        return "FreshsalesUpdateNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[NoteMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateNoteFlow(dex.Flow[UpdateNoteInput]):
    """Replace the text of an existing note."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateNoteCompleted()
        self._operation = new_update_note_step(
            step_type="FreshsalesUpdateNote",
            step_input_type=UpdateNoteInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Replace the text of an existing note.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesUpdateNotePython"

    def get_steps(self) -> dex.StepList[UpdateNoteInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _DeleteNoteCompleted(dex.Step[MutationResult[DeletedCRMRecord]]):
    def get_step_type(self) -> str:
        return "FreshsalesDeleteNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedCRMRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteNoteFlow(dex.Flow[DeleteNoteInput]):
    """Delete one note by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteNoteCompleted()
        self._operation = new_delete_note_step(
            step_type="FreshsalesDeleteNote",
            step_input_type=DeleteNoteInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Delete one note by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesDeleteNotePython"

    def get_steps(self) -> dex.StepList[DeleteNoteInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _UpdateAppointmentCompleted(dex.Step[MutationResult[AppointmentMetadata]]):
    def get_step_type(self) -> str:
        return "FreshsalesUpdateAppointmentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AppointmentMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateAppointmentFlow(dex.Flow[UpdateAppointmentInput]):
    """Replace an appointment title."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateAppointmentCompleted()
        self._operation = new_update_appointment_step(
            step_type="FreshsalesUpdateAppointment",
            step_input_type=UpdateAppointmentInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Replace an appointment title.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesUpdateAppointmentPython"

    def get_steps(self) -> dex.StepList[UpdateAppointmentInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _DeleteAppointmentCompleted(dex.Step[MutationResult[DeletedCRMRecord]]):
    def get_step_type(self) -> str:
        return "FreshsalesDeleteAppointmentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedCRMRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteAppointmentFlow(dex.Flow[DeleteAppointmentInput]):
    """Delete an appointment by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteAppointmentCompleted()
        self._operation = new_delete_appointment_step(
            step_type="FreshsalesDeleteAppointment",
            step_input_type=DeleteAppointmentInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Delete an appointment by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesDeleteAppointmentPython"

    def get_steps(self) -> dex.StepList[DeleteAppointmentInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _UpdateSalesActivityCompleted(dex.Step[MutationResult[SalesActivityMetadata]]):
    def get_step_type(self) -> str:
        return "FreshsalesUpdateSalesActivityCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SalesActivityMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateSalesActivityFlow(dex.Flow[UpdateSalesActivityInput]):
    """Replace a sales activity title."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateSalesActivityCompleted()
        self._operation = new_update_sales_activity_step(
            step_type="FreshsalesUpdateSalesActivity",
            step_input_type=UpdateSalesActivityInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Replace a sales activity title.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesUpdateSalesActivityPython"

    def get_steps(self) -> dex.StepList[UpdateSalesActivityInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _DeleteSalesActivityCompleted(dex.Step[MutationResult[DeletedCRMRecord]]):
    def get_step_type(self) -> str:
        return "FreshsalesDeleteSalesActivityCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedCRMRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteSalesActivityFlow(dex.Flow[DeleteSalesActivityInput]):
    """Delete a sales activity by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteSalesActivityCompleted()
        self._operation = new_delete_sales_activity_step(
            step_type="FreshsalesDeleteSalesActivity",
            step_input_type=DeleteSalesActivityInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Delete a sales activity by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesDeleteSalesActivityPython"

    def get_steps(self) -> dex.StepList[DeleteSalesActivityInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
