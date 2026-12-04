# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_DRAFT_CAMPAIGN_DEFINITION, CREATE_LIST_DEFINITION, CREATE_SEGMENT_DEFINITION, DELETE_CAMPAIGN_DEFINITION, DELETE_LIST_DEFINITION, DELETE_SEGMENT_DEFINITION, DELETE_SUBSCRIBER_DEFINITION, GET_CAMPAIGN_SUMMARY_DEFINITION, GET_LIST_DEFINITION, GET_SEGMENT_DEFINITION, GET_SUBSCRIBER_DEFINITION, LIST_CAMPAIGNS_DEFINITION, LIST_CLIENTS_DEFINITION, LIST_SEGMENTS_DEFINITION, LIST_SUBSCRIBERS_DEFINITION, LIST_SUBSCRIBER_LISTS_DEFINITION, SEND_CAMPAIGN_DEFINITION, SEND_CAMPAIGN_PREVIEW_DEFINITION, UNSCHEDULE_CAMPAIGN_DEFINITION, UNSUBSCRIBE_SUBSCRIBER_DEFINITION, UPDATE_LIST_DEFINITION, UPDATE_SEGMENT_DEFINITION, UPDATE_SUBSCRIBER_DEFINITION, UPSERT_SUBSCRIBER_DEFINITION
from ..models import CampaignIdentity, CampaignSummary, CampaignsPage, ClientsList, CreateDraftCampaignInput, CreateListInput, CreateSegmentInput, DeleteCampaignInput, DeleteListInput, DeleteSegmentInput, DeleteSubscriberInput, GetCampaignSummaryInput, GetListInput, GetSegmentInput, GetSubscriberInput, ListCampaignsInput, ListClientsInput, ListIdentity, ListProfile, ListSegmentsInput, ListSubscriberListsInput, ListSubscribersInput, SegmentIdentity, SegmentProfile, SegmentsList, SendCampaignInput, SendCampaignPreviewInput, SubscriberIdentity, SubscriberLists, SubscriberProfile, SubscribersPage, UnscheduleCampaignInput, UnsubscribeSubscriberInput, UpdateListInput, UpdateSegmentInput, UpdateSubscriberInput, UpsertSubscriberInput

