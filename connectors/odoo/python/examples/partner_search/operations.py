# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Odoo management Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.odoo import (
    Connection,
    Contact,
    ContactsPage,
    CreateContactInput,
    CreatedContact,
    CreatedOpportunity,
    CreatedRecord,
    CreateOpportunityInput,
    CreateRecordInput,
    DeleteContactInput,
    DeletedContact,
    DeletedOpportunity,
    DeletedRecord,
    DeleteOpportunityInput,
    DeleteRecordInput,
    GetContactInput,
    GetOpportunityInput,
    GetRecordInput,
    ListContactsInput,
    ListOpportunitiesInput,
    ListRecordsInput,
    OpportunitiesPage,
    Opportunity,
    Record,
    RecordsPage,
    UpdateContactInput,
    UpdatedContact,
    UpdatedOpportunity,
    UpdatedRecord,
    UpdateOpportunityInput,
    UpdateRecordInput,
    new_create_contact_step,
    new_create_opportunity_step,
    new_create_record_step,
    new_delete_contact_step,
    new_delete_opportunity_step,
    new_delete_record_step,
    new_get_contact_step,
    new_get_opportunity_step,
    new_get_record_step,
    new_list_contacts_step,
    new_list_opportunities_step,
    new_list_records_step,
    new_update_contact_step,
    new_update_opportunity_step,
    new_update_record_step,
)

CONNECTION_NAME = "odoo"


