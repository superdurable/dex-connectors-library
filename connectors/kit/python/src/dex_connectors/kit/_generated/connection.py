# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, ADD_SUBSCRIBER_TO_FORM_DEFINITION, ADD_SUBSCRIBER_TO_SEQUENCE_DEFINITION, CREATE_CUSTOM_FIELD_DEFINITION, CREATE_TAG_DEFINITION, DELETE_CUSTOM_FIELD_DEFINITION, GET_SUBSCRIBER_DEFINITION, LIST_CUSTOM_FIELDS_DEFINITION, LIST_FORMS_DEFINITION, LIST_FORM_SUBSCRIBERS_DEFINITION, LIST_SEQUENCES_DEFINITION, LIST_SEQUENCE_SUBSCRIBERS_DEFINITION, LIST_SUBSCRIBERS_DEFINITION, LIST_TAGS_DEFINITION, LIST_TAG_SUBSCRIBERS_DEFINITION, REMOVE_TAG_FROM_SUBSCRIBER_DEFINITION, TAG_SUBSCRIBER_DEFINITION, UPDATE_CUSTOM_FIELD_DEFINITION, UPSERT_SUBSCRIBER_DEFINITION
from ..models import AddSubscriberToFormInput, AddSubscriberToSequenceInput, CreateCustomFieldInput, CreateTagInput, CustomFieldDeletion, CustomFieldIDInput, CustomFieldMetadata, CustomFieldsPage, FormsPage, GetSubscriberInput, ListCustomFieldsInput, ListFormSubscribersInput, ListFormsInput, ListSequenceSubscribersInput, ListSequencesInput, ListSubscribersInput, ListTagSubscribersInput, ListTagsInput, SequencesPage, SubscriberMetadata, SubscribersPage, TagMetadata, TagRemoval, TagSubscriberInput, TagsPage, UpdateCustomFieldInput, UpsertSubscriberInput

