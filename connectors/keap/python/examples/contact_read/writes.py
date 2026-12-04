# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Keap metadata Flows."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.keap import (
    CompanyDeletion,
    CompanyIDInput,
    CompanyProfile,
    Connection,
    ContactDeletion,
    ContactNote,
    ContactNoteDeletion,
    ContactNoteIDInput,
    ContactProfile,
    ContactTagChange,
    ContactTagInput,
    EmailRecordDeletion,
    EmailRecordIDInput,
    FileDeletion,
    FileIDInput,
    GetContactInput,
    OrderDeletion,
    OrderIDInput,
    OrderProfile,
    ProductDeletion,
    ProductIDInput,
    ProductProfile,
    UpdateCompanyInput,
    UpdateContactNoteInput,
    UpdateOrderTitleInput,
    UpdateProductInput,
    UpsertContactInput,
    new_apply_contact_tag_step,
    new_delete_company_step,
    new_delete_contact_note_step,
    new_delete_contact_step,
    new_delete_email_record_step,
    new_delete_file_step,
    new_delete_order_step,
    new_delete_product_step,
    new_remove_contact_tag_step,
    new_update_company_step,
    new_update_contact_note_step,
    new_update_order_title_step,
    new_update_product_step,
    new_upsert_contact_step,
)

