# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replace the selected fields on one CRM record using the close connection."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.close import (
    Connection,
    UpdateCallInput,
    UpdateContactInput,
    UpdateEmailDraftInput,
    UpdateLeadInput,
    UpdateMeetingInput,
    UpdateNoteInput,
    UpdateOpportunityInput,
    UpdateSMSDraftInput,
    UpdateTaskInput,
    new_update_call_step,
    new_update_contact_step,
    new_update_email_draft_step,
    new_update_lead_step,
    new_update_meeting_step,
    new_update_note_step,
    new_update_opportunity_step,
    new_update_sms_draft_step,
    new_update_task_step,
)

CONNECTION_NAME = "close"


@dataclass(frozen=True, slots=True)
class UpdateSelection:
    """Supply the typed input of exactly one Close operation."""

    update_lead: UpdateLeadInput | None = field(
        default=None, metadata={"dex_json_name": "updateLead", "dex_json_omit_default": True}
    )
    update_contact: UpdateContactInput | None = field(
        default=None, metadata={"dex_json_name": "updateContact", "dex_json_omit_default": True}
    )
    update_opportunity: UpdateOpportunityInput | None = field(
        default=None, metadata={"dex_json_name": "updateOpportunity", "dex_json_omit_default": True}
    )
    update_task: UpdateTaskInput | None = field(
        default=None, metadata={"dex_json_name": "updateTask", "dex_json_omit_default": True}
    )
    update_note: UpdateNoteInput | None = field(
        default=None, metadata={"dex_json_name": "updateNote", "dex_json_omit_default": True}
    )
    update_call: UpdateCallInput | None = field(
        default=None, metadata={"dex_json_name": "updateCall", "dex_json_omit_default": True}
    )
    update_email_draft: UpdateEmailDraftInput | None = field(
        default=None, metadata={"dex_json_name": "updateEmailDraft", "dex_json_omit_default": True}
    )
    update_sms_draft: UpdateSMSDraftInput | None = field(
        default=None, metadata={"dex_json_name": "updateSMSDraft", "dex_json_omit_default": True}
    )
    update_meeting: UpdateMeetingInput | None = field(
        default=None, metadata={"dex_json_name": "updateMeeting", "dex_json_omit_default": True}
    )


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Select the one Close operation requested by the caller."
class _SelectUpdate(dex.Step[UpdateSelection]):
    def get_step_type(self) -> str:
        return "SelectUpdate"

    def execute(self, context: dex.Context, input: UpdateSelection) -> dex.StepDecision:
        if (
            sum(
                value is not None
                for value in (
                    input.update_lead,
                    input.update_contact,
                    input.update_opportunity,
                    input.update_task,
                    input.update_note,
                    input.update_call,
                    input.update_email_draft,
                    input.update_sms_draft,
                    input.update_meeting,
                )
            )
            != 1
        ):
            return dex.force_fail("Select exactly one Close operation")
        if input.update_lead is not None:
            return dex.go_to(dex.StepRef("UpdateLead"), input.update_lead)
        if input.update_contact is not None:
            return dex.go_to(dex.StepRef("UpdateContact"), input.update_contact)
        if input.update_opportunity is not None:
            return dex.go_to(dex.StepRef("UpdateOpportunity"), input.update_opportunity)
        if input.update_task is not None:
            return dex.go_to(dex.StepRef("UpdateTask"), input.update_task)
        if input.update_note is not None:
            return dex.go_to(dex.StepRef("UpdateNote"), input.update_note)
        if input.update_call is not None:
            return dex.go_to(dex.StepRef("UpdateCall"), input.update_call)
        if input.update_email_draft is not None:
            return dex.go_to(dex.StepRef("UpdateEmailDraft"), input.update_email_draft)
        if input.update_sms_draft is not None:
            return dex.go_to(dex.StepRef("UpdateSMSDraft"), input.update_sms_draft)
        if input.update_meeting is not None:
            return dex.go_to(dex.StepRef("UpdateMeeting"), input.update_meeting)
        return dex.force_fail("Missing Close operation")


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Return the confirmed Close operation output to the caller."
class _ReturnUpdate(dex.Step[MutationResult[dict[str, object]]]):
    def get_step_type(self) -> str:
        return "ReturnUpdate"

    def execute(self, context: dex.Context, input: MutationResult[dict[str, object]]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateFlow(dex.Flow[UpdateSelection]):
    """Replace the selected fields on one CRM record and return the provider result."""

    def __init__(self, connection: Connection) -> None:
        self.start = _SelectUpdate()
        self.complete = _ReturnUpdate()
        self.update_lead = new_update_lead_step(
            step_type="UpdateLead",
            step_input_type=UpdateLeadInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=dex.StepRef("ReturnUpdate"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Replace the supplied fields on the selected lead.",
            },
        )
        self.update_contact = new_update_contact_step(
            step_type="UpdateContact",
            step_input_type=UpdateContactInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=dex.StepRef("ReturnUpdate"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Replace the supplied fields on the selected contact.",
            },
        )
        self.update_opportunity = new_update_opportunity_step(
            step_type="UpdateOpportunity",
            step_input_type=UpdateOpportunityInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=dex.StepRef("ReturnUpdate"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Replace the supplied fields on the selected opportunity.",
            },
        )
        self.update_task = new_update_task_step(
            step_type="UpdateTask",
            step_input_type=UpdateTaskInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=dex.StepRef("ReturnUpdate"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Replace the supplied fields on the selected task.",
            },
        )
        self.update_note = new_update_note_step(
            step_type="UpdateNote",
            step_input_type=UpdateNoteInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=dex.StepRef("ReturnUpdate"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Replace the supplied fields on the selected note.",
            },
        )
        self.update_call = new_update_call_step(
            step_type="UpdateCall",
            step_input_type=UpdateCallInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=dex.StepRef("ReturnUpdate"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Replace the supplied fields on the selected call.",
            },
        )
        self.update_email_draft = new_update_email_draft_step(
            step_type="UpdateEmailDraft",
            step_input_type=UpdateEmailDraftInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=dex.StepRef("ReturnUpdate"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Replace the supplied fields on the selected email.",
            },
        )
        self.update_sms_draft = new_update_sms_draft_step(
            step_type="UpdateSMSDraft",
            step_input_type=UpdateSMSDraftInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=dex.StepRef("ReturnUpdate"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Replace the supplied fields on the selected sms.",
            },
        )
        self.update_meeting = new_update_meeting_step(
            step_type="UpdateMeeting",
            step_input_type=UpdateMeetingInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=dex.StepRef("ReturnUpdate"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Replace the supplied fields on the selected meeting.",
            },
        )

    def get_flow_type(self) -> str:
        return "CloseUpdatePython"

    def get_steps(self) -> dex.StepList[UpdateSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.update_lead,
            self.update_contact,
            self.update_opportunity,
            self.update_task,
            self.update_note,
            self.update_call,
            self.update_email_draft,
            self.update_sms_draft,
            self.update_meeting,
            self.complete,
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
