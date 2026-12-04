# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Keap metadata Flows."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.keap import (
    CompaniesPage,
    CompanyIDInput,
    CompanyProfile,
    Connection,
    ContactNote,
    ContactNoteIDInput,
    ContactNotesPage,
    ContactsPage,
    ContactTagsPage,
    EmailsPage,
    FilesPage,
    ListCompaniesInput,
    ListContactNotesInput,
    ListContactsInput,
    ListContactTagsInput,
    ListEmailsInput,
    ListFilesInput,
    ListOrdersInput,
    ListProductsInput,
    OrderIDInput,
    OrderProfile,
    OrdersPage,
    ProductIDInput,
    ProductProfile,
    ProductsPage,
    new_get_company_step,
    new_get_contact_note_step,
    new_get_order_step,
    new_get_product_step,
    new_list_companies_step,
    new_list_contact_notes_step,
    new_list_contact_tags_step,
    new_list_contacts_step,
    new_list_emails_step,
    new_list_files_step,
    new_list_orders_step,
    new_list_products_step,
)

CONNECTION_NAME = "keap"


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _ListContactsCompleted(dex.Step[QueryResult[ContactsPage]]):
    def get_step_type(self) -> str:
        return "KeapListContactsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ContactsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListContactsFlow(dex.Flow[ListContactsInput]):
    """List one bounded page of Keap CRM v2 contacts."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListContactsCompleted()
        self._operation = new_list_contacts_step(
            step_type="KeapListContacts",
            step_input_type=ListContactsInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "List one bounded page of Keap CRM v2 contacts.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapListContactsPython"

    def get_steps(self) -> dex.StepList[ListContactsInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _GetCompanyCompleted(dex.Step[QueryResult[CompanyProfile]]):
    def get_step_type(self) -> str:
        return "KeapGetCompanyCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CompanyProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCompanyFlow(dex.Flow[CompanyIDInput]):
    """Read one Keap company by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCompanyCompleted()
        self._operation = new_get_company_step(
            step_type="KeapGetCompany",
            step_input_type=CompanyIDInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Read one Keap company by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapGetCompanyPython"

    def get_steps(self) -> dex.StepList[CompanyIDInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _ListCompaniesCompleted(dex.Step[QueryResult[CompaniesPage]]):
    def get_step_type(self) -> str:
        return "KeapListCompaniesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CompaniesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCompaniesFlow(dex.Flow[ListCompaniesInput]):
    """List one bounded page of Keap companies."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCompaniesCompleted()
        self._operation = new_list_companies_step(
            step_type="KeapListCompanies",
            step_input_type=ListCompaniesInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "List one bounded page of Keap companies.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapListCompaniesPython"

    def get_steps(self) -> dex.StepList[ListCompaniesInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _GetContactNoteCompleted(dex.Step[QueryResult[ContactNote]]):
    def get_step_type(self) -> str:
        return "KeapGetContactNoteCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ContactNote]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetContactNoteFlow(dex.Flow[ContactNoteIDInput]):
    """Read one note attached to a Keap contact."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetContactNoteCompleted()
        self._operation = new_get_contact_note_step(
            step_type="KeapGetContactNote",
            step_input_type=ContactNoteIDInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Read one note attached to a Keap contact.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapGetContactNotePython"

    def get_steps(self) -> dex.StepList[ContactNoteIDInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _ListContactNotesCompleted(dex.Step[QueryResult[ContactNotesPage]]):
    def get_step_type(self) -> str:
        return "KeapListContactNotesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ContactNotesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListContactNotesFlow(dex.Flow[ListContactNotesInput]):
    """List one page of notes attached to a Keap contact."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListContactNotesCompleted()
        self._operation = new_list_contact_notes_step(
            step_type="KeapListContactNotes",
            step_input_type=ListContactNotesInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "List one page of notes attached to a Keap contact.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapListContactNotesPython"

    def get_steps(self) -> dex.StepList[ListContactNotesInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _ListContactTagsCompleted(dex.Step[QueryResult[ContactTagsPage]]):
    def get_step_type(self) -> str:
        return "KeapListContactTagsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ContactTagsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListContactTagsFlow(dex.Flow[ListContactTagsInput]):
    """List one page of tags applied to a Keap contact."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListContactTagsCompleted()
        self._operation = new_list_contact_tags_step(
            step_type="KeapListContactTags",
            step_input_type=ListContactTagsInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "List one page of tags applied to a Keap contact.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapListContactTagsPython"

    def get_steps(self) -> dex.StepList[ListContactTagsInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _GetOrderCompleted(dex.Step[QueryResult[OrderProfile]]):
    def get_step_type(self) -> str:
        return "KeapGetOrderCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OrderProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetOrderFlow(dex.Flow[OrderIDInput]):
    """Read one Keap order by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetOrderCompleted()
        self._operation = new_get_order_step(
            step_type="KeapGetOrder",
            step_input_type=OrderIDInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Read one Keap order by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapGetOrderPython"

    def get_steps(self) -> dex.StepList[OrderIDInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _ListOrdersCompleted(dex.Step[QueryResult[OrdersPage]]):
    def get_step_type(self) -> str:
        return "KeapListOrdersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OrdersPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListOrdersFlow(dex.Flow[ListOrdersInput]):
    """List one bounded page of Keap orders."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListOrdersCompleted()
        self._operation = new_list_orders_step(
            step_type="KeapListOrders",
            step_input_type=ListOrdersInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "List one bounded page of Keap orders.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapListOrdersPython"

    def get_steps(self) -> dex.StepList[ListOrdersInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _GetProductCompleted(dex.Step[QueryResult[ProductProfile]]):
    def get_step_type(self) -> str:
        return "KeapGetProductCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProductProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetProductFlow(dex.Flow[ProductIDInput]):
    """Read one Keap product by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetProductCompleted()
        self._operation = new_get_product_step(
            step_type="KeapGetProduct",
            step_input_type=ProductIDInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "Read one Keap product by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapGetProductPython"

    def get_steps(self) -> dex.StepList[ProductIDInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _ListProductsCompleted(dex.Step[QueryResult[ProductsPage]]):
    def get_step_type(self) -> str:
        return "KeapListProductsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProductsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListProductsFlow(dex.Flow[ListProductsInput]):
    """List one bounded page of Keap products."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListProductsCompleted()
        self._operation = new_list_products_step(
            step_type="KeapListProducts",
            step_input_type=ListProductsInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "List one bounded page of Keap products.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapListProductsPython"

    def get_steps(self) -> dex.StepList[ListProductsInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _ListEmailsCompleted(dex.Step[QueryResult[EmailsPage]]):
    def get_step_type(self) -> str:
        return "KeapListEmailsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[EmailsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListEmailsFlow(dex.Flow[ListEmailsInput]):
    """List one bounded page of Keap sent-email records."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListEmailsCompleted()
        self._operation = new_list_emails_step(
            step_type="KeapListEmails",
            step_input_type=ListEmailsInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "List one bounded page of Keap sent-email records.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapListEmailsPython"

    def get_steps(self) -> dex.StepList[ListEmailsInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:keap group-label:"Keap"
# dex:explanation text:"Return the successful result."
class _ListFilesCompleted(dex.Step[QueryResult[FilesPage]]):
    def get_step_type(self) -> str:
        return "KeapListFilesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[FilesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListFilesFlow(dex.Flow[ListFilesInput]):
    """List one bounded page of Keap file metadata."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListFilesCompleted()
        self._operation = new_list_files_step(
            step_type="KeapListFiles",
            step_input_type=ListFilesInput,
            annotations={
                "groupId": "keap",
                "groupLabel": "Keap",
                "explanation": "List one bounded page of Keap file metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "KeapListFilesPython"

    def get_steps(self) -> dex.StepList[ListFilesInput]:
        """Register the Keap operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
