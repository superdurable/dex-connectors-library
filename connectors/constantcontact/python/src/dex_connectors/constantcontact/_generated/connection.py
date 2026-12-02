# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString, CredentialRefreshDriver
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject
from dex_connectors.sdk.projectconfig.provider import RefreshingCredentialProvider
from dex_connectors.sdk.oauthtoken import ManifestCredentialRefreshDriver

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_CONTACT_DEFINITION, CREATE_CONTACT_LIST_DEFINITION, CREATE_SEGMENT_DEFINITION, DELETE_CONTACT_DEFINITION, DELETE_CONTACT_LIST_DEFINITION, DELETE_SEGMENT_DEFINITION, GET_ACTIVITY_DEFINITION, GET_CONTACT_DEFINITION, GET_CONTACT_LIST_DEFINITION, GET_SEGMENT_DEFINITION, LIST_ACTIVITIES_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_CONTACT_LISTS_DEFINITION, LIST_SEGMENTS_DEFINITION, UPDATE_CONTACT_DEFINITION, UPDATE_CONTACT_LIST_DEFINITION, UPDATE_SEGMENT_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import ActivitiesPage, ActivityMetadata, ContactListMetadata, ContactListsPage, ContactMetadata, ContactsPage, CreateContactInput, CreateContactListInput, CreateSegmentInput, DeleteContactInput, DeleteContactListInput, DeleteContactListOutput, DeleteContactOutput, DeleteSegmentInput, DeleteSegmentOutput, GetActivityInput, GetContactInput, GetContactListInput, GetSegmentInput, ListActivitiesInput, ListContactListsInput, ListContactsInput, ListSegmentsInput, SegmentMetadata, SegmentsPage, UpdateContactInput, UpdateContactListInput, UpdateSegmentInput