CONNECTION_NAME = "keap"


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _UpsertContactCompleted(dex.Step[MutationResult[ContactProfile]]):
    def get_step_type(self) -> str:
        return "KeapUpsertContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpsertContactFlow(dex.Flow[UpsertContactInput]):
    """Create or update a contact by email using Keap duplicate matching."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpsertContactCompleted()
        self._operation = new_upsert_contact_step(
            step_type="KeapUpsertContact",
            step_input_type=UpsertContactInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Create or update a contact by email using Keap duplicate matching.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            upserted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapUpsertContactPython"

    def get_steps(self) -> dex.StepList[UpsertContactInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _DeleteContactCompleted(dex.Step[MutationResult[ContactDeletion]]):
    def get_step_type(self) -> str:
        return "KeapDeleteContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactDeletion]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteContactFlow(dex.Flow[GetContactInput]):
    """Delete one Keap CRM v2 contact by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteContactCompleted()
        self._operation = new_delete_contact_step(
            step_type="KeapDeleteContact",
            step_input_type=GetContactInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Delete one Keap CRM v2 contact by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapDeleteContactPython"

    def get_steps(self) -> dex.StepList[GetContactInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _UpdateCompanyCompleted(dex.Step[MutationResult[CompanyProfile]]):
    def get_step_type(self) -> str:
        return "KeapUpdateCompanyCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CompanyProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCompanyFlow(dex.Flow[UpdateCompanyInput]):
    """Replace a Keap company's name by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCompanyCompleted()
        self._operation = new_update_company_step(
            step_type="KeapUpdateCompany",
            step_input_type=UpdateCompanyInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Replace a Keap company's name by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapUpdateCompanyPython"

    def get_steps(self) -> dex.StepList[UpdateCompanyInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _DeleteCompanyCompleted(dex.Step[MutationResult[CompanyDeletion]]):
    def get_step_type(self) -> str:
        return "KeapDeleteCompanyCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CompanyDeletion]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteCompanyFlow(dex.Flow[CompanyIDInput]):
    """Delete one Keap company by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteCompanyCompleted()
        self._operation = new_delete_company_step(
            step_type="KeapDeleteCompany",
            step_input_type=CompanyIDInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Delete one Keap company by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapDeleteCompanyPython"

    def get_steps(self) -> dex.StepList[CompanyIDInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _UpdateContactNoteCompleted(dex.Step[MutationResult[ContactNote]]):
    def get_step_type(self) -> str:
        return "KeapUpdateContactNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactNote]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateContactNoteFlow(dex.Flow[UpdateContactNoteInput]):
    """Replace a Keap contact note's title and text."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateContactNoteCompleted()
        self._operation = new_update_contact_note_step(
            step_type="KeapUpdateContactNote",
            step_input_type=UpdateContactNoteInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Replace a Keap contact note's title and text.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapUpdateContactNotePython"

    def get_steps(self) -> dex.StepList[UpdateContactNoteInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _DeleteContactNoteCompleted(dex.Step[MutationResult[ContactNoteDeletion]]):
    def get_step_type(self) -> str:
        return "KeapDeleteContactNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactNoteDeletion]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteContactNoteFlow(dex.Flow[ContactNoteIDInput]):
    """Delete a Keap contact note."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteContactNoteCompleted()
        self._operation = new_delete_contact_note_step(
            step_type="KeapDeleteContactNote",
            step_input_type=ContactNoteIDInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Delete a Keap contact note.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapDeleteContactNotePython"

    def get_steps(self) -> dex.StepList[ContactNoteIDInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _ApplyContactTagCompleted(dex.Step[MutationResult[ContactTagChange]]):
    def get_step_type(self) -> str:
        return "KeapApplyContactTagCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactTagChange]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ApplyContactTagFlow(dex.Flow[ContactTagInput]):
    """Apply an existing Keap tag to one contact."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ApplyContactTagCompleted()
        self._operation = new_apply_contact_tag_step(
            step_type="KeapApplyContactTag",
            step_input_type=ContactTagInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Apply an existing Keap tag to one contact.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            applied=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapApplyContactTagPython"

    def get_steps(self) -> dex.StepList[ContactTagInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _RemoveContactTagCompleted(dex.Step[MutationResult[ContactTagChange]]):
    def get_step_type(self) -> str:
        return "KeapRemoveContactTagCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactTagChange]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RemoveContactTagFlow(dex.Flow[ContactTagInput]):
    """Remove an existing Keap tag from one contact."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RemoveContactTagCompleted()
        self._operation = new_remove_contact_tag_step(
            step_type="KeapRemoveContactTag",
            step_input_type=ContactTagInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Remove an existing Keap tag from one contact.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            removed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapRemoveContactTagPython"

    def get_steps(self) -> dex.StepList[ContactTagInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _UpdateOrderTitleCompleted(dex.Step[MutationResult[OrderProfile]]):
    def get_step_type(self) -> str:
        return "KeapUpdateOrderTitleCompleted"

    def execute(self, context: dex.Context, input: MutationResult[OrderProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateOrderTitleFlow(dex.Flow[UpdateOrderTitleInput]):
    """Replace a Keap order's title by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateOrderTitleCompleted()
        self._operation = new_update_order_title_step(
            step_type="KeapUpdateOrderTitle",
            step_input_type=UpdateOrderTitleInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Replace a Keap order's title by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapUpdateOrderTitlePython"

    def get_steps(self) -> dex.StepList[UpdateOrderTitleInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _DeleteOrderCompleted(dex.Step[MutationResult[OrderDeletion]]):
    def get_step_type(self) -> str:
        return "KeapDeleteOrderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[OrderDeletion]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteOrderFlow(dex.Flow[OrderIDInput]):
    """Delete one Keap order by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteOrderCompleted()
        self._operation = new_delete_order_step(
            step_type="KeapDeleteOrder",
            step_input_type=OrderIDInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Delete one Keap order by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapDeleteOrderPython"

    def get_steps(self) -> dex.StepList[OrderIDInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _UpdateProductCompleted(dex.Step[MutationResult[ProductProfile]]):
    def get_step_type(self) -> str:
        return "KeapUpdateProductCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ProductProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateProductFlow(dex.Flow[UpdateProductInput]):
    """Replace a Keap product's name and price."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateProductCompleted()
        self._operation = new_update_product_step(
            step_type="KeapUpdateProduct",
            step_input_type=UpdateProductInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Replace a Keap product's name and price.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapUpdateProductPython"

    def get_steps(self) -> dex.StepList[UpdateProductInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _DeleteProductCompleted(dex.Step[MutationResult[ProductDeletion]]):
    def get_step_type(self) -> str:
        return "KeapDeleteProductCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ProductDeletion]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteProductFlow(dex.Flow[ProductIDInput]):
    """Delete one Keap product by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteProductCompleted()
        self._operation = new_delete_product_step(
            step_type="KeapDeleteProduct",
            step_input_type=ProductIDInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Delete one Keap product by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapDeleteProductPython"

    def get_steps(self) -> dex.StepList[ProductIDInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _DeleteEmailRecordCompleted(dex.Step[MutationResult[EmailRecordDeletion]]):
    def get_step_type(self) -> str:
        return "KeapDeleteEmailRecordCompleted"

    def execute(self, context: dex.Context, input: MutationResult[EmailRecordDeletion]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteEmailRecordFlow(dex.Flow[EmailRecordIDInput]):
    """Delete one Keap sent-email record."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteEmailRecordCompleted()
        self._operation = new_delete_email_record_step(
            step_type="KeapDeleteEmailRecord",
            step_input_type=EmailRecordIDInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Delete one Keap sent-email record.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapDeleteEmailRecordPython"

    def get_steps(self) -> dex.StepList[EmailRecordIDInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _DeleteFileCompleted(dex.Step[MutationResult[FileDeletion]]):
    def get_step_type(self) -> str:
        return "KeapDeleteFileCompleted"

    def execute(self, context: dex.Context, input: MutationResult[FileDeletion]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteFileFlow(dex.Flow[FileIDInput]):
    """Delete one Keap file by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteFileCompleted()
        self._operation = new_delete_file_step(
            step_type="KeapDeleteFile",
            step_input_type=FileIDInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Delete one Keap file by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapDeleteFilePython"

    def get_steps(self) -> dex.StepList[FileIDInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
