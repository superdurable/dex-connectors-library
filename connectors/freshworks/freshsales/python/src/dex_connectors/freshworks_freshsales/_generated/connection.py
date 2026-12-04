# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_ACCOUNT_DEFINITION, CREATE_APPOINTMENT_DEFINITION, CREATE_CONTACT_DEFINITION, CREATE_DEAL_DEFINITION, CREATE_NOTE_DEFINITION, CREATE_SALES_ACTIVITY_DEFINITION, DELETE_ACCOUNT_DEFINITION, DELETE_APPOINTMENT_DEFINITION, DELETE_CONTACT_DEFINITION, DELETE_DEAL_DEFINITION, DELETE_NOTE_DEFINITION, DELETE_SALES_ACTIVITY_DEFINITION, GET_ACCOUNT_DEFINITION, GET_APPOINTMENT_DEFINITION, GET_CONTACT_DEFINITION, GET_DEAL_DEFINITION, GET_SALES_ACTIVITY_DEFINITION, LIST_ACCOUNTS_DEFINITION, LIST_ACCOUNT_VIEWS_DEFINITION, LIST_APPOINTMENTS_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_CONTACT_VIEWS_DEFINITION, LIST_DEALS_DEFINITION, LIST_DEAL_VIEWS_DEFINITION, LIST_SALES_ACTIVITIES_DEFINITION, UPDATE_ACCOUNT_DEFINITION, UPDATE_APPOINTMENT_DEFINITION, UPDATE_CONTACT_DEFINITION, UPDATE_DEAL_DEFINITION, UPDATE_NOTE_DEFINITION, UPDATE_SALES_ACTIVITY_DEFINITION
from ..models import AppointmentMetadata, AppointmentPage, CRMRecordMetadata, CRMRecordsPage, CRMViews, ContactMetadata, ContactViews, ContactsPage, CreateAccountInput, CreateAppointmentInput, CreateContactInput, CreateDealInput, CreateNoteInput, CreateSalesActivityInput, DeleteAccountInput, DeleteAppointmentInput, DeleteContactInput, DeleteDealInput, DeleteNoteInput, DeleteSalesActivityInput, DeletedCRMRecord, DeletedContact, GetAccountInput, GetAppointmentInput, GetContactInput, GetDealInput, GetSalesActivityInput, ListAccountViewsInput, ListAccountsInput, ListAppointmentsInput, ListContactViewsInput, ListContactsInput, ListDealViewsInput, ListDealsInput, ListSalesActivitiesInput, NoteMetadata, SalesActivityMetadata, SalesActivityPage, UpdateAccountInput, UpdateAppointmentInput, UpdateContactInput, UpdateDealInput, UpdateNoteInput, UpdateSalesActivityInput

