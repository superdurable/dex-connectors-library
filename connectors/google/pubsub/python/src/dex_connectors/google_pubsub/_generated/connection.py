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
from .definitions import CONNECTOR_ID, ACKNOWLEDGE_MESSAGES_DEFINITION, CREATE_SUBSCRIPTION_DEFINITION, CREATE_TOPIC_DEFINITION, DELETE_SUBSCRIPTION_DEFINITION, DELETE_TOPIC_DEFINITION, GET_SUBSCRIPTION_DEFINITION, GET_TOPIC_DEFINITION, LIST_SUBSCRIPTIONS_DEFINITION, LIST_TOPICS_DEFINITION, PUBLISH_MESSAGE_DEFINITION, PULL_MESSAGES_DEFINITION, UPDATE_SUBSCRIPTION_LABELS_DEFINITION, UPDATE_TOPIC_LABELS_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import AcknowledgeMessagesInput, AcknowledgedMessages, CreateSubscriptionInput, CreateTopicInput, DeleteSubscriptionInput, DeleteTopicInput, DeletedSubscription, DeletedTopic, GetSubscriptionInput, GetTopicInput, ListSubscriptionsInput, ListTopicsInput, PublishMessageInput, PublishedMessage, PullMessagesInput, PulledMessages, Subscription, SubscriptionsPage, Topic, TopicsPage, UpdateSubscriptionLabelsInput, UpdateTopicLabelsInput