# dex:group group-id:odoo group-label:"Odoo"
# dex:explanation text:"Return the listed result."
class _ListContactsCompleted(dex.Step[QueryResult[ContactsPage]]):
    def get_step_type(self) -> str:
        return "OdooListContactsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ContactsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListContactsFlow(dex.Flow[ListContactsInput]):
    """List a bounded page of Odoo contacts."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListContactsCompleted()
        self._operation = new_list_contacts_step(
            step_type="OdooListContacts",
            step_input_type=ListContactsInput,
            annotations={
                "groupId": "odoo",
                "groupLabel": "Odoo",
                "explanation": "List a bounded page of Odoo contacts.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OdooListContactsPython"

    def get_steps(self) -> dex.StepList[ListContactsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:odoo group-label:"Odoo"
# dex:explanation text:"Return the found result."
class _GetContactCompleted(dex.Step[QueryResult[Contact]]):
    def get_step_type(self) -> str:
        return "OdooGetContactCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Contact]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetContactFlow(dex.Flow[GetContactInput]):
    """Read one Odoo contact by numeric ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetContactCompleted()
        self._operation = new_get_contact_step(
            step_type="OdooGetContact",
            step_input_type=GetContactInput,
            annotations={
                "groupId": "odoo",
                "groupLabel": "Odoo",
                "explanation": "Read one Odoo contact by numeric ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OdooGetContactPython"

    def get_steps(self) -> dex.StepList[GetContactInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:odoo group-label:"Odoo"
# dex:explanation text:"Return the created result."
class _CreateContactCompleted(dex.Step[MutationResult[CreatedContact]]):
    def get_step_type(self) -> str:
        return "OdooCreateContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CreatedContact]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateContactFlow(dex.Flow[CreateContactInput]):
    """Create one Odoo contact."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateContactCompleted()
        self._operation = new_create_contact_step(
            step_type="OdooCreateContact",
            step_input_type=CreateContactInput,
            annotations={
                "groupId": "odoo",
                "groupLabel": "Odoo",
                "explanation": "Create one Odoo contact.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OdooCreateContactPython"

    def get_steps(self) -> dex.StepList[CreateContactInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:odoo group-label:"Odoo"
# dex:explanation text:"Return the updated result."
class _UpdateContactCompleted(dex.Step[MutationResult[UpdatedContact]]):
    def get_step_type(self) -> str:
        return "OdooUpdateContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UpdatedContact]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateContactFlow(dex.Flow[UpdateContactInput]):
    """Set a contact's name, email, and phone."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateContactCompleted()
        self._operation = new_update_contact_step(
            step_type="OdooUpdateContact",
            step_input_type=UpdateContactInput,
            annotations={
                "groupId": "odoo",
                "groupLabel": "Odoo",
                "explanation": "Set a contact's name, email, and phone.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OdooUpdateContactPython"

    def get_steps(self) -> dex.StepList[UpdateContactInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:odoo group-label:"Odoo"
# dex:explanation text:"Return the deleted result."
class _DeleteContactCompleted(dex.Step[MutationResult[DeletedContact]]):
    def get_step_type(self) -> str:
        return "OdooDeleteContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedContact]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteContactFlow(dex.Flow[DeleteContactInput]):
    """Delete one Odoo contact."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteContactCompleted()
        self._operation = new_delete_contact_step(
            step_type="OdooDeleteContact",
            step_input_type=DeleteContactInput,
            annotations={
                "groupId": "odoo",
                "groupLabel": "Odoo",
                "explanation": "Delete one Odoo contact.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OdooDeleteContactPython"

    def get_steps(self) -> dex.StepList[DeleteContactInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:odoo group-label:"Odoo"
# dex:explanation text:"Return the listed result."
class _ListOpportunitiesCompleted(dex.Step[QueryResult[OpportunitiesPage]]):
    def get_step_type(self) -> str:
        return "OdooListOpportunitiesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OpportunitiesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListOpportunitiesFlow(dex.Flow[ListOpportunitiesInput]):
    """List a bounded page of CRM opportunities."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListOpportunitiesCompleted()
        self._operation = new_list_opportunities_step(
            step_type="OdooListOpportunities",
            step_input_type=ListOpportunitiesInput,
            annotations={
                "groupId": "odoo",
                "groupLabel": "Odoo",
                "explanation": "List a bounded page of CRM opportunities.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OdooListOpportunitiesPython"

    def get_steps(self) -> dex.StepList[ListOpportunitiesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:odoo group-label:"Odoo"
# dex:explanation text:"Return the found result."
class _GetOpportunityCompleted(dex.Step[QueryResult[Opportunity]]):
    def get_step_type(self) -> str:
        return "OdooGetOpportunityCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Opportunity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetOpportunityFlow(dex.Flow[GetOpportunityInput]):
    """Read one CRM opportunity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetOpportunityCompleted()
        self._operation = new_get_opportunity_step(
            step_type="OdooGetOpportunity",
            step_input_type=GetOpportunityInput,
            annotations={
                "groupId": "odoo",
                "groupLabel": "Odoo",
                "explanation": "Read one CRM opportunity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OdooGetOpportunityPython"

    def get_steps(self) -> dex.StepList[GetOpportunityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:odoo group-label:"Odoo"
# dex:explanation text:"Return the created result."
class _CreateOpportunityCompleted(dex.Step[MutationResult[CreatedOpportunity]]):
    def get_step_type(self) -> str:
        return "OdooCreateOpportunityCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CreatedOpportunity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateOpportunityFlow(dex.Flow[CreateOpportunityInput]):
    """Create one CRM opportunity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateOpportunityCompleted()
        self._operation = new_create_opportunity_step(
            step_type="OdooCreateOpportunity",
            step_input_type=CreateOpportunityInput,
            annotations={
                "groupId": "odoo",
                "groupLabel": "Odoo",
                "explanation": "Create one CRM opportunity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OdooCreateOpportunityPython"

    def get_steps(self) -> dex.StepList[CreateOpportunityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:odoo group-label:"Odoo"
# dex:explanation text:"Return the updated result."
class _UpdateOpportunityCompleted(dex.Step[MutationResult[UpdatedOpportunity]]):
    def get_step_type(self) -> str:
        return "OdooUpdateOpportunityCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UpdatedOpportunity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateOpportunityFlow(dex.Flow[UpdateOpportunityInput]):
    """Set an opportunity's title, email, and phone."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateOpportunityCompleted()
        self._operation = new_update_opportunity_step(
            step_type="OdooUpdateOpportunity",
            step_input_type=UpdateOpportunityInput,
            annotations={
                "groupId": "odoo",
                "groupLabel": "Odoo",
                "explanation": "Set an opportunity's title, email, and phone.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OdooUpdateOpportunityPython"

    def get_steps(self) -> dex.StepList[UpdateOpportunityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:odoo group-label:"Odoo"
# dex:explanation text:"Return the deleted result."
class _DeleteOpportunityCompleted(dex.Step[MutationResult[DeletedOpportunity]]):
    def get_step_type(self) -> str:
        return "OdooDeleteOpportunityCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedOpportunity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteOpportunityFlow(dex.Flow[DeleteOpportunityInput]):
    """Delete one CRM opportunity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteOpportunityCompleted()
        self._operation = new_delete_opportunity_step(
            step_type="OdooDeleteOpportunity",
            step_input_type=DeleteOpportunityInput,
            annotations={
                "groupId": "odoo",
                "groupLabel": "Odoo",
                "explanation": "Delete one CRM opportunity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OdooDeleteOpportunityPython"

    def get_steps(self) -> dex.StepList[DeleteOpportunityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:odoo group-label:"Odoo"
# dex:explanation text:"Return the listed result."
class _ListRecordsCompleted(dex.Step[QueryResult[RecordsPage]]):
    def get_step_type(self) -> str:
        return "OdooListRecordsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[RecordsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListRecordsFlow(dex.Flow[ListRecordsInput]):
    """List a bounded page of selected Odoo records."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListRecordsCompleted()
        self._operation = new_list_records_step(
            step_type="OdooListRecords",
            step_input_type=ListRecordsInput,
            annotations={
                "groupId": "odoo",
                "groupLabel": "Odoo",
                "explanation": "List a bounded page of selected Odoo records.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OdooListRecordsPython"

    def get_steps(self) -> dex.StepList[ListRecordsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:odoo group-label:"Odoo"
# dex:explanation text:"Return the found result."
class _GetRecordCompleted(dex.Step[QueryResult[Record]]):
    def get_step_type(self) -> str:
        return "OdooGetRecordCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Record]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetRecordFlow(dex.Flow[GetRecordInput]):
    """Read selected fields from one Odoo record."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetRecordCompleted()
        self._operation = new_get_record_step(
            step_type="OdooGetRecord",
            step_input_type=GetRecordInput,
            annotations={
                "groupId": "odoo",
                "groupLabel": "Odoo",
                "explanation": "Read selected fields from one Odoo record.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OdooGetRecordPython"

    def get_steps(self) -> dex.StepList[GetRecordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:odoo group-label:"Odoo"
# dex:explanation text:"Return the created result."
class _CreateRecordCompleted(dex.Step[MutationResult[CreatedRecord]]):
    def get_step_type(self) -> str:
        return "OdooCreateRecordCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CreatedRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateRecordFlow(dex.Flow[CreateRecordInput]):
    """Create one selected Odoo record."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateRecordCompleted()
        self._operation = new_create_record_step(
            step_type="OdooCreateRecord",
            step_input_type=CreateRecordInput,
            annotations={
                "groupId": "odoo",
                "groupLabel": "Odoo",
                "explanation": "Create one selected Odoo record.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OdooCreateRecordPython"

    def get_steps(self) -> dex.StepList[CreateRecordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:odoo group-label:"Odoo"
# dex:explanation text:"Return the updated result."
class _UpdateRecordCompleted(dex.Step[MutationResult[UpdatedRecord]]):
    def get_step_type(self) -> str:
        return "OdooUpdateRecordCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UpdatedRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateRecordFlow(dex.Flow[UpdateRecordInput]):
    """Set selected fields on one Odoo record."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateRecordCompleted()
        self._operation = new_update_record_step(
            step_type="OdooUpdateRecord",
            step_input_type=UpdateRecordInput,
            annotations={
                "groupId": "odoo",
                "groupLabel": "Odoo",
                "explanation": "Set selected fields on one Odoo record.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OdooUpdateRecordPython"

    def get_steps(self) -> dex.StepList[UpdateRecordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:odoo group-label:"Odoo"
# dex:explanation text:"Return the deleted result."
class _DeleteRecordCompleted(dex.Step[MutationResult[DeletedRecord]]):
    def get_step_type(self) -> str:
        return "OdooDeleteRecordCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteRecordFlow(dex.Flow[DeleteRecordInput]):
    """Delete one selected Odoo record."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteRecordCompleted()
        self._operation = new_delete_record_step(
            step_type="OdooDeleteRecord",
            step_input_type=DeleteRecordInput,
            annotations={
                "groupId": "odoo",
                "groupLabel": "Odoo",
                "explanation": "Delete one selected Odoo record.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OdooDeleteRecordPython"

    def get_steps(self) -> dex.StepList[DeleteRecordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
