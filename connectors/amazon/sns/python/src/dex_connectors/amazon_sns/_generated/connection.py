# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_TOPIC_DEFINITION, DELETE_TOPIC_DEFINITION, GET_SUBSCRIPTION_ATTRIBUTES_DEFINITION, GET_TOPIC_ATTRIBUTES_DEFINITION, LIST_SUBSCRIPTIONS_BY_TOPIC_DEFINITION, LIST_SUBSCRIPTIONS_DEFINITION, LIST_TOPICS_DEFINITION, PUBLISH_MESSAGE_DEFINITION, SET_SUBSCRIPTION_ATTRIBUTE_DEFINITION, SET_TOPIC_ATTRIBUTE_DEFINITION, SUBSCRIBE_ENDPOINT_DEFINITION, UNSUBSCRIBE_ENDPOINT_DEFINITION
from ..models import CreateTopicInput, ListSubscriptionsByTopicInput, ListSubscriptionsInput, ListTopicsInput, PublishMessageInput, PublishedMessage, SetSubscriptionAttributeInput, SetTopicAttributeInput, SubscribeEndpointInput, SubscriptionARNInput, SubscriptionAttributes, SubscriptionIdentity, SubscriptionPage, TopicARNInput, TopicAttributes, TopicIdentity, TopicPage

class Connection:

    __slots__ = ('_create_topic', '_delete_topic', '_set_topic_attribute', '_get_topic_attributes', '_publish_message', '_list_topics', '_subscribe_endpoint', '_list_subscriptions_by_topic', '_list_subscriptions', '_get_subscription_attributes', '_set_subscription_attribute', '_unsubscribe_endpoint', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        create_topic: Mutation[CreateTopicInput, TopicIdentity],
        delete_topic: Mutation[TopicARNInput, TopicIdentity],
        set_topic_attribute: Mutation[SetTopicAttributeInput, TopicIdentity],
        get_topic_attributes: Query[TopicARNInput, TopicAttributes],
        publish_message: Mutation[PublishMessageInput, PublishedMessage],
        list_topics: Query[ListTopicsInput, TopicPage],
        subscribe_endpoint: Mutation[SubscribeEndpointInput, SubscriptionIdentity],
        list_subscriptions_by_topic: Query[ListSubscriptionsByTopicInput, SubscriptionPage],
        list_subscriptions: Query[ListSubscriptionsInput, SubscriptionPage],
        get_subscription_attributes: Query[SubscriptionARNInput, SubscriptionAttributes],
        set_subscription_attribute: Mutation[SetSubscriptionAttributeInput, SubscriptionIdentity],
        unsubscribe_endpoint: Mutation[SubscriptionARNInput, SubscriptionIdentity],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or create_topic is None or delete_topic is None or set_topic_attribute is None or get_topic_attributes is None or publish_message is None or list_topics is None or subscribe_endpoint is None or list_subscriptions_by_topic is None or list_subscriptions is None or get_subscription_attributes is None or set_subscription_attribute is None or unsubscribe_endpoint is None:
            raise ValueError("Amazon SNS connection provider and operations are required")
        if create_topic.definition().operation != CREATE_TOPIC_DEFINITION.operation:
            raise ValueError("Amazon SNS connection operation identity differs")
        if delete_topic.definition().operation != DELETE_TOPIC_DEFINITION.operation:
            raise ValueError("Amazon SNS connection operation identity differs")
        if set_topic_attribute.definition().operation != SET_TOPIC_ATTRIBUTE_DEFINITION.operation:
            raise ValueError("Amazon SNS connection operation identity differs")
        if get_topic_attributes.definition().operation != GET_TOPIC_ATTRIBUTES_DEFINITION.operation:
            raise ValueError("Amazon SNS connection operation identity differs")
        if publish_message.definition().operation != PUBLISH_MESSAGE_DEFINITION.operation:
            raise ValueError("Amazon SNS connection operation identity differs")
        if list_topics.definition().operation != LIST_TOPICS_DEFINITION.operation:
            raise ValueError("Amazon SNS connection operation identity differs")
        if subscribe_endpoint.definition().operation != SUBSCRIBE_ENDPOINT_DEFINITION.operation:
            raise ValueError("Amazon SNS connection operation identity differs")
        if list_subscriptions_by_topic.definition().operation != LIST_SUBSCRIPTIONS_BY_TOPIC_DEFINITION.operation:
            raise ValueError("Amazon SNS connection operation identity differs")
        if list_subscriptions.definition().operation != LIST_SUBSCRIPTIONS_DEFINITION.operation:
            raise ValueError("Amazon SNS connection operation identity differs")
        if get_subscription_attributes.definition().operation != GET_SUBSCRIPTION_ATTRIBUTES_DEFINITION.operation:
            raise ValueError("Amazon SNS connection operation identity differs")
        if set_subscription_attribute.definition().operation != SET_SUBSCRIPTION_ATTRIBUTE_DEFINITION.operation:
            raise ValueError("Amazon SNS connection operation identity differs")
        if unsubscribe_endpoint.definition().operation != UNSUBSCRIBE_ENDPOINT_DEFINITION.operation:
            raise ValueError("Amazon SNS connection operation identity differs")
        self.reference = reference
        self._create_topic = create_topic
        self._delete_topic = delete_topic
        self._set_topic_attribute = set_topic_attribute
        self._get_topic_attributes = get_topic_attributes
        self._publish_message = publish_message
        self._list_topics = list_topics
        self._subscribe_endpoint = subscribe_endpoint
        self._list_subscriptions_by_topic = list_subscriptions_by_topic
        self._list_subscriptions = list_subscriptions
        self._get_subscription_attributes = get_subscription_attributes
        self._set_subscription_attribute = set_subscription_attribute
        self._unsubscribe_endpoint = unsubscribe_endpoint
        self._client = client

    def create_topic(self) -> Mutation[CreateTopicInput, TopicIdentity]:
        return self._create_topic

    def delete_topic(self) -> Mutation[TopicARNInput, TopicIdentity]:
        return self._delete_topic

    def set_topic_attribute(self) -> Mutation[SetTopicAttributeInput, TopicIdentity]:
        return self._set_topic_attribute

    def get_topic_attributes(self) -> Query[TopicARNInput, TopicAttributes]:
        return self._get_topic_attributes

    def publish_message(self) -> Mutation[PublishMessageInput, PublishedMessage]:
        return self._publish_message

    def list_topics(self) -> Query[ListTopicsInput, TopicPage]:
        return self._list_topics

    def subscribe_endpoint(self) -> Mutation[SubscribeEndpointInput, SubscriptionIdentity]:
        return self._subscribe_endpoint

    def list_subscriptions_by_topic(self) -> Query[ListSubscriptionsByTopicInput, SubscriptionPage]:
        return self._list_subscriptions_by_topic

    def list_subscriptions(self) -> Query[ListSubscriptionsInput, SubscriptionPage]:
        return self._list_subscriptions

    def get_subscription_attributes(self) -> Query[SubscriptionARNInput, SubscriptionAttributes]:
        return self._get_subscription_attributes

    def set_subscription_attribute(self) -> Mutation[SetSubscriptionAttributeInput, SubscriptionIdentity]:
        return self._set_subscription_attribute

    def unsubscribe_endpoint(self) -> Mutation[SubscriptionARNInput, SubscriptionIdentity]:
        return self._unsubscribe_endpoint

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "amazon_sns.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Amazon SNS connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.amazon_sns.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Amazon SNS client is required")
    return Connection(reference, client.create_topic(), client.delete_topic(), client.set_topic_attribute(), client.get_topic_attributes(), client.publish_message(), client.list_topics(), client.subscribe_endpoint(), client.list_subscriptions_by_topic(), client.list_subscriptions(), client.get_subscription_attributes(), client.set_subscription_attribute(), client.unsubscribe_endpoint(), client)

