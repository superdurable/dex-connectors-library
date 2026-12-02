# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Brevo contact, attribute, sender, and transactional email Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.brevo import (
    AttributeChangeResult,
    AttributesList,
    Connection,
    ContactChangeResult,
    ContactsList,
    ContactWriteResult,
    CreateAttributeInput,
    CreateContactInput,
    CreateSenderInput,
    DeleteAttributeInput,
    DeleteContactInput,
    DeleteSenderInput,
    EmailSendResult,
    ListAttributesInput,
    ListContactsInput,
    ListSendersInput,
    SendEmailInput,
    SenderChangeResult,
    SendersList,
    SendTemplateEmailInput,
    UpdateAttributeInput,
    UpdateContactInput,
    UpdateSenderInput,
    new_create_attribute_step,
    new_create_contact_step,
    new_create_sender_step,
    new_delete_attribute_step,
    new_delete_contact_step,
    new_delete_sender_step,
    new_list_attributes_step,
    new_list_contacts_step,
    new_list_senders_step,
    new_send_email_step,
    new_send_template_email_step,
    new_update_attribute_step,
    new_update_contact_step,
    new_update_sender_step,
)

CONNECTION_NAME = "brevo"


# dex:group group-id:brevo group-label:"Brevo"
# dex:explanation text:"Return the created result."
class _CreateContactCompleted(dex.Step[MutationResult[ContactWriteResult]]):
    def get_step_type(self) -> str:
        return "BrevoCreateContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateContactFlow(dex.Flow[CreateContactInput]):
    """Create a contact by email without updating an existing contact."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateContactCompleted()
        self._operation = new_create_contact_step(
            step_type="BrevoCreateContact",
            step_input_type=CreateContactInput,
            annotations={
                "groupId": "brevo",
                "groupLabel": "Brevo",
                "explanation": "Create a contact by email without updating an existing contact.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrevoCreateContactPython"

    def get_steps(self) -> dex.StepList[CreateContactInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:brevo group-label:"Brevo"
# dex:explanation text:"Return the listed result."
class _ListContactsCompleted(dex.Step[QueryResult[ContactsList]]):
    def get_step_type(self) -> str:
        return "BrevoListContactsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ContactsList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListContactsFlow(dex.Flow[ListContactsInput]):
    """List one page of contact IDs and emails."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListContactsCompleted()
        self._operation = new_list_contacts_step(
            step_type="BrevoListContacts",
            step_input_type=ListContactsInput,
            annotations={
                "groupId": "brevo",
                "groupLabel": "Brevo",
                "explanation": "List one page of contact IDs and emails.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrevoListContactsPython"

    def get_steps(self) -> dex.StepList[ListContactsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:brevo group-label:"Brevo"
# dex:explanation text:"Return the updated result."
class _UpdateContactCompleted(dex.Step[MutationResult[ContactChangeResult]]):
    def get_step_type(self) -> str:
        return "BrevoUpdateContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactChangeResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateContactFlow(dex.Flow[UpdateContactInput]):
    """Set absolute attributes on a contact identified by email."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateContactCompleted()
        self._operation = new_update_contact_step(
            step_type="BrevoUpdateContact",
            step_input_type=UpdateContactInput,
            annotations={
                "groupId": "brevo",
                "groupLabel": "Brevo",
                "explanation": "Set absolute attributes on a contact identified by email.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrevoUpdateContactPython"

    def get_steps(self) -> dex.StepList[UpdateContactInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:brevo group-label:"Brevo"
# dex:explanation text:"Return the deleted result."
class _DeleteContactCompleted(dex.Step[MutationResult[ContactChangeResult]]):
    def get_step_type(self) -> str:
        return "BrevoDeleteContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactChangeResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteContactFlow(dex.Flow[DeleteContactInput]):
    """Delete a contact identified by email."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteContactCompleted()
        self._operation = new_delete_contact_step(
            step_type="BrevoDeleteContact",
            step_input_type=DeleteContactInput,
            annotations={
                "groupId": "brevo",
                "groupLabel": "Brevo",
                "explanation": "Delete a contact identified by email.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrevoDeleteContactPython"

    def get_steps(self) -> dex.StepList[DeleteContactInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:brevo group-label:"Brevo"
# dex:explanation text:"Return the listed result."
class _ListAttributesCompleted(dex.Step[QueryResult[AttributesList]]):
    def get_step_type(self) -> str:
        return "BrevoListAttributesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[AttributesList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListAttributesFlow(dex.Flow[ListAttributesInput]):
    """List contact attribute names, categories, and types."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListAttributesCompleted()
        self._operation = new_list_attributes_step(
            step_type="BrevoListAttributes",
            step_input_type=ListAttributesInput,
            annotations={
                "groupId": "brevo",
                "groupLabel": "Brevo",
                "explanation": "List contact attribute names, categories, and types.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrevoListAttributesPython"

    def get_steps(self) -> dex.StepList[ListAttributesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:brevo group-label:"Brevo"
# dex:explanation text:"Return the created result."
class _CreateAttributeCompleted(dex.Step[MutationResult[AttributeChangeResult]]):
    def get_step_type(self) -> str:
        return "BrevoCreateAttributeCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AttributeChangeResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateAttributeFlow(dex.Flow[CreateAttributeInput]):
    """Create a contact attribute with its type, options, or formula."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateAttributeCompleted()
        self._operation = new_create_attribute_step(
            step_type="BrevoCreateAttribute",
            step_input_type=CreateAttributeInput,
            annotations={
                "groupId": "brevo",
                "groupLabel": "Brevo",
                "explanation": "Create a contact attribute with its type, options, or formula.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrevoCreateAttributePython"

    def get_steps(self) -> dex.StepList[CreateAttributeInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:brevo group-label:"Brevo"
# dex:explanation text:"Return the updated result."
class _UpdateAttributeCompleted(dex.Step[MutationResult[AttributeChangeResult]]):
    def get_step_type(self) -> str:
        return "BrevoUpdateAttributeCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AttributeChangeResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateAttributeFlow(dex.Flow[UpdateAttributeInput]):
    """Replace a contact attribute's choices or formula."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateAttributeCompleted()
        self._operation = new_update_attribute_step(
            step_type="BrevoUpdateAttribute",
            step_input_type=UpdateAttributeInput,
            annotations={
                "groupId": "brevo",
                "groupLabel": "Brevo",
                "explanation": "Replace a contact attribute's choices or formula.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrevoUpdateAttributePython"

    def get_steps(self) -> dex.StepList[UpdateAttributeInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:brevo group-label:"Brevo"
# dex:explanation text:"Return the deleted result."
class _DeleteAttributeCompleted(dex.Step[MutationResult[AttributeChangeResult]]):
    def get_step_type(self) -> str:
        return "BrevoDeleteAttributeCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AttributeChangeResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteAttributeFlow(dex.Flow[DeleteAttributeInput]):
    """Delete a contact attribute by category and name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteAttributeCompleted()
        self._operation = new_delete_attribute_step(
            step_type="BrevoDeleteAttribute",
            step_input_type=DeleteAttributeInput,
            annotations={
                "groupId": "brevo",
                "groupLabel": "Brevo",
                "explanation": "Delete a contact attribute by category and name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrevoDeleteAttributePython"

    def get_steps(self) -> dex.StepList[DeleteAttributeInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:brevo group-label:"Brevo"
# dex:explanation text:"Return the listed result."
class _ListSendersCompleted(dex.Step[QueryResult[SendersList]]):
    def get_step_type(self) -> str:
        return "BrevoListSendersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SendersList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSendersFlow(dex.Flow[ListSendersInput]):
    """List email sender IDs, names, addresses, and active status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSendersCompleted()
        self._operation = new_list_senders_step(
            step_type="BrevoListSenders",
            step_input_type=ListSendersInput,
            annotations={
                "groupId": "brevo",
                "groupLabel": "Brevo",
                "explanation": "List email sender IDs, names, addresses, and active status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrevoListSendersPython"

    def get_steps(self) -> dex.StepList[ListSendersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:brevo group-label:"Brevo"
# dex:explanation text:"Return the created result."
class _CreateSenderCompleted(dex.Step[MutationResult[SenderChangeResult]]):
    def get_step_type(self) -> str:
        return "BrevoCreateSenderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SenderChangeResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateSenderFlow(dex.Flow[CreateSenderInput]):
    """Create an email sender. Brevo sends an address verification message."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateSenderCompleted()
        self._operation = new_create_sender_step(
            step_type="BrevoCreateSender",
            step_input_type=CreateSenderInput,
            annotations={
                "groupId": "brevo",
                "groupLabel": "Brevo",
                "explanation": "Create an email sender. Brevo sends an address verification message.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrevoCreateSenderPython"

    def get_steps(self) -> dex.StepList[CreateSenderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:brevo group-label:"Brevo"
# dex:explanation text:"Return the updated result."
class _UpdateSenderCompleted(dex.Step[MutationResult[SenderChangeResult]]):
    def get_step_type(self) -> str:
        return "BrevoUpdateSenderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SenderChangeResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateSenderFlow(dex.Flow[UpdateSenderInput]):
    """Set an existing sender's display name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateSenderCompleted()
        self._operation = new_update_sender_step(
            step_type="BrevoUpdateSender",
            step_input_type=UpdateSenderInput,
            annotations={
                "groupId": "brevo",
                "groupLabel": "Brevo",
                "explanation": "Set an existing sender's display name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrevoUpdateSenderPython"

    def get_steps(self) -> dex.StepList[UpdateSenderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:brevo group-label:"Brevo"
# dex:explanation text:"Return the deleted result."
class _DeleteSenderCompleted(dex.Step[MutationResult[SenderChangeResult]]):
    def get_step_type(self) -> str:
        return "BrevoDeleteSenderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SenderChangeResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteSenderFlow(dex.Flow[DeleteSenderInput]):
    """Delete an email sender by numeric ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteSenderCompleted()
        self._operation = new_delete_sender_step(
            step_type="BrevoDeleteSender",
            step_input_type=DeleteSenderInput,
            annotations={
                "groupId": "brevo",
                "groupLabel": "Brevo",
                "explanation": "Delete an email sender by numeric ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrevoDeleteSenderPython"

    def get_steps(self) -> dex.StepList[DeleteSenderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:brevo group-label:"Brevo"
# dex:explanation text:"Return the sent result."
class _SendEmailCompleted(dex.Step[MutationResult[EmailSendResult]]):
    def get_step_type(self) -> str:
        return "BrevoSendEmailCompleted"

    def execute(self, context: dex.Context, input: MutationResult[EmailSendResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendEmailFlow(dex.Flow[SendEmailInput]):
    """Send one transactional email with inline text or HTML content."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendEmailCompleted()
        self._operation = new_send_email_step(
            step_type="BrevoSendEmail",
            step_input_type=SendEmailInput,
            annotations={
                "groupId": "brevo",
                "groupLabel": "Brevo",
                "explanation": "Send one transactional email with inline text or HTML content.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrevoSendEmailPython"

    def get_steps(self) -> dex.StepList[SendEmailInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:brevo group-label:"Brevo"
# dex:explanation text:"Return the sent result."
class _SendTemplateEmailCompleted(dex.Step[MutationResult[EmailSendResult]]):
    def get_step_type(self) -> str:
        return "BrevoSendTemplateEmailCompleted"

    def execute(self, context: dex.Context, input: MutationResult[EmailSendResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendTemplateEmailFlow(dex.Flow[SendTemplateEmailInput]):
    """Send one transactional email from a configured Brevo template."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendTemplateEmailCompleted()
        self._operation = new_send_template_email_step(
            step_type="BrevoSendTemplateEmail",
            step_input_type=SendTemplateEmailInput,
            annotations={
                "groupId": "brevo",
                "groupLabel": "Brevo",
                "explanation": "Send one transactional email from a configured Brevo template.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BrevoSendTemplateEmailPython"

    def get_steps(self) -> dex.StepList[SendTemplateEmailInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