class Connection:

    __slots__ = ('_list_campaigns', '_get_campaign_summary', '_create_draft_campaign', '_send_campaign', '_send_campaign_preview', '_unschedule_campaign', '_delete_campaign', '_list_segments', '_get_segment', '_create_segment', '_update_segment', '_delete_segment', '_get_list', '_create_list', '_update_list', '_delete_list', '_list_subscribers', '_list_subscriber_lists', '_get_subscriber', '_upsert_subscriber', '_update_subscriber', '_delete_subscriber', '_unsubscribe_subscriber', '_list_clients', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_campaigns: Query[ListCampaignsInput, CampaignsPage],
        get_campaign_summary: Query[GetCampaignSummaryInput, CampaignSummary],
        create_draft_campaign: Mutation[CreateDraftCampaignInput, CampaignIdentity],
        send_campaign: Mutation[SendCampaignInput, CampaignIdentity],
        send_campaign_preview: Mutation[SendCampaignPreviewInput, CampaignIdentity],
        unschedule_campaign: Mutation[UnscheduleCampaignInput, CampaignIdentity],
        delete_campaign: Mutation[DeleteCampaignInput, CampaignIdentity],
        list_segments: Query[ListSegmentsInput, SegmentsList],
        get_segment: Query[GetSegmentInput, SegmentProfile],
        create_segment: Mutation[CreateSegmentInput, SegmentIdentity],
        update_segment: Mutation[UpdateSegmentInput, SegmentIdentity],
        delete_segment: Mutation[DeleteSegmentInput, SegmentIdentity],
        get_list: Query[GetListInput, ListProfile],
        create_list: Mutation[CreateListInput, ListIdentity],
        update_list: Mutation[UpdateListInput, ListIdentity],
        delete_list: Mutation[DeleteListInput, ListIdentity],
        list_subscribers: Query[ListSubscribersInput, SubscribersPage],
        list_subscriber_lists: Query[ListSubscriberListsInput, SubscriberLists],
        get_subscriber: Query[GetSubscriberInput, SubscriberProfile],
        upsert_subscriber: Mutation[UpsertSubscriberInput, SubscriberIdentity],
        update_subscriber: Mutation[UpdateSubscriberInput, SubscriberIdentity],
        delete_subscriber: Mutation[DeleteSubscriberInput, SubscriberIdentity],
        unsubscribe_subscriber: Mutation[UnsubscribeSubscriberInput, SubscriberIdentity],
        list_clients: Query[ListClientsInput, ClientsList],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_campaigns is None or get_campaign_summary is None or create_draft_campaign is None or send_campaign is None or send_campaign_preview is None or unschedule_campaign is None or delete_campaign is None or list_segments is None or get_segment is None or create_segment is None or update_segment is None or delete_segment is None or get_list is None or create_list is None or update_list is None or delete_list is None or list_subscribers is None or list_subscriber_lists is None or get_subscriber is None or upsert_subscriber is None or update_subscriber is None or delete_subscriber is None or unsubscribe_subscriber is None or list_clients is None:
            raise ValueError("Campaign Monitor connection provider and operations are required")
        if list_campaigns.definition().operation != LIST_CAMPAIGNS_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if get_campaign_summary.definition().operation != GET_CAMPAIGN_SUMMARY_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if create_draft_campaign.definition().operation != CREATE_DRAFT_CAMPAIGN_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if send_campaign.definition().operation != SEND_CAMPAIGN_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if send_campaign_preview.definition().operation != SEND_CAMPAIGN_PREVIEW_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if unschedule_campaign.definition().operation != UNSCHEDULE_CAMPAIGN_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if delete_campaign.definition().operation != DELETE_CAMPAIGN_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if list_segments.definition().operation != LIST_SEGMENTS_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if get_segment.definition().operation != GET_SEGMENT_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if create_segment.definition().operation != CREATE_SEGMENT_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if update_segment.definition().operation != UPDATE_SEGMENT_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if delete_segment.definition().operation != DELETE_SEGMENT_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if get_list.definition().operation != GET_LIST_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if create_list.definition().operation != CREATE_LIST_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if update_list.definition().operation != UPDATE_LIST_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if delete_list.definition().operation != DELETE_LIST_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if list_subscribers.definition().operation != LIST_SUBSCRIBERS_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if list_subscriber_lists.definition().operation != LIST_SUBSCRIBER_LISTS_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if get_subscriber.definition().operation != GET_SUBSCRIBER_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if upsert_subscriber.definition().operation != UPSERT_SUBSCRIBER_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if update_subscriber.definition().operation != UPDATE_SUBSCRIBER_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if delete_subscriber.definition().operation != DELETE_SUBSCRIBER_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if unsubscribe_subscriber.definition().operation != UNSUBSCRIBE_SUBSCRIBER_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        if list_clients.definition().operation != LIST_CLIENTS_DEFINITION.operation:
            raise ValueError("Campaign Monitor connection operation identity differs")
        self.reference = reference
        self._list_campaigns = list_campaigns
        self._get_campaign_summary = get_campaign_summary
        self._create_draft_campaign = create_draft_campaign
        self._send_campaign = send_campaign
        self._send_campaign_preview = send_campaign_preview
        self._unschedule_campaign = unschedule_campaign
        self._delete_campaign = delete_campaign
        self._list_segments = list_segments
        self._get_segment = get_segment
        self._create_segment = create_segment
        self._update_segment = update_segment
        self._delete_segment = delete_segment
        self._get_list = get_list
        self._create_list = create_list
        self._update_list = update_list
        self._delete_list = delete_list
        self._list_subscribers = list_subscribers
        self._list_subscriber_lists = list_subscriber_lists
        self._get_subscriber = get_subscriber
        self._upsert_subscriber = upsert_subscriber
        self._update_subscriber = update_subscriber
        self._delete_subscriber = delete_subscriber
        self._unsubscribe_subscriber = unsubscribe_subscriber
        self._list_clients = list_clients
        self._client = client

    def list_campaigns(self) -> Query[ListCampaignsInput, CampaignsPage]:
        return self._list_campaigns

    def get_campaign_summary(self) -> Query[GetCampaignSummaryInput, CampaignSummary]:
        return self._get_campaign_summary

    def create_draft_campaign(self) -> Mutation[CreateDraftCampaignInput, CampaignIdentity]:
        return self._create_draft_campaign

    def send_campaign(self) -> Mutation[SendCampaignInput, CampaignIdentity]:
        return self._send_campaign

    def send_campaign_preview(self) -> Mutation[SendCampaignPreviewInput, CampaignIdentity]:
        return self._send_campaign_preview

    def unschedule_campaign(self) -> Mutation[UnscheduleCampaignInput, CampaignIdentity]:
        return self._unschedule_campaign

    def delete_campaign(self) -> Mutation[DeleteCampaignInput, CampaignIdentity]:
        return self._delete_campaign

    def list_segments(self) -> Query[ListSegmentsInput, SegmentsList]:
        return self._list_segments

    def get_segment(self) -> Query[GetSegmentInput, SegmentProfile]:
        return self._get_segment

    def create_segment(self) -> Mutation[CreateSegmentInput, SegmentIdentity]:
        return self._create_segment

    def update_segment(self) -> Mutation[UpdateSegmentInput, SegmentIdentity]:
        return self._update_segment

    def delete_segment(self) -> Mutation[DeleteSegmentInput, SegmentIdentity]:
        return self._delete_segment

    def get_list(self) -> Query[GetListInput, ListProfile]:
        return self._get_list

    def create_list(self) -> Mutation[CreateListInput, ListIdentity]:
        return self._create_list

    def update_list(self) -> Mutation[UpdateListInput, ListIdentity]:
        return self._update_list

    def delete_list(self) -> Mutation[DeleteListInput, ListIdentity]:
        return self._delete_list

    def list_subscribers(self) -> Query[ListSubscribersInput, SubscribersPage]:
        return self._list_subscribers

    def list_subscriber_lists(self) -> Query[ListSubscriberListsInput, SubscriberLists]:
        return self._list_subscriber_lists

    def get_subscriber(self) -> Query[GetSubscriberInput, SubscriberProfile]:
        return self._get_subscriber

    def upsert_subscriber(self) -> Mutation[UpsertSubscriberInput, SubscriberIdentity]:
        return self._upsert_subscriber

    def update_subscriber(self) -> Mutation[UpdateSubscriberInput, SubscriberIdentity]:
        return self._update_subscriber

    def delete_subscriber(self) -> Mutation[DeleteSubscriberInput, SubscriberIdentity]:
        return self._delete_subscriber

    def unsubscribe_subscriber(self) -> Mutation[UnsubscribeSubscriberInput, SubscriberIdentity]:
        return self._unsubscribe_subscriber

    def list_clients(self) -> Query[ListClientsInput, ClientsList]:
        return self._list_clients

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "campaignmonitor.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Campaign Monitor connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.campaignmonitor.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Campaign Monitor client is required")
    return Connection(reference, client.list_campaigns(), client.get_campaign_summary(), client.create_draft_campaign(), client.send_campaign(), client.send_campaign_preview(), client.unschedule_campaign(), client.delete_campaign(), client.list_segments(), client.get_segment(), client.create_segment(), client.update_segment(), client.delete_segment(), client.get_list(), client.create_list(), client.update_list(), client.delete_list(), client.list_subscribers(), client.list_subscriber_lists(), client.get_subscriber(), client.upsert_subscriber(), client.update_subscriber(), client.delete_subscriber(), client.unsubscribe_subscriber(), client.list_clients(), client)

