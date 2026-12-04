# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, DELETE_USER_PROFILE_DEFINITION, GET_USER_PROFILE_DEFINITION, LIST_CAMPAIGNS_DEFINITION, LIST_CANVASES_DEFINITION, LIST_SEGMENTS_DEFINITION, TRIGGER_CAMPAIGN_SEND_DEFINITION, TRIGGER_CANVAS_SEND_DEFINITION, UPDATE_USER_PROFILE_DEFINITION
from ..models import CampaignsList, CanvasesList, DeleteUserProfileInput, GetUserProfileInput, ListCampaignsInput, ListCanvasesInput, ListSegmentsInput, SegmentsList, TargetedSendResult, TriggerCampaignSendInput, TriggerCanvasSendInput, UpdateUserProfileInput, UserDeleteResult, UserProfile, UserWriteResult

class Connection:

    __slots__ = ('_get_user_profile', '_update_user_profile', '_delete_user_profile', '_list_campaigns', '_list_canvases', '_list_segments', '_trigger_campaign_send', '_trigger_canvas_send', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_user_profile: Query[GetUserProfileInput, UserProfile],
        update_user_profile: Mutation[UpdateUserProfileInput, UserWriteResult],
        delete_user_profile: Mutation[DeleteUserProfileInput, UserDeleteResult],
        list_campaigns: Query[ListCampaignsInput, CampaignsList],
        list_canvases: Query[ListCanvasesInput, CanvasesList],
        list_segments: Query[ListSegmentsInput, SegmentsList],
        trigger_campaign_send: Mutation[TriggerCampaignSendInput, TargetedSendResult],
        trigger_canvas_send: Mutation[TriggerCanvasSendInput, TargetedSendResult],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_user_profile is None or update_user_profile is None or delete_user_profile is None or list_campaigns is None or list_canvases is None or list_segments is None or trigger_campaign_send is None or trigger_canvas_send is None:
            raise ValueError("Braze connection provider and operations are required")
        if get_user_profile.definition().operation != GET_USER_PROFILE_DEFINITION.operation:
            raise ValueError("Braze connection operation identity differs")
        if update_user_profile.definition().operation != UPDATE_USER_PROFILE_DEFINITION.operation:
            raise ValueError("Braze connection operation identity differs")
        if delete_user_profile.definition().operation != DELETE_USER_PROFILE_DEFINITION.operation:
            raise ValueError("Braze connection operation identity differs")
        if list_campaigns.definition().operation != LIST_CAMPAIGNS_DEFINITION.operation:
            raise ValueError("Braze connection operation identity differs")
        if list_canvases.definition().operation != LIST_CANVASES_DEFINITION.operation:
            raise ValueError("Braze connection operation identity differs")
        if list_segments.definition().operation != LIST_SEGMENTS_DEFINITION.operation:
            raise ValueError("Braze connection operation identity differs")
        if trigger_campaign_send.definition().operation != TRIGGER_CAMPAIGN_SEND_DEFINITION.operation:
            raise ValueError("Braze connection operation identity differs")
        if trigger_canvas_send.definition().operation != TRIGGER_CANVAS_SEND_DEFINITION.operation:
            raise ValueError("Braze connection operation identity differs")
        self.reference = reference
        self._get_user_profile = get_user_profile
        self._update_user_profile = update_user_profile
        self._delete_user_profile = delete_user_profile
        self._list_campaigns = list_campaigns
        self._list_canvases = list_canvases
        self._list_segments = list_segments
        self._trigger_campaign_send = trigger_campaign_send
        self._trigger_canvas_send = trigger_canvas_send
        self._client = client

    def get_user_profile(self) -> Query[GetUserProfileInput, UserProfile]:
        return self._get_user_profile

    def update_user_profile(self) -> Mutation[UpdateUserProfileInput, UserWriteResult]:
        return self._update_user_profile

    def delete_user_profile(self) -> Mutation[DeleteUserProfileInput, UserDeleteResult]:
        return self._delete_user_profile

    def list_campaigns(self) -> Query[ListCampaignsInput, CampaignsList]:
        return self._list_campaigns

    def list_canvases(self) -> Query[ListCanvasesInput, CanvasesList]:
        return self._list_canvases

    def list_segments(self) -> Query[ListSegmentsInput, SegmentsList]:
        return self._list_segments

    def trigger_campaign_send(self) -> Mutation[TriggerCampaignSendInput, TargetedSendResult]:
        return self._trigger_campaign_send

    def trigger_canvas_send(self) -> Mutation[TriggerCanvasSendInput, TargetedSendResult]:
        return self._trigger_canvas_send

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "braze.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Braze connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.braze.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Braze client is required")
    return Connection(reference, client.get_user_profile(), client.update_user_profile(), client.delete_user_profile(), client.list_campaigns(), client.list_canvases(), client.list_segments(), client.trigger_campaign_send(), client.trigger_canvas_send(), client)

setattr(new_connection, '__module__', 'dex_connectors.braze.connection')


def new_connection_with_operations(
    get_user_profile: Query[GetUserProfileInput, UserProfile],
    update_user_profile: Mutation[UpdateUserProfileInput, UserWriteResult],
    delete_user_profile: Mutation[DeleteUserProfileInput, UserDeleteResult],
    list_campaigns: Query[ListCampaignsInput, CampaignsList],
    list_canvases: Query[ListCanvasesInput, CanvasesList],
    list_segments: Query[ListSegmentsInput, SegmentsList],
    trigger_campaign_send: Mutation[TriggerCampaignSendInput, TargetedSendResult],
    trigger_canvas_send: Mutation[TriggerCanvasSendInput, TargetedSendResult],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_user_profile, update_user_profile, delete_user_profile, list_campaigns, list_canvases, list_segments, trigger_campaign_send, trigger_canvas_send)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.braze.connection')


class CredentialMaterialError(ValueError):
    "Stored Braze credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Braze stored credential does not match the connector credential fields")
        if set(material) - set(('rest_api_key',)):
            raise CredentialMaterialError("Braze stored credential does not match the connector credential fields")
        rest_api_key = material.get("rest_api_key")
        if rest_api_key is not None and not (isinstance(rest_api_key, str)):
            raise CredentialMaterialError("Braze credential rest_api_key has an invalid type")
        if not rest_api_key:
            raise CredentialMaterialError("Braze credential rest_api_key is required")
        return Credentials(SecretString(rest_api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Braze connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Braze project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Braze project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.braze.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Braze configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Braze configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    else:
        raise ValueError("Braze configuration baseUrl is required")
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Braze configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Braze configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
