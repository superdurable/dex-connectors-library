# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_ATTRIBUTE_DEFINITION, CREATE_CONTACT_DEFINITION, CREATE_OR_UPDATE_CONTACT_DEFINITION, CREATE_SENDER_DEFINITION, DELETE_ATTRIBUTE_DEFINITION, DELETE_CONTACT_DEFINITION, DELETE_SENDER_DEFINITION, GET_CONTACT_DEFINITION, LIST_ATTRIBUTES_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_SENDERS_DEFINITION, SEND_EMAIL_DEFINITION, SEND_TEMPLATE_EMAIL_DEFINITION, UPDATE_ATTRIBUTE_DEFINITION, UPDATE_CONTACT_DEFINITION, UPDATE_SENDER_DEFINITION
from ..models import AttributeChangeResult, AttributesList, Contact, ContactChangeResult, ContactWriteResult, ContactsList, CreateAttributeInput, CreateContactInput, CreateOrUpdateContactInput, CreateSenderInput, DeleteAttributeInput, DeleteContactInput, DeleteSenderInput, EmailSendResult, GetContactInput, ListAttributesInput, ListContactsInput, ListSendersInput, SendEmailInput, SendTemplateEmailInput, SenderChangeResult, SendersList, UpdateAttributeInput, UpdateContactInput, UpdateSenderInput

class Connection:

    __slots__ = ('_create_contact', '_list_contacts', '_update_contact', '_delete_contact', '_list_attributes', '_create_attribute', '_update_attribute', '_delete_attribute', '_list_senders', '_create_sender', '_update_sender', '_delete_sender', '_send_email', '_send_template_email', '_create_or_update_contact', '_get_contact', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        create_contact: Mutation[CreateContactInput, ContactWriteResult],
        list_contacts: Query[ListContactsInput, ContactsList],
        update_contact: Mutation[UpdateContactInput, ContactChangeResult],
        delete_contact: Mutation[DeleteContactInput, ContactChangeResult],
        list_attributes: Query[ListAttributesInput, AttributesList],
        create_attribute: Mutation[CreateAttributeInput, AttributeChangeResult],
        update_attribute: Mutation[UpdateAttributeInput, AttributeChangeResult],
        delete_attribute: Mutation[DeleteAttributeInput, AttributeChangeResult],
        list_senders: Query[ListSendersInput, SendersList],
        create_sender: Mutation[CreateSenderInput, SenderChangeResult],
        update_sender: Mutation[UpdateSenderInput, SenderChangeResult],
        delete_sender: Mutation[DeleteSenderInput, SenderChangeResult],
        send_email: Mutation[SendEmailInput, EmailSendResult],
        send_template_email: Mutation[SendTemplateEmailInput, EmailSendResult],
        create_or_update_contact: Mutation[CreateOrUpdateContactInput, ContactWriteResult],
        get_contact: Query[GetContactInput, Contact],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or create_contact is None or list_contacts is None or update_contact is None or delete_contact is None or list_attributes is None or create_attribute is None or update_attribute is None or delete_attribute is None or list_senders is None or create_sender is None or update_sender is None or delete_sender is None or send_email is None or send_template_email is None or create_or_update_contact is None or get_contact is None:
            raise ValueError("Brevo connection provider and operations are required")
        if create_contact.definition().operation != CREATE_CONTACT_DEFINITION.operation:
            raise ValueError("Brevo connection operation identity differs")
        if list_contacts.definition().operation != LIST_CONTACTS_DEFINITION.operation:
            raise ValueError("Brevo connection operation identity differs")
        if update_contact.definition().operation != UPDATE_CONTACT_DEFINITION.operation:
            raise ValueError("Brevo connection operation identity differs")
        if delete_contact.definition().operation != DELETE_CONTACT_DEFINITION.operation:
            raise ValueError("Brevo connection operation identity differs")
        if list_attributes.definition().operation != LIST_ATTRIBUTES_DEFINITION.operation:
            raise ValueError("Brevo connection operation identity differs")
        if create_attribute.definition().operation != CREATE_ATTRIBUTE_DEFINITION.operation:
            raise ValueError("Brevo connection operation identity differs")
        if update_attribute.definition().operation != UPDATE_ATTRIBUTE_DEFINITION.operation:
            raise ValueError("Brevo connection operation identity differs")
        if delete_attribute.definition().operation != DELETE_ATTRIBUTE_DEFINITION.operation:
            raise ValueError("Brevo connection operation identity differs")
        if list_senders.definition().operation != LIST_SENDERS_DEFINITION.operation:
            raise ValueError("Brevo connection operation identity differs")
        if create_sender.definition().operation != CREATE_SENDER_DEFINITION.operation:
            raise ValueError("Brevo connection operation identity differs")
        if update_sender.definition().operation != UPDATE_SENDER_DEFINITION.operation:
            raise ValueError("Brevo connection operation identity differs")
        if delete_sender.definition().operation != DELETE_SENDER_DEFINITION.operation:
            raise ValueError("Brevo connection operation identity differs")
        if send_email.definition().operation != SEND_EMAIL_DEFINITION.operation:
            raise ValueError("Brevo connection operation identity differs")
        if send_template_email.definition().operation != SEND_TEMPLATE_EMAIL_DEFINITION.operation:
            raise ValueError("Brevo connection operation identity differs")
        if create_or_update_contact.definition().operation != CREATE_OR_UPDATE_CONTACT_DEFINITION.operation:
            raise ValueError("Brevo connection operation identity differs")
        if get_contact.definition().operation != GET_CONTACT_DEFINITION.operation:
            raise ValueError("Brevo connection operation identity differs")
        self.reference = reference
        self._create_contact = create_contact
        self._list_contacts = list_contacts
        self._update_contact = update_contact
        self._delete_contact = delete_contact
        self._list_attributes = list_attributes
        self._create_attribute = create_attribute
        self._update_attribute = update_attribute
        self._delete_attribute = delete_attribute
        self._list_senders = list_senders
        self._create_sender = create_sender
        self._update_sender = update_sender
        self._delete_sender = delete_sender
        self._send_email = send_email
        self._send_template_email = send_template_email
        self._create_or_update_contact = create_or_update_contact
        self._get_contact = get_contact
        self._client = client

    def create_contact(self) -> Mutation[CreateContactInput, ContactWriteResult]:
        return self._create_contact

    def list_contacts(self) -> Query[ListContactsInput, ContactsList]:
        return self._list_contacts

    def update_contact(self) -> Mutation[UpdateContactInput, ContactChangeResult]:
        return self._update_contact

    def delete_contact(self) -> Mutation[DeleteContactInput, ContactChangeResult]:
        return self._delete_contact

    def list_attributes(self) -> Query[ListAttributesInput, AttributesList]:
        return self._list_attributes

    def create_attribute(self) -> Mutation[CreateAttributeInput, AttributeChangeResult]:
        return self._create_attribute

    def update_attribute(self) -> Mutation[UpdateAttributeInput, AttributeChangeResult]:
        return self._update_attribute

    def delete_attribute(self) -> Mutation[DeleteAttributeInput, AttributeChangeResult]:
        return self._delete_attribute

    def list_senders(self) -> Query[ListSendersInput, SendersList]:
        return self._list_senders

    def create_sender(self) -> Mutation[CreateSenderInput, SenderChangeResult]:
        return self._create_sender

    def update_sender(self) -> Mutation[UpdateSenderInput, SenderChangeResult]:
        return self._update_sender

    def delete_sender(self) -> Mutation[DeleteSenderInput, SenderChangeResult]:
        return self._delete_sender

    def send_email(self) -> Mutation[SendEmailInput, EmailSendResult]:
        return self._send_email

    def send_template_email(self) -> Mutation[SendTemplateEmailInput, EmailSendResult]:
        return self._send_template_email

    def create_or_update_contact(self) -> Mutation[CreateOrUpdateContactInput, ContactWriteResult]:
        return self._create_or_update_contact

    def get_contact(self) -> Query[GetContactInput, Contact]:
        return self._get_contact

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "brevo.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Brevo connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.brevo.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Brevo client is required")
    return Connection(reference, client.create_contact(), client.list_contacts(), client.update_contact(), client.delete_contact(), client.list_attributes(), client.create_attribute(), client.update_attribute(), client.delete_attribute(), client.list_senders(), client.create_sender(), client.update_sender(), client.delete_sender(), client.send_email(), client.send_template_email(), client.create_or_update_contact(), client.get_contact(), client)