class Connection:

    __slots__ = ('_list_contact_views', '_get_contact', '_list_contacts', '_create_contact', '_update_contact', '_delete_contact', '_list_account_views', '_get_account', '_list_accounts', '_create_account', '_update_account', '_delete_account', '_list_deal_views', '_get_deal', '_list_deals', '_create_deal', '_update_deal', '_delete_deal', '_create_note', '_update_note', '_delete_note', '_get_appointment', '_list_appointments', '_create_appointment', '_update_appointment', '_delete_appointment', '_get_sales_activity', '_list_sales_activities', '_create_sales_activity', '_update_sales_activity', '_delete_sales_activity', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_contact_views: Query[ListContactViewsInput, ContactViews],
        get_contact: Query[GetContactInput, ContactMetadata],
        list_contacts: Query[ListContactsInput, ContactsPage],
        create_contact: Mutation[CreateContactInput, ContactMetadata],
        update_contact: Mutation[UpdateContactInput, ContactMetadata],
        delete_contact: Mutation[DeleteContactInput, DeletedContact],
        list_account_views: Query[ListAccountViewsInput, CRMViews],
        get_account: Query[GetAccountInput, CRMRecordMetadata],
        list_accounts: Query[ListAccountsInput, CRMRecordsPage],
        create_account: Mutation[CreateAccountInput, CRMRecordMetadata],
        update_account: Mutation[UpdateAccountInput, CRMRecordMetadata],
        delete_account: Mutation[DeleteAccountInput, DeletedCRMRecord],
        list_deal_views: Query[ListDealViewsInput, CRMViews],
        get_deal: Query[GetDealInput, CRMRecordMetadata],
        list_deals: Query[ListDealsInput, CRMRecordsPage],
        create_deal: Mutation[CreateDealInput, CRMRecordMetadata],
        update_deal: Mutation[UpdateDealInput, CRMRecordMetadata],
        delete_deal: Mutation[DeleteDealInput, DeletedCRMRecord],
        create_note: Mutation[CreateNoteInput, NoteMetadata],
        update_note: Mutation[UpdateNoteInput, NoteMetadata],
        delete_note: Mutation[DeleteNoteInput, DeletedCRMRecord],
        get_appointment: Query[GetAppointmentInput, AppointmentMetadata],
        list_appointments: Query[ListAppointmentsInput, AppointmentPage],
        create_appointment: Mutation[CreateAppointmentInput, AppointmentMetadata],
        update_appointment: Mutation[UpdateAppointmentInput, AppointmentMetadata],
        delete_appointment: Mutation[DeleteAppointmentInput, DeletedCRMRecord],
        get_sales_activity: Query[GetSalesActivityInput, SalesActivityMetadata],
        list_sales_activities: Query[ListSalesActivitiesInput, SalesActivityPage],
        create_sales_activity: Mutation[CreateSalesActivityInput, SalesActivityMetadata],
        update_sales_activity: Mutation[UpdateSalesActivityInput, SalesActivityMetadata],
        delete_sales_activity: Mutation[DeleteSalesActivityInput, DeletedCRMRecord],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_contact_views is None or get_contact is None or list_contacts is None or create_contact is None or update_contact is None or delete_contact is None or list_account_views is None or get_account is None or list_accounts is None or create_account is None or update_account is None or delete_account is None or list_deal_views is None or get_deal is None or list_deals is None or create_deal is None or update_deal is None or delete_deal is None or create_note is None or update_note is None or delete_note is None or get_appointment is None or list_appointments is None or create_appointment is None or update_appointment is None or delete_appointment is None or get_sales_activity is None or list_sales_activities is None or create_sales_activity is None or update_sales_activity is None or delete_sales_activity is None:
            raise ValueError("Freshsales connection provider and operations are required")
        if list_contact_views.definition().operation != LIST_CONTACT_VIEWS_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if get_contact.definition().operation != GET_CONTACT_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if list_contacts.definition().operation != LIST_CONTACTS_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if create_contact.definition().operation != CREATE_CONTACT_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if update_contact.definition().operation != UPDATE_CONTACT_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if delete_contact.definition().operation != DELETE_CONTACT_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if list_account_views.definition().operation != LIST_ACCOUNT_VIEWS_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if get_account.definition().operation != GET_ACCOUNT_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if list_accounts.definition().operation != LIST_ACCOUNTS_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if create_account.definition().operation != CREATE_ACCOUNT_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if update_account.definition().operation != UPDATE_ACCOUNT_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if delete_account.definition().operation != DELETE_ACCOUNT_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if list_deal_views.definition().operation != LIST_DEAL_VIEWS_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if get_deal.definition().operation != GET_DEAL_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if list_deals.definition().operation != LIST_DEALS_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if create_deal.definition().operation != CREATE_DEAL_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if update_deal.definition().operation != UPDATE_DEAL_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if delete_deal.definition().operation != DELETE_DEAL_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if create_note.definition().operation != CREATE_NOTE_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if update_note.definition().operation != UPDATE_NOTE_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if delete_note.definition().operation != DELETE_NOTE_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if get_appointment.definition().operation != GET_APPOINTMENT_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if list_appointments.definition().operation != LIST_APPOINTMENTS_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if create_appointment.definition().operation != CREATE_APPOINTMENT_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if update_appointment.definition().operation != UPDATE_APPOINTMENT_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if delete_appointment.definition().operation != DELETE_APPOINTMENT_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if get_sales_activity.definition().operation != GET_SALES_ACTIVITY_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if list_sales_activities.definition().operation != LIST_SALES_ACTIVITIES_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if create_sales_activity.definition().operation != CREATE_SALES_ACTIVITY_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if update_sales_activity.definition().operation != UPDATE_SALES_ACTIVITY_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        if delete_sales_activity.definition().operation != DELETE_SALES_ACTIVITY_DEFINITION.operation:
            raise ValueError("Freshsales connection operation identity differs")
        self.reference = reference
        self._list_contact_views = list_contact_views
        self._get_contact = get_contact
        self._list_contacts = list_contacts
        self._create_contact = create_contact
        self._update_contact = update_contact
        self._delete_contact = delete_contact
        self._list_account_views = list_account_views
        self._get_account = get_account
        self._list_accounts = list_accounts
        self._create_account = create_account
        self._update_account = update_account
        self._delete_account = delete_account
        self._list_deal_views = list_deal_views
        self._get_deal = get_deal
        self._list_deals = list_deals
        self._create_deal = create_deal
        self._update_deal = update_deal
        self._delete_deal = delete_deal
        self._create_note = create_note
        self._update_note = update_note
        self._delete_note = delete_note
        self._get_appointment = get_appointment
        self._list_appointments = list_appointments
        self._create_appointment = create_appointment
        self._update_appointment = update_appointment
        self._delete_appointment = delete_appointment
        self._get_sales_activity = get_sales_activity
        self._list_sales_activities = list_sales_activities
        self._create_sales_activity = create_sales_activity
        self._update_sales_activity = update_sales_activity
        self._delete_sales_activity = delete_sales_activity
        self._client = client

    def list_contact_views(self) -> Query[ListContactViewsInput, ContactViews]:
        return self._list_contact_views

    def get_contact(self) -> Query[GetContactInput, ContactMetadata]:
        return self._get_contact

    def list_contacts(self) -> Query[ListContactsInput, ContactsPage]:
        return self._list_contacts

    def create_contact(self) -> Mutation[CreateContactInput, ContactMetadata]:
        return self._create_contact

    def update_contact(self) -> Mutation[UpdateContactInput, ContactMetadata]:
        return self._update_contact

    def delete_contact(self) -> Mutation[DeleteContactInput, DeletedContact]:
        return self._delete_contact

    def list_account_views(self) -> Query[ListAccountViewsInput, CRMViews]:
        return self._list_account_views

    def get_account(self) -> Query[GetAccountInput, CRMRecordMetadata]:
        return self._get_account

    def list_accounts(self) -> Query[ListAccountsInput, CRMRecordsPage]:
        return self._list_accounts

    def create_account(self) -> Mutation[CreateAccountInput, CRMRecordMetadata]:
        return self._create_account

    def update_account(self) -> Mutation[UpdateAccountInput, CRMRecordMetadata]:
        return self._update_account

    def delete_account(self) -> Mutation[DeleteAccountInput, DeletedCRMRecord]:
        return self._delete_account

    def list_deal_views(self) -> Query[ListDealViewsInput, CRMViews]:
        return self._list_deal_views

    def get_deal(self) -> Query[GetDealInput, CRMRecordMetadata]:
        return self._get_deal

    def list_deals(self) -> Query[ListDealsInput, CRMRecordsPage]:
        return self._list_deals

    def create_deal(self) -> Mutation[CreateDealInput, CRMRecordMetadata]:
        return self._create_deal

    def update_deal(self) -> Mutation[UpdateDealInput, CRMRecordMetadata]:
        return self._update_deal

    def delete_deal(self) -> Mutation[DeleteDealInput, DeletedCRMRecord]:
        return self._delete_deal

    def create_note(self) -> Mutation[CreateNoteInput, NoteMetadata]:
        return self._create_note

    def update_note(self) -> Mutation[UpdateNoteInput, NoteMetadata]:
        return self._update_note

    def delete_note(self) -> Mutation[DeleteNoteInput, DeletedCRMRecord]:
        return self._delete_note

    def get_appointment(self) -> Query[GetAppointmentInput, AppointmentMetadata]:
        return self._get_appointment

    def list_appointments(self) -> Query[ListAppointmentsInput, AppointmentPage]:
        return self._list_appointments

    def create_appointment(self) -> Mutation[CreateAppointmentInput, AppointmentMetadata]:
        return self._create_appointment

    def update_appointment(self) -> Mutation[UpdateAppointmentInput, AppointmentMetadata]:
        return self._update_appointment

    def delete_appointment(self) -> Mutation[DeleteAppointmentInput, DeletedCRMRecord]:
        return self._delete_appointment

    def get_sales_activity(self) -> Query[GetSalesActivityInput, SalesActivityMetadata]:
        return self._get_sales_activity

    def list_sales_activities(self) -> Query[ListSalesActivitiesInput, SalesActivityPage]:
        return self._list_sales_activities

    def create_sales_activity(self) -> Mutation[CreateSalesActivityInput, SalesActivityMetadata]:
        return self._create_sales_activity

    def update_sales_activity(self) -> Mutation[UpdateSalesActivityInput, SalesActivityMetadata]:
        return self._update_sales_activity

    def delete_sales_activity(self) -> Mutation[DeleteSalesActivityInput, DeletedCRMRecord]:
        return self._delete_sales_activity

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "freshworks_freshsales.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Freshsales connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.freshworks_freshsales.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Freshsales client is required")
    return Connection(reference, client.list_contact_views(), client.get_contact(), client.list_contacts(), client.create_contact(), client.update_contact(), client.delete_contact(), client.list_account_views(), client.get_account(), client.list_accounts(), client.create_account(), client.update_account(), client.delete_account(), client.list_deal_views(), client.get_deal(), client.list_deals(), client.create_deal(), client.update_deal(), client.delete_deal(), client.create_note(), client.update_note(), client.delete_note(), client.get_appointment(), client.list_appointments(), client.create_appointment(), client.update_appointment(), client.delete_appointment(), client.get_sales_activity(), client.list_sales_activities(), client.create_sales_activity(), client.update_sales_activity(), client.delete_sales_activity(), client)

