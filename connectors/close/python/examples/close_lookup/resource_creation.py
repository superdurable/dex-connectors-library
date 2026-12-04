# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create a CRM record or log a call using the close connection."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.close import (
    Connection,
    CreateContactInput,
    CreateEmailInput,
    CreateLeadInput,
    CreateNoteInput,
    CreateOpportunityInput,
    CreateSMSInput,
    CreateTaskInput,
    LogCallInput,
    new_create_contact_step,
    new_create_email_step,
    new_create_lead_step,
    new_create_note_step,
    new_create_opportunity_step,
    new_create_sms_step,
    new_create_task_step,
    new_log_call_step,
)

CONNECTION_NAME = "close"


@dataclass(frozen=True, slots=True)
class CreationSelection:
    """Supply the typed input of exactly one Close operation."""

    create_lead: CreateLeadInput | None = field(
        default=None, metadata={"dex_json_name": "createLead", "dex_json_omit_default": True}
    )
    create_contact: CreateContactInput | None = field(
        default=None, metadata={"dex_json_name": "createContact", "dex_json_omit_default": True}
    )
    create_opportunity: CreateOpportunityInput | None = field(
        default=None, metadata={"dex_json_name": "createOpportunity", "dex_json_omit_default": True}
    )
    create_task: CreateTaskInput | None = field(
        default=None, metadata={"dex_json_name": "createTask", "dex_json_omit_default": True}
    )
    create_note: CreateNoteInput | None = field(
        default=None, metadata={"dex_json_name": "createNote", "dex_json_omit_default": True}
    )
    log_call: LogCallInput | None = field(
        default=None, metadata={"dex_json_name": "logCall", "dex_json_omit_default": True}
    )
    create_email: CreateEmailInput | None = field(
        default=None, metadata={"dex_json_name": "createEmail", "dex_json_omit_default": True}
    )
    create_sms: CreateSMSInput | None = field(
        default=None, metadata={"dex_json_name": "createSMS", "dex_json_omit_default": True}
    )


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Select the one Close operation requested by the caller."
class _SelectCreation(dex.Step[CreationSelection]):
    def get_step_type(self) -> str:
        return "SelectCreation"

    def execute(self, context: dex.Context, input: CreationSelection) -> dex.StepDecision:
        if (
            sum(
                value is not None
                for value in (
                    input.create_lead,
                    input.create_contact,
                    input.create_opportunity,
                    input.create_task,
                    input.create_note,
                    input.log_call,
                    input.create_email,
                    input.create_sms,
                )
            )
            != 1
        ):
            return dex.force_fail("Select exactly one Close operation")
        if input.create_lead is not None:
            return dex.go_to(dex.StepRef("CreateLead"), input.create_lead)
        if input.create_contact is not None:
            return dex.go_to(dex.StepRef("CreateContact"), input.create_contact)
        if input.create_opportunity is not None:
            return dex.go_to(dex.StepRef("CreateOpportunity"), input.create_opportunity)
        if input.create_task is not None:
            return dex.go_to(dex.StepRef("CreateTask"), input.create_task)
        if input.create_note is not None:
            return dex.go_to(dex.StepRef("CreateNote"), input.create_note)
        if input.log_call is not None:
            return dex.go_to(dex.StepRef("LogCall"), input.log_call)
        if input.create_email is not None:
            return dex.go_to(dex.StepRef("CreateEmail"), input.create_email)
        if input.create_sms is not None:
            return dex.go_to(dex.StepRef("CreateSMS"), input.create_sms)
        return dex.force_fail("Missing Close operation")


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Return the confirmed Close operation output to the caller."
class _ReturnCreation(dex.Step[MutationResult[dict[str, object]]]):
    def get_step_type(self) -> str:
        return "ReturnCreation"

    def execute(self, context: dex.Context, input: MutationResult[dict[str, object]]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreationFlow(dex.Flow[CreationSelection]):
    """Create a CRM record or log a call and return the provider result."""

    def __init__(self, connection: Connection) -> None:
        self.start = _SelectCreation()
        self.complete = _ReturnCreation()
        self.create_lead = new_create_lead_step(
            step_type="CreateLead",
            step_input_type=CreateLeadInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=dex.StepRef("ReturnCreation"),
            annotations={"groupId": "close", "groupLabel": "Close", "explanation": "Create a lead in Close."},
        )
        self.create_contact = new_create_contact_step(
            step_type="CreateContact",
            step_input_type=CreateContactInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=dex.StepRef("ReturnCreation"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Create a contact in Close.",
            },
        )
        self.create_opportunity = new_create_opportunity_step(
            step_type="CreateOpportunity",
            step_input_type=CreateOpportunityInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=dex.StepRef("ReturnCreation"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Create a opportunity in Close.",
            },
        )
        self.create_task = new_create_task_step(
            step_type="CreateTask",
            step_input_type=CreateTaskInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=dex.StepRef("ReturnCreation"),
            annotations={"groupId": "close", "groupLabel": "Close", "explanation": "Create a task in Close."},
        )
        self.create_note = new_create_note_step(
            step_type="CreateNote",
            step_input_type=CreateNoteInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=dex.StepRef("ReturnCreation"),
            annotations={"groupId": "close", "groupLabel": "Close", "explanation": "Create a note in Close."},
        )
        self.log_call = new_log_call_step(
            step_type="LogCall",
            step_input_type=LogCallInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            logged=dex.StepRef("ReturnCreation"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Log a completed call on the lead.",
            },
        )
        self.create_email = new_create_email_step(
            step_type="CreateEmail",
            step_input_type=CreateEmailInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=dex.StepRef("ReturnCreation"),
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Create a email in Close.",
            },
        )
        self.create_sms = new_create_sms_step(
            step_type="CreateSMS",
            step_input_type=CreateSMSInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=dex.StepRef("ReturnCreation"),
            annotations={"groupId": "close", "groupLabel": "Close", "explanation": "Create a sms in Close."},
        )

    def get_flow_type(self) -> str:
        return "CloseCreationPython"

    def get_steps(self) -> dex.StepList[CreationSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.create_lead,
            self.create_contact,
            self.create_opportunity,
            self.create_task,
            self.create_note,
            self.log_call,
            self.create_email,
            self.create_sms,
            self.complete,
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