class Connection:

    __slots__ = ('_list_subscribers', '_get_subscriber', '_upsert_subscriber', '_list_tags', '_create_tag', '_tag_subscriber', '_remove_tag_from_subscriber', '_list_custom_fields', '_create_custom_field', '_update_custom_field', '_delete_custom_field', '_list_forms', '_list_form_subscribers', '_add_subscriber_to_form', '_list_sequences', '_list_sequence_subscribers', '_add_subscriber_to_sequence', '_list_tag_subscribers', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_subscribers: Query[ListSubscribersInput, SubscribersPage],
        get_subscriber: Query[GetSubscriberInput, SubscriberMetadata],
        upsert_subscriber: Mutation[UpsertSubscriberInput, SubscriberMetadata],
        list_tags: Query[ListTagsInput, TagsPage],
        create_tag: Mutation[CreateTagInput, TagMetadata],
        tag_subscriber: Mutation[TagSubscriberInput, SubscriberMetadata],
        remove_tag_from_subscriber: Mutation[TagSubscriberInput, TagRemoval],
        list_custom_fields: Query[ListCustomFieldsInput, CustomFieldsPage],
        create_custom_field: Mutation[CreateCustomFieldInput, CustomFieldMetadata],
        update_custom_field: Mutation[UpdateCustomFieldInput, CustomFieldMetadata],
        delete_custom_field: Mutation[CustomFieldIDInput, CustomFieldDeletion],
        list_forms: Query[ListFormsInput, FormsPage],
        list_form_subscribers: Query[ListFormSubscribersInput, SubscribersPage],
        add_subscriber_to_form: Mutation[AddSubscriberToFormInput, SubscriberMetadata],
        list_sequences: Query[ListSequencesInput, SequencesPage],
        list_sequence_subscribers: Query[ListSequenceSubscribersInput, SubscribersPage],
        add_subscriber_to_sequence: Mutation[AddSubscriberToSequenceInput, SubscriberMetadata],
        list_tag_subscribers: Query[ListTagSubscribersInput, SubscribersPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_subscribers is None or get_subscriber is None or upsert_subscriber is None or list_tags is None or create_tag is None or tag_subscriber is None or remove_tag_from_subscriber is None or list_custom_fields is None or create_custom_field is None or update_custom_field is None or delete_custom_field is None or list_forms is None or list_form_subscribers is None or add_subscriber_to_form is None or list_sequences is None or list_sequence_subscribers is None or add_subscriber_to_sequence is None or list_tag_subscribers is None:
            raise ValueError("Kit connection provider and operations are required")
        if list_subscribers.definition().operation != LIST_SUBSCRIBERS_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        if get_subscriber.definition().operation != GET_SUBSCRIBER_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        if upsert_subscriber.definition().operation != UPSERT_SUBSCRIBER_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        if list_tags.definition().operation != LIST_TAGS_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        if create_tag.definition().operation != CREATE_TAG_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        if tag_subscriber.definition().operation != TAG_SUBSCRIBER_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        if remove_tag_from_subscriber.definition().operation != REMOVE_TAG_FROM_SUBSCRIBER_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        if list_custom_fields.definition().operation != LIST_CUSTOM_FIELDS_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        if create_custom_field.definition().operation != CREATE_CUSTOM_FIELD_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        if update_custom_field.definition().operation != UPDATE_CUSTOM_FIELD_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        if delete_custom_field.definition().operation != DELETE_CUSTOM_FIELD_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        if list_forms.definition().operation != LIST_FORMS_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        if list_form_subscribers.definition().operation != LIST_FORM_SUBSCRIBERS_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        if add_subscriber_to_form.definition().operation != ADD_SUBSCRIBER_TO_FORM_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        if list_sequences.definition().operation != LIST_SEQUENCES_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        if list_sequence_subscribers.definition().operation != LIST_SEQUENCE_SUBSCRIBERS_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        if add_subscriber_to_sequence.definition().operation != ADD_SUBSCRIBER_TO_SEQUENCE_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        if list_tag_subscribers.definition().operation != LIST_TAG_SUBSCRIBERS_DEFINITION.operation:
            raise ValueError("Kit connection operation identity differs")
        self.reference = reference
        self._list_subscribers = list_subscribers
        self._get_subscriber = get_subscriber
        self._upsert_subscriber = upsert_subscriber
        self._list_tags = list_tags
        self._create_tag = create_tag
        self._tag_subscriber = tag_subscriber
        self._remove_tag_from_subscriber = remove_tag_from_subscriber
        self._list_custom_fields = list_custom_fields
        self._create_custom_field = create_custom_field
        self._update_custom_field = update_custom_field
        self._delete_custom_field = delete_custom_field
        self._list_forms = list_forms
        self._list_form_subscribers = list_form_subscribers
        self._add_subscriber_to_form = add_subscriber_to_form
        self._list_sequences = list_sequences
        self._list_sequence_subscribers = list_sequence_subscribers
        self._add_subscriber_to_sequence = add_subscriber_to_sequence
        self._list_tag_subscribers = list_tag_subscribers
        self._client = client

    def list_subscribers(self) -> Query[ListSubscribersInput, SubscribersPage]:
        return self._list_subscribers

    def get_subscriber(self) -> Query[GetSubscriberInput, SubscriberMetadata]:
        return self._get_subscriber

    def upsert_subscriber(self) -> Mutation[UpsertSubscriberInput, SubscriberMetadata]:
        return self._upsert_subscriber

    def list_tags(self) -> Query[ListTagsInput, TagsPage]:
        return self._list_tags

    def create_tag(self) -> Mutation[CreateTagInput, TagMetadata]:
        return self._create_tag

    def tag_subscriber(self) -> Mutation[TagSubscriberInput, SubscriberMetadata]:
        return self._tag_subscriber

    def remove_tag_from_subscriber(self) -> Mutation[TagSubscriberInput, TagRemoval]:
        return self._remove_tag_from_subscriber

    def list_custom_fields(self) -> Query[ListCustomFieldsInput, CustomFieldsPage]:
        return self._list_custom_fields

    def create_custom_field(self) -> Mutation[CreateCustomFieldInput, CustomFieldMetadata]:
        return self._create_custom_field

    def update_custom_field(self) -> Mutation[UpdateCustomFieldInput, CustomFieldMetadata]:
        return self._update_custom_field

    def delete_custom_field(self) -> Mutation[CustomFieldIDInput, CustomFieldDeletion]:
        return self._delete_custom_field

    def list_forms(self) -> Query[ListFormsInput, FormsPage]:
        return self._list_forms

    def list_form_subscribers(self) -> Query[ListFormSubscribersInput, SubscribersPage]:
        return self._list_form_subscribers

    def add_subscriber_to_form(self) -> Mutation[AddSubscriberToFormInput, SubscriberMetadata]:
        return self._add_subscriber_to_form

    def list_sequences(self) -> Query[ListSequencesInput, SequencesPage]:
        return self._list_sequences

    def list_sequence_subscribers(self) -> Query[ListSequenceSubscribersInput, SubscribersPage]:
        return self._list_sequence_subscribers

    def add_subscriber_to_sequence(self) -> Mutation[AddSubscriberToSequenceInput, SubscriberMetadata]:
        return self._add_subscriber_to_sequence

    def list_tag_subscribers(self) -> Query[ListTagSubscribersInput, SubscribersPage]:
        return self._list_tag_subscribers

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "kit.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Kit connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.kit.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Kit client is required")
    return Connection(reference, client.list_subscribers(), client.get_subscriber(), client.upsert_subscriber(), client.list_tags(), client.create_tag(), client.tag_subscriber(), client.remove_tag_from_subscriber(), client.list_custom_fields(), client.create_custom_field(), client.update_custom_field(), client.delete_custom_field(), client.list_forms(), client.list_form_subscribers(), client.add_subscriber_to_form(), client.list_sequences(), client.list_sequence_subscribers(), client.add_subscriber_to_sequence(), client.list_tag_subscribers(), client)

setattr(new_connection, '__module__', 'dex_connectors.kit.connection')


def new_connection_with_operations(
    list_subscribers: Query[ListSubscribersInput, SubscribersPage],
    get_subscriber: Query[GetSubscriberInput, SubscriberMetadata],
    upsert_subscriber: Mutation[UpsertSubscriberInput, SubscriberMetadata],
    list_tags: Query[ListTagsInput, TagsPage],
    create_tag: Mutation[CreateTagInput, TagMetadata],
    tag_subscriber: Mutation[TagSubscriberInput, SubscriberMetadata],
    remove_tag_from_subscriber: Mutation[TagSubscriberInput, TagRemoval],
    list_custom_fields: Query[ListCustomFieldsInput, CustomFieldsPage],
    create_custom_field: Mutation[CreateCustomFieldInput, CustomFieldMetadata],
    update_custom_field: Mutation[UpdateCustomFieldInput, CustomFieldMetadata],
    delete_custom_field: Mutation[CustomFieldIDInput, CustomFieldDeletion],
    list_forms: Query[ListFormsInput, FormsPage],
    list_form_subscribers: Query[ListFormSubscribersInput, SubscribersPage],
    add_subscriber_to_form: Mutation[AddSubscriberToFormInput, SubscriberMetadata],
    list_sequences: Query[ListSequencesInput, SequencesPage],
    list_sequence_subscribers: Query[ListSequenceSubscribersInput, SubscribersPage],
    add_subscriber_to_sequence: Mutation[AddSubscriberToSequenceInput, SubscriberMetadata],
    list_tag_subscribers: Query[ListTagSubscribersInput, SubscribersPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_subscribers, get_subscriber, upsert_subscriber, list_tags, create_tag, tag_subscriber, remove_tag_from_subscriber, list_custom_fields, create_custom_field, update_custom_field, delete_custom_field, list_forms, list_form_subscribers, add_subscriber_to_form, list_sequences, list_sequence_subscribers, add_subscriber_to_sequence, list_tag_subscribers)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.kit.connection')


class CredentialMaterialError(ValueError):
    "Stored Kit credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Kit stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Kit stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Kit credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Kit credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Kit connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Kit project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Kit project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.kit.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Kit configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Kit configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Kit configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Kit configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