class Connection:

    __slots__ = ('_get_segment', '_list_segments', '_create_segment', '_update_segment', '_delete_segment', '_get_activity', '_list_activities', '_create_contact', '_list_contacts', '_update_contact', '_delete_contact', '_get_contact', '_get_contact_list', '_list_contact_lists', '_create_contact_list', '_update_contact_list', '_delete_contact_list', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_segment: Query[GetSegmentInput, SegmentMetadata],
        list_segments: Query[ListSegmentsInput, SegmentsPage],
        create_segment: Mutation[CreateSegmentInput, SegmentMetadata],
        update_segment: Mutation[UpdateSegmentInput, SegmentMetadata],
        delete_segment: Mutation[DeleteSegmentInput, DeleteSegmentOutput],
        get_activity: Query[GetActivityInput, ActivityMetadata],
        list_activities: Query[ListActivitiesInput, ActivitiesPage],
        create_contact: Mutation[CreateContactInput, ContactMetadata],
        list_contacts: Query[ListContactsInput, ContactsPage],
        update_contact: Mutation[UpdateContactInput, ContactMetadata],
        delete_contact: Mutation[DeleteContactInput, DeleteContactOutput],
        get_contact: Query[GetContactInput, ContactMetadata],
        get_contact_list: Query[GetContactListInput, ContactListMetadata],
        list_contact_lists: Query[ListContactListsInput, ContactListsPage],
        create_contact_list: Mutation[CreateContactListInput, ContactListMetadata],
        update_contact_list: Mutation[UpdateContactListInput, ContactListMetadata],
        delete_contact_list: Mutation[DeleteContactListInput, DeleteContactListOutput],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_segment is None or list_segments is None or create_segment is None or update_segment is None or delete_segment is None or get_activity is None or list_activities is None or create_contact is None or list_contacts is None or update_contact is None or delete_contact is None or get_contact is None or get_contact_list is None or list_contact_lists is None or create_contact_list is None or update_contact_list is None or delete_contact_list is None:
            raise ValueError("Constant Contact connection provider and operations are required")
        if get_segment.definition().operation != GET_SEGMENT_DEFINITION.operation:
            raise ValueError("Constant Contact connection operation identity differs")
        if list_segments.definition().operation != LIST_SEGMENTS_DEFINITION.operation:
            raise ValueError("Constant Contact connection operation identity differs")
        if create_segment.definition().operation != CREATE_SEGMENT_DEFINITION.operation:
            raise ValueError("Constant Contact connection operation identity differs")
        if update_segment.definition().operation != UPDATE_SEGMENT_DEFINITION.operation:
            raise ValueError("Constant Contact connection operation identity differs")
        if delete_segment.definition().operation != DELETE_SEGMENT_DEFINITION.operation:
            raise ValueError("Constant Contact connection operation identity differs")
        if get_activity.definition().operation != GET_ACTIVITY_DEFINITION.operation:
            raise ValueError("Constant Contact connection operation identity differs")
        if list_activities.definition().operation != LIST_ACTIVITIES_DEFINITION.operation:
            raise ValueError("Constant Contact connection operation identity differs")
        if create_contact.definition().operation != CREATE_CONTACT_DEFINITION.operation:
            raise ValueError("Constant Contact connection operation identity differs")
        if list_contacts.definition().operation != LIST_CONTACTS_DEFINITION.operation:
            raise ValueError("Constant Contact connection operation identity differs")
        if update_contact.definition().operation != UPDATE_CONTACT_DEFINITION.operation:
            raise ValueError("Constant Contact connection operation identity differs")
        if delete_contact.definition().operation != DELETE_CONTACT_DEFINITION.operation:
            raise ValueError("Constant Contact connection operation identity differs")
        if get_contact.definition().operation != GET_CONTACT_DEFINITION.operation:
            raise ValueError("Constant Contact connection operation identity differs")
        if get_contact_list.definition().operation != GET_CONTACT_LIST_DEFINITION.operation:
            raise ValueError("Constant Contact connection operation identity differs")
        if list_contact_lists.definition().operation != LIST_CONTACT_LISTS_DEFINITION.operation:
            raise ValueError("Constant Contact connection operation identity differs")
        if create_contact_list.definition().operation != CREATE_CONTACT_LIST_DEFINITION.operation:
            raise ValueError("Constant Contact connection operation identity differs")
        if update_contact_list.definition().operation != UPDATE_CONTACT_LIST_DEFINITION.operation:
            raise ValueError("Constant Contact connection operation identity differs")
        if delete_contact_list.definition().operation != DELETE_CONTACT_LIST_DEFINITION.operation:
            raise ValueError("Constant Contact connection operation identity differs")
        self.reference = reference
        self._get_segment = get_segment
        self._list_segments = list_segments
        self._create_segment = create_segment
        self._update_segment = update_segment
        self._delete_segment = delete_segment
        self._get_activity = get_activity
        self._list_activities = list_activities
        self._create_contact = create_contact
        self._list_contacts = list_contacts
        self._update_contact = update_contact
        self._delete_contact = delete_contact
        self._get_contact = get_contact
        self._get_contact_list = get_contact_list
        self._list_contact_lists = list_contact_lists
        self._create_contact_list = create_contact_list
        self._update_contact_list = update_contact_list
        self._delete_contact_list = delete_contact_list
        self._client = client

    def get_segment(self) -> Query[GetSegmentInput, SegmentMetadata]:
        return self._get_segment

    def list_segments(self) -> Query[ListSegmentsInput, SegmentsPage]:
        return self._list_segments

    def create_segment(self) -> Mutation[CreateSegmentInput, SegmentMetadata]:
        return self._create_segment

    def update_segment(self) -> Mutation[UpdateSegmentInput, SegmentMetadata]:
        return self._update_segment

    def delete_segment(self) -> Mutation[DeleteSegmentInput, DeleteSegmentOutput]:
        return self._delete_segment

    def get_activity(self) -> Query[GetActivityInput, ActivityMetadata]:
        return self._get_activity

    def list_activities(self) -> Query[ListActivitiesInput, ActivitiesPage]:
        return self._list_activities

    def create_contact(self) -> Mutation[CreateContactInput, ContactMetadata]:
        return self._create_contact

    def list_contacts(self) -> Query[ListContactsInput, ContactsPage]:
        return self._list_contacts

    def update_contact(self) -> Mutation[UpdateContactInput, ContactMetadata]:
        return self._update_contact

    def delete_contact(self) -> Mutation[DeleteContactInput, DeleteContactOutput]:
        return self._delete_contact

    def get_contact(self) -> Query[GetContactInput, ContactMetadata]:
        return self._get_contact

    def get_contact_list(self) -> Query[GetContactListInput, ContactListMetadata]:
        return self._get_contact_list

    def list_contact_lists(self) -> Query[ListContactListsInput, ContactListsPage]:
        return self._list_contact_lists

    def create_contact_list(self) -> Mutation[CreateContactListInput, ContactListMetadata]:
        return self._create_contact_list

    def update_contact_list(self) -> Mutation[UpdateContactListInput, ContactListMetadata]:
        return self._update_contact_list

    def delete_contact_list(self) -> Mutation[DeleteContactListInput, DeleteContactListOutput]:
        return self._delete_contact_list

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "constantcontact.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Constant Contact connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.constantcontact.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Constant Contact client is required")
    return Connection(reference, client.get_segment(), client.list_segments(), client.create_segment(), client.update_segment(), client.delete_segment(), client.get_activity(), client.list_activities(), client.create_contact(), client.list_contacts(), client.update_contact(), client.delete_contact(), client.get_contact(), client.get_contact_list(), client.list_contact_lists(), client.create_contact_list(), client.update_contact_list(), client.delete_contact_list(), client)

