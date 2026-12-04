# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Freshsales metadata Flows."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.freshworks_freshsales import (
    AppointmentMetadata,
    AppointmentPage,
    Connection,
    ContactsPage,
    CRMRecordMetadata,
    CRMRecordsPage,
    CRMViews,
    GetAccountInput,
    GetAppointmentInput,
    GetDealInput,
    GetSalesActivityInput,
    ListAccountsInput,
    ListAccountViewsInput,
    ListAppointmentsInput,
    ListContactsInput,
    ListDealsInput,
    ListDealViewsInput,
    ListSalesActivitiesInput,
    SalesActivityMetadata,
    SalesActivityPage,
    new_get_account_step,
    new_get_appointment_step,
    new_get_deal_step,
    new_get_sales_activity_step,
    new_list_account_views_step,
    new_list_accounts_step,
    new_list_appointments_step,
    new_list_contacts_step,
    new_list_deal_views_step,
    new_list_deals_step,
    new_list_sales_activities_step,
)

CONNECTION_NAME = "freshsales"


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _ListContactsCompleted(dex.Step[QueryResult[ContactsPage]]):
    def get_step_type(self) -> str:
        return "FreshsalesListContactsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ContactsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListContactsFlow(dex.Flow[ListContactsInput]):
    """List one page of contacts from an accessible view."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListContactsCompleted()
        self._operation = new_list_contacts_step(
            step_type="FreshsalesListContacts",
            step_input_type=ListContactsInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "List one page of contacts from an accessible view.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesListContactsPython"

    def get_steps(self) -> dex.StepList[ListContactsInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _ListAccountViewsCompleted(dex.Step[QueryResult[CRMViews]]):
    def get_step_type(self) -> str:
        return "FreshsalesListAccountViewsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CRMViews]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListAccountViewsFlow(dex.Flow[ListAccountViewsInput]):
    """List available sales account views."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListAccountViewsCompleted()
        self._operation = new_list_account_views_step(
            step_type="FreshsalesListAccountViews",
            step_input_type=ListAccountViewsInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "List available sales account views.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesListAccountViewsPython"

    def get_steps(self) -> dex.StepList[ListAccountViewsInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _GetAccountCompleted(dex.Step[QueryResult[CRMRecordMetadata]]):
    def get_step_type(self) -> str:
        return "FreshsalesGetAccountCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CRMRecordMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetAccountFlow(dex.Flow[GetAccountInput]):
    """Read one sales account identity and name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetAccountCompleted()
        self._operation = new_get_account_step(
            step_type="FreshsalesGetAccount",
            step_input_type=GetAccountInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Read one sales account identity and name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesGetAccountPython"

    def get_steps(self) -> dex.StepList[GetAccountInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _ListAccountsCompleted(dex.Step[QueryResult[CRMRecordsPage]]):
    def get_step_type(self) -> str:
        return "FreshsalesListAccountsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CRMRecordsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListAccountsFlow(dex.Flow[ListAccountsInput]):
    """List one page of sales accounts from a view."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListAccountsCompleted()
        self._operation = new_list_accounts_step(
            step_type="FreshsalesListAccounts",
            step_input_type=ListAccountsInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "List one page of sales accounts from a view.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesListAccountsPython"

    def get_steps(self) -> dex.StepList[ListAccountsInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _ListDealViewsCompleted(dex.Step[QueryResult[CRMViews]]):
    def get_step_type(self) -> str:
        return "FreshsalesListDealViewsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CRMViews]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListDealViewsFlow(dex.Flow[ListDealViewsInput]):
    """List available deal views."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListDealViewsCompleted()
        self._operation = new_list_deal_views_step(
            step_type="FreshsalesListDealViews",
            step_input_type=ListDealViewsInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "List available deal views.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesListDealViewsPython"

    def get_steps(self) -> dex.StepList[ListDealViewsInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _GetDealCompleted(dex.Step[QueryResult[CRMRecordMetadata]]):
    def get_step_type(self) -> str:
        return "FreshsalesGetDealCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CRMRecordMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetDealFlow(dex.Flow[GetDealInput]):
    """Read one deal identity and name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetDealCompleted()
        self._operation = new_get_deal_step(
            step_type="FreshsalesGetDeal",
            step_input_type=GetDealInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Read one deal identity and name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesGetDealPython"

    def get_steps(self) -> dex.StepList[GetDealInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _ListDealsCompleted(dex.Step[QueryResult[CRMRecordsPage]]):
    def get_step_type(self) -> str:
        return "FreshsalesListDealsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CRMRecordsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListDealsFlow(dex.Flow[ListDealsInput]):
    """List one page of deals from a view."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListDealsCompleted()
        self._operation = new_list_deals_step(
            step_type="FreshsalesListDeals",
            step_input_type=ListDealsInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "List one page of deals from a view.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesListDealsPython"

    def get_steps(self) -> dex.StepList[ListDealsInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _GetAppointmentCompleted(dex.Step[QueryResult[AppointmentMetadata]]):
    def get_step_type(self) -> str:
        return "FreshsalesGetAppointmentCompleted"

    def execute(self, context: dex.Context, input: QueryResult[AppointmentMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetAppointmentFlow(dex.Flow[GetAppointmentInput]):
    """Read one appointment by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetAppointmentCompleted()
        self._operation = new_get_appointment_step(
            step_type="FreshsalesGetAppointment",
            step_input_type=GetAppointmentInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Read one appointment by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesGetAppointmentPython"

    def get_steps(self) -> dex.StepList[GetAppointmentInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _ListAppointmentsCompleted(dex.Step[QueryResult[AppointmentPage]]):
    def get_step_type(self) -> str:
        return "FreshsalesListAppointmentsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[AppointmentPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListAppointmentsFlow(dex.Flow[ListAppointmentsInput]):
    """List appointments with the required provider filter."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListAppointmentsCompleted()
        self._operation = new_list_appointments_step(
            step_type="FreshsalesListAppointments",
            step_input_type=ListAppointmentsInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "List appointments with the required provider filter.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesListAppointmentsPython"

    def get_steps(self) -> dex.StepList[ListAppointmentsInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _GetSalesActivityCompleted(dex.Step[QueryResult[SalesActivityMetadata]]):
    def get_step_type(self) -> str:
        return "FreshsalesGetSalesActivityCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SalesActivityMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetSalesActivityFlow(dex.Flow[GetSalesActivityInput]):
    """Read one sales activity by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetSalesActivityCompleted()
        self._operation = new_get_sales_activity_step(
            step_type="FreshsalesGetSalesActivity",
            step_input_type=GetSalesActivityInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "Read one sales activity by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesGetSalesActivityPython"

    def get_steps(self) -> dex.StepList[GetSalesActivityInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:freshsales group-label:"Freshsales"
# dex:explanation text:"Return the successful result."
class _ListSalesActivitiesCompleted(dex.Step[QueryResult[SalesActivityPage]]):
    def get_step_type(self) -> str:
        return "FreshsalesListSalesActivitiesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SalesActivityPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSalesActivitiesFlow(dex.Flow[ListSalesActivitiesInput]):
    """List one page of sales activities."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSalesActivitiesCompleted()
        self._operation = new_list_sales_activities_step(
            step_type="FreshsalesListSalesActivities",
            step_input_type=ListSalesActivitiesInput,
            annotations={
                "groupId": "freshsales",
                "groupLabel": "Freshsales",
                "explanation": "List one page of sales activities.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "FreshsalesListSalesActivitiesPython"

    def get_steps(self) -> dex.StepList[ListSalesActivitiesInput]:
        """Register the Freshsales operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
