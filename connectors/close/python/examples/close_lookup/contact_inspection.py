# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first contact for a selected lead."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.close import (
    Connection,
    Contact,
    ContactPage,
    GetContactInput,
    ListContactsInput,
    new_get_contact_step,
    new_list_contacts_step,
)

CONNECTION_NAME = "close"


@dataclass(frozen=True, slots=True)
class ContactPageSelection:
    """Select a lead and the offset and size of its contact page."""

    lead_id: str = field(metadata={"dex_json_name": "leadId"})
    skip: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class ContactInspection:
    """The selected contact, or an empty result when the page has no rows."""

    record: Contact | None = None


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Use the supplied lead ID and page window."
class _StartPage(dex.Step[ContactPageSelection]):
    def get_step_type(self) -> str:
        return "StartContactPage"

    def execute(self, context: dex.Context, input: ContactPageSelection) -> dex.StepDecision:
        return dex.go_to(
            dex.StepRef("ListContacts"),
            ListContactsInput(lead_id=input.lead_id, skip=input.skip, limit=input.limit),
        )


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectContact(dex.Step[QueryResult[ContactPage]]):
    def get_step_type(self) -> str:
        return "SelectContact"

    def execute(self, context: dex.Context, input: QueryResult[ContactPage]) -> dex.StepDecision:
        if not input.value.contacts:
            return dex.graceful_complete(ContactInspection())
        return dex.go_to(dex.StepRef("GetContact"), GetContactInput(contact_id=input.value.contacts[0].id))


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnContact(dex.Step[QueryResult[Contact]]):
    def get_step_type(self) -> str:
        return "ReturnContact"

    def execute(self, context: dex.Context, input: QueryResult[Contact]) -> dex.StepDecision:
        return dex.graceful_complete(ContactInspection(input.value))


class ContactInspectionFlow(dex.Flow[ContactPageSelection]):
    """List contacts and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectContact()
        self.complete = _ReturnContact()
        self.page = new_list_contacts_step(
            step_type="ListContacts",
            step_input_type=ListContactsInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Read the selected page of contacts.",
            },
        )
        self.detail = new_get_contact_step(
            step_type="GetContact",
            step_input_type=GetContactInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Look up the selected contact by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "CloseContactInspectionPython"

    def get_steps(self) -> dex.StepList[ContactPageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