setattr(new_connection, '__module__', 'dex_connectors.campaignmonitor.connection')


def new_connection_with_operations(
    list_campaigns: Query[ListCampaignsInput, CampaignsPage],
    get_campaign_summary: Query[GetCampaignSummaryInput, CampaignSummary],
    create_draft_campaign: Mutation[CreateDraftCampaignInput, CampaignIdentity],
    send_campaign: Mutation[SendCampaignInput, CampaignIdentity],
    send_campaign_preview: Mutation[SendCampaignPreviewInput, CampaignIdentity],
    unschedule_campaign: Mutation[UnscheduleCampaignInput, CampaignIdentity],
    delete_campaign: Mutation[DeleteCampaignInput, CampaignIdentity],
    list_segments: Query[ListSegmentsInput, SegmentsList],
    get_segment: Query[GetSegmentInput, SegmentProfile],
    create_segment: Mutation[CreateSegmentInput, SegmentIdentity],
    update_segment: Mutation[UpdateSegmentInput, SegmentIdentity],
    delete_segment: Mutation[DeleteSegmentInput, SegmentIdentity],
    get_list: Query[GetListInput, ListProfile],
    create_list: Mutation[CreateListInput, ListIdentity],
    update_list: Mutation[UpdateListInput, ListIdentity],
    delete_list: Mutation[DeleteListInput, ListIdentity],
    list_subscribers: Query[ListSubscribersInput, SubscribersPage],
    list_subscriber_lists: Query[ListSubscriberListsInput, SubscriberLists],
    get_subscriber: Query[GetSubscriberInput, SubscriberProfile],
    upsert_subscriber: Mutation[UpsertSubscriberInput, SubscriberIdentity],
    update_subscriber: Mutation[UpdateSubscriberInput, SubscriberIdentity],
    delete_subscriber: Mutation[DeleteSubscriberInput, SubscriberIdentity],
    unsubscribe_subscriber: Mutation[UnsubscribeSubscriberInput, SubscriberIdentity],
    list_clients: Query[ListClientsInput, ClientsList],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_campaigns, get_campaign_summary, create_draft_campaign, send_campaign, send_campaign_preview, unschedule_campaign, delete_campaign, list_segments, get_segment, create_segment, update_segment, delete_segment, get_list, create_list, update_list, delete_list, list_subscribers, list_subscriber_lists, get_subscriber, upsert_subscriber, update_subscriber, delete_subscriber, unsubscribe_subscriber, list_clients)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.campaignmonitor.connection')


class CredentialMaterialError(ValueError):
    "Stored Campaign Monitor credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Campaign Monitor stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Campaign Monitor stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Campaign Monitor credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Campaign Monitor credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Campaign Monitor connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Campaign Monitor project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Campaign Monitor project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.campaignmonitor.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Campaign Monitor configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Campaign Monitor configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Campaign Monitor configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Campaign Monitor configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