class Connection:

    __slots__ = ('_publish_message', '_pull_messages', '_acknowledge_messages', '_list_subscriptions', '_get_subscription', '_create_subscription', '_update_subscription_labels', '_delete_subscription', '_get_topic', '_create_topic', '_update_topic_labels', '_delete_topic', '_list_topics', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        publish_message: Mutation[PublishMessageInput, PublishedMessage],
        pull_messages: Query[PullMessagesInput, PulledMessages],
        acknowledge_messages: Mutation[AcknowledgeMessagesInput, AcknowledgedMessages],
        list_subscriptions: Query[ListSubscriptionsInput, SubscriptionsPage],
        get_subscription: Query[GetSubscriptionInput, Subscription],
        create_subscription: Mutation[CreateSubscriptionInput, Subscription],
        update_subscription_labels: Mutation[UpdateSubscriptionLabelsInput, Subscription],
        delete_subscription: Mutation[DeleteSubscriptionInput, DeletedSubscription],
        get_topic: Query[GetTopicInput, Topic],
        create_topic: Mutation[CreateTopicInput, Topic],
        update_topic_labels: Mutation[UpdateTopicLabelsInput, Topic],
        delete_topic: Mutation[DeleteTopicInput, DeletedTopic],
        list_topics: Query[ListTopicsInput, TopicsPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or publish_message is None or pull_messages is None or acknowledge_messages is None or list_subscriptions is None or get_subscription is None or create_subscription is None or update_subscription_labels is None or delete_subscription is None or get_topic is None or create_topic is None or update_topic_labels is None or delete_topic is None or list_topics is None:
            raise ValueError("Google Cloud Pub/Sub connection provider and operations are required")
        if publish_message.definition().operation != PUBLISH_MESSAGE_DEFINITION.operation:
            raise ValueError("Google Cloud Pub/Sub connection operation identity differs")
        if pull_messages.definition().operation != PULL_MESSAGES_DEFINITION.operation:
            raise ValueError("Google Cloud Pub/Sub connection operation identity differs")
        if acknowledge_messages.definition().operation != ACKNOWLEDGE_MESSAGES_DEFINITION.operation:
            raise ValueError("Google Cloud Pub/Sub connection operation identity differs")
        if list_subscriptions.definition().operation != LIST_SUBSCRIPTIONS_DEFINITION.operation:
            raise ValueError("Google Cloud Pub/Sub connection operation identity differs")
        if get_subscription.definition().operation != GET_SUBSCRIPTION_DEFINITION.operation:
            raise ValueError("Google Cloud Pub/Sub connection operation identity differs")
        if create_subscription.definition().operation != CREATE_SUBSCRIPTION_DEFINITION.operation:
            raise ValueError("Google Cloud Pub/Sub connection operation identity differs")
        if update_subscription_labels.definition().operation != UPDATE_SUBSCRIPTION_LABELS_DEFINITION.operation:
            raise ValueError("Google Cloud Pub/Sub connection operation identity differs")
        if delete_subscription.definition().operation != DELETE_SUBSCRIPTION_DEFINITION.operation:
            raise ValueError("Google Cloud Pub/Sub connection operation identity differs")
        if get_topic.definition().operation != GET_TOPIC_DEFINITION.operation:
            raise ValueError("Google Cloud Pub/Sub connection operation identity differs")
        if create_topic.definition().operation != CREATE_TOPIC_DEFINITION.operation:
            raise ValueError("Google Cloud Pub/Sub connection operation identity differs")
        if update_topic_labels.definition().operation != UPDATE_TOPIC_LABELS_DEFINITION.operation:
            raise ValueError("Google Cloud Pub/Sub connection operation identity differs")
        if delete_topic.definition().operation != DELETE_TOPIC_DEFINITION.operation:
            raise ValueError("Google Cloud Pub/Sub connection operation identity differs")
        if list_topics.definition().operation != LIST_TOPICS_DEFINITION.operation:
            raise ValueError("Google Cloud Pub/Sub connection operation identity differs")
        self.reference = reference
        self._publish_message = publish_message
        self._pull_messages = pull_messages
        self._acknowledge_messages = acknowledge_messages
        self._list_subscriptions = list_subscriptions
        self._get_subscription = get_subscription
        self._create_subscription = create_subscription
        self._update_subscription_labels = update_subscription_labels
        self._delete_subscription = delete_subscription
        self._get_topic = get_topic
        self._create_topic = create_topic
        self._update_topic_labels = update_topic_labels
        self._delete_topic = delete_topic
        self._list_topics = list_topics
        self._client = client

    def publish_message(self) -> Mutation[PublishMessageInput, PublishedMessage]:
        return self._publish_message

    def pull_messages(self) -> Query[PullMessagesInput, PulledMessages]:
        return self._pull_messages

    def acknowledge_messages(self) -> Mutation[AcknowledgeMessagesInput, AcknowledgedMessages]:
        return self._acknowledge_messages

    def list_subscriptions(self) -> Query[ListSubscriptionsInput, SubscriptionsPage]:
        return self._list_subscriptions

    def get_subscription(self) -> Query[GetSubscriptionInput, Subscription]:
        return self._get_subscription

    def create_subscription(self) -> Mutation[CreateSubscriptionInput, Subscription]:
        return self._create_subscription

    def update_subscription_labels(self) -> Mutation[UpdateSubscriptionLabelsInput, Subscription]:
        return self._update_subscription_labels

    def delete_subscription(self) -> Mutation[DeleteSubscriptionInput, DeletedSubscription]:
        return self._delete_subscription

    def get_topic(self) -> Query[GetTopicInput, Topic]:
        return self._get_topic

    def create_topic(self) -> Mutation[CreateTopicInput, Topic]:
        return self._create_topic

    def update_topic_labels(self) -> Mutation[UpdateTopicLabelsInput, Topic]:
        return self._update_topic_labels

    def delete_topic(self) -> Mutation[DeleteTopicInput, DeletedTopic]:
        return self._delete_topic

    def list_topics(self) -> Query[ListTopicsInput, TopicsPage]:
        return self._list_topics

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "google_pubsub.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Google Cloud Pub/Sub connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.google_pubsub.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Google Cloud Pub/Sub client is required")
    return Connection(reference, client.publish_message(), client.pull_messages(), client.acknowledge_messages(), client.list_subscriptions(), client.get_subscription(), client.create_subscription(), client.update_subscription_labels(), client.delete_subscription(), client.get_topic(), client.create_topic(), client.update_topic_labels(), client.delete_topic(), client.list_topics(), client)

setattr(new_connection, '__module__', 'dex_connectors.google_pubsub.connection')


def new_connection_with_operations(
    publish_message: Mutation[PublishMessageInput, PublishedMessage],
    pull_messages: Query[PullMessagesInput, PulledMessages],
    acknowledge_messages: Mutation[AcknowledgeMessagesInput, AcknowledgedMessages],
    list_subscriptions: Query[ListSubscriptionsInput, SubscriptionsPage],
    get_subscription: Query[GetSubscriptionInput, Subscription],
    create_subscription: Mutation[CreateSubscriptionInput, Subscription],
    update_subscription_labels: Mutation[UpdateSubscriptionLabelsInput, Subscription],
    delete_subscription: Mutation[DeleteSubscriptionInput, DeletedSubscription],
    get_topic: Query[GetTopicInput, Topic],
    create_topic: Mutation[CreateTopicInput, Topic],
    update_topic_labels: Mutation[UpdateTopicLabelsInput, Topic],
    delete_topic: Mutation[DeleteTopicInput, DeletedTopic],
    list_topics: Query[ListTopicsInput, TopicsPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, publish_message, pull_messages, acknowledge_messages, list_subscriptions, get_subscription, create_subscription, update_subscription_labels, delete_subscription, get_topic, create_topic, update_topic_labels, delete_topic, list_topics)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.google_pubsub.connection')


class CredentialMaterialError(ValueError):
    "Stored Google Cloud Pub/Sub credential material fails the connector credential checks, so no retry can succeed."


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
        raise CredentialMaterialError("Google Cloud Pub/Sub stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("Google Cloud Pub/Sub stored credential does not match the connector credential fields")
    is_shared = shared
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("Google Cloud Pub/Sub credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("Google Cloud Pub/Sub credential oauth_client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Google Cloud Pub/Sub credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("Google Cloud Pub/Sub credential refresh_token has an invalid type")
    if not oauth_client_id:
        raise CredentialMaterialError("Google Cloud Pub/Sub credential oauth_client_id is required")
    if not oauth_client_secret and not is_shared:
        raise CredentialMaterialError("Google Cloud Pub/Sub credential oauth_client_secret is required")
    if not access_token:
        raise CredentialMaterialError("Google Cloud Pub/Sub credential access_token is required")
    if not refresh_token and not is_shared:
        raise CredentialMaterialError("Google Cloud Pub/Sub credential refresh_token is required")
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
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Google Cloud Pub/Sub", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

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
        raise ValueError("Google Cloud Pub/Sub connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Google Cloud Pub/Sub project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Google Cloud Pub/Sub project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.google_pubsub.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Google Cloud Pub/Sub configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Google Cloud Pub/Sub configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Google Cloud Pub/Sub configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Google Cloud Pub/Sub configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