setattr(new_connection, '__module__', 'dex_connectors.constantcontact.connection')


def new_connection_with_operations(
    get_segment: Query[GetSegmentInput, SegmentMetadata],
    list_segments: Query[ListSegmentsInput, SegmentsPage],
    create_segment: Mutation[CreateSegmentInput, SegmentMetadata],
    update_segment: Mutation[UpdateSegmentInput, SegmentMetadata],
    delete_segment: Mutation[DeleteSegmentInput, DeleteSegmentOutput],
    get_activity: Query[GetActivityInput, ActivityMetadata],
    list_activities: Query[ListActivitiesInput, ActivitiesPage],
    create_contact: Mutation[CreateContactInput, ContactMetadata],
    list_contacts: Query[ListContactsInput, ContactsPage],
    update_contact: Mutation[UpdateContactInput, ContactMetadata],
    delete_contact: Mutation[DeleteContactInput, DeleteContactOutput],
    get_contact: Query[GetContactInput, ContactMetadata],
    get_contact_list: Query[GetContactListInput, ContactListMetadata],
    list_contact_lists: Query[ListContactListsInput, ContactListsPage],
    create_contact_list: Mutation[CreateContactListInput, ContactListMetadata],
    update_contact_list: Mutation[UpdateContactListInput, ContactListMetadata],
    delete_contact_list: Mutation[DeleteContactListInput, DeleteContactListOutput],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_segment, list_segments, create_segment, update_segment, delete_segment, get_activity, list_activities, create_contact, list_contacts, update_contact, delete_contact, get_contact, get_contact_list, list_contact_lists, create_contact_list, update_contact_list, delete_contact_list)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.constantcontact.connection')


class CredentialMaterialError(ValueError):
    "Stored Constant Contact credential material fails the connector credential checks, so no retry can succeed."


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


def decode_credentials(material: dict[str, Any], *, shared: bool = False) -> Credentials:
    if not isinstance(material, dict):
        raise CredentialMaterialError("Constant Contact stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("Constant Contact stored credential does not match the connector credential fields")
    is_shared = shared
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("Constant Contact credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("Constant Contact credential oauth_client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Constant Contact credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("Constant Contact credential refresh_token has an invalid type")
    if not oauth_client_id:
        raise CredentialMaterialError("Constant Contact credential oauth_client_id is required")
    if not oauth_client_secret and not is_shared:
        raise CredentialMaterialError("Constant Contact credential oauth_client_secret is required")
    if not access_token:
        raise CredentialMaterialError("Constant Contact credential access_token is required")
    if not refresh_token and not is_shared:
        raise CredentialMaterialError("Constant Contact credential refresh_token is required")
    return Credentials(oauth_client_id, SecretString(oauth_client_secret or ''), SecretString(access_token), SecretString(refresh_token or ''))


def decode_shared_credentials(material: dict[str, Any]) -> Credentials:
    return decode_credentials(material, shared=True)


def encode_credentials(credentials: Credentials) -> dict[str, Any]:
    material: dict[str, Any] = {}
    if credentials.oauth_client_id:
        material["oauth_client_id"] = credentials.oauth_client_id
    if credentials.oauth_client_secret.reveal():
        material["oauth_client_secret"] = credentials.oauth_client_secret.reveal()
    if credentials.access_token.reveal():
        material["access_token"] = credentials.access_token.reveal()
    if credentials.refresh_token.reveal():
        material["refresh_token"] = credentials.refresh_token.reveal()
    decode_credentials(material)
    return material


class _ProjectCredentialSource:
    def __init__(self, project: LoadedProject, key: ConnectionKey, http_client: httpx.AsyncClient, settings: dict[str, Any]) -> None:
        self.provider = RefreshingCredentialProvider(
            project.connections, key, decode_credentials, encode_credentials, decode_shared_credentials
        )
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Constant Contact", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

    async def resolve(self, call: Call) -> Credentials:
        return await self.provider.resolve_with_refresh(call, self.driver)

    async def resolve_with_refresh(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_with_refresh(call, driver or self.driver)

    async def resolve_after_rejection(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_after_rejection(call, driver or self.driver)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Constant Contact connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Constant Contact project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Constant Contact project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.constantcontact.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Constant Contact configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Constant Contact configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Constant Contact configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Constant Contact configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