setattr(new_connection, '__module__', 'dex_connectors.amazon_sns.connection')


def new_connection_with_operations(
    create_topic: Mutation[CreateTopicInput, TopicIdentity],
    delete_topic: Mutation[TopicARNInput, TopicIdentity],
    set_topic_attribute: Mutation[SetTopicAttributeInput, TopicIdentity],
    get_topic_attributes: Query[TopicARNInput, TopicAttributes],
    publish_message: Mutation[PublishMessageInput, PublishedMessage],
    list_topics: Query[ListTopicsInput, TopicPage],
    subscribe_endpoint: Mutation[SubscribeEndpointInput, SubscriptionIdentity],
    list_subscriptions_by_topic: Query[ListSubscriptionsByTopicInput, SubscriptionPage],
    list_subscriptions: Query[ListSubscriptionsInput, SubscriptionPage],
    get_subscription_attributes: Query[SubscriptionARNInput, SubscriptionAttributes],
    set_subscription_attribute: Mutation[SetSubscriptionAttributeInput, SubscriptionIdentity],
    unsubscribe_endpoint: Mutation[SubscriptionARNInput, SubscriptionIdentity],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, create_topic, delete_topic, set_topic_attribute, get_topic_attributes, publish_message, list_topics, subscribe_endpoint, list_subscriptions_by_topic, list_subscriptions, get_subscription_attributes, set_subscription_attribute, unsubscribe_endpoint)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.amazon_sns.connection')


class CredentialMaterialError(ValueError):
    "Stored Amazon SNS credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Amazon SNS stored credential does not match the connector credential fields")
        if set(material) - set(('access_key_id', 'secret_access_key', 'session_token')):
            raise CredentialMaterialError("Amazon SNS stored credential does not match the connector credential fields")
        access_key_id = material.get("access_key_id")
        if access_key_id is not None and not (isinstance(access_key_id, str)):
            raise CredentialMaterialError("Amazon SNS credential access_key_id has an invalid type")
        secret_access_key = material.get("secret_access_key")
        if secret_access_key is not None and not (isinstance(secret_access_key, str)):
            raise CredentialMaterialError("Amazon SNS credential secret_access_key has an invalid type")
        session_token = material.get("session_token")
        if session_token is not None and not (isinstance(session_token, str)):
            raise CredentialMaterialError("Amazon SNS credential session_token has an invalid type")
        if not access_key_id:
            raise CredentialMaterialError("Amazon SNS credential access_key_id is required")
        if not secret_access_key:
            raise CredentialMaterialError("Amazon SNS credential secret_access_key is required")
        return Credentials(SecretString(access_key_id), SecretString(secret_access_key), SecretString(session_token or ''))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Amazon SNS connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Amazon SNS project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Amazon SNS project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.amazon_sns.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"region", "endpoint", "timeout", "maxResponseBytes"}:
        raise ValueError("Amazon SNS configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "region" in value and value["region"] != '':
        region = value["region"]
        if not (isinstance(region, str)):
            raise ValueError("Amazon SNS configuration region has an invalid type")
        config_arguments['region'] = region
    if "endpoint" in value and value["endpoint"] != '':
        endpoint = value["endpoint"]
        if not (isinstance(endpoint, str)):
            raise ValueError("Amazon SNS configuration endpoint has an invalid type")
        config_arguments['endpoint'] = endpoint
    else:
        config_arguments['endpoint'] = ''
    if "timeout" in value and value["timeout"] != '':
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Amazon SNS configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value and value["maxResponseBytes"] != '':
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Amazon SNS configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
