# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, ACTIVATE_CAMPAIGN_DEFINITION, DELETE_SUBSCRIBER_DEFINITION, GET_CAMPAIGN_DEFINITION, GET_SUBSCRIBER_DEFINITION, LIST_ACCOUNTS_DEFINITION, LIST_CAMPAIGNS_DEFINITION, LIST_CAMPAIGN_SUBSCRIBERS_DEFINITION, LIST_SUBSCRIBERS_DEFINITION, LIST_SUBSCRIBER_CAMPAIGN_SUBSCRIPTIONS_DEFINITION, PAUSE_CAMPAIGN_DEFINITION, REMOVE_SUBSCRIBER_FROM_CAMPAIGN_DEFINITION, SUBSCRIBE_TO_CAMPAIGN_DEFINITION, UNSUBSCRIBE_SUBSCRIBER_FROM_ALL_DEFINITION, UPSERT_SUBSCRIBER_DEFINITION
from ..models import AccountsList, CampaignIdentityInput, CampaignMetadata, CampaignState, CampaignSubscriptionsPage, CampaignsPage, DeleteSubscriberInput, DeletedSubscriber, GetSubscriberInput, ListAccountsInput, ListCampaignSubscribersInput, ListCampaignsInput, ListSubscribersInput, SubscribeToCampaignInput, SubscriberCampaignIdentityInput, SubscriberIdentityInput, SubscriberMetadata, SubscribersPage, UpsertSubscriberInput

class Connection:

    __slots__ = ('_list_campaigns', '_get_campaign', '_activate_campaign', '_pause_campaign', '_list_campaign_subscribers', '_list_subscriber_campaign_subscriptions', '_subscribe_to_campaign', '_remove_subscriber_from_campaign', '_unsubscribe_subscriber_from_all', '_list_accounts', '_get_subscriber', '_list_subscribers', '_upsert_subscriber', '_delete_subscriber', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_campaigns: Query[ListCampaignsInput, CampaignsPage],
        get_campaign: Query[CampaignIdentityInput, CampaignMetadata],
        activate_campaign: Mutation[CampaignIdentityInput, CampaignState],
        pause_campaign: Mutation[CampaignIdentityInput, CampaignState],
        list_campaign_subscribers: Query[ListCampaignSubscribersInput, SubscribersPage],
        list_subscriber_campaign_subscriptions: Query[SubscriberIdentityInput, CampaignSubscriptionsPage],
        subscribe_to_campaign: Mutation[SubscribeToCampaignInput, SubscriberMetadata],
        remove_subscriber_from_campaign: Mutation[SubscriberCampaignIdentityInput, SubscriberMetadata],
        unsubscribe_subscriber_from_all: Mutation[SubscriberIdentityInput, SubscriberMetadata],
        list_accounts: Query[ListAccountsInput, AccountsList],
        get_subscriber: Query[GetSubscriberInput, SubscriberMetadata],
        list_subscribers: Query[ListSubscribersInput, SubscribersPage],
        upsert_subscriber: Mutation[UpsertSubscriberInput, SubscriberMetadata],
        delete_subscriber: Mutation[DeleteSubscriberInput, DeletedSubscriber],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_campaigns is None or get_campaign is None or activate_campaign is None or pause_campaign is None or list_campaign_subscribers is None or list_subscriber_campaign_subscriptions is None or subscribe_to_campaign is None or remove_subscriber_from_campaign is None or unsubscribe_subscriber_from_all is None or list_accounts is None or get_subscriber is None or list_subscribers is None or upsert_subscriber is None or delete_subscriber is None:
            raise ValueError("Drip connection provider and operations are required")
        if list_campaigns.definition().operation != LIST_CAMPAIGNS_DEFINITION.operation:
            raise ValueError("Drip connection operation identity differs")
        if get_campaign.definition().operation != GET_CAMPAIGN_DEFINITION.operation:
            raise ValueError("Drip connection operation identity differs")
        if activate_campaign.definition().operation != ACTIVATE_CAMPAIGN_DEFINITION.operation:
            raise ValueError("Drip connection operation identity differs")
        if pause_campaign.definition().operation != PAUSE_CAMPAIGN_DEFINITION.operation:
            raise ValueError("Drip connection operation identity differs")
        if list_campaign_subscribers.definition().operation != LIST_CAMPAIGN_SUBSCRIBERS_DEFINITION.operation:
            raise ValueError("Drip connection operation identity differs")
        if list_subscriber_campaign_subscriptions.definition().operation != LIST_SUBSCRIBER_CAMPAIGN_SUBSCRIPTIONS_DEFINITION.operation:
            raise ValueError("Drip connection operation identity differs")
        if subscribe_to_campaign.definition().operation != SUBSCRIBE_TO_CAMPAIGN_DEFINITION.operation:
            raise ValueError("Drip connection operation identity differs")
        if remove_subscriber_from_campaign.definition().operation != REMOVE_SUBSCRIBER_FROM_CAMPAIGN_DEFINITION.operation:
            raise ValueError("Drip connection operation identity differs")
        if unsubscribe_subscriber_from_all.definition().operation != UNSUBSCRIBE_SUBSCRIBER_FROM_ALL_DEFINITION.operation:
            raise ValueError("Drip connection operation identity differs")
        if list_accounts.definition().operation != LIST_ACCOUNTS_DEFINITION.operation:
            raise ValueError("Drip connection operation identity differs")
        if get_subscriber.definition().operation != GET_SUBSCRIBER_DEFINITION.operation:
            raise ValueError("Drip connection operation identity differs")
        if list_subscribers.definition().operation != LIST_SUBSCRIBERS_DEFINITION.operation:
            raise ValueError("Drip connection operation identity differs")
        if upsert_subscriber.definition().operation != UPSERT_SUBSCRIBER_DEFINITION.operation:
            raise ValueError("Drip connection operation identity differs")
        if delete_subscriber.definition().operation != DELETE_SUBSCRIBER_DEFINITION.operation:
            raise ValueError("Drip connection operation identity differs")
        self.reference = reference
        self._list_campaigns = list_campaigns
        self._get_campaign = get_campaign
        self._activate_campaign = activate_campaign
        self._pause_campaign = pause_campaign
        self._list_campaign_subscribers = list_campaign_subscribers
        self._list_subscriber_campaign_subscriptions = list_subscriber_campaign_subscriptions
        self._subscribe_to_campaign = subscribe_to_campaign
        self._remove_subscriber_from_campaign = remove_subscriber_from_campaign
        self._unsubscribe_subscriber_from_all = unsubscribe_subscriber_from_all
        self._list_accounts = list_accounts
        self._get_subscriber = get_subscriber
        self._list_subscribers = list_subscribers
        self._upsert_subscriber = upsert_subscriber
        self._delete_subscriber = delete_subscriber
        self._client = client

    def list_campaigns(self) -> Query[ListCampaignsInput, CampaignsPage]:
        return self._list_campaigns

    def get_campaign(self) -> Query[CampaignIdentityInput, CampaignMetadata]:
        return self._get_campaign

    def activate_campaign(self) -> Mutation[CampaignIdentityInput, CampaignState]:
        return self._activate_campaign

    def pause_campaign(self) -> Mutation[CampaignIdentityInput, CampaignState]:
        return self._pause_campaign

    def list_campaign_subscribers(self) -> Query[ListCampaignSubscribersInput, SubscribersPage]:
        return self._list_campaign_subscribers

    def list_subscriber_campaign_subscriptions(self) -> Query[SubscriberIdentityInput, CampaignSubscriptionsPage]:
        return self._list_subscriber_campaign_subscriptions

    def subscribe_to_campaign(self) -> Mutation[SubscribeToCampaignInput, SubscriberMetadata]:
        return self._subscribe_to_campaign

    def remove_subscriber_from_campaign(self) -> Mutation[SubscriberCampaignIdentityInput, SubscriberMetadata]:
        return self._remove_subscriber_from_campaign

    def unsubscribe_subscriber_from_all(self) -> Mutation[SubscriberIdentityInput, SubscriberMetadata]:
        return self._unsubscribe_subscriber_from_all

    def list_accounts(self) -> Query[ListAccountsInput, AccountsList]:
        return self._list_accounts

    def get_subscriber(self) -> Query[GetSubscriberInput, SubscriberMetadata]:
        return self._get_subscriber

    def list_subscribers(self) -> Query[ListSubscribersInput, SubscribersPage]:
        return self._list_subscribers

    def upsert_subscriber(self) -> Mutation[UpsertSubscriberInput, SubscriberMetadata]:
        return self._upsert_subscriber

    def delete_subscriber(self) -> Mutation[DeleteSubscriberInput, DeletedSubscriber]:
        return self._delete_subscriber

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "drip.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Drip connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.drip.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Drip client is required")
    return Connection(reference, client.list_campaigns(), client.get_campaign(), client.activate_campaign(), client.pause_campaign(), client.list_campaign_subscribers(), client.list_subscriber_campaign_subscriptions(), client.subscribe_to_campaign(), client.remove_subscriber_from_campaign(), client.unsubscribe_subscriber_from_all(), client.list_accounts(), client.get_subscriber(), client.list_subscribers(), client.upsert_subscriber(), client.delete_subscriber(), client)