setattr(new_connection, '__module__', 'dex_connectors.freshworks_freshsales.connection')


def new_connection_with_operations(
    list_contact_views: Query[ListContactViewsInput, ContactViews],
    get_contact: Query[GetContactInput, ContactMetadata],
    list_contacts: Query[ListContactsInput, ContactsPage],
    create_contact: Mutation[CreateContactInput, ContactMetadata],
    update_contact: Mutation[UpdateContactInput, ContactMetadata],
    delete_contact: Mutation[DeleteContactInput, DeletedContact],
    list_account_views: Query[ListAccountViewsInput, CRMViews],
    get_account: Query[GetAccountInput, CRMRecordMetadata],
    list_accounts: Query[ListAccountsInput, CRMRecordsPage],
    create_account: Mutation[CreateAccountInput, CRMRecordMetadata],
    update_account: Mutation[UpdateAccountInput, CRMRecordMetadata],
    delete_account: Mutation[DeleteAccountInput, DeletedCRMRecord],
    list_deal_views: Query[ListDealViewsInput, CRMViews],
    get_deal: Query[GetDealInput, CRMRecordMetadata],
    list_deals: Query[ListDealsInput, CRMRecordsPage],
    create_deal: Mutation[CreateDealInput, CRMRecordMetadata],
    update_deal: Mutation[UpdateDealInput, CRMRecordMetadata],
    delete_deal: Mutation[DeleteDealInput, DeletedCRMRecord],
    create_note: Mutation[CreateNoteInput, NoteMetadata],
    update_note: Mutation[UpdateNoteInput, NoteMetadata],
    delete_note: Mutation[DeleteNoteInput, DeletedCRMRecord],
    get_appointment: Query[GetAppointmentInput, AppointmentMetadata],
    list_appointments: Query[ListAppointmentsInput, AppointmentPage],
    create_appointment: Mutation[CreateAppointmentInput, AppointmentMetadata],
    update_appointment: Mutation[UpdateAppointmentInput, AppointmentMetadata],
    delete_appointment: Mutation[DeleteAppointmentInput, DeletedCRMRecord],
    get_sales_activity: Query[GetSalesActivityInput, SalesActivityMetadata],
    list_sales_activities: Query[ListSalesActivitiesInput, SalesActivityPage],
    create_sales_activity: Mutation[CreateSalesActivityInput, SalesActivityMetadata],
    update_sales_activity: Mutation[UpdateSalesActivityInput, SalesActivityMetadata],
    delete_sales_activity: Mutation[DeleteSalesActivityInput, DeletedCRMRecord],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_contact_views, get_contact, list_contacts, create_contact, update_contact, delete_contact, list_account_views, get_account, list_accounts, create_account, update_account, delete_account, list_deal_views, get_deal, list_deals, create_deal, update_deal, delete_deal, create_note, update_note, delete_note, get_appointment, list_appointments, create_appointment, update_appointment, delete_appointment, get_sales_activity, list_sales_activities, create_sales_activity, update_sales_activity, delete_sales_activity)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.freshworks_freshsales.connection')


class CredentialMaterialError(ValueError):
    "Stored Freshsales credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("Freshsales stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Freshsales stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Freshsales credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Freshsales credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Freshsales connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Freshsales project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Freshsales project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.freshworks_freshsales.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Freshsales configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Freshsales configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    else:
        raise ValueError("Freshsales configuration baseUrl is required")
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Freshsales configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Freshsales configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