setattr(new_connection, '__module__', 'dex_connectors.brevo.connection')


def new_connection_with_operations(
    create_contact: Mutation[CreateContactInput, ContactWriteResult],
    list_contacts: Query[ListContactsInput, ContactsList],
    update_contact: Mutation[UpdateContactInput, ContactChangeResult],
    delete_contact: Mutation[DeleteContactInput, ContactChangeResult],
    list_attributes: Query[ListAttributesInput, AttributesList],
    create_attribute: Mutation[CreateAttributeInput, AttributeChangeResult],
    update_attribute: Mutation[UpdateAttributeInput, AttributeChangeResult],
    delete_attribute: Mutation[DeleteAttributeInput, AttributeChangeResult],
    list_senders: Query[ListSendersInput, SendersList],
    create_sender: Mutation[CreateSenderInput, SenderChangeResult],
    update_sender: Mutation[UpdateSenderInput, SenderChangeResult],
    delete_sender: Mutation[DeleteSenderInput, SenderChangeResult],
    send_email: Mutation[SendEmailInput, EmailSendResult],
    send_template_email: Mutation[SendTemplateEmailInput, EmailSendResult],
    create_or_update_contact: Mutation[CreateOrUpdateContactInput, ContactWriteResult],
    get_contact: Query[GetContactInput, Contact],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, create_contact, list_contacts, update_contact, delete_contact, list_attributes, create_attribute, update_attribute, delete_attribute, list_senders, create_sender, update_sender, delete_sender, send_email, send_template_email, create_or_update_contact, get_contact)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.brevo.connection')


class CredentialMaterialError(ValueError):
    "Stored Brevo credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Brevo stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Brevo stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Brevo credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Brevo credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Brevo connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Brevo project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Brevo project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.brevo.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Brevo configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Brevo configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Brevo configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Brevo configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