setattr(new_connection, '__module__', 'dex_connectors.drip.connection')


def new_connection_with_operations(
    list_campaigns: Query[ListCampaignsInput, CampaignsPage],
    get_campaign: Query[CampaignIdentityInput, CampaignMetadata],
    activate_campaign: Mutation[CampaignIdentityInput, CampaignState],
    pause_campaign: Mutation[CampaignIdentityInput, CampaignState],
    list_campaign_subscribers: Query[ListCampaignSubscribersInput, SubscribersPage],
    list_subscriber_campaign_subscriptions: Query[SubscriberIdentityInput, CampaignSubscriptionsPage],
    subscribe_to_campaign: Mutation[SubscribeToCampaignInput, SubscriberMetadata],
    remove_subscriber_from_campaign: Mutation[SubscriberCampaignIdentityInput, SubscriberMetadata],
    unsubscribe_subscriber_from_all: Mutation[SubscriberIdentityInput, SubscriberMetadata],
    list_accounts: Query[ListAccountsInput, AccountsList],
    get_subscriber: Query[GetSubscriberInput, SubscriberMetadata],
    list_subscribers: Query[ListSubscribersInput, SubscribersPage],
    upsert_subscriber: Mutation[UpsertSubscriberInput, SubscriberMetadata],
    delete_subscriber: Mutation[DeleteSubscriberInput, DeletedSubscriber],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_campaigns, get_campaign, activate_campaign, pause_campaign, list_campaign_subscribers, list_subscriber_campaign_subscriptions, subscribe_to_campaign, remove_subscriber_from_campaign, unsubscribe_subscriber_from_all, list_accounts, get_subscriber, list_subscribers, upsert_subscriber, delete_subscriber)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.drip.connection')


class CredentialMaterialError(ValueError):
    "Stored Drip credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Drip stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Drip stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Drip credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Drip credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Drip connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Drip project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Drip project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.drip.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Drip configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Drip configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Drip configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Drip configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
