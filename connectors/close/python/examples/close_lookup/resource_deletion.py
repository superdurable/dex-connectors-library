# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete one CRM record using the close connection."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.close import (
    Connection,
    DeleteCallInput,
    DeleteContactInput,
    DeleteEmailInput,
    DeleteLeadInput,
    DeleteMeetingInput,
    DeleteNoteInput,
    DeleteOpportunityInput,
    DeleteSMSInput,
    DeleteTaskInput,
    new_delete_call_step,
    new_delete_contact_step,
    new_delete_email_step,
    new_delete_lead_step,
    new_delete_meeting_step,
    new_delete_note_step,
    new_delete_opportunity_step,
    new_delete_sms_step,
    new_delete_task_step,
)

CONNECTION_NAME = "close"


@dataclass(frozen=True, slots=True)
class DeletionSelection:
    """Supply the typed input of exactly one Close operation."""

    delete_lead: DeleteLeadInput | None = field(
        default=None, metadata={"dex_json_name": "deleteLead", "dex_json_omit_default": True}
    )
    delete_contact: DeleteContactInput | None = field(
        default=None, metadata={"dex_json_name": "deleteContact", "dex_json_omit_default": True}
    )
    delete_opportunity: DeleteOpportunityInput | None = field(
        default=None, metadata={"dex_json_name": "deleteOpportunity", "dex_json_omit_default": True}
    )
    delete_task: DeleteTaskInput | None = field(
        default=None, metadata={"dex_json_name": "deleteTask", "dex_json_omit_default": True}
    )
    delete_note: DeleteNoteInput | None = field(
        default=None, metadata={"dex_json_name": "deleteNote", "dex_json_omit_default": True}
    )
    delete_call: DeleteCallInput | None = field(
        default=None, metadata={"dex_json_name": "deleteCall", "dex_json_omit_default": True}
    )
    delete_email: DeleteEmailInput | None = field(
        default=None, metadata={"dex_json_name": "deleteEmail", "dex_json_omit_default": True}
    )
    delete_sms: DeleteSMSInput | None = field(
        default=None, metadata={"dex_json_name": "deleteSMS", "dex_json_omit_default": True}
    )
    delete_meeting: DeleteMeetingInput | None = field(
        default=None, metadata={"dex_json_name": "deleteMeeting", "dex_json_omit_default": True}
    )


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Select the one Close operation requested by the caller."
class _SelectDeletion(dex.Step[DeletionSelection]):
    def get_step_type(self) -> str:
        return "SelectDeletion"

    def execute(self, context: dex.Context, input: DeletionSelection) -> dex.StepDecision:
        if (
            sum(
                value is not None
                for value in (
                    input.delete_lead,
                    input.delete_contact,
                    input.delete_opportunity,
                    input.delete_task,
                    input.delete_note,
                    input.delete_call,
                    input.delete_email,
                    input.delete_sms,
                    input.delete_meeting,
                )
            )
            != 1
        ):
            return dex.force_fail("Select exactly one Close operation")
        if input.delete_lead is not None:
            return dex.go_to(dex.StepRef("DeleteLead"), input.delete_lead)
        if input.delete_contact is not None:
            return dex.go_to(dex.StepRef("DeleteContact"), input.delete_contact)
        if input.delete_opportunity is not None:
            return dex.go_to(dex.StepRef("DeleteOpportunity"), input.delete_opportunity)
        if input.delete_task is not None:
            return dex.go_to(dex.StepRef("DeleteTask"), input.delete_task)
        if input.delete_note is not None:
            return dex.go_to(dex.StepRef("DeleteNote"), input.delete_note)
        if input.delete_call is not None:
            return dex.go_to(dex.StepRef("DeleteCall"), input.delete_call)
        if input.delete_email is not None:
            return dex.go_to(dex.StepRef("DeleteEmail"), input.delete_email)
        if input.delete_sms is not None:
            return dex.go_to(dex.StepRef("DeleteSMS"), input.delete_sms)
        if input.delete_meeting is not None:
            return dex.go_to(dex.StepRef("DeleteMeeting"), input.delete_meeting)
        return dex.force_fail("Missing Close operation")


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Return the confirmed Close operation output to the caller."
class _ReturnDeletion(dex.Step[MutationResult[dict[str, object]]]):
    def get_step_type(self) -> str:
        return "ReturnDeletion"

    def execute(self, context: dex.Context, input: MutationResult[dict[str, object]]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeletionFlow(dex.Flow[DeletionSelection]):
    """Delete one CRM record and return the provider result."""

    def __init__(self, connection: Connection) -> None:
        self.start = _SelectDeletion()
        self.complete = _ReturnDeletion()
        self.delete_lead = new_delete_lead_step(
            step_type="DeleteLead",
            step_input_type=DeleteLeadInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            deleted=dex.StepRef("ReturnDeletion"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Delete the selected lead by its Close ID.",
            },
        )
        self.delete_contact = new_delete_contact_step(
            step_type="DeleteContact",
            step_input_type=DeleteContactInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            deleted=dex.StepRef("ReturnDeletion"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Delete the selected contact by its Close ID.",
            },
        )
        self.delete_opportunity = new_delete_opportunity_step(
            step_type="DeleteOpportunity",
            step_input_type=DeleteOpportunityInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            deleted=dex.StepRef("ReturnDeletion"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Delete the selected opportunity by its Close ID.",
            },
        )
        self.delete_task = new_delete_task_step(
            step_type="DeleteTask",
            step_input_type=DeleteTaskInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            deleted=dex.StepRef("ReturnDeletion"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Delete the selected task by its Close ID.",
            },
        )
        self.delete_note = new_delete_note_step(
            step_type="DeleteNote",
            step_input_type=DeleteNoteInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            deleted=dex.StepRef("ReturnDeletion"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Delete the selected note by its Close ID.",
            },
        )
        self.delete_call = new_delete_call_step(
            step_type="DeleteCall",
            step_input_type=DeleteCallInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            deleted=dex.StepRef("ReturnDeletion"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Delete the selected call by its Close ID.",
            },
        )
        self.delete_email = new_delete_email_step(
            step_type="DeleteEmail",
            step_input_type=DeleteEmailInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            deleted=dex.StepRef("ReturnDeletion"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Delete the selected email by its Close ID.",
            },
        )
        self.delete_sms = new_delete_sms_step(
            step_type="DeleteSMS",
            step_input_type=DeleteSMSInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            deleted=dex.StepRef("ReturnDeletion"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Delete the selected sms by its Close ID.",
            },
        )
        self.delete_meeting = new_delete_meeting_step(
            step_type="DeleteMeeting",
            step_input_type=DeleteMeetingInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            deleted=dex.StepRef("ReturnDeletion"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Delete the selected meeting by its Close ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "CloseDeletionPython"

    def get_steps(self) -> dex.StepList[DeletionSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.delete_lead,
            self.delete_contact,
            self.delete_opportunity,
            self.delete_task,
            self.delete_note,
            self.delete_call,
            self.delete_email,
            self.delete_sms,
            self.delete_meeting,
            self.complete,
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
