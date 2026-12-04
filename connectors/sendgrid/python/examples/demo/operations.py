# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable SendGrid marketing and mail Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.sendgrid import (
    Connection,
    Contact,
    ContactIDInput,
    ContactJobOutput,
    CreateListInput,
    DeletedListOutput,
    ListContactsInput,
    ListIDInput,
    ListListsInput,
    ListListsOutput,
    MarketingList,
    SearchContactsInput,
    SearchContactsOutput,
    SendMailInput,
    SendMailOutput,
    UpdateListInput,
    UpsertContactInput,
    new_create_list_step,
    new_delete_contact_step,
    new_delete_list_step,
    new_get_contact_step,
    new_get_list_step,
    new_list_contacts_step,
    new_list_lists_step,
    new_search_contacts_step,
    new_send_mail_step,
    new_update_list_step,
    new_upsert_contact_step,
)

CONNECTION_NAME = "sendgrid"


# dex:group group-id:sendgrid group-label:"SendGrid"
# dex:explanation text:"Return the found result."
class _GetContactCompleted(dex.Step[QueryResult[Contact]]):
    def get_step_type(self) -> str:
        return "SendGridGetContactCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Contact]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetContactFlow(dex.Flow[ContactIDInput]):
    """Read one marketing contact."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetContactCompleted()
        self._operation = new_get_contact_step(
            step_type="SendGridGetContact",
            step_input_type=ContactIDInput,
            annotations={
                "groupId": "sendgrid",
                "groupLabel": "SendGrid",
                "explanation": "Read one marketing contact.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SendGridGetContactPython"

    def get_steps(self) -> dex.StepList[ContactIDInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sendgrid group-label:"SendGrid"
# dex:explanation text:"Return the found result."
class _SearchContactsCompleted(dex.Step[QueryResult[SearchContactsOutput]]):
    def get_step_type(self) -> str:
        return "SendGridSearchContactsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SearchContactsOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchContactsFlow(dex.Flow[SearchContactsInput]):
    """Search marketing contacts with a bounded SGQL expression."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchContactsCompleted()
        self._operation = new_search_contacts_step(
            step_type="SendGridSearchContacts",
            step_input_type=SearchContactsInput,
            annotations={
                "groupId": "sendgrid",
                "groupLabel": "SendGrid",
                "explanation": "Search marketing contacts with a bounded SGQL expression.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SendGridSearchContactsPython"

    def get_steps(self) -> dex.StepList[SearchContactsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sendgrid group-label:"SendGrid"
# dex:explanation text:"Return the listed result."
class _ListContactsCompleted(dex.Step[QueryResult[SearchContactsOutput]]):
    def get_step_type(self) -> str:
        return "SendGridListContactsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SearchContactsOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListContactsFlow(dex.Flow[ListContactsInput]):
    """Read the recent contact sample."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListContactsCompleted()
        self._operation = new_list_contacts_step(
            step_type="SendGridListContacts",
            step_input_type=ListContactsInput,
            annotations={
                "groupId": "sendgrid",
                "groupLabel": "SendGrid",
                "explanation": "Read the recent contact sample.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SendGridListContactsPython"

    def get_steps(self) -> dex.StepList[ListContactsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sendgrid group-label:"SendGrid"
# dex:explanation text:"Return the queued result."
class _UpsertContactCompleted(dex.Step[MutationResult[ContactJobOutput]]):
    def get_step_type(self) -> str:
        return "SendGridUpsertContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactJobOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpsertContactFlow(dex.Flow[UpsertContactInput]):
    """Queue a contact upsert by email."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpsertContactCompleted()
        self._operation = new_upsert_contact_step(
            step_type="SendGridUpsertContact",
            step_input_type=UpsertContactInput,
            annotations={
                "groupId": "sendgrid",
                "groupLabel": "SendGrid",
                "explanation": "Queue a contact upsert by email.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            queued=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SendGridUpsertContactPython"

    def get_steps(self) -> dex.StepList[UpsertContactInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sendgrid group-label:"SendGrid"
# dex:explanation text:"Return the queued result."
class _DeleteContactCompleted(dex.Step[MutationResult[ContactJobOutput]]):
    def get_step_type(self) -> str:
        return "SendGridDeleteContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactJobOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteContactFlow(dex.Flow[ContactIDInput]):
    """Queue deletion of one contact."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteContactCompleted()
        self._operation = new_delete_contact_step(
            step_type="SendGridDeleteContact",
            step_input_type=ContactIDInput,
            annotations={
                "groupId": "sendgrid",
                "groupLabel": "SendGrid",
                "explanation": "Queue deletion of one contact.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            queued=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SendGridDeleteContactPython"

    def get_steps(self) -> dex.StepList[ContactIDInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sendgrid group-label:"SendGrid"
# dex:explanation text:"Return the found result."
class _GetListCompleted(dex.Step[QueryResult[MarketingList]]):
    def get_step_type(self) -> str:
        return "SendGridGetListCompleted"

    def execute(self, context: dex.Context, input: QueryResult[MarketingList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetListFlow(dex.Flow[ListIDInput]):
    """Read one static marketing list."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetListCompleted()
        self._operation = new_get_list_step(
            step_type="SendGridGetList",
            step_input_type=ListIDInput,
            annotations={
                "groupId": "sendgrid",
                "groupLabel": "SendGrid",
                "explanation": "Read one static marketing list.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SendGridGetListPython"

    def get_steps(self) -> dex.StepList[ListIDInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sendgrid group-label:"SendGrid"
# dex:explanation text:"Return the listed result."
class _ListListsCompleted(dex.Step[QueryResult[ListListsOutput]]):
    def get_step_type(self) -> str:
        return "SendGridListListsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ListListsOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListListsFlow(dex.Flow[ListListsInput]):
    """Read one page of static marketing lists."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListListsCompleted()
        self._operation = new_list_lists_step(
            step_type="SendGridListLists",
            step_input_type=ListListsInput,
            annotations={
                "groupId": "sendgrid",
                "groupLabel": "SendGrid",
                "explanation": "Read one page of static marketing lists.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SendGridListListsPython"

    def get_steps(self) -> dex.StepList[ListListsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sendgrid group-label:"SendGrid"
# dex:explanation text:"Return the updated result."
class _UpdateListCompleted(dex.Step[MutationResult[MarketingList]]):
    def get_step_type(self) -> str:
        return "SendGridUpdateListCompleted"

    def execute(self, context: dex.Context, input: MutationResult[MarketingList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateListFlow(dex.Flow[UpdateListInput]):
    """Replace a static marketing list name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateListCompleted()
        self._operation = new_update_list_step(
            step_type="SendGridUpdateList",
            step_input_type=UpdateListInput,
            annotations={
                "groupId": "sendgrid",
                "groupLabel": "SendGrid",
                "explanation": "Replace a static marketing list name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SendGridUpdateListPython"

    def get_steps(self) -> dex.StepList[UpdateListInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sendgrid group-label:"SendGrid"
# dex:explanation text:"Return the deleted result."
class _DeleteListCompleted(dex.Step[MutationResult[DeletedListOutput]]):
    def get_step_type(self) -> str:
        return "SendGridDeleteListCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedListOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteListFlow(dex.Flow[ListIDInput]):
    """Delete a list while retaining its contacts."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteListCompleted()
        self._operation = new_delete_list_step(
            step_type="SendGridDeleteList",
            step_input_type=ListIDInput,
            annotations={
                "groupId": "sendgrid",
                "groupLabel": "SendGrid",
                "explanation": "Delete a list while retaining its contacts.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SendGridDeleteListPython"

    def get_steps(self) -> dex.StepList[ListIDInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sendgrid group-label:"SendGrid"
# dex:explanation text:"Return the created result."
class _CreateListCompleted(dex.Step[MutationResult[MarketingList]]):
    def get_step_type(self) -> str:
        return "SendGridCreateListCompleted"

    def execute(self, context: dex.Context, input: MutationResult[MarketingList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateListFlow(dex.Flow[CreateListInput]):
    """Create a static marketing list."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateListCompleted()
        self._operation = new_create_list_step(
            step_type="SendGridCreateList",
            step_input_type=CreateListInput,
            annotations={
                "groupId": "sendgrid",
                "groupLabel": "SendGrid",
                "explanation": "Create a static marketing list.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SendGridCreateListPython"

    def get_steps(self) -> dex.StepList[CreateListInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:sendgrid group-label:"SendGrid"
# dex:explanation text:"Return the accepted result."
class _SendMailCompleted(dex.Step[MutationResult[SendMailOutput]]):
    def get_step_type(self) -> str:
        return "SendGridSendMailCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SendMailOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendMailFlow(dex.Flow[SendMailInput]):
    """Submit one transactional email for delivery."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendMailCompleted()
        self._operation = new_send_mail_step(
            step_type="SendGridSendMail",
            step_input_type=SendMailInput,
            annotations={
                "groupId": "sendgrid",
                "groupLabel": "SendGrid",
                "explanation": "Submit one transactional email for delivery.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            accepted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "SendGridSendMailPython"

    def get_steps(self) -> dex.StepList[SendMailInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
